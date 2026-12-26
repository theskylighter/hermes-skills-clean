# Agent-Based Research Cron Pattern

A reusable pattern for a **rate-limited, resumable, agent-based cron job** that conducts long-running multi-source research using `web_search`/`web_extract` tools, persists state to a user-visible vault, and delivers status updates via the cron delivery layer.

## When to Use

- Research tasks requiring 100s of API calls over days/weeks
- Rate-limited sources (Google, Instagram via Google, YouTube, LinkedIn)
- Need for persistent progress survive session/restart
- User wants periodic status updates in Discord/Telegram
- Must not exhaust API quotas for other work

## Architecture

```
research_project/
├── research_prompt.py      # Generates the agent prompt (static or dynamic)
├── check_status.py         # Manual status checker (CLI)
└── (state lives in user vault, not here)
```

**State location (persistent, user-auditable):**
`~/Documents/Obsidian Vault/CAREER/Interview-Prep/Research/<Project>/`
- `research_state.json` — query index, discovered accounts, case studies, run counters
- `research_results.json` — raw search results
- `research_log.md` — append-only human-readable log

## Cron Job Configuration

```python
cronjob_manage(action='create',
  name='<Project> Research',
  schedule='every 30m',           # Or 'every hour', 'every 2h'
  deliver='origin',               # Posts to creation thread
  no_agent=False,                 # AGENT-BASED — has tool access
  prompt='<generated agent prompt>',
  wrap_response=False)            # Clean delivery
```

- **no_agent=False**: Agent runs with `web_search`, `web_extract`, `execute_code` tools
- **deliver='origin'**: Agent's final response text = Discord message
- **wrap_response=False**: Suppresses cron header/footer
- **Agent prompt MUST NOT call connector tools** (discord, telegram) — no credentials in cron session

## Agent Prompt Template

The prompt passed to `cronjob_manage` must instruct the agent to:

1. **Load persistent state** from vault JSON at start
2. **Execute ONE batch** (N queries, rate-limited)
3. **Parse/extract** structured data (handles, channels, cases)
4. **Update state** (counters, index, discovered items)
5. **Write state back** to vault JSON
6. **Append to log** (markdown, human-readable)
7. **Return concise status block** (≤1900 chars) as FINAL RESPONSE

**Critical prompt instructions:**
```
- "Your FINAL RESPONSE text will be auto-delivered to this thread by the cron system — do NOT try to call any Discord tool or send_message."
- "Return ONLY a concise status block (≤1900 chars). NO markdown formatting beyond the code block. NO extra commentary."
- "Wait 8-15 seconds between API calls (tool pacing handles this)."
- "If daily run limit reached, return a status note and exit cleanly."
```

## Rate Limiting & Quota Management

| Parameter | Recommended | Rationale |
|-----------|-------------|-----------|
| Queries per batch | 3 | Fits 3-min cron timeout with 2×API calls/query |
| Schedule | every 30m | 48 runs/day max; adjustable |
| Daily run limit | 48 | Hard cap in state; resets at midnight |
| Inter-call delay | 8-15s | Respects search backend rate limits |
| Extract char_limit | 8000 | Balances detail vs token usage |

**Daily quota protection:** State tracks `runs_today` and `last_reset_date`. Agent checks date on each run; if date changed, resets counter. If `runs_today >= MAX_RUNS_PER_DAY`, agent returns status and exits without API calls.

## State Schema (research_state.json)

```json
{
  "query_index": 0,
  "completed_queries": [],
  "failed_queries": [],
  "total_runs": 0,
  "total_api_calls": 0,
  "last_run": null,
  "runs_today": 0,
  "last_reset_date": "2026-12-01",
  "discovered_accounts": [
    {"handle": "...", "platform": "instagram|youtube|linkedin", "source_query": "...", "source_url": "...", "discovered_at": "..."}
  ],
  "case_studies": [
    {"source_url": "...", "signals_found": 3, "snippet": "...", "detected_at": "...", "category": "unclassified", "verified": false}
  ],
  "status": "running"
}
```

## Status Output Format (Discord Message)

```
🔬 <Project> Research — Batch #N complete

Queries: [q1, q2, q3]
Results: X collected
New accounts: Y (instagram: A, youtube: B)
New founder cases: Z
Cumulative: N runs, M API calls, A accounts, B cases
Runs today: N/48
Next: queries [next_3]
```

## Manual Status Check

Run anytime:
```bash
~/.hermes/hermes-agent/venv/bin/python3 ~/.hermes/scripts/research_project/check_status.py
```

## Pitfalls

- **Agent calls connector tool** → 403 in cron session, delivery falls back. Fix: prompt explicitly forbids `discord`/`telegram` tool calls.
- **State in scratch** → pruned after 24h. Fix: always use Obsidian vault path.
- **No daily limit** → exhausts API quota. Fix: enforce `runs_today` cap in prompt.
- **No rate limiting** → backend 429/block. Fix: prompt instructs 8-15s delays; tool pacing helps.
- **Prompt too long** → hits context limit. Fix: keep prompt under ~8K chars; load queries from static list in prompt.
- **Discord 2000-char limit** → message truncated. Fix: enforce ≤1900 chars in prompt; test with `wc -c`.
- **Query rotation broken** → same queries repeat. Fix: `query_index` modulo query list length; persist index.
- **Date reset fails** → daily limit never resets. Fix: compare `last_reset_date` to `today` at start of each run.

## Extending

- **Multi-phase**: Add `phase` field to state; prompt branches on phase (discovery → deep-dive → synthesis)
- **Parallel workstreams**: Spawn sub-agents via `delegate_task` from main agent; each writes own state file
- **Watchdog cron**: Second cron job (every 12m) checks for stale workstreams and re-dispatches (see `parallel-agent-watchdog.md`)
- **Classification step**: Add LLM call to categorize detected cases into niche buckets
- **Verification step**: Cross-reference discovered accounts with YouTube/LinkedIn for follower counts, revenue signals

## Example: Engineer Pivot Research (India)

- **Queries**: 21 rotating queries (Instagram via Google, YouTube, LinkedIn, podcasts, startup media)
- **Platforms**: Instagram (via site: search), YouTube, LinkedIn, YourStory, Inc42, Entrackr
- **Extraction**: Instagram handles, YouTube channels, founder case signals
- **Schedule**: every 30m, 48 runs/day max
- **State**: ~500 accounts, ~100 cases after ~1 week
- **Delivery**: Discord thread (origin)

## Related Patterns

- `weekly-content-reminder.md` — no_agent script-based cron (simpler, no tool access needed)
- `intelligent-engagement-agent` skill — active learning agent, different prompt shape
- `parallel-agent-watchdog.md` — for multi-subagent research with auto-resume
- `cron-job-management/references/delivery-routing.md` — delivery target verification
