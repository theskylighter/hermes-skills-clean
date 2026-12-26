---
name: deadline-tracker
description: "Multi-fire daily deadline tracker with TSV data source and bash report."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [cron, deadline-tracker, tsv, bash, multi-fire]
    related_skills: [cron-scheduler]
---

## When to Use

Use when you need a persistent, multi-fire daily reminder of upcoming deadlines that:
- Pulls from a single editable TSV master list (no cron updates when deadlines change)
- Fires at multiple fixed times per day (e.g. 09:00, 14:00, 19:00)
- Highlights the single NEXT deadline with a visual boundary
- Shows days-remaining for every future deadline
- Auto-excludes past deadlines without manual cleanup

This pattern replaces one-shot reminder cron jobs for each deadline with a single perpetual tracker job.

# Deadline Tracker Pattern

A reusable cron job that fires multiple times daily, reads a TSV master list of deadlines, and reports the next deadline plus all future ones with days-remaining.

## Components

### 1. Data file: `~/.hermes/scripts/deadlines.tsv`

Tab-separated: ISO date \t label. One deadline per line.

```tsv
2026-11-16	Project report to respective supervisor + midterm evaluation
2026-11-17	All students must ensure that their seminar evaluation is completed
2026-11-17	LLM Project presentation
2026-11-18	OOAD Project presentation
2026-11-20	Exam time available (all courses) - exams begin
2026-11-21	EMMT Subject Assignment submission deadline (Friday)
2026-11-23	OOAD Exam - 08:00-10:30 AM (Monday) - Prof. Dinesh Gopalani
```

**Conventions:**
- Dates in ISO format (YYYY-MM-DD) for lexicographic sort
- Single TAB as delimiter (not spaces)
- No header row needed
- Add new deadlines by appending lines — the script auto-filters and sorts

### 2. Report script: `~/.hermes/scripts/deadlines_report.sh`

```bash
#!/usr/bin/env bash
# General deadline tracker: next deadline + all future ones.
# Master list: deadlines.tsv (ISO date<TAB>label). Add any deadline line.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TSV="$DIR/deadlines.tsv"
export TZ=Asia/Kolkata

# Today's date in ISO format
today=$(date +%F)

# Filter and sort deadlines on/after today
mapfile -t rows < <(awk -F'\t' -v t="$today" '$1 >= t' "$TSV" | sort)

if [ "${#rows[@]}" -eq 0 ]; then
  echo "All deadlines are in the past - nothing due."
  exit 0
fi

printf "PROJECT DEADLINES (as of %s):\n" "$today"
printf "%s\n" "------------------------------------------------------------"
first=1
for line in "${rows[@]}"; do
  d=$(echo "$line" | cut -f1)
  label=$(echo "$line" | cut -f2-)
  # Days from today
  sec_today=$(date -d "$today" +%s)
  sec_d=$(date -d "$d" +%s)
  days=$(( (sec_d - sec_today) / 86400 ))
  if [ "$first" -eq 1 ]; then
    if [ "$days" -eq 0 ]; then
      rel="TODAY"
    else
      rel="in $days day(s)"
    fi
    printf "NEXT: %s - %s (%s)\n" "$d" "$label" "$rel"
    printf "%s\n\n" "------------------------------------------------------------"
    first=0
  else
    printf "  %s - %s (in %s day(s))\n" "$d" "$label" "$days"
    printf "\n"
  fi
done
```

**Key features:**
- Filters to dates >= today (past deadlines silently drop)
- Sorts by date (awk sort)
- Calculates days-remaining using epoch seconds
- Highlights NEXT deadline with dashed boundary
- Blank line between each item for readability
- Uses `printf` with format strings (avoids `printf --` issues)
- Timezone locked to Asia/Kolkata via `export TZ`

### 3. Cron job: Adaptive Frequency (Smart Tracker)

**Recommended: Adaptive 30-min cron** — fires every 30 minutes but only notifies based on urgency of the closest deadline:

```python
cronjob_manage(action='create',
  name='Smart Deadline Tracker',
  schedule='*/30 * * * *',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER,discord:SNOWFLAKE_ID_PLACEHOLDER',
  script='deadlines_smart_report.sh',
  no_agent=True,
  timezone='Asia/Kolkata')
```

**Script:** `deadlines_smart_report.sh` (in `~/.hermes/scripts/`) — reads `deadlines.tsv`, tracks last-notification timestamps in `.deadlines_state.json`, and only outputs when the closest deadline crosses its urgency threshold.

**Adaptive intervals** (based on days until closest deadline):

| Closest Deadline | Notification Interval |
|------------------|----------------------|
| **Today** (0 days) | Every 30 min |
| **Tomorrow** (1 day) | Every 2 hours |
| **Within 3 days** | Every 4 hours |
| **Within 7 days** | Every 8 hours |
| **Beyond 7 days** | Daily (24h) |

**Legacy: Fixed 3×/day** (still works, but less responsive):
```python
cronjob_manage(action='create',
  name='Deadline tracker',
  schedule='0 9,14,19 * * *',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER',
  script='deadlines_report.sh',
  no_agent=True)
```

**Schedule:** `0 9,14,19 * * *` — fires at 09:00, 14:00, 19:00 local time.

**no_agent=True** — lightweight, no LLM, stdout delivered verbatim.

**Script name only** (`deadlines_report.sh`) — resolves under `~/.hermes/scripts/`.

## Usage

1. Create `~/.hermes/scripts/deadlines.tsv` with your deadlines
2. Create `~/.hermes/scripts/deadlines_report.sh` (make executable: `chmod +x`)
3. Create cron job with the schedule above
4. Add new deadlines by appending lines to the TSV — no cron update needed

## Output format

```
PROJECT DEADLINES (as of 2026-11-16):
------------------------------------------------------------
NEXT: 2026-11-17 - All students must ensure that their seminar evaluation is completed (in 1 day(s))
------------------------------------------------------------

  2026-11-17 - LLM Project presentation (in 1 day(s))

  2026-11-18 - OOAD Project presentation (in 2 day(s))

  2026-11-18 - Project report to respective supervisor + midterm evaluation (in 2 day(s))

  ...
```

## Pitfalls

- **Blank line after each item** requires `printf "\n"` after each entry — using `echo` adds extra newlines or fails with `-n` flag issues
- **Dashed boundary** must use `printf "%s\n" "------------------------------------------------------------"` — bare `printf "-----"` interprets dashes as format flags
- **Timezone** must be set in script (`export TZ=Asia/Kolkata`) — cron runs in UTC by default
- **Days calculation** uses integer division of epoch seconds — works for whole days, not partial days
- **Past deadlines** automatically excluded by awk filter (`$1 >= t`) — no manual cleanup needed
- **TSV delimiter** must be a literal TAB — spaces break `cut -f`

## Extending

- Add more columns to TSV (e.g. priority, category) — update script to use `cut -f3-` etc.
- Change fire times by updating cron schedule
- Change output format by editing printf statements
- Add color/emoji by extending label text in TSV

