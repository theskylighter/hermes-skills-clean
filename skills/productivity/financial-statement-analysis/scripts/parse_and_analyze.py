#!/usr/bin/env python3
"""
Credit card statement ingestion: PDF -> SQLite.

Steps per PDF: unlock, extract text (OCR for image-only PDFs), detect bank, parse,
normalize and categorize, check against the statement's printed totals, store.

This script does NOT write reports. scripts/cc_analysis/generate_reports.py is the
only report generator and reads the database this script fills.

Exit codes: 0 all statements fine, 2 some statements failed (the rest are stored and
reportable), 1 nothing usable.

Usage:
    python parse_and_analyze.py --input-dir ./input [--db-path DB] [--status-path run.json]
"""

import argparse
import hashlib
import json
import logging
import os
import re
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.cards import resolve_card_id
from scripts.categorization.category_map import categorize_merchant, load_category_map
from scripts.categorization.deduplicate import Transaction, TransactionDeduplicator
from scripts.categorization.merchants import BILL_PAYMENT, normalize_merchant
from scripts.parsers.detect_bank import Bank, detect_bank
from scripts.parsers.registry import auto_detect_parser, get_parser
from scripts.pdf_processing.unlock import (extract_text_from_pdf, is_encrypted, ocr_pdf,
                                           unlock_pdf_with_fallback)
from scripts.reconciliation import reconcile
from scripts.storage.sqlite_store import TransactionStore

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("cc_pipeline")

PARSER_VERSION = "3.0"
CC_DIR = Path("~/.hermes/scripts/cc_analysis").expanduser()


class StatementError(Exception):
    """A statement that could not be processed, with a message fit for the user."""


def previous_period_start(period_end: str) -> str:
    end = date.fromisoformat(period_end)
    last_of_prev = end.replace(day=1) - timedelta(days=1)
    return (last_of_prev.replace(day=min(end.day, last_of_prev.day)) + timedelta(days=1)).isoformat()


def date_from_filename(name: str) -> Optional[str]:
    """SBI names its files <number>_DDMMYYYY.pdf, dated the statement date."""
    m = re.search(r"_(\d{2})(\d{2})(20\d{2})\.pdf$", name)
    if not m:
        return None
    try:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


class CCAnalysisPipeline:
    def __init__(self, input_dir, db_path=None, state_path=None):
        self.input_dir = Path(input_dir)
        self.db_path = Path(db_path).expanduser() if db_path else CC_DIR / "cc_analysis.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.store = TransactionStore(self.db_path)
        self.dedup = TransactionDeduplicator(
            Path(state_path).expanduser() if state_path else CC_DIR / "state.json")
        self.category_map = load_category_map()

    # -- reading ------------------------------------------------------------

    def _open(self, pdf_path: Path, workdir: Path) -> Path:
        """Return a readable copy of the PDF, unlocking it if needed."""
        if not is_encrypted(pdf_path):
            return pdf_path
        ok, data, _ = unlock_pdf_with_fallback(
            pdf_path, dob=os.environ.get("CC_DOB"), pan=os.environ.get("CC_PAN"),
            card_last4=os.environ.get("CC_CARD_LAST4"), name=os.environ.get("CC_NAME"))
        if not ok:
            unset = [k for k in ("CC_NAME", "CC_CARD_LAST4") if not os.environ.get(k)]
            hint = f" (not set in .env: {', '.join(unset)})" if unset else ""
            raise StatementError(f"password-protected and none of the configured passwords open it{hint}")
        out = workdir / "unlocked.pdf"
        out.write_bytes(data)
        return out

    def _parse(self, text: str, bank_hint: Optional[Bank] = None):
        bank = bank_hint or detect_bank(text)[0]
        parser = get_parser(bank.value) if bank != Bank.UNKNOWN else auto_detect_parser(text)
        if not parser:
            raise StatementError("bank not recognised")
        meta = parser.extract_metadata(text)
        txns = parser.parse_transactions(text)
        debits = sum(t.amount for t in txns if t.txn_type == "debit")
        credits = sum(t.amount for t in txns if t.txn_type == "credit")
        check = reconcile(debits, credits, {**vars(meta), "fees": (meta.extra or {}).get("fees")})
        return bank, parser, meta, txns, check

    def _read(self, pdf: Path):
        """Try the text layer, then OCR if there is none or its totals don't add up."""
        attempts: List[Tuple[str, Any]] = []
        layout = extract_text_from_pdf(pdf)
        if layout.strip():
            bank = detect_bank(layout)[0]
            text = extract_text_from_pdf(pdf, raw=True) if bank == Bank.ICICI else layout
            attempts.append(("text", self._parse(text, bank)))
        if not attempts or attempts[0][1][4]["status"] == "mismatch" or not attempts[0][1][3]:
            logger.info("Text layer %s, trying OCR", "unusable" if attempts else "missing")
            try:
                # Page 1 normally holds everything; read further only if it doesn't add up.
                result = self._parse(ocr_pdf(pdf, max_pages=1))
                if result[4]["status"] != "reconciled":
                    result = self._parse(ocr_pdf(pdf, max_pages=4))
                attempts.append(("ocr", result))
            except StatementError:
                raise
            except Exception as e:
                if not attempts:
                    raise StatementError(f"image-only PDF and OCR failed: {e}")
                logger.warning("OCR failed: %s", e)
        rank = {"reconciled": 0, "unverified": 1, "mismatch": 2}
        source, best = min(attempts, key=lambda a: (rank[a[1][4]["status"]], not a[1][3]))
        return (source, *best)

    # -- one statement ------------------------------------------------------

    def process_pdf(self, pdf_path: Path) -> Dict[str, Any]:
        logger.info("Processing: %s", pdf_path.name)
        file_hash = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
        existing = self.store.get_statement_by_hash(file_hash)
        if existing and existing["parser_version"] == PARSER_VERSION and existing["status"] == "reconciled":
            return {"outcome": "skipped", "detail": "already processed"}
        if self.store.get_state(f"duplicate:{file_hash}") == PARSER_VERSION:
            return {"outcome": "skipped", "detail": "duplicate copy of a processed statement"}

        with tempfile.TemporaryDirectory() as td:
            try:
                pdf = self._open(pdf_path, Path(td))
            except StatementError as e:
                if not existing:
                    raise
                # Rows from an earlier run are still usable; just say they are unchecked.
                self._ensure_period(existing, pdf_path.name)
                existing = self.store.get_statement_by_hash(file_hash)
                if existing["period_end"] and any(
                        s["status"] == "reconciled" and s["id"] != existing["id"] for s in
                        self.store.find_cycle_statements(existing["card_id"], existing["period_end"])):
                    self.store.drop_statement(existing["id"])
                    self.store.set_state(f"duplicate:{file_hash}", PARSER_VERSION)
                    return {"outcome": "skipped", "detail": "older rows replaced by a verified copy"}
                self.store.reconcile_statement(existing["id"])
                return {"outcome": "stale", "detail": f"{e}; using earlier, unverified transactions"}
            source, bank, parser, meta, parsed, check = self._read(pdf)

        if not parsed:
            raise StatementError("no transactions found (layout not recognised)")

        period_end = meta.period_end or meta.statement_date or date_from_filename(pdf_path.name)
        if not period_end:
            period_end = max(d for d in (parser.parse_date(t.date) for t in parsed) if d)
            logger.warning("No statement date found; using last transaction %s", period_end)
        period_start = meta.period_start or previous_period_start(period_end)
        card_id = resolve_card_id(bank.value, meta.card_last4)

        # The same statement can arrive twice (e.g. original and a printed-to-image copy).
        siblings = self.store.find_cycle_statements(card_id, period_end)
        others = [s for s in siblings if s["file_hash"] != file_hash]
        if any(s["status"] == "reconciled" and s["parser_version"] == PARSER_VERSION for s in others):
            self.store.set_state(f"duplicate:{file_hash}", PARSER_VERSION)
            return {"outcome": "skipped", "detail": f"duplicate copy of {card_id} {period_end[:7]}"}
        replace_ids = [s["id"] for s in siblings]
        if existing and existing["id"] not in replace_ids:
            replace_ids.append(existing["id"])

        txns = self._normalize(parser, parsed, card_id)
        self.dedup.processed_hashes = self.store.transaction_hashes(exclude_statements=replace_ids)
        new = self.dedup.filter_new_transactions(txns)

        sid = self.store.save_statement({
            "file_hash": file_hash, "file_name": pdf_path.name, "file_path": str(pdf_path),
            "bank": bank.value, "card_id": card_id, "statement_date": meta.statement_date or period_end,
            "period_start": period_start, "period_end": period_end, "due_date": meta.due_date,
            "total_due": meta.total_due, "min_due": meta.min_due, "credit_limit": meta.credit_limit,
            "available_credit": meta.available_credit, "previous_balance": meta.previous_balance,
            "stated_purchases": meta.stated_purchases, "stated_credits": meta.stated_credits,
            "fees": (meta.extra or {}).get("fees"), "source": source,
            "transaction_count": len(new), "parser_version": PARSER_VERSION,
        }, [t.to_dict() for t in new], replace_ids)
        self.store.log_extraction({"statement_id": sid, "stage": "parse",
                                   "status": "success" if check["status"] == "reconciled" else "warning",
                                   "message": f"{len(new)} transactions, {check['status']} {check['note']}".strip(),
                                   "details": {"source": source, "duplicates": len(txns) - len(new)}})
        logger.info("%s: %d transactions via %s, %s", card_id, len(new), source, check["status"])
        return {"outcome": "processed", "detail": f"{card_id} {period_end[:7]}: {check['status']}",
                "status": check["status"], "note": check["note"]}

    def _normalize(self, parser, parsed, card_id: str) -> List[Transaction]:
        out = []
        for t in parsed:
            iso = parser.parse_date(t.date)
            if not iso:
                raise StatementError(f"unreadable transaction date {t.date!r}")
            merchant = normalize_merchant(t.merchant)
            kind = ("purchase" if t.txn_type == "debit" else
                    "payment" if merchant == BILL_PAYMENT else "refund")
            category = ("Bill Payment" if kind == "payment" else
                        categorize_merchant(merchant, self.category_map)
                        or t.metadata.get("category_hint") or "Uncategorized")
            out.append(Transaction(date=iso, merchant=merchant, amount=abs(t.amount), category=category,
                                   card=card_id, type=t.txn_type, raw_merchant=t.raw_merchant, hash="",
                                   txn_ref=str(t.metadata.get("txn_ref") or ""), kind=kind))
        return out

    def _ensure_period(self, stmt: Dict[str, Any], file_name: str):
        if not stmt.get("period_end"):
            dates = [t["date"] for t in self.store.get_transactions() if t["statement_id"] == stmt["id"]]
            end = date_from_filename(file_name) or max(dates, default=None)
            if end:
                self.store.set_statement_period(stmt["id"], previous_period_start(end), end)

    # -- all statements -----------------------------------------------------

    def run(self) -> Dict[str, Any]:
        results: Dict[str, Any] = {"run_date": datetime.now().isoformat(timespec="seconds"),
                                   "processed": [], "skipped": [], "warnings": [], "errors": []}
        for pdf in sorted(self.input_dir.rglob("*.pdf")):
            try:
                r = self.process_pdf(pdf)
                bucket = {"processed": "processed", "skipped": "skipped", "stale": "warnings"}[r["outcome"]]
                results[bucket].append({"file": pdf.name, "detail": r["detail"]})
                if r.get("status") in ("mismatch", "unverified"):
                    results["warnings"].append({"file": pdf.name, "detail": r["note"]})
            except StatementError as e:
                logger.error("%s: %s", pdf.name, e)
                results["errors"].append({"file": pdf.name, "detail": str(e)})
            except Exception as e:  # one bad PDF must never stop the others
                logger.exception("Unexpected failure on %s", pdf.name)
                results["errors"].append({"file": pdf.name, "detail": f"{type(e).__name__}: {e}"})

        self.store.update_rollups()
        self.dedup.processed_hashes = self.store.transaction_hashes()
        self.dedup._save_state()
        results["statements_in_db"] = len(self.store.get_all_statements())
        return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Credit card statement ingestion")
    ap.add_argument("--input-dir", required=True)
    ap.add_argument("--db-path")
    ap.add_argument("--state-path")
    ap.add_argument("--status-path", help="Write the run result as JSON for the report step")
    args = ap.parse_args()

    results = CCAnalysisPipeline(args.input_dir, args.db_path, args.state_path).run()
    if args.status_path:
        Path(args.status_path).write_text(json.dumps(results, indent=2))

    print(f"Processed: {len(results['processed'])}  Skipped: {len(results['skipped'])}  "
          f"Warnings: {len(results['warnings'])}  Errors: {len(results['errors'])}")
    for level in ("warnings", "errors"):
        for item in results[level]:
            print(f"  {level[:-1].upper()}: {item['file']}: {item['detail']}")

    if not results["statements_in_db"]:
        return 1
    return 2 if results["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
