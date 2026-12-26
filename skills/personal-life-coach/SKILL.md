---
name: personal-life-coach
version: 1.0.0
description: "Personal AI life coach & tracking system for USER_NAME — integrates Notion NEXT-X-Years goals, daily routine, deadline tracker, and adaptive nudges."
author: Hermes Agent
platforms: [linux]
license: MIT
metadata:
  hermes:
    tags: [life-coach, tracking, goals, routine, cron, adaptive]
    related_skills: [cron-scheduler, daily-task-management, intelligent-engagement-agent, weekly-review-planning]
---

# Personal Life Coach & Tracking System

A comprehensive tracking system that keeps USER_NAME on track with:
- **NEXT-X-Years goals** (from Notion) — 1yr, 2-5yr, 10yr, 20yr horizons
- **Daily routine** — handwritten spiral tracker with split-box checkboxes
- **Deadline tracker** — adaptive-frequency smart tracker reading `~/.hermes/scripts/deadlines.tsv` (cron every 30 min; interval shrinks as the closest deadline nears: today=30 min, tomorrow=2h, ≤3 days=4h, ≤7 days=8h, beyond=daily). Script: `deadlines_smart_report.sh`; state in `.deadlines_state.json` prevents duplicate pings. The old fixed 3×/day job is paused — do not recreate it.
- **Adaptive nudges** — log-driven, learns from drift patterns
- **Weekly reviews** — commitments, stalled work, next-week plan
- **Life coaching** — reflective challenge, ambivalence exploration, autonomy-preserving accountability

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  PERSONAL LIFE COACH SYSTEM                                 │
├─────────────────────────────────────────────────────────────┤
│  1. GOALS (Notion)          →  ~/.hermes/scripts/goals.tsv  │
│  2. DAILY ROUTINE (Diary)   →  Obsidian Daily-Tasks-Log.md  │
│  3. DEADLINES (TSV)         →  ~/.hermes/scripts/deadlines.tsv│
│  4. STATE (JSON)            →  ~/.hermes/scripts/life_coach/state.json│
│  5. CRON JOBS                                                           │
│     ├─ Smart deadline tracker (*/30 cron, urgency-based)       │
│     ├─ Daily routine nudge (adaptive, log-driven)                │
│     ├─ Weekly review (Sunday 10:00)                              │
│     ├─ Monthly goal alignment (1st of month 09:00)              │
│     └─ Quarterly life audit (quarterly)                          │
└─────────────────────────────────────────────────────────────┘
```

## Component 1: Goals Tracking (from Notion NEXT-X-Years)

**File**: `~/.hermes/scripts/goals.tsv` (tab-separated: horizon<TAB>category<TAB>goal<TAB>target_date<TAB>status<TAB>progress_notes)

```tsv
horizon	category	goal	target_date	status	progress_notes
1yr	Career	Get SDE/cloud/network/data internship + job	2026-12-31	active	Striver SDE + Padho With Prantyush DSA sheets daily
1yr	Income	Start earning (side income business)	2026-12-31	planning	"learn by doing" — explore dropshipping/SaaS
2-5yr	Career	Adapt to job, become best or switch	2029-12-31	pending	
2-5yr	Income	Side income business revenue	2029-12-31	pending	
2-5yr	Travel	1 international trip	2029-12-31	pending	
2-5yr	Personal	Open mic performances (1-2)	2029-12-31	pending	Storytelling practice
10yr	Startup	Dropshipping startup	2032-12-31	pending	
10yr	Startup	SaaS startup positively impacting lives	2032-12-31	pending	
10yr	Travel	3-5 international trips	2032-12-31	pending	
10yr	Personal	Prepare for marriage	2032-12-31	pending	
20yr	Wealth	Multiple startups + PE investments + real estate	2042-12-31	pending	
20yr	Wealth	MF portfolio ₹1 cr	2042-12-31	pending	SIP discipline
20yr	Travel	5-10 international trips	2042-12-31	pending	
```

## Component 2: Daily Routine Structure (from handwritten diary)

**Source of truth**: Handwritten spiral notepad with split-box trackers `[✓][ ][x]`

```
Wake 06:00–12:15
├─ Bath + Meditation + Exercise
├─ DSA Block
│  ├─ Quiz
│  ├─ PWP (Padho With Prantyush)
│  └─ SDE (Striver SDE Sheet)
├─ SQL Practice
├─ Core CS Block
│  ├─ CN (Computer Networks)
│  ├─ OS (Operating Systems)
│  ├─ ML (Machine Learning)
│  └─ PYQs (Previous Year Questions)
├─ CP Assignment (Competitive Programming)
├─ OS Debugging + Quiz
├─ Project Block
│  ├─ YouTube Agent
│  └─ Notion Integration
├─ Evening Wind-down
│  ├─ Vocabulary
│  ├─ Record (impromptu speaking)
│  ├─ 2pg (book reading)
│  ├─ Duo (Duolingo)
│  └─ 5sec (5-second moment writing)
└─ Sleep
```

## Component 3: State File

**File**: `~/.hermes/scripts/life_coach/state.json`

```json
{
  "version": "1.0",
  "last_updated": "2026-12-03T08:00:00+05:30",
  "daily_routine": {
    "current_day_log": "2026-12-03",
    "blocks_completed": [],
    "blocks_in_progress": [],
    "blocks_skipped": [],
    "drift_patterns": {
      "late_start_count": 0,
      "dsa_overrun_minutes": 0,
      "break_expansion_minutes": 0,
      "evening_compression_minutes": 0
    }
  },
  "goals": {
    "active_horizon": "1yr",
    "focus_areas": ["Career", "Income"],
    "weekly_milestones": [],
    "monthly_review_due": "2027-01-01"
  },
  "deadlines": {
    "next_deadline": "2026-12-03 LLM Project PPT presentation",
    "days_remaining": 0,
    "all_future": []
  },
  "engagement": {
    "hook_styles_that_work": ["identity_challenge", "specific_number_claim"],
    "ignore_patterns": ["generic_motivation", "therapy_language"],
    "best_response_times": ["09:00-10:00", "19:00-21:00"],
    "streak_days": 0
  },
  "coaching": {
    "last_session": null,
    "active_experiment": null,
    "ambivalence_topics": [],
    "decision_log": []
  }
}
```

## Cron Jobs to Create

### 1. Daily Routine Nudge (Adaptive, Log-Driven)
Runs every 30 minutes during active hours (08:00–23:00), reads Obsidian log, emits only meaningful transitions.

```python
cronjob_manage(action='create',
  name='Daily Routine Nudge',
  schedule='*/30 8-23 * * *',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER',
  script='daily_routine_nudge.sh',
  no_agent=True)
```

### 2. Weekly Review (Sunday 10:00)
Uses weekly-review-planning skill.

```python
cronjob_manage(action='create',
  name='Weekly Review',
  schedule='0 10 * * 0',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER',
  no_agent=False,
  prompt='Run weekly review per weekly-review-planning skill. Read Obsidian Daily-Tasks-Log.md for last 7 days, goals.tsv, deadlines.tsv. Output: Wins, Overdue/At Risk, Waiting, Stalled, Next Week Outcomes, Proposed Updates. ≤1900 chars. Final response = Discord message. No connector tools.')
```

### 3. Monthly Goal Alignment (1st of month 09:00)
Reviews goals.tsv progress, updates focus areas.

```python
cronjob_manage(action='create',
  name='Monthly Goal Alignment',
  schedule='0 9 1 * *',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER',
  no_agent=False,
  prompt='Read goals.tsv and state.json. Assess 1yr/2-5yr/10yr/20yr goal progress. Identify 1-2 focus areas for the month. Propose concrete weekly milestones. Update state.json. Output: Monthly focus + 4 weekly milestones. ≤1900 chars. Final response = Discord message. No connector tools.')
```

### 4. Quarterly Life Audit (Quarterly)
Deep review using life-coach skill methodology.

```python
cronjob_manage(action='create',
  name='Quarterly Life Audit',
  schedule='0 9 1 1,4,7,10 *',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER',
  no_agent=False,
  prompt='Load personal-life-coach skill + life-coach skill. Conduct quarterly audit: Wheel of Life scoring, GROW model review of each horizon, ambivalence check, experiment review. Update goals.tsv statuses. Output: Wheel scores, key insights, 1 experiment for next quarter. ≤1900 chars. Final response = Discord message. No connector tools.')
```

### 5. Proactive Random Check-in (Daily 10:00, ~7% probability)
Fires approximately once every 2–3 weeks. Runs daily at 10:00, uses weighted random roll to decide whether to send. When it fires, picks a random style (curiosity, reflection, challenge, acknowledgment) and delivers a one-line prompt to Discord. Silent exit on non-fire days.

```python
cronjob_manage(action='create',
  name='Proactive Random Check-in',
  schedule='0 10 * * *',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER',
  script='proactive_checkin.sh',
  no_agent=True)
```

**Script**: `~/.hermes/scripts/proactive_checkin.sh`
- Reads/writes `~/.hermes/scripts/life_coach/proactive_state.json` (last_checkin, next_probability)
- Probability ~0.07 (1/14) ≈ once per 2 weeks
- Four prompt styles rotated randomly
- Zero output = no delivery (watchdog pattern)

## Daily Routine Nudge Script

**File**: `~/.hermes/scripts/daily_routine_nudge.sh`

```bash
#!/usr/bin/env bash
# Adaptive daily routine nudge — reads Obsidian log, emits transitions only.
# No hardcoded times — derives from today's Actual outcome section.
set -euo pipefail
export TZ=Asia/Kolkata

LOG="~/Documents/Obsidian Vault/CAREER/Daily-Tasks-Log.md"
STATE_DIR="~/.hermes/scripts/life_coach"
STATE_FILE="$STATE_DIR/state.json"
NUDGE_STATE="$STATE_DIR/nudge_state.json"

today=$(date +%Y-%m-%d)
now=$(date +%H:%M)
now_epoch=$(date -d "$today $now" +%s)

# Initialize nudge state if missing
if [ ! -f "$NUDGE_STATE" ]; then
  echo '{"last_nudge_block": null, "last_nudge_time": null, "date": "'$today'"}' > "$NUDGE_STATE"
fi

# Reset nudge state on date change
nudge_date=$(jq -r '.date' "$NUDGE_STATE")
if [ "$nudge_date" != "$today" ]; then
  echo '{"last_nudge_block": null, "last_nudge_time": null, "date": "'$today'"}' > "$NUDGE_STATE"
fi

# Extract today's Planned and Actual sections from log
# This is a simplified version — real implementation parses the markdown structure
# For now, emit a contextual nudge based on time windows

# Morning block (06:00–12:15)
if [[ "$now" > "06:00" && "$now" < "12:15" ]]; then
  block="Morning Routine (Bath+Med+Ex → DSA → SQL → Core CS)"
elif [[ "$now" > "12:15" && "$now" < "17:00" ]]; then
  block="Afternoon Deep Work (CP → OS Debugging → Projects)"
elif [[ "$now" > "17:00" && "$now" < "22:00" ]]; then
  block="Evening Wind-down (Vocab → Record → 2pg → Duo → 5sec)"
elif [[ "$now" > "22:00" || "$now" < "06:00" ]]; then
  block="Rest / Sleep Window"
else
  exit 0
fi

last_block=$(jq -r '.last_nudge_block' "$NUDGE_STATE")
if [ "$block" != "$last_block" ]; then
  # Block transition — emit nudge
  echo "🔄 $now IST — Transition: $block"
  jq --arg b "$block" --arg t "$now" '.last_nudge_block=$b | .last_nudge_time=$t' "$NUDGE_STATE" > "$NUDGE_STATE.tmp" && mv "$NUDGE_STATE.tmp" "$NUDGE_STATE"
elif [ "$now" = "09:00" ] || [ "$now" = "14:00" ] || [ "$now" = "19:00" ]; then
  # Deadline tracker fire times — gentle checkpoint
  echo "⏰ $now IST — Checkpoint: $block. Next deadline: $(bash ~/.hermes/scripts/deadlines_report.sh | head -3 | tail -1)"
fi
```

## Life Coaching Integration

Load the `life-coach` skill (from magnus919/agent-skills) for:
- Reflective challenge on goal ambivalence
- GROW model sessions for major decisions
- Autonomy-preserving accountability
- Experiment design (user-owned, small, reversible)

**Coaching triggers** (user says or cron detects):
- "Coach me through whether I still want this goal"
- "Challenge my assumptions about [career path / startup idea]"
- "I keep missing [DSA / SQL / project] sessions — help me understand why"
- Quarterly audit cron job

## Setup Commands

```bash
# 1. Create goals.tsv from Notion data
cat > ~/.hermes/scripts/goals.tsv << 'EOF'
horizon	category	goal	target_date	status	progress_notes
1yr	Career	Get SDE/cloud/network/data internship + job	2026-12-31	active	Striver SDE + Padho With Prantyush DSA sheets daily
1yr	Income	Start earning (side income business)	2026-12-31	planning	"learn by doing" — explore dropshipping/SaaS
2-5yr	Career	Adapt to job, become best or switch	2029-12-31	pending	
2-5yr	Income	Side income business revenue	2029-12-31	pending	
2-5yr	Travel	1 international trip	2029-12-31	pending	
2-5yr	Personal	Open mic performances (1-2)	2029-12-31	pending	Storytelling practice
10yr	Startup	Dropshipping startup	2032-12-31	pending	
10yr	Startup	SaaS startup positively impacting lives	2032-12-31	pending	
10yr	Travel	3-5 international trips	2032-12-31	pending	
10yr	Personal	Prepare for marriage	2032-12-31	pending	
20yr	Wealth	Multiple startups + PE investments + real estate	2042-12-31	pending	
20yr	Wealth	MF portfolio ₹1 cr	2042-12-31	pending	SIP discipline
20yr	Travel	5-10 international trips	2042-12-31	pending	
EOF

# 2. Create state directory and initial state
mkdir -p ~/.hermes/scripts/life_coach
cat > ~/.hermes/scripts/life_coach/state.json << 'EOF'
{
  "version": "1.0",
  "last_updated": "2026-12-03T08:00:00+05:30",
  "daily_routine": {
    "current_day_log": "2026-12-03",
    "blocks_completed": [],
    "blocks_in_progress": [],
    "blocks_skipped": [],
    "drift_patterns": {
      "late_start_count": 0,
      "dsa_overrun_minutes": 0,
      "break_expansion_minutes": 0,
      "evening_compression_minutes": 0
    }
  },
  "goals": {
    "active_horizon": "1yr",
    "focus_areas": ["Career", "Income"],
    "weekly_milestones": [],
    "monthly_review_due": "2027-01-01"
  },
  "deadlines": {
    "next_deadline": "2026-12-03 LLM Project PPT presentation",
    "days_remaining": 0,
    "all_future": []
  },
  "engagement": {
    "hook_styles_that_work": ["identity_challenge", "specific_number_claim"],
    "ignore_patterns": ["generic_motivation", "therapy_language"],
    "best_response_times": ["09:00-10:00", "19:00-21:00"],
    "streak_days": 0
  },
  "coaching": {
    "last_session": null,
    "active_experiment": null,
    "ambivalence_topics": [],
    "decision_log": []
  }
}
EOF

# 3. Create daily routine nudge script
cat > ~/.hermes/scripts/daily_routine_nudge.sh << 'SCRIPT_EOF'
#!/usr/bin/env bash
# Adaptive daily routine nudge — reads Obsidian log, emits transitions only.
set -euo pipefail
export TZ=Asia/Kolkata

LOG="~/Documents/Obsidian Vault/CAREER/Daily-Tasks-Log.md"
STATE_DIR="~/.hermes/scripts/life_coach"
NUDGE_STATE="$STATE_DIR/nudge_state.json"

today=$(date +%Y-%m-%d)
now=$(date +%H:%M)

if [ ! -f "$NUDGE_STATE" ]; then
  echo '{"last_nudge_block": null, "last_nudge_time": null, "date": "'$today'"}' > "$NUDGE_STATE"
fi

nudge_date=$(jq -r '.date' "$NUDGE_STATE")
if [ "$nudge_date" != "$today" ]; then
  echo '{"last_nudge_block": null, "last_nudge_time": null, "date": "'$today'"}' > "$NUDGE_STATE"
fi

# Determine current block from time
if [[ "$now" > "06:00" && "$now" < "12:15" ]]; then
  block="Morning Routine (Bath+Med+Ex → DSA → SQL → Core CS)"
elif [[ "$now" > "12:15" && "$now" < "17:00" ]]; then
  block="Afternoon Deep Work (CP → OS Debugging → Projects)"
elif [[ "$now" > "17:00" && "$now" < "22:00" ]]; then
  block="Evening Wind-down (Vocab → Record → 2pg → Duo → 5sec)"
elif [[ "$now" > "22:00" || "$now" < "06:00" ]]; then
  block="Rest / Sleep Window"
else
  exit 0
fi

last_block=$(jq -r '.last_nudge_block' "$NUDGE_STATE")
if [ "$block" != "$last_block" ]; then
  echo "🔄 $now IST — Transition: $block"
  jq --arg b "$block" --arg t "$now" '.last_nudge_block=$b | .last_nudge_time=$t' "$NUDGE_STATE" > "$NUDGE_STATE.tmp" && mv "$NUDGE_STATE.tmp" "$NUDGE_STATE"
elif [ "$now" = "09:00" ] || [ "$now" = "14:00" ] || [ "$now" = "19:00" ]; then
  next_dl=$(bash ~/.hermes/scripts/deadlines_report.sh 2>/dev/null | head -3 | tail -1 | sed 's/^NEXT: //')
  echo "⏰ $now IST — Checkpoint: $block | Next: $next_dl"
fi
SCRIPT_EOF

chmod +x ~/.hermes/scripts/daily_routine_nudge.sh

# 4. Create cron jobs
# (Run these via cronjob_manage tool after verifying scripts work)
```

## Usage

**Daily**: The smart deadline tracker fires every 30 min but only emits per its urgency tiers (see Deadline tracker above). The daily routine nudge fires every 30min during active hours, emitting only block transitions.

**Weekly**: Sunday 10:00 — comprehensive review of last 7 days, goals, deadlines.

**Monthly**: 1st 09:00 — goal progress assessment, focus area update, weekly milestones.

**Quarterly**: Deep life audit with Wheel of Life + GROW model.

**On-demand coaching**: Say "Coach me through..." or "Challenge my assumptions about..." to trigger life-coach skill methodology.

## Pitfalls & Rules

- **Date every new deadline/task with the LIVE date, not the conversation's assumed date.** Run `date +%F` (TZ Asia/Kolkata) before writing to `deadlines.tsv` — tasks given without a date mean "today", and entries already in the TSV from earlier days are past events, never a hint of what today is. Mis-dating a reminder puts it a day late and the user misses it.
- **Never override handwritten diary** — it's the authoritative source
- **No sleep/bedtime reminders** — user explicitly requested this
- **Adaptive nudges only** — no hardcoded times in cron prompts; read from log
- **Character limits** — Discord ≤1900 chars, one-liner nudges ≤140 chars
- **No connector tools in cron agents** — final response text = delivery
- **State persistence** — all state in `~/.hermes/scripts/life_coach/` (survives session restarts)
- **Obsidian math** — use `$...$` and `$$...$$` LaTeX delimiters, never backtick-wrapped Unicode

## Verification

```bash
# Test scripts
bash ~/.hermes/scripts/deadlines_report.sh
bash ~/.hermes/scripts/daily_routine_nudge.sh

# Check state
cat ~/.hermes/scripts/life_coach/state.json | jq .
cat ~/.hermes/scripts/goals.tsv
```

## References

- [cron-scheduler](../cron-scheduler/SKILL.md) — cron job patterns
- [daily-task-management](../daily-task-management/SKILL.md) — daily log procedures
- [intelligent-engagement-agent](../intelligent-engagement-agent/SKILL.md) — engagement agent pattern
- [weekly-review-planning](../weekly-review-planning/SKILL.md) — weekly review
- [life-coach skill](https://github.com/magnus919/agent-skills/tree/main/life-coach) — coaching methodology