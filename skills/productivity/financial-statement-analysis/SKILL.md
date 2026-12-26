---
name: financial-statement-analysis
category: productivity
description: Analyze credit card PDFs into spending reports with charts.
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, credit-card, pdf, analysis, reporting, automation, sqlite]
    related_skills: [pdf, xlsx, document-to-action-items, cron-scheduler, email-himalaya]
---

# Financial Statement Analysis Skill v2.0

## When to Use
- User provides credit card or bank statement PDFs and wants a spending analysis report
- Recurring monthly/quarterly expense review across multiple cards
- Need multi-format output (PDF for sharing, HTML for interactive charts, Markdown for Obsidian, JSON for programmatic reuse)
- **Automated monthly pipeline** via cron-scheduler with email gateway integration

Covers the full pipeline: PDF unlock → text extraction → bank detection → transaction parsing → categorization → deduplication → SQLite storage → multi-format report generation → multi-channel delivery → Obsidian vault storage.

## Supported Statement Formats
- **SBI Card** (PDF tax invoice format with transaction table)
- **ICICI Amazon Pay Card** (PDF with spends overview table — actual layout is `Date TxnRef Merchant RewardPoints Amount [C/D]`, single-digit day/month possible. Working regex: `r"(\\d{1,2}/\\d{1,2}/\\d{4})\\s+(\\d+)\\s+(.+?)\\s+(?:(\\d+)\\s+)?([\\d,]+\\.?\\d*)\\s*([CDR]?)?\\s*$"` — groups: date, txn_ref, merchant, reward_points(optional), amount, cd_flag(optional). Older parsers expected `SerNo Date TxnRef Merchant Category% Intl# Amount RewardPoints` and matched zero transactions — verify against real OCR'd text before trusting output)
- **Slice Card** (PDF with UPI transaction list — current layout is a 3-line block: merchant+amount / prefix letter / date • mode; legacy single-line also supported)
- **HDFC Bank** (stub parser — extendable)
- **Axis Bank** (stub parser — extendable)
- **Kotak Mahindra** (stub parser — extendable)
- **Yes Bank** (stub parser — extendable)
- **CSB Bank** (stub parser — extendable)
- **Federal Bank** (stub parser — extendable)
- **IDFC First Bank** (stub parser — extendable)
- **Generic fallback** (heuristic extraction for unknown formats)
- **Extensible**: add new parsers to `scripts/parsers/` following the registry pattern

## Architecture Overview

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Email Gateway  │────▶│  PDF Processing  │────▶│  Cron Scheduler │
│  (IMAP/SMTP)    │     │  (Pipeline)      │     │  (monthly)      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  SQLite Storage     │
                    │  (transactions,     │
                    │   statements,       │
                    │   user_cards,       │
                    │   card_benefits)    │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  Report Generation  │
                    │  (PDF, HTML, MD,    │
                    │   JSON)             │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  Multi-Channel      │
                    │  Delivery           │
                    │  (Telegram, Email,  │
                    │   Obsidian)         │
                    └─────────────────────┘
```

## Procedure

### 1. Extract Text from PDFs (with unlock support)
```bash
# Auto-unlock password-protected PDFs (DOB, PAN, card last4 patterns)
pdftotext "input.pdf" -
```
- **NEW**: `scripts/pdf_processing/unlock.py` — tries DOB (DDMMYYYY), PAN, card last4, custom patterns via `pikepdf`
- Uses `pdftotext` (poppler-utils) via terminal — fast, no OCR needed for digital PDFs
- Falls back to `pdfplumber` table extraction, then OCR, then local LLM (future)
- Save full text output to temp file for parsing

### 2. Auto-Detect Bank & Parse Transactions
- **NEW**: `scripts/parsers/detect_bank.py` — keyword + regex based detection with confidence scoring
- **NEW**: `scripts/parsers/registry.py` — pluggable parser architecture with `@register_parser` decorator
- Each bank parser in `scripts/parsers/{bank}_parser.py` implements `BaseParser` interface
- Normalize fields: `date`, `merchant`, `category`, `amount`, `type` (debit/credit), `card`, `bank`
- Handle credits (payments, refunds) as negative amounts

### 3. Categorize Spend
- **NEW**: `scripts/categorization/category_map.py` — loads YAML mapping, supports fuzzy matching
- Default categories: Shopping, Food Delivery, Groceries, Wallet Load, Entertainment, Travel, Food/Dining, Subscriptions, Services, Personal Transfer, Transport
- **NEW**: Auto-learn new merchants via `add_merchant_mapping()` 
- Flag wallet loads and high-frequency merchants for insights

### 4. Deduplication & SQLite Storage
- **NEW**: `scripts/categorization/deduplicate.py` — SHA256 hash of (date|merchant|amount|card|type) with persistent state file
- **NEW**: `scripts/storage/sqlite_store.py` — full relational schema:
  - `transactions` — indexed by hash, date, card, bank
  - `statements` — metadata, file_hash for idempotency
  - `user_cards` — card registry with nickname, type, network
  - `card_benefits` — reward rates per category per card (for optimization)
  - `pipeline_state` — key-value state
  - `extraction_log` — debugging audit trail

### 5. Compute Portfolio Metrics
- Per-card: total due, min due, credit limit, available credit, utilization %, transaction count
- Aggregate: total due, total limit, total available, overall utilization
- Category totals, percentages, transaction counts, avg/txn
- Top merchants by spend
- Large transactions (>₹500 threshold)
- **NEW**: Monthly trend, card optimization data

### 6. Generate Insights
- **Positive**: Low utilization (<30%), no interest/fees, rewards earning
- **Optimization**: Wallet loads (lose cashback), high-frequency food delivery, high-utilization cards, subscription audit
- **Upcoming fee changes**: Extract from statement "Important Messages" sections
- **NEW**: Card optimization — per-transaction best-card advisor, N-card portfolio optimizer (uses `card_benefits` table)
- **Actionable recommendations**: Numbered, specific, with estimated savings

### 7. Produce Outputs
| Format | Tool | Use Case |
|--------|------|----------|
| **Interactive HTML** | Chart.js via `execute_code` | Browser viewing, drilling into charts |
| **PDF** | Playwright (`chromium` headless) | Sharing, printing, archival |
| **Markdown** | `execute_code` + `write_file` | Obsidian vault, searchable notes |
| **JSON** | `execute_code` | Programmatic reuse, further analysis |

- After processing current PDFs, `CCAnalysisPipeline.run_analysis()` loads ALL DB transactions (not just current-run), rebuilds `monthly_rollups`, `category_rollups`, `merchant_rollups` via `self.store.update_rollups()`, and stores `statement_meta` with parsed vs stated due reconciliation (`processed` vs `mismatch` status).
- Each parsed statement is stored as a row in `transactions` with its hash; dedup hash is saved to `state.json` only after the DB insert succeeds (call `self.deduplicator.add_transaction(txn)` after each `insert_transaction()`).
- Report summary is built from DB rows (all statements), not just current-run files, so re-runs produce cumulative data.

- Save Markdown to Obsidian vault: `~/Documents/Obsidian Vault/Hermes/Shopping/CC_Expense_Analysis_<YYYYMM>.md`
- Save PDF/HTML/JSON to `~/.hermes/scripts/cc_analysis/output/`
- Include Table of Contents for reports >5 sections

### 8. Automated Monthly Pipeline (Cron) — LIVE
- `~/.hermes/scripts/monthly_cc_analysis.sh` — cron wrapper; calls the skill's `scripts/parse_and_analyze.py` via `/usr/bin/python3` (default `python3` on PATH lacks yaml/playwright)
- **Live job**: `Monthly CC Analysis` (ID `CRON_JOB_ID_PLACEHOLDER`), cron `0 22 20-28 * *` (10 PM daily 20th–28th per user preference — statements arrive ~20th–21st, so running daily covers all cards without manual sync), deliver `telegram:TELEGRAM_CHAT_ID_PLACEHOLDER`
- Input: PDFs <35 days old in `~/.hermes/cache/documents/native-inputs` (statements uploaded to Discord land there) AND `~/.hermes/cache/documents/` (email gateway caches as `doc_*.pdf`) — wrapper scans both, skips `CC_Analysis_*.pdf` to avoid self-ingestion loop
- **Delivery**: Telegram (PDF + summary), Email (HTML attachment, optional SMTP env), Obsidian (Markdown)
- **State tracking**: `state.json` with processed file hashes, last statement dates

### 9. Daily Due Date Reminders (Complementary)
- **NEW**: `~/.hermes/scripts/daily_cc_reminders.sh` — cron wrapper for daily checks
- **NEW**: `scripts/cc_due_reminders.py` — checks due dates, sends Telegram reminders at 7/3/1/0 days before
- **Live job**: `Daily CC Due Reminders` (ID `CRON_JOB_ID_PLACEHOLDER`), daily 09:00, deliver `telegram:TELEGRAM_CHAT_ID_PLACEHOLDER` — resumed Dec 21 2026 after token fix
- **Paid tracking**: `reminder_state.json` with `paid_dates` per card/month to suppress reminders after payment
- **Reminder intervals**: 7 days, 3 days, 1 day, due date (0), overdue (next day)

## Tooling
- **PDF extraction**: `terminal` + `pdftotext` (poppler-utils) + `pikepdf` (unlock)
- **Parsing/analysis**: `execute_code` (Python) — `scripts/parse_and_analyze.py`
- **Charts**: Chart.js embedded in HTML output
- **PDF generation**: Playwright via `execute_code` (async)
- **Obsidian write**: `write_file` to vault path
- **SQLite**: `sqlite3` stdlib via `scripts/storage/sqlite_store.py`
- **Cron**: `cron-scheduler` skill with `no_agent=True` wrapper

## Project Structure

financial-statement-analysis/
├── SKILL.md
├── references/
│   ├── parsers.md           # Regex patterns per bank
│   ├── category-map.md      # Legacy reference (YAML preferred)
│   ├── fee-changes.md       # Upcoming fee changes
│   └── email-automation-workflow.md  # Architecture doc
├── data/
│   └── cards/
│       ├── sbi_cashback.yaml + _benefits.yaml
│       ├── icici_amazon_pay_prime.yaml + _benefits.yaml
│       ├── slice_super.yaml + _benefits.yaml
│       └── ... (8 cards total)
├── scripts/
│   ├── parse_and_analyze.py          # Main pipeline CLI
│   ├── cc_due_reminders.py           # Daily due date checker
│   ├── pdf_processing/
│   │   └── unlock.py                 # PDF password unlock
│   ├── parsers/
│   │   ├── registry.py               # Parser registry + base class
│   │   ├── detect_bank.py            # Bank auto-detection
│   │   ├── sbi_parser.py             # SBI Card parser
│   │   ├── icici_parser.py           # ICICI Amazon Pay parser
│   │   ├── slice_parser.py           # Slice Card parser
│   │   ├── generic_parser.py         # Fallback heuristic parser
│   │   └── *_parser.py               # Stubs for HDFC, Axis, Kotak, etc.
│   ├── categorization/
│   │   ├── category_map.py           # Merchant → category (YAML + fuzzy)
│   │   └── deduplicate.py            # Hash-based deduplication
│   ├── storage/
│   │   └── sqlite_store.py           # SQLite relational storage
│   ├── optimization/
│   │   └── (future: card_advisor.py)
│   └── reports/                      # Historical insight report generators
│       ├── trend_report.py           # Month-over-month category/trend analysis
│       ├── category_drift.py         # Category shifts + --recategorize
│       ├── merchant_heatmap.py       # Merchant × month spend heatmap
│       ├── card_utilization.py       # Per-card spend + credit utilization
│       └── reconcile.py              # Parsed vs stated due-date reconciliation
├── templates/
│   └── (future: report-template.html)
├── cron/
│   ├── monthly_cc_analysis.sh        # Monthly analysis wrapper
│   └── daily_cc_reminders.sh         # Daily reminders wrapper
├── migrate_historical.py             # One-time schema migration + rollup backfill
└── scripts/storage/sqlite_store.py   # Now includes insert_statement_meta(), update_rollups(), get_rollups(), get_category_rollups(), get_merchant_rollups()
```

## Pitfalls
- **Don't assume PDF structure is stable** — banks change statement layouts; always verify parser output against raw text before trusting
- **Wallet loads ≠ purchases** — Amazon Pay / wallet loads don't earn same cashback; flag separately in insights
- **Utilization per card matters** — Slice at 8.4% on ₹25k limit is riskier than ICICI at 3.5% on ₹1.5L; report per-card utilization
- **Statement periods differ** — Align by calendar month, not statement date; note period in report
- **Credits are negative amounts** — Payments/refunds must subtract from spend totals; don't double-count
- **Merchant names are noisy** — Normalize (e.g., `SWIGGY_FOOD`, `AMAZON_ECOMMERCE`) before categorization; maintain mapping file
- **Merchant data integrity in reports** — Reports must query `merchant_rollups` table (card_id, year, month, merchant, total_spend, txn_count) for merchant data, NOT `monthly_rollups` card totals. Card names (Slice Card, SBI ELITE, ICICI Amazon Pay) must never appear as merchants in merchant tables/charts. Before generating reports, rebuild rollups from `transactions` table if merchant data looks wrong: `DELETE FROM merchant_rollups; INSERT INTO merchant_rollups SELECT card, CAST(substr(statement_month,1,4) AS INTEGER), CAST(substr(statement_month,6,2) AS INTEGER), merchant, ROUND(SUM(CASE WHEN txn_type='debit' THEN amount ELSE 0 END),2), COUNT(*) FROM transactions WHERE statement_month IS NOT NULL AND txn_type='debit' GROUP BY card, statement_month, merchant;`
- **Obsidian math rendering** — Use LaTeX delimiters `$...$` / `$$...$$`, never backticks for math symbols
- **Playwright async** — Must run in async context; use `asyncio.run()` wrapper in `execute_code`
- **Cron wrapper exit codes** — Must `exit $EXIT_CODE` in bash wrapper; unconditional success logging hides failures
- **Agent-based cron lacks connector tokens** — Use `no_agent=True` script for delivery; script handles API calls directly
- **Email gateway credentials not in cron session** — Agent-based cron jobs lack connector tokens
- **PDF unlock graceful degradation** — Guard `pikepdf` import with try/except; raise clear `RuntimeError` if unlock attempted without it installed
- **Parser relative imports** — Parsers in `scripts/parsers/` are a package; use `from .registry import` not `from scripts.parsers.registry import`
- **Deduplication state** (`state.json`) must survive across runs; write atomically, load on init
- **Dedup hash must carry an occurrence index** — hashing only `date|merchant|amount|card|type` collapses two genuinely separate identical charges on the same day (two ₹15 payments to one merchant) into one and understates the total. Suffix the hash with the occurrence count of that key within the current batch: a cross-statement repeat keeps the same index and is dropped, a real extra charge gets a higher index and is kept. After any parser change, reconcile the summed debits against the statement's stated total before trusting the report.
- **A statement marked already-processed yields an empty report** — the pipeline skips files whose hash is in the DB and then writes the report from the current run only, so a re-run of an already-ingested statement produces a ₹0 report even though the rows are in SQLite. To regenerate, delete that statement's rows (and its dedup hashes) and re-run; don't read the blank report as "no spend".
- **Report summary only reflects current-run statements** — `run_analysis()` builds `all_transactions`/`all_statements` only from files processed in the current invocation. Previously ingested statements in SQLite are excluded from the summary, so a re-run with no new PDFs shows ₹0 even though the DB holds spend data. Fix: after processing current PDFs, load all statements from `store.get_all_statements()` and all transactions from `store.get_transactions()`, then rebuild `all_statements`/`all_transactions` from DB rows before generating the summary and reports.
- **PDF unlock fallback order** — Try `pdftotext` without password first; only invoke `pikepdf` if text extraction fails or shows encryption
- **pikepdf `save_to_bytes()` removed in v10.x** — `pikepdf.Pdf.save_to_bytes()` does not exist in pikepdf 10.x; calling it raises `AttributeError` which is swallowed by the broad `except Exception` and the PDF silently fails to unlock. Save to a temp file with `pdf.save(tmp_path)` then read bytes with `tmp_path.read_bytes()`, and `tmp_path.unlink(missing_ok=True)` in a `finally`.
- **Garbled font encoding in ICICI PDFs** — Custom fonts can turn summary amounts into character garbage (e.g. `` `M,NLO.JN ``). Use `pdftotext -raw` mode to get readable transaction amounts; summary figures may still be unrecoverable and should be noted as undecoded rather than guessed.
- **Merchant normalization before categorization** — Apply uppercase + underscore collapse + punctuation stripping before `category_map.py` lookup
- **Amount sign convention** — Store absolute values in DB; `txn_type` ('debit'/'credit') tracks direction; credits subtract from totals
- **SQLite connection pooling** — Use context manager with `row_factory=sqlite3.Row`; enable foreign keys; commit explicitly
- **Playwright headless PDF** — Wait for Chart.js render (`page.wait_for_timeout(2000)`) before `page.pdf()`; print_background=True for charts
- **Chart canvas sizing for PDF** — HTML charts rendered via Playwright need a `chart-wrapper` div with fixed `height: 340px` and `width: 100%`; canvas without fixed height renders too small/cut off in PDF. Set `maintainAspectRatio: true` and `responsive: false` in Chart.js config — `responsive: true` stretches the canvas to fill its container in Playwright's fixed viewport, distorting donut circles into ovals and warping bar proportions. Keep canvas width/height modest (e.g. 340×255) so charts fit inside A4 pages with margins without scaling artifacts.
- **Chart.js `document.getElementById()` template syntax** — In `generate_reports.py` `chart_container()`, the JS must close the paren before the config object: `document.getElementById('{chart_id}'), {`. Missing `)` produces `new Chart(document.getElementById('spendDonut', { ... });` which throws `missing ) after argument list` and all charts fail silently. Verify by loading the generated HTML in Playwright and checking `typeof Chart` + `Chart.getChart(el)` per canvas.
- **PDF page overflow in multi-section reports** — A4 pages overflow when CSS uses generous padding/font sizes and tables/charts stack vertically across sections. Before generating, compact all CSS: body padding ≤16px, page padding ≤16px, h1 ≤24px/h2 ≤17px, table td padding ≤4px 8px, table font-size ≤11px, chart canvas ≤340×255. Verify page count with `pdfinfo` — each report section should occupy exactly one page; if a section spills, shrink the preceding section's elements, not the page margins.
- **Footer inside page div** — Place the report footer inside the last `.page` div, not after `</body>`. A footer rendered outside all page divs creates an extra blank page with only the footer text.
- **Cron env vars for unlock** — Pass `CC_DOB`, `CC_PAN`, `CC_CARD_LAST4` via wrapper script or `~/.hermes/.env`; cron session has no interactive input
- **python3 on PATH ≠ /usr/bin/python3** — the Hermes tools python lacks `yaml`/`playwright`; wrappers must call `/usr/bin/python3` explicitly
- **Pipeline sys.path** — `parse_and_analyze.py` must insert `Path(__file__).parent.parent` (skill root), not `parent`, or `from scripts.* import` fails with ModuleNotFoundError
- **Skip CC_Analysis_*.pdf in input scan** — The monthly wrapper copies all PDFs <35 days old into `cc_analysis/input/`, but previously generated `CC_Analysis_YYYYMM.pdf` reports accumulate there and get re-scanned as statements, producing an "unknown" bank statement with zero transactions. Add a basename check `[[ "$(basename "$pdf")" == CC_Analysis_*.pdf ]] && continue` before copying in both the `native-inputs` and `cache/documents` scan loops.
- **Argparse strings aren't Paths** — `CCAnalysisPipeline` must coerce `--db-path`/`--state-path` with `Path(...).expanduser()`; wrappers pass CLI strings
- **TELEGRAM_BOT_TOKEN lives in ~/.hermes/.env, not the cron env** — no_agent scripts don't inherit it; wrappers grep it from `.env` and `export` it (Python reads `os.environ`, so bare assignment is not enough)
- **native-inputs cache is pruned** — uploaded statement PDFs disappear over time; the monthly wrapper only sees PDFs <35 days old, so run it within the statement month
- **Email gateway `EMAIL_ALLOWED_USERS` nullifies `EMAIL_ALLOW_ALL_USERS`** — The sender gate checks `not allowed_raw` before falling back to allow-all; if `EMAIL_ALLOWED_USERS` has any entries, `EMAIL_ALLOW_ALL_USERS=true` does nothing. Either keep `EMAIL_ALLOWED_USERS` empty, or list every address that should pass the gate.
- **Gmail forwarding rewrites `From:`** — When you forward mail, the `From:` header becomes your forwarder's address (e.g. `EMAIL_PLACEHOLDER`), not the original bank sender. Allowlisting bank addresses won't catch forwarded statements; allowlist your forwarder address instead.
- **Self-addressed mail is dropped** — the sender gate rejects any `From:` equal to the gateway's own address, so you cannot forward a statement from `EMAIL_PLACEHOLDER` to itself. Always forward from a different account (e.g. `EMAIL_PLACEHOLDER` or `EMAIL_PLACEHOLDER`).
- **First connect marks all pre-existing mail seen** — on a connect with no saved seen-UID snapshot, `_probe_imap` adds every existing UID to the seen-set, so statements that arrived before that reconnect are permanently skipped. Re-forward only AFTER a fresh gateway reconnect; new arrivals get new UIDs not in the skip-set.
- **Fresh attachments cache to `cache/documents/doc_*.pdf`, not `native-inputs/`** — the email gateway's `cache_document_from_bytes` writes to the cache root; only Discord/Telegram uploads land in `native-inputs/`. The monthly wrapper must scan both.
- **`grep ... || true` under `set -euo pipefail`** — `grep` exits 1 when no match is found, which aborts the wrapper. Append `|| true` to every `grep ... | cut ...` fallthrough that reads optional env vars like `CC_PAN`, `CC_CARD_LAST4`, `TELEGRAM_BOT_TOKEN`.
- **Parser `datetime` import missing** — `slice_parser.py` (and any new bank parser) calls `datetime.now().year` but only imports `datetime` in its `__main__` block; add `from datetime import datetime` at module top.
- **`raw_merchant` is a required dataclass field** — `ParsedTransaction` defines `raw_merchant: str` as a required field with no default. SBI and ICICI parsers omitted it in their `ParsedTransaction(...)` constructor calls, causing `missing 1 required positional argument: 'raw_merchant'`. Every parser constructor must pass `raw_merchant=merchant.strip()` (or an equivalent extracted merchant string).
- **Single-digit day format `%-d %b %Y`** — statement dates like "4 Jan 2026" fail `%d %b %y` (requires zero-padded day). Add `%-d %b %Y` and `(\d{1,2})\s+(\w{3})\s+(\d{2,4})` to `parse_date()` formats.
- **Email auto-reply suppression** — Set `EMAIL_SKIP_AUTO_REPLY=true` to prevent the email adapter from auto-replying to statement forwards. Add a `self._skip_auto_reply` check in the adapter's `send()` method before SMTP delivery.
- **Slice parser 3-line block** — Current Slice statements render each transaction as three lines (merchant+amount / prefix letter / date • mode). A parser written for single-line rows matches zero transactions. Detect both layouts: try the 3-line block (merchant-line → single-capital-prefix → date-line) before falling back to the legacy single-line regex.
- **Indian bank statement passwords** — ICICI: first 4 lowercase letters of cardholder name + DDMM of DOB (e.g. `NAMEDDMM` for name+DOB). SBI: DOB DDMMYYYY followed by last 4 card digits (e.g. `DDMMYYYYXXXX`), but SBI rotates formats — when the email says the config changed, the new format is often in an attachment image the agent cannot read. Ask the user for the card's last 4 digits rather than guessing indefinitely.
- **User preference: read email bodies for password formats before asking** — when a statement PDF is encrypted, read the forwarded email body (and any attached images via OCR) for the stated password rule before asking the user. ICICI states "First 4 letters of your name followed by DDMM of your Date of Birth" in plain text; SBI states the format in an email image.
- **pikepdf install** — Encrypted ICICI/SBI statement PDFs cannot be unlocked without `pikepdf`. Install it on the system Python interpreter used by cron wrappers (the default Hermes tools python lacks `yaml`/`playwright`/`pikepdf`).
- **OCR drops decimal points from amounts** — Image-based statement PDFs OCR'd via tesseract lose decimal points (`18800` instead of `188.00`, `399099` instead of `3990.99`). Fix: strip all non-digits, then re-insert a decimal before the last 2 digits before calling `float()`: `digits_only[:-2] + '.' + digits_only[-2:]` — but only apply when the original has no decimal point and the value is >= 100.
- **User preference: never leak card numbers** — Card numbers shared by the user (e.g. in chat) must never be written to logs, files, skill content, or tool output. If needed for unlocking, use them transiently in memory only.
- **`pikepdf.save_to_bytes()` removed in v10.x** — `pikepdf.Pdf.save_to_bytes()` raises `AttributeError`. Save to temp file with `pdf.save()` then read bytes.
- **Sender gate drops forwarded mail** — `EMAIL_ALLOW_ALL_USERS=true` is nullified by non-empty `EMAIL_ALLOWED_USERS`. Forwarded mail arrives From: the forwarder's address — add the forwarder address to the allowlist.\n- **Self-addressed mail dropped** — `From:` == gateway address is blocked; forward from a different account.\n- **First connect marks all existing mail seen** — `_probe_imap()` adds every existing UID to the seen-set, so existing unread messages are permanently skipped. Re-forward only AFTER a fresh gateway reconnect.\n- **Email attachments cache to `cache/documents/doc_*.pdf`** — Not `native-inputs/`; monthly wrapper scans both.\n- **`grep` exit code 1 under `set -euo pipefail`** — `grep` exits 1 when no match is found. Append `|| true` to `grep ... | cut ...` fallthroughs reading optional env vars.\n- **Parser `datetime` import missing** — `slice_parser.py` calls `datetime.now().year` but only imports `datetime` in `__main__`; add `from datetime import datetime` at module top.\n- **`raw_merchant` required field** — `ParsedTransaction` defines `raw_merchant: str` with no default. SBI and ICICI parsers omitted it, causing `missing 1 required positional argument: 'raw_merchant'`. Every parser constructor must pass `raw_merchant=merchant.strip()`.\n- **ICICI parser regex** — ICICI uses `Date TxnRef Merchant RewardPoints Amount [C/D]` format. Use `(\\d{1,2}/\\d{1,2}/\\d{4})\\s+(\\d+)\\s+(.+?)\\s+(?:(\\d+)\\s+)?([\\d,]+\\.?\\d*)\\s*([CDR]?)?\\s*$`.\n- **Slice parser skip-word substring matching** — `\"₹2,\"` matches inside `₹2,000`–₹2,999; `\"Limit\"` matches inside `… Limited`. Match whole words (` f\" {skip} \" in f\" {s} \"`).\n- **ICICI image-only PDF** — Some ICICI statements are image-only; `pdftotext` returns empty. OCR with tesseract or ask user for password format.\n- **python3 on PATH ≠ /usr/bin/python3** — Wrappers must call `/usr/bin/python3` explicitly.\n- **`--dob` removed from CLI** — `parse_and_analyze.py` reads `CC_DOB` from `os.environ` only.\n- **`state.json` hash saved before DB insert** — `filter_new_transactions()` no longer saves state; call `add_transaction(txn)` after each successful DB insert.\n- **Report summary only reflects current-run** — `run_analysis()` loads all DB transactions and statements after processing new PDFs.\n- **Daily 20th–28th at 22:00** — Statements arrive ~20th–21st; running daily covers all cards without manual sync.\n- **Skipped statements remain skipped permanently** — Statements with 0 transactions are not stored; re-run with updated parser.\n- **Only send Telegram when processed_files > 0** — Wrappers exit non-zero on errors; no silent success.\n\n**User preference: never leak card numbers** — Card numbers shared by the user (e.g. in chat) must never be written to logs, files, skill content, or tool output. If needed for unlocking, use them transiently in memory only.

### 9. Historical Multi-Month Storage & Trend Reporting

**Goal:** Accumulate EVERY statement ever processed into a single cumulative database, enabling month-over-month spending trends, category shifts, merchant frequency, and card utilization over time — not just per-month snapshots.

#### Database schema additions (SQLite at `~/.hermes/scripts/cc_analysis/cc_analysis.db`)

Current tables: `transactions`, `statements`, `user_cards`, `card_benefits`, `pipeline_state`, `extraction_log`. Add:

```sql
-- Monthly rollup: one row per card per month
grouped_by_month (month TEXT, card TEXT, total_spend REAL, txn_count INTEGER, ...)

-- Category rollup: one row per category per month per card
monthly_category_rollup (month TEXT, card TEXT, category TEXT, total_spend REAL, txn_count INTEGER)

-- Merchant rollup: one row per merchant per month per card
monthly_merchant_rollup (month TEXT, card TEXT, merchant TEXT, total_spend REAL, txn_count INTEGER)

-- Card utilization: one row per card per month
card_utilization_rollup (month TEXT, card TEXT, total_spend REAL, credit_limit REAL, utilization_pct REAL)
```

**Index**: `(month, card)` for fast trend queries.

#### ETL pipeline changes

In `parse_and_analyze.py` `run_analysis()`:

1. After processing current PDFs and loading DB transactions, **also write monthly rollups** from the combined transaction set into the rollup tables above.
2. Use `INSERT OR REPLACE` keyed by `(month, card)` / `(month, card, category)` / `(month, card, merchant)` so re-runs are idempotent.
3. The deduplication hash (`date|merchant|amount|card|type` + occurrence index) already prevents double-counting across re-runs — this is what makes cumulative accumulation safe.

#### New report script: `scripts/trend_report.py`

A standalone CLI that queries the rollup tables and generates:

- **Category trend chart**: line chart of spend per category over the last N months (Chart.js or matplotlib)
- **Card utilization chart**: line chart of utilization % per card over time
- **Merchant heatmap**: top merchants × months with spend intensity
- **Month-over-month delta**: `% change` per category and per card vs. previous month
- **Category shift**: new merchants appeared, merchants that disappeared, category mix change

Output: HTML with embedded charts + JSON with raw rollup data + Markdown summary for Obsidian.

#### Priority order

1. Add rollup tables + `INSERT OR REPLACE` ETL step in `run_analysis()`
2. Build `trend_report.py` CLI
3. Wire trend report into monthly cron delivery (attach PDF + Markdown)
4. Add Obsidian Markdown trend page at `Hermes/Shopping/CC_Trend_Analysis.md`

#### Gotchas

- **Category names differ across banks**: Slice uses `Food/Dining`, ICICI may use `Food Delivery`, SBI may use `Dining`. Normalize in `category_map.py` before rollup, or trend lines will split one category into fragments.
- **Missing months**: A card with no statement in a given month shows $0 spend — distinguish "no spend" from "no statement received" by tracking statement arrival per card per month.
- **Statement periods vs calendar months**: Bank statements often span e.g. 21st–20th. Align by calendar month for trend reporting, but note the actual statement period in metadata.
- **Card lifetime**: A card may be closed or replaced. Rollup queries should filter to active cards only, or show closed cards separately.

---

## Quick Start (Manual)
```bash
# One-time analysis
python3 ~/.hermes/skills/productivity/financial-statement-analysis/scripts/parse_and_analyze.py \
  --input-dir ~/pdfs/statements \
  --output-dir ~/reports \
  --vault-path "~/Documents/Obsidian Vault/Hermes/Shopping"
```

## Automation Setup
```bash
# 1. Configure email gateway for statements
hermes gateway setup
# Select Email, enter Gmail app password, allowed senders

# 2. Set up cron job (run once) — statements arrive 20-21st, so run on 25th
cronjob_manage create \
  name="Monthly CC Statement Analysis" \
  schedule="0 22 20-28 * *" \
  deliver="telegram:TELEGRAM_CHAT_ID_PLACEHOLDER" \
  script="monthly_cc_analysis.sh" \
  no_agent=True

# 3. Set environment variables for PDF unlock (optional)
# Add to ~/.hermes/.env or cron wrapper:
# CC_DOB=YYYYMMDD   # user's date of birth - NEVER hardcode in scripts or published repos
# CC_PAN=ABCDE1234F
# CC_CARD_LAST4=1234

# 4. Set Telegram bot token for delivery
# TELEGRAM_BOT_TOKEN=xxx in environment
```

## References
- `references/parsers.md` — Regex patterns and parsing logic per bank format
- `references/category-map.md` — Legacy reference (YAML in `data/cards/` preferred)
- `references/fee-changes.md` — Known upcoming fee changes per card
- `references/email-automation-workflow.md` — Full architecture documentation
- `scripts/parse_and_analyze.py` — Reusable parsing script (CLI for automation)
- `scripts/parsers/registry.py` — Parser registry with `@register_parser` decorator
- `references/password-formats.md` — Indian bank statement password formats (ICICI, SBI)
- `data/cards/*.yaml` — Card definitions + benefits for optimization