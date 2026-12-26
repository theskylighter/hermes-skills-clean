---
name: intelligent-engagement-agent
version: 1.0.0
description: "Cron agents that maintain state, learn, provoke on Discord."
author: Hermes Agent
platforms: [linux]
license: MIT
metadata:
  hermes:
    tags: [cron, agent, engagement, learning, discord]
    related_skills: [cron-scheduler, youtube-content, discord-api-posting]
---

# Intelligent Engagement Agent

A cron-based LLM agent pattern for active content engagement (YouTube Watch Later, read-later, etc.). The agent maintains persistent JSON state, fetches transcripts, generates personalized hooks, learns from user responses, and delivers via its final response text (not tool calls).

## When to Use

Use when you need a cron job that:
- Actively engages a user with personalized content (not passive digests)
- Maintains long-term state across runs
- Learns user preferences from engagement patterns
- Delivers via Discord/Telegram as a conversational agent
- Runs on a schedule (e.g., every 6 hours)

## Architecture

```
Cron Job (every 6h) → LLM Agent (fresh session) → Reads state.json → Decides action → Updates state.json → Final response = Discord message
```

**State File** (`~/.hermes/scripts/<name>/data.json`):
```json
{
  "items": [
    {
      "url": "",
      "title": "",
      "video_id": "",
      "status": "unwatched",
      "transcript_summary": "",
      "hooks_generated": [{"hook": "", "style": "", "timestamp": ""}],
      "last_nudged": null,
      "watch_count": 0
    }
  ],
  "settings": {},
  "user_profile": {
    "interests": [],
    "responsive_to": [],
    "ignore_patterns": [],
    "best_times": []
  },
  "engagement_log": [
    {"type": "hook_generated|nudge_sent|pruned", "item_id": "", "hook_used": "", "response": null, "timestamp": ""}
  ]
}
```

## Agent Prompt Template

```
You are the <Name> Agent for <User>. Manage <content type> with active, personalized engagement.

STATE: ~/.hermes/scripts/<name>/data.json

CAPABILITIES: Read/write JSON, fetch transcripts (via youtube-content skill), final response = Discord message.

EACH RUN (pick ONE action):
1. Load state
2. Pick ONE: generate hook / send nudge / surface insight / prune / update profile
3. Update data.json
4. Respond: EXACTLY ONE LINE, MAX 140 CHARACTERS. COUNT: 'https://youtu.be/XXXXXXXXX' = 22 chars. You have ~118 chars for text. IF OVER 140, YOU FAILED — CUT. No markdown, no bullets, no paragraphs. One punchy sentence + FULL https://youtu.be/... link.

RULES:
- Use actual transcript content (fetch if missing)
- Context: <user context: role, priorities, current phase>
- Hook styles: curiosity_gap, identity_challenge, contrarian_insight, specific_number_claim, youll_miss_this_if
- Max hooks per item: UNLIMITED — keep evolving new hooks until the item is watched/read, 1 new per run
- Log in engagement_log with type, item_id, hook_used, response, timestamp, scoring_rationale, style_choice_rationale, transcript_source, strategy_decision, cooldown_status
- Learn: track responses, update user_profile.interests, responsive_to, best_times, ignore_patterns
- Scoring formula: (hours_unwatched × 0.4) + (profile_interest_match × 0.4) + (3 - hooks_generated_count) × 0.2 — pick highest-scoring item not nudged in 24h

OUTPUT: One line ≤140 chars with FULL https://youtu.be/... link. COUNT CHARS BEFORE SENDING. FAIL IF OVER 140.
```

## Creating the Cron Job

```python
cronjob_manage(action='create',
  name='<Name> Engagement Agent',
  schedule='every 6h',
  deliver='discord:<channel_id>',
  no_agent=False,
  prompt='<agent prompt from template above>')
```

**Critical**: `deliver='discord:<channel_id>'` + `no_agent=False` = agent's final response text is auto-posted to the specified Discord channel. The agent MUST NOT call Discord/Telegram tools (no credentials in cron session). Use explicit channel ID (e.g., `discord:SNOWFLAKE_ID_PLACEHOLDER`) — survives thread archival/renaming. `deliver='origin'` pins to creation thread which breaks if archived.

## Hook Generation Rules

| Style | Template | Example |
|-------|----------|---------|
| `curiosity_gap` | "X did Y — but the twist is Z. What would you do?" | "Zerodha has no managers. BDFL per project. Vishnu took a pay cut for zero hierarchy. You're in placement season: 30% pay cut for full ownership?" |
| `identity_challenge` | "The person who built X was a Y at age Z. What's your longest hands-on project?" | "The guy who built Zerodha's tech tinkered with SMPS voltage switches at 7 in Calicut — and still codes today. What's your longest hands-on project?" |
| `contrarian_insight` | "X does Y which contradicts industry norm Z. Your move?" | "Zerodha helps competitors debug outages. Compete on product, not someone else's crash. What culture have you seen that does this?" |
| `specific_number_claim` | "X metric: Y → Z. The implication for you: ..." | "Rachana's ₹1Cr Bangalore flat becomes ₹3Cr by purchase time — but her teammate built a 5-room bungalow in hometown for same money. Which city are you optimizing for?" |
| `youll_miss_this_if` | "X data point matters because Y. You'll miss it if you don't watch." | "Infosys/TCS: 10yrs same pay. F&O wiping capital. Her fix: ₹100 SIP in overseas FoF. You're graduating into this market — the math isn't optional." |

**Character Limit Enforcement**

**Pitfall — agents ignore soft limits**: The prompt must specify a HARD character count with explicit counting instruction: "Count characters. If over X, CUT IT." Models will exceed soft limits ("keep it short") but respect hard limits with counting instructions.

**Critical**: For Discord one-liners, use **≤140 chars** (22 chars for `https://youtu.be/XXXXXXXXX` link, ~118 for text). The 160-char limit in earlier versions was still exceeded (214, 332, 410 chars observed). Notion links (`https://app.notion.com/p/...`) are 50+ chars — budget ~100 chars for text.

**Verification**: Check cron output at `~/.hermes/cron/output/<job_id>/<timestamp>.md` → `Response Characters` field. If >140, tighten prompt.

**Prompt pattern that works**:
```
Respond: EXACTLY ONE LINE, MAX 140 CHARACTERS. COUNT: 'https://youtu.be/XXXXXXXXX' = 22 chars. You have ~118 chars for text. IF OVER 140, YOU FAILED — CUT.
```

## Learning Loop

Each run updates `engagement_log` and `user_profile`:
- `hook_generated` → track which styles were used
- `nudge_sent` → track which item, which hook, user context
- `pruned` → track ignore_pattern matches
- On user reply/click: manually add `response` field to log entry, then agent learns from it next run

**Profile updates** (agent does this):
- `interests`: topics user engages with
- `responsive_to`: hook styles that work
- `ignore_patterns`: content types user never touches
- `best_times`: when user typically responds

**Full Clickable URLs Required**

Links MUST be full `https://youtu.be/...` or `https://www.youtube.com/watch?v=...` — bare `youtu.be/...` is NOT clickable in Discord. Prompt must specify: "FULL https://youtu.be/... link."

**Delivery Target Format**

For Discord channels, use `deliver='discord:<channel_id>'` (e.g., `discord:SNOWFLAKE_ID_PLACEHOLDER`). Omitting `deliver` or using `origin` delivers to the thread where the job was created. Explicit channel ID survives thread archival/renaming.

**Gateway Connection Errors Are Not Fatal**

Cron runs may show "Gateway connection failed; no local fallback" or "Fire claim ownership lost" but the message may still be delivered. Verify by fetching messages in the target channel, not by job status alone. If message appears, the run succeeded.

**Discord-Only Interface**

User interacts via Discord messages only — no CLI. Agent should parse commands from thread:
- Paste YouTube link → auto-add to Watch Later
- `weekly add read "url" "Title" Category "Notes"` → add read-later
- `weekly list` / `weekly list youtube` / `weekly list read` → view backlog
- `weekly remove youtube <n>` / `weekly remove read <n>` → remove by index

**Common Pitfalls**

1. **Agent calls connector tool** → 403 error, delivery falls back. Fix: prompt must say "final response IS delivery, no tool calls."
2. **Response exceeds Discord 2000-char limit** → silent failure. Fix: hard character limit in prompt (≤140 for one-liner).
3. **Transcript fetch fails silently** → agent hallucinates. Fix: require `transcript_summary` field in state, only generate hooks if transcript exists.
4. **State file not read before write** → stale data overwrites. Fix: agent must load state at start of every run.
5. **Multiple actions per run** → unfocused, verbose output. Fix: prompt enforces "pick ONE action per run."
6. **No learning loop** → agent repeats same hooks. Fix: engagement_log + user_profile updates required every run.
7. **Music/generic content not pruned** → clutter. Fix: user_profile.ignore_patterns + prune action.
8. **Bare youtu.be/... links** → not clickable in Discord. Fix: prompt requires FULL https://youtu.be/... link.
9. **Using `deliver='origin'`** → breaks if thread archived. Fix: use explicit `discord:<channel_id>`.

## Read-Later Items (Notion & Articles)

The agent manages read-later items (Notion database items, articles, etc.) alongside YouTube videos. Read-later items use the same scoring formula, hook rotation, and 24h cooldown.

**Adding Notion items:** Use `notion_sync.py` to pull items from Notion databases into `data.json` as `read_later`. Each item includes: url, title, category, added date, notes, notion_db_id, notion_item_id, source="notion".

**Two-way sync:** `notion_push.py` pushes completed items back to Notion (marks status Done/Completed via PATCH on `/data_sources/{db_id}/items/{item_id}`).

**Read-later scoring:** Same formula as videos — `(hours_unwatched × 0.4) + (profile_interest_match × 0.4) + (3 - hooks_generated_count) × 0.2`. Item type field distinguishes `youtube` vs `read` in engagement_log.

## WakeAgent Monitor Pattern

The monitor script runs before each agent tick to decide whether to fire. It returns `{"wakeAgent": true/false, "eligible": N}`. **Must include `eligible` count** — if the output is identical across ticks (only `wakeAgent: true` without count), the cron suppresses the run as "no_change" even when work is pending.

**Critical**: The monitor output hash is compared tick-to-tick. If it doesn't change, the agent is skipped. Include a changing field (eligible count, timestamp hash) so each run with different state wakes the agent.

## attach_to_session

Set `attach_to_session=false` for fire-and-forget channel delivery. `attach_to_session=true` creates a new thread per run on Discord — the channel feed shows only a thread-starter line and the actual payload hides inside the thread. Use `false` when the payload itself (a nudge) is what should be seen inline.

## References

- [cron-scheduler](../cron-scheduler/SKILL.md) — base cron job patterns
- [youtube-content](../media/youtube-content/SKILL.md) — transcript fetching
- [discord-api-posting](../discord-api-posting/SKILL.md) — Discord delivery (agent uses `deliver='discord:<channel_id>'`)
- [productivity/notion/SKILL.md](../productivity/notion/SKILL.md) — Notion API for syncing read-later items

## Example Implementation

See `~/.hermes/scripts/weekly_reminder/` for a working example:
- `data.json` — state file (38 YouTube videos + 34 read-later items)
- `add_item.py`, `list_items.py`, `remove_item.py` — Discord command helpers
- `notion_sync.py` — pulls Notion databases into data.json
- `notion_push.py` — pushes completed items back to Notion
- `add_playlist.py` — merges YouTube Watch Later playlist via yt-dlp
- `weekly_reminder.py` — weekly digest script with transcript fallback
- Cron job: `Intelligent Watch Later Agent` (ID: `86f74c37a0e1`) — every 9h, deliver='discord:SNOWFLAKE_ID_PLACEHOLDER,telegram', no_agent=False