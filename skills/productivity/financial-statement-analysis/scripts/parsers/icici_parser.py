"""
ICICI Amazon Pay Card Statement Parser

Handles both forms of the statement:

* Text PDF (use `pdftotext -raw`). ICICI scrambles the text layer: every row is
  present twice, once with a readable but WRONG amount (e.g. 156.67) and once with
  the amount in a remapped font (`HOO.QQ`), which is what the page actually shows
  (188.00). Only the remapped amount is used.
* OCR text from an image-only PDF, where amounts are plain digits.

Either way the caller should check the result against the statement's own printed
totals (see scripts/reconciliation.py) before trusting it.
"""

import re
from datetime import date, timedelta
from itertools import product
from typing import Dict, List, Optional, Tuple

from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser

# Remapped digit font: H..P are 1..9 and Q is 0.
_GLYPHS = str.maketrans("HIJKLMNOPQ", "1234567890")
_ENCODED = r"[H-Q]{1,3}(?:,[H-Q]{2,3})*\.[H-Q]{2}"
# Last form is OCR reading "3,990.99" as "3.99099".
_PLAIN = r"\d[\d,]*\.\d{2}|\d[\d,]{2,}|\d{1,3}\.\d{5}"
_ENCODED_RE = re.compile(rf"(?<![A-Za-z]){_ENCODED}(?![A-Za-z])")

_ROW_START = re.compile(r"(\d{1,2}/\d{1,2}/\d{4})\s+(\d{9,13})\s+(.*)$")
# CR in any case, plus what OCR makes of it: "¢R", "C R", or just "R".
_CR = r"(?:[Cc¢€(]\s?[Rr]|R)"
_CR_LINE = re.compile(r"^[Cc¢]\s?[Rr][.|]?$")
# Reward points, negative on refunds. OCR may turn the hyphen into a dash or minus
# sign, and may misread a lone digit as a letter or degree sign.
_POINTS = r"[-\u2010-\u2015\u2212]?\d{1,5}|[°ºoOa]"
# Tail of a row: reward points, amount, optional CR, optional stray table rule
_ROW_TAIL = re.compile(rf"^(.*?)\s+({_POINTS})\s+({_ENCODED}|{_PLAIN})\s*({_CR})?[\s.|]*$")
_SECTION_END = re.compile(r"International Spends|^\s*#|Credit Limit|IMPORTANT MESSAGES|EARNINGS")


def decode_glyphs(token: str) -> str:
    return token.translate(_GLYPHS)


def parse_points(token: str) -> int:
    """Signed reward points; 0 when OCR left something unreadable."""
    digits = re.sub(r"\D", "", token)
    if not digits:
        return 0
    return int(digits) if token[0].isdigit() else -int(digits)


@register_parser
class ICICIParser(BaseParser):
    bank_name = "icici"
    identification_keywords = [
        "ICICI Bank", "Amazon Pay ICICI",
        "iMobile Pay", "Amazon Pay balance"
    ]
    transaction_patterns: List[str] = []

    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        scrambled = bool(_ENCODED_RE.search(text))
        rows: Dict[str, ParsedTransaction] = {}
        order: List[str] = []
        lines = [ln.strip() for ln in text.splitlines()]

        for i, line in enumerate(lines):
            start = _ROW_START.search(line)
            if not start:
                continue
            date_str, ref, rest = start.groups()

            # Long merchants wrap: join following lines until the row has its amount.
            tail = _ROW_TAIL.match(rest)
            j = i + 1
            while not tail and j < len(lines) and j <= i + 3:
                if _ROW_START.search(lines[j]) or _SECTION_END.search(lines[j]):
                    break
                rest = f"{rest} {lines[j]}"
                tail = _ROW_TAIL.match(rest)
                j += 1
            if not tail:
                continue

            merchant, points_token, amount_token, cr = tail.groups()
            encoded = bool(re.fullmatch(_ENCODED, amount_token))
            if scrambled and not encoded:
                continue  # decoy amount; the real one is in the remapped copy of this row

            # The CR flag can wrap onto a line of its own.
            if not cr and j < len(lines) and _CR_LINE.match(lines[j]):
                cr = lines[j]
                rest = f"{rest} {cr}"

            if encoded:
                amount = float(decode_glyphs(amount_token).replace(",", ""))
            else:
                if re.fullmatch(r"\d{1,3}\.\d{5}", amount_token):
                    amount_token = amount_token.replace(".", "")
                amount = self.normalize_amount(amount_token, ocr=True)
            # A CR flag or negative reward points both mean money came back.
            points = parse_points(points_token)
            is_credit = bool(cr) or points < 0

            if ref not in rows:
                order.append(ref)
            rows[ref] = ParsedTransaction(
                date=date_str,
                merchant=merchant.strip(),
                amount=amount,
                txn_type="credit" if is_credit else "debit",
                raw_line=rest,
                metadata={"txn_ref": ref, "reward_points": points},
                raw_merchant=merchant.strip(),
            )
        return [rows[r] for r in order]

    # -- metadata -----------------------------------------------------------

    @staticmethod
    def _amounts(line: str) -> List[float]:
        """All money values on a line, decoding remapped digits."""
        found = _ENCODED_RE.findall(line)
        if found:
            return [float(decode_glyphs(t).replace(",", "")) for t in found]
        return [float(t.replace(",", "")) for t in re.findall(r"\d[\d,]*\.\d{2}", line)]

    @staticmethod
    def _find_summary(values: List[List[float]], ocr: bool) -> Optional[Tuple[float, ...]]:
        """Find (total due, previous, purchases, cash advances, credits).

        The accounting identity picks out the right numbers:
        previous + purchases + cash advances - credits = total due.
        A nil or credit-balance statement gives a total due of zero or below.

        OCR can read the rupee sign as a digit (₹3,990.99 -> 33,990.99), so there each
        figure is also tried without its first digit; the identity decides.
        """
        def readings(x: float) -> List[Tuple[float, int]]:
            s = f"{x:.2f}"
            return [(x, 0)] + ([(float(s[1:]), 1)] if ocr and s[1] != "." else [])

        def combos(window: List[float]) -> List[Tuple[int, Tuple[float, ...]]]:
            """(how many figures were altered, figures), fewest altered first."""
            found = [(sum(n for _, n in c), tuple(x for x, _ in c))
                     for c in product(*map(readings, window))]
            return sorted(found, key=lambda c: c[0])

        def due_of(prev: float, purchases: float, cash: float, credits: float) -> float:
            return round(prev + purchases + cash - credits, 2)

        # OCR puts the total due on the same line, just before the other four.
        for v in values:
            for k in range(len(v) - 4):
                for _, (due, *parts) in combos(v[k:k + 5]):
                    actual = due_of(*parts)
                    if (parts[0] or parts[1]) and abs(abs(actual) - due) < 0.01:
                        return (actual, *parts)

        # In the text layer the four stand alone and the total is printed elsewhere.
        printed = [r for v in values for x in v for r, _ in readings(x)]
        windows = [v[k:k + 4] for v in values for k in range(1 if len(v) > 4 else 0, len(v) - 3)]
        matches = []
        for window in windows:
            for altered, parts in combos(window):
                due = due_of(*parts)
                if not (parts[0] or parts[1]):
                    continue
                if due == 0 or any(abs(abs(due) - x) < 0.01 for x in printed):
                    matches.append((altered, due <= 0, (due, *parts)))
        # Exact readings beat altered ones; then prefer a statement with something owing.
        return min(matches, key=lambda m: m[:2])[2] if matches else None

    def extract_metadata(self, text: str) -> StatementMetadata:
        md = StatementMetadata(bank="icici", extra={})
        # Everything needed is on page 1; later pages hold worked examples full of
        # sample "Minimum Amount Due" and "Credit Limit" figures.
        text = text.split("\f")[0]
        lines = text.splitlines()

        m = re.search(r"\b\d{8}_(\d{4})\b", text)
        if m:
            md.card_last4 = m.group(1)

        month = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
        long_date = rf"{month}\s+\d{{1,2}}[,.]\s*\d{{4}}"
        fix = lambda d: self.parse_date(re.sub(r"[,.]\s*", ", ", d))

        period = re.search(rf"Statement period\s*:?\s*({long_date})\s+to\s+({long_date})", text, re.I)
        if period:
            md.period_start, md.period_end = fix(period.group(1)), fix(period.group(2))

        # Statement date precedes due date; both stand alone on (the start of) a line.
        standalone = [d for d in (fix(x) for x in re.findall(rf"^\s*({long_date})", text, re.M)) if d]
        standalone = sorted(set(standalone))
        if len(standalone) == 1 and md.period_end and standalone[0] > md.period_end:
            md.due_date = standalone[0]  # only the due date was readable
        elif standalone:
            md.statement_date = standalone[0]
            if len(standalone) > 1:
                md.due_date = standalone[1]
        md.statement_date = md.statement_date or md.period_end
        if md.statement_date and not md.period_end:
            end = date.fromisoformat(md.statement_date)
            prev_close = (end.replace(day=1) - timedelta(days=1))
            prev_close = prev_close.replace(day=min(end.day, prev_close.day))
            md.period_end = md.statement_date
            md.period_start = (prev_close + timedelta(days=1)).isoformat()

        values = [(i, self._amounts(ln)) for i, ln in enumerate(lines)]
        values = [(i, v) for i, v in values if v]

        summary = self._find_summary([v for _, v in values], ocr=not _ENCODED_RE.search(text))
        if summary:
            md.total_due, md.previous_balance, purchases, cash, md.stated_credits = summary
            md.stated_purchases = round(purchases + cash, 2)

        # Credit limit row: limit, available, cash limit, available cash
        for i, v in values:
            if len(v) >= 4 and v[0] >= v[1] and v[0] >= 5000 and v[0] % 500 == 0 and v[2] <= v[0]:
                md.credit_limit, md.available_credit = v[0], v[1]
                md.extra["cash_limit"] = v[2]
                break

        # Minimum due: labelled in OCR text; in the raw text layer it is the smaller of
        # the two values printed twice in the summary box, just before the total.
        m = re.search(r"Minimum Amount due(?:[^\d\n]*\n)?[^\d\n]{0,12}(\d[\d,]*\.\d{2})", text, re.I)
        if md.total_due is not None and md.total_due <= 0:
            md.min_due = 0.0
        elif m and md.total_due and float(m.group(1).replace(",", "")) <= md.total_due:
            md.min_due = float(m.group(1).replace(",", ""))
        elif md.total_due is not None:
            pairs = [v[0] for _, v in values if len(v) == 2 and v[0] == v[1]]
            smaller = [x for x in pairs if 0 < x < md.total_due]
            if smaller:
                md.min_due = smaller[0]
        return md
