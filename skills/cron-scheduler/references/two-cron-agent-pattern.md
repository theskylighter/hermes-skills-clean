---
name: two-cron-agent-pattern
description: Two-cron-job pattern for agent-based tasks with dynamic prompts — prep job selects target and writes prompt, exec agent reads and executes.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [cron, agent-based, dynamic-prompts, two-job-pattern]
    related_skills: [cron-scheduler, places-wishlist-management]
---

# Two-Cron-Job Pattern for Dynamic Agent Prompts

Use when an agent-based cron job needs a different prompt each run (rotating targets, lure types, query sets) — the prompt is generated at runtime, not hardcoded.

## Architecture

```
Job 1: Prep (no_agent=True)          Job 2: Exec (no_agent=False)
─────────────────────                ─────────────────────
Runs every 3 days 09:30                     Runs every 3 days 10:00
Selects target (place, query)  ──►   Reads prompt from vault
Builds detailed prompt               Executes with web_search/web_extract
Writes to next_prompt.json           Saves full response to vault
Deterministic (no probabilistic)     Returns formatted markdown ≤1900 chars
Updates state (counters, history)    Updates prompt status to completed
```

## Vault State Structure

```
<Project>/
├── lure_state.json        # {places_lured, lure_history, runs_today, MAX_RUNS_PER_DAY}
├── lure_log.md            # Append-only human-readable log
├── next_prompt.json       # Handoff: {place, lure_type, prompt, prepared_at, status}
└── itineraries/           # Saved full responses (one file per run)
```

State lives in Obsidian vault under `Hermes/Places_Lure_Agent/` (or any project-specific subfolder under `Hermes/`).

## Prep Job Script Template

```python
#!/usr/bin/env python3
import json, random, sys
from pathlib import Path
from datetime import date

STATE_FILE = Path(".../lure_state.json")
PROMPT_FILE = Path(".../next_prompt.json")

# 1. Load state, check daily cap & probabilistic fire
# 2. Parse source list (wishlist, query list, etc.)
# 3. Select target via weighted random (never-lured > old > less frequent)
# 4. Pick task type favoring unexplored per target
# 5. Build detailed prompt with user context + requirements
# 6. Write prompt file with status="pending"
# 7. Update state (counters, history)
# 8. Print one-line status (delivered) or silent exit
```

## Exec Agent Prompt Template (passed to cronjob_manage)

```
You are the <Name> Agent. Execute a prepared prompt.

STEPS:
1. Read prompt file at <VAULT_PATH>/next_prompt.json
2. If status != "pending" or file missing, exit silently (print nothing).
3. Extract the `prompt` field — this is your ACTUAL TASK.
4. Execute using web_search, web_extract, execute_code tools.
5. Build comprehensive response (itinerary, deals, events, etc.).
6. Format as clean markdown ≤1900 chars for Discord.
7. Save full response to itineraries/<timestamp>_<place>.md
8. Update prompt file: status="completed", response=<full>, completed_at=<now>
9. Return ONLY the formatted response as FINAL ANSWER.

CRITICAL:
- Do NOT call Discord/Telegram/connector tools — no credentials in cron session
- Your final response text IS the delivery — write it and stop
- 3 queries max per run, 8-15s between API calls
- If daily limit reached, return brief status and exit
```

## Cronjob Creation

```python
# Prep job
cronjob_manage(action='create',
  name='<Project> Prep',
  schedule='every 3 days',
  deliver='origin',
  script='<project>_prep.sh',
  no_agent=True,
  wrap_response=False)

# Exec job
cronjob_manage(action='create',
  name='<Project> Exec',
  schedule='every 3 days',
  deliver='origin',
  no_agent=False,
  prompt='<exec agent prompt above>',
  wrap_response=False)
```

## Adaptation Logic

**Place selection weights:**
- Never lured: base 5.0
- >30 days since: +3.0
- >14 days: +2.0
- >7 days: +1.0
- Decay: divide by (1 + lure_count × 0.3)

**Task type rotation:**
- Track `lure_type` per place in history
- 70% chance: pick from unexplored types for this place
- 30% chance: any type (allows re-exploration)

## Pitfalls

- **Exec agent runs before prep** — schedule prep 30min earlier; add status check in exec prompt
- **Prompt file stale** — exec prompt must check `status == "pending"` and `prepared_at` is today
- **Daily cap not enforced** — prep job must increment `runs_today` and reset on date change
- **State in scratch** — use Obsidian vault path; scratch pruned after 24h
- **Agent calls connector tool** — exec prompt must explicitly forbid; delivery layer handles posting
- **Instagram CDN extraction** — exec agent searches `site:instagram.com/reel` and `site:instagram.com/p/` via web_search, extracts post/reel URLs, fetches each to find direct CDN image URLs (`instagram.fxxx-xxx.fbcdn.net/...`), embeds 2-3 as markdown images
- **Response >1900 chars** — truncates in Discord; exec prompt must enforce limit
- **No rate limiting** — exec prompt must instruct 8-15s delays between API calls