# Email Automation Workflow for CC Statement Analysis

Composite pattern: **Email Gateway → PDF Extraction → Financial Analysis → Scheduled Delivery**

## Architecture

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│  Email Gateway      │────▶│  PDF Processing     │────▶│  Cron Scheduler     │
│  (IMAP/SMTP)        │     │  (financial-        │     │  (cron-scheduler)   │
│                     │     │   statement-analysis)│     │                     │
│ • Dedicated inbox   │     │ • pdftotext         │     │ • Monthly trigger   │
│ • App password      │     │ • Parser per card   │     │ • no_agent script   │
│ • Allowed senders   │     │ • Categorization    │     │ • Multi-delivery    │
└─────────────────────┘     │ • Report gen (PDF,  │     │   (Telegram, Email, │
                            │   HTML, MD, JSON)   │     │   Obsidian)         │
                            └─────────────────────┘     └─────────────────────┘
```

## Setup Steps

### 1. Email Gateway Configuration

```bash
hermes gateway setup
# Select: Email
# Enter:
# EMAIL_ADDRESS=EMAIL_PLACEHOLDER
# EMAIL_PASSWORD=<gmail-app-password>
# EMAIL_IMAP_HOST=imap.gmail.com
# EMAIL_SMTP_HOST=smtp.gmail.com
# EMAIL_ALLOWED_USERS=EMAIL_PLACEHOLDER,EMAIL_PLACEHOLDER,ELITE.card@sbicard.com,credit_cards@icici.bank.in,noreply@slice.bank.in,protect@cred.club
# EMAIL_TRUST_FROM_HEADER=true
# EMAIL_SKIP_AUTO_REPLY=true
# EMAIL_POLL_INTERVAL=15
```

- **`EMAIL_ALLOW_ALL_USERS=true` is nullified** if `EMAIL_ALLOWED_USERS` has any entries — either keep it empty, or list every address that should pass.
- **Gmail forwarding rewrites `From:`** — forwarded mail's `From:` is your forwarder address (e.g. `EMAIL_PLACEHOLDER`), not the bank sender. Allowlist your forwarder address, not bank domains.
- **Self-addressed mail is dropped** — cannot forward from `EMAIL_PLACEHOLDER` to itself; forward from a different account.
- **First connect marks all pre-existing mail seen** — re-forward statements only after a fresh gateway reconnect.

Gmail filters: Forward statement emails to the dedicated inbox with label `Hermes/CC-Statements`.

### 2. Processing Script (`~/.hermes/scripts/monthly_cc_analysis.sh`)

```bash
#!/bin/bash
set -euo pipefail

INPUT_DIR="~/.hermes/cache/documents/native-inputs"
WORK_DIR="~/.hermes/scripts/cc_analysis"
OUTPUT_DIR="$WORK_DIR/output"
VAULT_PATH="~/Documents/Obsidian Vault/Hermes/Shopping"

# Cron session lacks env vars — TELEGRAM_BOT_TOKEN, CC_DOB, CC_PAN,
# CC_CARD_LAST4 must be set in the environment before invoking the pipeline
/usr/bin/python3 "$WORK_DIR/parse_and_analyze.py" \
  --input-dir "$WORK_DIR/input" \
  --output-dir "$OUTPUT_DIR" \
  --vault-path "$VAULT_PATH" \
  --dob "$CC_DOB" --pan "$CC_PAN" --card-last4 "$CC_CARD_LAST4"

# Find PDFs from last 35 days in Discord-upload dir
find "$INPUT_DIR" -name "*.pdf" -mtime -35 -exec cp {} "$WORK_DIR/input/" \;

# Email gateway caches attachments as doc_<uuid>_<name>.pdf directly under cache/documents/
find "$HOME/.hermes/cache/documents/" -maxdepth 1 -name "doc_*.pdf" -mtime -35 -exec cp {} "$WORK_DIR/input/" \;
```

### 3. Cron Job Creation

Statements generate ~20-21st; schedule the 21st at 22:00 to catch them:

```bash
cronjob_manage create \
  name="Monthly CC Statement Analysis" \
  schedule="0 22 21 * *" \
  deliver="telegram:TELEGRAM_CHAT_ID_PLACEHOLDER" \
  script="monthly_cc_analysis.sh" \
  no_agent=True
```

## Key Integration Points

| Component | Skill | Config Location |
|-----------|-------|-----------------|
| Email receipt | Built-in gateway | `~/.hermes/.env`, `~/.hermes/config.yaml` |
| PDF parsing | financial-statement-analysis | `references/parsers.md` |
| Scheduling | cron-scheduler | `~/.hermes/cron/jobs.json` |
| Delivery | cron-scheduler + Telegram API | Script handles multi-channel |

## Pitfalls

- **Email gateway credentials not in cron session**: Agent-based cron jobs lack connector tokens. Use `no_agent=True` script for delivery; script handles API calls directly.
- **PDF attachment caching**: Gateway caches attachments to `~/.hermes/cache/documents/doc_*.pdf` — the monthly wrapper scans both `cache/documents/` and `native-inputs/`.
- **`grep ... || true` under `set -euo pipefail`**: `grep` exits 1 on no match, aborting the wrapper. Append `|| true` to optional env var lookups.
- **Statement period alignment**: Banks have different statement dates. Script uses `-mtime -35` to catch all cards' latest statements regardless of exact date.
- **Duplicate processing**: Track processed statement IDs (SHA256 of PDF) in `state.json` to avoid re-analyzing same statement.
- **Wrapper script exit codes**: Cron wrapper must `exit $EXIT_CODE` — unconditional success logging hides failures.
- **Default `python3` lacks `yaml`/`playwright`/`pikepdf`**: wrappers must call `/usr/bin/python3` explicitly.

## Multi-Channel Delivery Pattern

The script delivers to:
1. **Telegram**: PDF attachment + summary caption
2. **Email**: HTML report attached (via SMTP in script) — optional, requires SMTP env
3. **Obsidian**: Markdown file to `Hermes/Shopping/` (via `write_file`)

All three from single script run — no agent token dependency.

## State Tracking

Maintain `~/.hermes/scripts/cc_analysis/state.json`:
```json
{
  "last_run": "2026-11-01T09:00:00Z",
  "processed_hashes": ["sha256-of-statement-1.pdf", "sha256-of-statement-2.pdf"],
  "last_statement_dates": {
    "sbi": "2026-11-20",
    "icici": "2026-11-19",
    "slice": "2026-11-19"
  }
}
```
Check hashes before processing; update after successful analysis.

## References

- `financial-statement-analysis` skill: core parsing/analysis logic
- `cron-scheduler` skill: job creation, `no_agent` patterns, delivery targets
- Hermes email docs: `hermes-agent.nousresearch.com/docs/user-guide/messaging/email`
- `email-himalaya` skill: advanced mailbox ops if needed beyond gateway
