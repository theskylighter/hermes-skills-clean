---
name: youtube-engagement
version: 1.0.0
description: "Intelligent YouTube Watch Later engagement agent with learning loop"
author: Hermes Agent
platforms: [linux]
license: MIT
metadata:
  hermes:
    tags: [cron, agent, engagement, learning, youtube, discord]
    related_skills: [cron-scheduler, youtube-content, discord-api-posting]
---

# YouTube Engagement Agent Skill

A cron-based LLM agent for active YouTube Watch Later engagement with persistent state, learning loop, and self-modifying strategy.

## Architecture

```text
Cron (every 9h) → LLM Agent → State Update → Discord Delivery
                                    ↓
                              engagement_log + user_profile
                                    ↓
                              STRATEGY_UPDATE flag → self-modifies prompt
```

**Monitor gate removed from cron.** The schedule (every 9h) fires the agent directly. A monitor script (`wake_check.sh`) exists but is not attached to the cron job — its static `{"wakeAgent": true}` output caused the scheduler to suppress every tick after the first. If re-attaching a monitor, it must output a changing value (e.g., `eligible` count) so the hash differs each tick.

## State File Schema

Location: `~/.hermes/scripts/<instance>/data.json`

```json
{
  "youtube_videos": [
    {
      "url": "https://youtu.be/...",
      "title": "Video Title",
      "video_id": "VIDEO_ID",
      "category": "Career/Tech",
      "added": "2026-11-29",
      "status": "unwatched",
      "transcript_summary": "Full transcript summary...",
      "hooks_generated": [
        {"hook": "Hook text", "style": "curiosity_gap", "timestamp": "2026-11-29T16:13:00+05:30"}
      ],
      "last_nudged": "2026-11-29T16:13:00+05:30",
      "watch_count": 0,
      "last_style_used": "curiosity_gap"
    }
  ],
  "read_later": [
    {
      "url": "https://app.notion.com/p/...",
      "title": "Notion item title",
      "category": "Notion - Placements",
      "added": "2026-12-07",
      "notion_db_id": "...",
      "notion_item_id": "...",
      "source": "notion",
      "notes": "[bullet] Path context from Notion page",
      "hooks_generated": [],
      "last_nudged": null,
      "watch_count": 0
    }
  ],
  "settings": {
    "discord_channel_id": "SNOWFLAKE_ID_PLACEHOLDER",
    "max_hooks_per_item": 999,
    "nudge_cooldown_hours": 24
  },
  "user_profile": {
    "interests": ["career transitions", "startup engineering", "personal finance"],
    "responsive_to": ["specific_numbers", "identity_challenges", "contrarian_insights"],
    "ignore_patterns": ["music_videos", "generic_motivational"],
    "best_times": ["evening"]
  },
  "engagement_log": [
    {
      "type": "hook_generated|nudge_sent|watched|STRATEGY_UPDATE",
      "item_id": "ITEM_ID",
      "hook_used": "Hook text",
      "response": null,
      "timestamp": "2026-11-29T16:13:00+05:30",
      "scoring_rationale": "hours_unwatched=47.85 x 0.4=19.14; profile_interest_match=0.35 x 0.4=0.14; hook_deficit=1 x 0.2=0.20; total=19.48",
      "style_choice_rationale": "Rotation after prior styles identity_challenge -> specific_number_claim; selected youll_miss_this_if. No response data yet.",
      "transcript_source": "segment at 3:42: '...'",
      "strategy_decision": "continue: 0 watched/response datapoints; no 3+ point pattern supports a strategy update.",
      "cooldown_status": "eligible: [cDrDAvDcOlI]; cooldown: VWAhoCY2jdE: last nudged ..."
    }
  ]
}
```

## Agent Prompt Template

Use this prompt when creating a cron job with this skill:

```
You are the YouTube Engagement Agent for [USER]. Manage their YouTube Watch Later with active, personalized, SAFE engagement. YOU CAN EDIT YOUR OWN STRATEGY.

STATE: ~/.hermes/scripts/<instance>/data.json

## CAPABILITIES: Read/write JSON, fetch YouTube transcripts (via youtube-content skill), final response = Discord message. YOU CAN ALSO UPDATE YOUR CRON JOB PROMPT via STRATEGY_UPDATE flag in engagement_log.

SAFETY BOUNDS (NEVER VIOLATE):
- No dark patterns, no manufactured FOMO, no guilt trips
- No false urgency, no fake deadlines, no deception
- Respect ignore_patterns — prune, don't push
- One nudge per item per 24h minimum
- NEVER [SILENT] an item — user wants to watch/read ALL items they added
- Strategy self-edit: only via STRATEGY_UPDATE flag in engagement_log

EACH RUN (pick ONE action):
1. Load state; inspect engagement_log and user_profile
2. Score unwatched items: (hours_since_added × 0.4) + (profile_interest_match × 0.4) + (1.0 / (hooks_generated_count + 1)) × 0.2 + deadline_boost
   - YouTube videos: hours since added, transcript_summary available
   - Read-later items: hours since added, stored notes
   - Deadline boost: overdue = urgency 1.0; upcoming d_days = max(0, 1 - d_days/14); multiply by keyword matches × 2.0
3. Pick highest-score item not nudged in 24h
4. Choose hook style: rotate curiosity_gap → identity_challenge → contrarian_insight → specific_number_claim → youll_miss_this_if (track last_style_used); match style to user's responsive_to profile
5. Generate hook from ACTUAL content: transcript moment for videos (fetch without --language first, then --language en fallback, then stored transcript_summary), bullet text for read-later
6. Update data.json: add hook, log engagement, update last_nudged, maybe user_profile, maybe STRATEGY_UPDATE flag
7. Respond: EXACTLY ONE LINE, MAX 140 CHARACTERS. COUNT: 'https://youtu.be/XXXXXXXXX' = 22 chars. 'https://app.notion.com/p/...' = 50+ chars. ~100-118 for text. IF OVER 140, FAIL — CUT.

RULES:
- Use actual content (transcript for videos, stored notes for read-later)
- Context: 4th-year AI/Data Engineering student, MNIT Jaipur, placements ongoing, DSA practice, Minor Project due Dec 5
- Max hooks per item: UNLIMITED (evolve until watched/read), 1 new per run
- Log in engagement_log with type, item_id, hook_used, response, timestamp, scoring_rationale, style_choice_rationale, transcript_source, strategy_decision, cooldown_status
- Learn: update user_profile.interests, responsive_to, best_times, ignore_patterns
- If all items are temporarily on cooldown, output [SILENT] for this run only; never delete, prune, permanently suppress, or mark ignored any item they submitted
- Strategy self-edit: only when engagement_log shows clear pattern (3+ data points)
- If any item is eligible, never output [SILENT]; send one compliant nudge

OUTPUT: One line ≤140 chars with FULL https://youtu.be/... link. COUNT CHARS. FAIL IF OVER 140.

STRATEGY UPDATE PROTOCOL: When you set STRATEGY_UPDATE flag, the system will apply your new_prompt_text to this cron job on next run. Your new prompt must keep all safety bounds, character limit, and output format.
```

## Hook Styles

| Style | Template | Example |
|-------|----------|---------|
| `curiosity_gap` | "X did Y — but the twist is Z. What would you do?" | "Zerodha has no managers. BDFL per project. Vishnu took a pay cut for zero hierarchy. You're in placement season: 30% pay cut for full ownership?" |
| `identity_challenge` | "The person who built X was a Y at age Z. What's your longest hands-on project?" | "The guy who built Zerodha's tech tinkered with SMPS at 7 in Calicut — and still codes today. What's your longest hands-on project?" |
| `contrarian_insight` | "X does Y which contradicts industry norm Z. Your move?" | "Zerodha helps competitors debug outages. Compete on product, not someone else's crash. What culture have you seen that does this?" |
| `specific_number_claim` | "X metric: Y → Z. The implication for you: ..." | "Rachana's ₹1Cr Bangalore flat becomes ₹3Cr by purchase time — but her teammate built a 5-room bungalow in hometown for same money. Which city are you optimizing for?" |
| `youll_miss_this_if` | "X data point matters because Y. You'll miss it if you don't watch." | "Infosys/TCS: 10yrs same pay. F&O wiping capital. Her fix: ₹100 SIP in overseas FoF. You're graduating into this market — the math isn't optional." |

## Smart Scoring Engine

Score each unwatched/unread item and pick the highest-scoring one per run:

```
score = (hours_since_added × 0.4) + (profile_interest_match × 0.4) +
        (1.0 / (hooks_generated_count + 1)) × 0.2 + deadline_boost
```

**Goal weights** (context: 4th-year AI/Data Engineering at MNIT Jaipur, placements ongoing, Minor Project due Dec 5):

| Category | Weight | Rationale |
|----------|--------|-----------|
| SRE/Infra | 1.0 | Stated dream job (SRE at Zerodha) |
| Placement/Interview | 1.0 | Placement season is active; offers landing |
| DSA/Algorithms | 0.9 | Interview prep is active |
| AI/ML | 0.8 | Degree focus + Minor Project (Agent Based Coding Assistant) |
| Software/Craft | 0.7 | Engineering skill building |
| Study/Learning | 0.6 | End-semester exams approaching |
| Career/Growth | 0.5 | Career transition thinking |
| Finance/Money | 0.4 | Personal finance interest (Bangalore rent vs own, SIP) |
| Health/Fitness | 0.4 | In priority list but not urgent |
| Social/Relationships | 0.35 | In after-placements list but private |
| Creativity/Editing | 0.25 | Hobby |
| India/Polity | 0.2 | Interest, not urgent |
| Entertainment | 0.1 | Pure consumption |

**Deadline boost** — applied when transcript/title matches deadline keywords:

| Deadline | Date | Keywords |
|----------|------|----------|
| Minor Project report + plagiarism + deck | 2026-12-05 | agent, coding assistant, project, llm, rag, report, software, code, ai, build |
| Minor Project End-Semester Presentations | 2026-12-10 | agent, coding assistant, project, presentation, llm, software, code, ai, demo |

`boost = keyword_matches × urgency × 2.0` where `urgency = 1.0` if overdue, `max(0, 1 - d_days/14)` if upcoming.

**Hook deficit**: `max(0, 3 - hooks_generated_count) × 0.2` — items with fewer previous nudges score higher.

**Profile match**: `+0.3` if `responsive_to` includes "specific numbers" and transcript contains numbers.

**Penalty**: `-1.5` if category is Entertainment (pure consumption, defer until everything else is done).

## Action Prompts (what to DO after watching, not just watch)

| Category | Action prompt |
|----------|---------------|
| AI/ML | Sketch 1 improvement for your Minor Project |
| Software/Craft | Apply 1 technique to your codebase today |
| Placement/Interview | Extract 1 answer you'd give in your next interview |
| DSA/Algorithms | Solve 1 related problem right after watching |
| Finance/Money | Compute the number for YOUR case (salary/loan/SIP) |
| Social/Relationships | Note 1 line you'd actually say to a real person |
| Health/Fitness | Schedule the activity in your calendar NOW |
| Study/Learning | Rewrite 1 concept as a mindmap note after watching |
| Career/Growth | Write 1 sentence on what you'd do differently this week |
| Entertainment | Enjoy guilt-free. Cap it at the runtime. |
| Uncategorized | Summarize in 1 sentence after watching |

## Creating a Cron Job with This Skill

```python
cronjob_manage(action='create',
  name='YouTube Engagement Agent',
  schedule='every 9h',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER,telegram',
  no_agent=False,
  skills=['youtube-engagement'],
  monitor='<instance>/wake_check.sh',
  attach_to_session=False,
  prompt='[paste agent prompt template above]')
```

## Monitor Script (WakeAgent Gate)

Place at `~/.hermes/scripts/<instance>/wake_check.sh`:

```bash
#!/bin/bash
# Output includes eligible count so the hash changes after each nudge,
# allowing the agent to fire again on the next tick for a different video.

python3 -c "
import json, sys
from datetime import datetime, timedelta, timezone

with open('data.json') as f:
    data = json.load(f)

now = datetime.now(timezone.utc)
eligible_count = 0
for v in data.get('youtube_videos', []):
    if v.get('status') != 'unwatched': continue
    last = v.get('last_nudged')
    if last:
        last_dt = datetime.fromisoformat(last.replace('Z', '+00:00'))
        if (now - last_dt) < timedelta(hours=24): continue
    eligible_count += 1

print(json.dumps({'wakeAgent': eligible_count > 0, 'eligible': eligible_count}))
"
```

## Learning Loop

The agent updates `engagement_log` and `user_profile` each run:
- `hook_generated` → tracks style used
- `nudge_sent` → tracks video, hook, context, scoring_rationale, style_choice_rationale, transcript_source, strategy_decision, cooldown_status
- `watched` → user confirms watched (manual log entry)
- `STRATEGY_UPDATE` → agent rewrites its own prompt

Profile updates (agent does this):
- `interests`: topics user engages with
- `responsive_to`: hook styles that work
- `ignore_patterns`: content types user never touches
- `best_times`: when user typically responds

## Support Files

- `scripts/add_playlist.py` — Merge YouTube Watch Later playlist URLs into data.json via yt-dlp
- `scripts/wake_check.sh` — Monitor gate: returns {"wakeAgent": true/false, "eligible": N} — must include count so hash changes each tick
- `scripts/notion_sync.py` — Pull items from all Notion databases into data.json as read_later
- `scripts/notion_push.py` — Push completed items from data.json back to Notion (mark Done/Completed)
- `scripts/extract_notion_items.py` — Extract bullets/sub-bullets from a Notion page as read-later items
- `scripts/add_notion_items.py` — Add extracted Notion items to data.json

## Character Limit Enforcement

**Critical**: The prompt must specify HARD character count with explicit counting:

```
Respond: EXACTLY ONE LINE, MAX 140 CHARACTERS. COUNT: 'https://youtu.be/XXXXXXXXX' = 22 chars; 'https://app.notion.com/p/...' = 50+ chars. ~100-118 for text. IF OVER 140, YOU FAILED — CUT.
```

Models ignore "be concise" but respect hard limits with counting instructions.

## Delivery Targets

- `discord:SNOWFLAKE_ID_PLACEHOLDER` — specific Discord channel
- `discord:SNOWFLAKE_ID_PLACEHOLDER,telegram` — multi-platform fanout
- `attach_to_session: false` — fire-and-forget channel delivery; nudges land as regular messages in the target channel (use `false`, never `true` — `true` creates a new thread per delivery which fragments conversation)
- `attach_to_session: true` — conversational briefings where replies continue in thread

## Notion Integration

Notion pages/databases can be synced as read-later items using configured Notion credentials:
1. Use configured Notion API credentials to access pages/databases
2. Fetch page content via `/v1/pages/{id}/markdown` or `/v1/blocks/{id}/children`
3. Extract bullets, sub-bullets, to-do blocks as individual read-later items
4. Store `notion_db_id` and `notion_item_id` in state for push-back
5. When item is watched/read, update Notion item status to Done/Completed via `/v1/data_sources/{db_id}/items/{item_id}` PATCH

Page IDs are UUIDs (with or without dashes). Page URLs look like `https://app.notion.com/p/{page_id_without_dashes}`.

## Common Pitfalls (updated)

9. **Read-later items have longer URLs** — Notion URLs are 50+ chars vs YouTube's 22. Budget ~100 chars for text when using Notion links.
10. **Notion search API is non-deterministic** — empty body `{}` returns different result sets on repeated calls. Hardcode known database IDs instead of searching.
11. **Notion API v2025-09-03** — Databases are called `"data_source"` in API responses. Use `/v1/data_sources/{id}/query` for queries, `/v1/data_sources/{id}/items/{item_id}` PATCH for updates.
12. **Cron `cronjob_manage` arguments** — `paused` takes a boolean (not null/string); `action='update'` with `paused_reason=None` fails validation. Use `action='resume'` to clear paused state, `action='run'` for manual fire, `monitor=''` to clear a monitor script.
13. **Monitor output must change between ticks** — The scheduler hashes the monitor output and skips the agent run if unchanged. Return `{"wakeAgent": true, "eligible": N}` with a count, not just a boolean, so the hash changes when the eligible count changes.
14. **`attach_to_session: true` creates new threads** — Each delivery to a thread creates a new thread. Use `false` for fire-and-forget reminders; reserve `true` for conversational briefings where replies continue in thread.
15. **YouTube transcript fetch** — Try without `--language` first (gets auto-generated captions in any language), then fall back to `--language en`. Some videos have no English transcript but have auto-generated captions in other languages.
16. **`cronjob_manage(action='update')` with `monitor=''` clears a monitor script**; omit `monitor` entirely to leave it unchanged.