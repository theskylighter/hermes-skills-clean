---
name: notion-reminder-pattern
description: "Periodic Notion to-do extraction with Discord delivery via no_agent cron."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [cron, notion, reminder, no-agent, shopping-list]
    related_skills: [cron-scheduler, notion]
---

## When to Use

Use when you need a recurring reminder of actionable items from a Notion page that:
- Uses to-do blocks (checkboxes) for tracking
- May have nested structure (columns, toggles, empty placeholder checkboxes)
- Should fire on a schedule (daily, weekly) and deliver to Discord/Telegram
- Must filter out empty/placeholder checkboxes automatically

This pattern replaces manual Notion checks with a single perpetual cron job.

# Notion Reminder Pattern

A reusable cron job that fires on a schedule, fetches a Notion page as markdown, extracts only unchecked to-do items with actual content, and delivers a formatted reminder.

## Components

### 1. Extraction script: `~/.hermes/scripts/shopping_list_reminder.sh`

```bash
#!/usr/bin/env bash
# Shopping List Reminder - fetches unchecked items from Notion and prints reminder

set -euo pipefail

NOTION_PAGE_ID="3a752a9c-5a3d-8048-956d-dc795713b5d5"

# Fetch page as markdown
markdown=$(curl -s "https://api.notion.com/v1/pages/${NOTION_PAGE_ID}/markdown" \
  -H "Authorization: Bearer ${NOTION_API_KEY}" \
  -H "Notion-Version: 2025-09-03" | jq -r '.markdown')

# Extract unchecked items with actual content (skip empty checkboxes)
items=$(echo "$markdown" | awk '/^[[:space:]]*- \[ \] / {sub(/^[[:space:]]*- \[ \] /, ""); if (length($0) > 0 && $0 !~ /^[[:space:]]*$/) print}')

if [[ -z "$items" ]]; then
  echo "No pending shopping items ✅"
  exit 0
fi

# Format for Discord
echo "🛒 **Shopping List Reminder**"
echo ""
echo "Pending items:"
while IFS= read -r item; do
  echo "• $item"
done <<< "$items"

echo ""
echo "📝 [View in Notion](https://app.notion.com/p/Shopping-list-stuff-to-purchase-3a752a9c5a3d8048956ddc795713b5d5)"
```

**Key features:**
- Uses `awk` to extract only actionable to-do items (see [notion skill references/block-types.md](../notion/references/block-types.md#extracting-actionable-to-do-items-from-notion-flavored-markdown))
- Filters out empty placeholder checkboxes from column/toggle layouts
- Silent exit (empty stdout) when no items — cron delivers nothing (watchdog pattern)
- Timezone inherited from environment (cron runs in UTC; script uses API timestamps)
- Outputs plain text with Discord markdown formatting

### 2. Cron job: Daily at 11:00 IST

```python
cronjob_manage(action='create',
  name='Shopping List Reminder',
  schedule='0 11 * * *',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER',
  script='shopping_list_reminder.sh',
  no_agent=True,
  timezone='Asia/Kolkata')
```

**Schedule:** `0 11 * * *` — fires at 11:00 local time (IST).

**no_agent=True** — lightweight, no LLM, stdout delivered verbatim.

**Script name only** (`shopping_list_reminder.sh`) — resolves under `~/.hermes/scripts/`.

**timezone** — ensures correct local-time firing regardless of gateway TZ.

## Usage

1. Create the extraction script in `~/.hermes/scripts/` (make executable: `chmod +x`)
2. Update `NOTION_PAGE_ID` in the script to your target page
3. Create cron job with the schedule above
4. Add/remove items in Notion — no script or cron update needed

## Output format

```
🛒 **Shopping List Reminder**

Pending items:
• Microphone - ₹1,000
• Fast Charger - ₹700
• Spider Tripod - ₹300
• Stem-mounted mobile bag
• Pullover
• Maggi (Wok Tok 4 flavors)

📝 [View in Notion](https://app.notion.com/p/Shopping-list-stuff-to-purchase-3a752a9c5a3d8048956ddc795713b5d5)
```

## Pitfalls

- **Empty checkboxes in column layouts:** Notion renders empty columns as `- [ ]` lines. The awk filter `length($0) > 0 && $0 !~ /^[[:space:]]*$/` removes these. Plain grep/sed leaves artifacts.
- **Silent exit on no items:** Script must exit 0 with empty stdout — the cron watchdog pattern treats empty stdout as "nothing to report" and sends no message. Non-zero exit triggers error alert.
- **Notion API rate limit:** ~3 req/s. A single daily cron is well within limits. If increasing frequency, add `sleep` between calls.
- **Page must be shared with integration:** The integration token must have access to the page (page menu → Connect to → integration). Otherwise API returns 404.
- **Markdown format changes:** Notion-flavored markdown structure may change. The awk pattern targets the `- [ ]` prefix which is stable for to-do blocks.
- **Page ID format differs between API and URLs:** Notion page IDs contain dashes (`3a752a9c-5a3d-8048-956d-dc795713b5d5`) for API calls (`/v1/pages/{id}`) but must have dashes removed (`3a752a9c5a3d8048956ddc795713b5d5`) for `app.notion.com/p/{id}` URLs. Mixing them breaks either the API call or the link.

## Extending

- **Multiple pages:** Loop over an array of `NOTION_PAGE_ID`s, aggregate items with section headers
- **Different schedules:** Change cron expression (e.g., `0 9 * * 1` for Monday 9 AM)
- **Telegram delivery:** Change `deliver` to `telegram:CHAT_ID`
- **Rich formatting:** Add emoji/category grouping by parsing toggle headers in markdown
- **Purchase tracking:** Extend to also fetch checked items (`- [x]`) for "recently bought" section

## Relation to Deadline Tracker

This pattern mirrors [deadline-tracker.md](deadline-tracker.md) but sources from Notion API instead of a local TSV. Both use:
- `no_agent=True` lightweight script
- `schedule` with timezone-aware cron
- `deliver` to Discord
- Silent exit when nothing to report

The difference is the data source (Notion page vs TSV file) and extraction logic (awk on markdown vs awk on TSV).