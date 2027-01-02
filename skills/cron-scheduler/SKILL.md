---
name: cron-scheduler
version: 1.1.0
description: "Schedule, run, and manage durable cron jobs in Hermes."
author: Hermes Agent
platforms: [linux]
---

# Cron Scheduler

Manage durable scheduled jobs via the `cronjob_manage` tool. Covers routine nudges, periodic data collection, light automation, and any recurring/oneshot task that must outlive the conversation.

## Quick Start

Create a lightweight reminder (no LLM agent):

```bash
cronjob_manage(action='create', name='Morning Nudge',
  schedule='every day at 8:00',
  deliver='telegram:CHAT_ID',
  script='myscript.sh',
  no_agent=True)
```

The script must live directly in `~/.hermes/scripts/`. Use the **basename only** (e.g., `myscript.sh`), not a full path, inline code, absolute path, or `~`-relative path.

## Schedule Formats

1. **Recurring interval:** `'30m'`, `'every 2h'`, `'every hour'`
2. **One-shot by duration:** `'in 30m'`, `'in 2h'`
3. **Natural day/time:** `'every monday 9am'`, `'weekdays at 9am'`
4. **ISO timestamp:** `'2026-06-01T09:00:00'`

## no_agent Mode (Lightweight Jobs)

When `no_agent=True`, the scheduler runs only the `script` and delivers stdout verbatim. No LLM is invoked.

**Key pitfall — inline scripts and shebangs fail silently:**
Never pass `#!/bin/bash\necho 'message'` (or a multi-line bash snippet, or `#!/usr/bin/env python3 ...`) as the `script` parameter. The scheduler parses the newline/shebang as a **literal file path** and fails with `"Script not found: ~/.hermes/scripts/#!/bin/bash\n..."`. This bites hardest when the `script` field was **imported from another format** or hand-edited and accidentally retains a shebang prefix.

**The script field MUST be either:**
1. A bare basename resolving under `~/.hermes/scripts/` (e.g. `myscript.sh`) — the scheduler does NOT `chmod +x` for you, so mark it executable or a non-executable script silently fails.

**Diagnosis when a no_agent job silently fails:**
- Check `~/.hermes/cron/jobs.json` `script` field directly for stray `#!/...` prefixes or leading newlines.
- If editing `jobs.json` by hand (occasionally necessary when the CLI refuses to rewrite the field), the file lives at `~/.hermes/cron/jobs.json` — set `script` to the bare command and reset `"last_status": "success", "failure_streak": 0, "last_error": null`.
- **Escape hatch — avoid the scheduler's path resolution entirely:** point `script` at the interpreter + file as a single-space command with the interpreter given as an ABSOLUTE path (e.g. `/opt/venv/bin/python3 ~/scripts/myscript.py`). A bare `python3 /path/script.py` does NOT work — the scheduler parses the whole string as one relative path under `~/.hermes/scripts/` and fails with `Script file not found: ~/.hermes/scripts/python3 /path/script.py` (the error shows the entire command glued onto the scripts dir). When in doubt, use the `.sh` wrapper basename (Option B below), the most reliable form.

## Delivery Targets

- Omit `deliver` to address the origin chat
- `'local'` = save to `~/.hermes/cron/output/<job_id>/` only
- `'all'` = every connected Home channel
- `'telegram:<chat_id>'` = specific Telegram chat
- `'origin'` = back to the chat/thread where the job was created (for agent-based jobs, the agent's final response text is what gets posted)

## attach_to_session on Discord: the payload lands inside a thread

`attach_to_session=true` is documented as the right choice for conversational briefings, but on Discord the delivery then creates a **new thread per run** anchored in the target channel. The channel feed shows only a thread-starter line carrying the job name; the actual payload sits inside that thread and needs a click to read. Anything whose value is being seen inline (a P&L digest, a status brief) is therefore hidden behind a click, and the channel accumulates one orphan title-only thread per run. Leave `attach_to_session` unset when the payload itself is the point, and use it only when the user genuinely needs to reply and continue the conversation. When verifying delivery, fetch the channel *and* the thread separately — a title-only message in the channel is this behaviour, not a failed delivery.

## Agent-Based Jobs and Connector Credentials

**Critical — agent session vs. delivery layer credentials:**

An agent-based cron job (`deliver='origin'` or any platform target, no `no_agent=True`) executes in a **fresh Hermes session with NO connector credentials loaded** — the Discord bot token, Telegram token, etc. that the main session consumes from `.env` are NOT available to the cron agent. The agent therefore **cannot call connector tools** (e.g. the `discord` tool, `telegram` tool) — attempts return 403 / auth errors.

**The delivery layer IS credentialed** — it posts the agent's final response text to the target platform. So the correct pattern for agent-based cron jobs that need to deliver to Discord/Telegram/etc. is:

1. The agent writes its content as its **final response text** (no tool calls to connectors).
2. The `deliver` field handles posting that text to the target.

**Pitfall — agent calls connector tool in cron session:** Instructing the cron agent to `use the discord tool to post` (or any connector tool) will fail with 403/invalid-token in the cron session. The first run will fall back to another platform (e.g. Telegram) and the proposal will appear there instead of the intended Discord thread.

**Correct prompt shape for agent-based cron delivery:**

> "Your FINAL RESPONSE text will be auto-delivered to this thread by the cron system — do NOT try to call any Discord tool or send_message. Just write the proposal as your answer and stop."

**Diagnosis when an agent-based cron job posts to the wrong place or fails silently:**
- Read the cron output at `~/.hermes/cron/output/<job_id>/<timestamp>.md` — look for "403", "invalid token", "auth", or "could not fetch/post to Discord/Telegram".
- If found: the agent tried a connector tool call. Patch the prompt to remove that instruction and rely on `deliver` instead.
- If the job's `last_status` is `ok` and `last_delivery_error` is null but the message appeared on the wrong platform: same root cause — the agent invoked a connector tool and the delivery layer fell back.

**When the cron job genuinely needs to READ from a platform before responding** (e.g. read prior thread messages to tailor the proposal): that requires connector credentials in the agent session, which the cron agent does not have. Options:
- Accept that the agent cannot see prior context and design the prompt around that (e.g. ask the user to paste prior context in their reply).
- Use a `no_agent=True` script with connector tool access if the script environment has credentials set up — but this is a different job shape and needs its own credential verification.

## Two-Cron-Job Pattern for Dynamic Agent Prompts

For agent-based cron jobs where the prompt changes each run (e.g., different place, different lure type, rotating queries):

**Job 1 — Prep (`no_agent=True`, runs first)**
- Lightweight script selects target, builds detailed prompt, writes to vault JSON (`next_prompt.json`)
- Includes metadata: place, lure_type, prepared_at, status="pending"
- Probabilistic fire: `if random.random() > PROBABILITY: sys.exit(0)` — silent exit = no delivery
- Daily run cap: track `runs_today` in state, reset on date change
- Schedule: slightly before exec job (e.g., 09:30 vs 10:00)

**Job 2 — Exec (`no_agent=False`, runs after)**
- Agent prompt: "Read `next_prompt.json`; if status != pending, exit silently. Execute the `prompt` field using web_search/web_extract. Save full response to vault. Update status to completed. Return formatted markdown ≤1900 chars as FINAL RESPONSE."
- `deliver='origin'`, `wrap_response=False`
- Agent MUST NOT call connector tools — final response text = delivery
- Rate limiting: 3 queries/batch, 8-15s delays, daily cap enforced in prep

**State location**: Obsidian vault (persistent, user-auditable), e.g. `~/Documents/Obsidian Vault/Hermes/Places_Lure_Agent/` (or any project-specific subfolder under `Hermes/`)
- `lure_state.json` — counters, history, adaptation weights
- `lure_log.md` — human-readable append-only log
- `next_prompt.json` — handoff between prep and exec
- `itineraries/` — saved full responses

**Why this pattern**: Separates selection logic (cheap, deterministic, no LLM) from execution (expensive, tool-using, LLM). Prep job is fast, never times out, adapts via state. Exec agent only runs when there's work, uses tools for live data.

## Common Recipes

### Daily reminder at fixed time
```python
cronjob_manage(action='create',
  name='Sleep Nudge',
  schedule='every day at 22:00',
  deliver='telegram:TELEGRAM_CHAT_ID_PLACEHOLDER',
  script='sleep_nudge.sh',
  no_agent=True)
```

### Every 30 minutes (e.g., circadian lighting)
```python
cronjob_manage(action='create',
  name='Circadian Light',
  schedule='every 30m',
  script='circadian_light.py',
  no_agent=True)
```

### Python script as cron job (most common case)
```python
# Option A — interpreter command (interpreter MUST be an absolute path):
cronjob_manage(action='create',
  name='Daily Quiz', deliver='telegram:TELEGRAM_CHAT_ID_PLACEHOLDER',
  no_agent=True, schedule='every day at 8:00',
  script='~/.hermes/hermes-agent/venv/bin/python3 ~/.hermes/scripts/daily_quiz_sender.py')
# Bare 'python3 /path/script.py' FAILS — treated as a single relative path.

# Option B — bash wrapper (when you need shell setup):
# Create ~/.hermes/scripts/quiz_cron.sh:
#   #!/bin/bash
#   python3 ~/.hermes/scripts/daily_quiz_sender.py
# Then: script='quiz_cron.sh', no_agent=True
```

### Weekly content reminder (YouTube + read-later digest)
```python
cronjob_manage(action='create',
  name='Weekly Reminder',
  schedule='every monday 9am',
  deliver='origin',
  script='weekly_reminder/weekly_reminder_cron.sh',
  no_agent=True)
```
Wrapper script (`weekly_reminder/weekly_reminder_cron.sh`) runs the main Python script with Hermes venv Python, logs exit codes. Main script fetches YouTube transcripts via `youtube-content` skill, generates summaries, formats markdown, sends to Discord via `discord.py` (chunked for 2000-char limit). Data stored in `weekly_reminder/data.json`. CLI tools: `add_item.py`, `list_items.py`, `remove_item.py`. See [cron-job-management references/weekly-content-reminder.md](../cron-job-management/references/weekly-content-reminder.md) for full pattern.

### Intelligent engagement agent (active, learning, Discord-delivered)
```python
cronjob_manage(action='create',
  name='<Name> Engagement Agent',
  schedule='every 6h',
  deliver='discord:<channel_id>',
  no_agent=False,
  prompt='<agent prompt from intelligent-engagement-agent skill>')
```
- **no_agent=False**: LLM agent runs, final response text = Discord message
- **deliver='discord:<channel_id>'**: Explicit channel ID (e.g., `discord:SNOWFLAKE_ID_PLACEHOLDER`) survives thread archival
- **Prompt must enforce**: one action/run, ≤140 chars with counting, full https:// links, no markdown/bullets
- **Agent MUST NOT call Discord tools** — no credentials in cron session; `deliver` handles posting

## Agent-Based Research Cron (rate-limited, resumable, long-running)

For multi-source research requiring 100s of API calls over days/weeks with periodic status updates.

```python
cronjob_manage(action='create',
  name='<Project> Research',
  schedule='every 30m',
  deliver='origin',
  no_agent=False,
  prompt='<agent prompt from references/agent-research-cron.md>',
  wrap_response=False)
```

- **no_agent=False**: Agent has `web_search`, `web_extract`, `execute_code` tool access
- **deliver='origin'**: Posts to creation thread; agent's final response = message
- **wrap_response=False**: Clean delivery without cron header/footer
- **State in Obsidian vault**: `~/Documents/Obsidian Vault/Hermes/.../<Project>/` (persistent, user-auditable)
- **Rate limiting**: 3 queries/batch, 8-15s inter-call delays, 48 runs/day max
- **Agent prompt MUST forbid connector tools** (discord, telegram) — no credentials in cron session

See [references/agent-research-cron.md](references/agent-research-cron.md) for full prompt template, state schema, pitfalls, and extension patterns.

**Key pitfall — no_agent timeout vs API call volume:** The 3-minute hard interrupt limits how many external API calls a script can make. For Telegram polls (each `sendPoll` call takes ~1-2s + network latency), limit to 3 polls per cron run. Use `import time; time.sleep(0.5)` between requests if hitting rate limits. If you need more polls, split across multiple cron jobs or send a single batch message instead.

**Pitfall — subdirectory scripts can't see sibling modules in parent dir:** When a Python script lives in a subdirectory of `~/.hermes/scripts/` (e.g. `quiz_engine/daily_quiz.py`) and imports a module that lives in the parent (`from net_utils import ...`), Python only searches the script's own directory — it does NOT look in the parent. `net_utils.py` lives in `~/.hermes/scripts/`, so any `quiz_engine/*.py` that does `from net_utils import ...` will fail with `ModuleNotFoundError` unless you:

1. Symlink the module into the subdirectory: `ln -sf ../net_utils.py quiz_engine/net_utils.py`
2. Or add the parent to `sys.path` at the top of the script: `sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))`
3. Or replicate the module inside the subdirectory

**The cron wrapper makes this worse** — `daily_quiz_cron.sh` does `cd quiz_engine/` before running, so even a bare `python3 daily_quiz.py` from the wrapper runs with `quiz_engine/` as CWD, guaranteeing the parent-module import fails.

**Applies to:** any cron script in a subdirectory that imports shared utilities from the scripts/ root. Check before scheduling: `cd <subdir> && python3 script.py` — if it fails with `ModuleNotFoundError` for a module that exists in the parent dir, this is the cause.

## Build Gate — Create Paused, Arm on Approval

Never create a live-scheduled job in the same turn you build it. The default workflow for any new job is:

1. Build the script and run it **manually in the foreground**.
2. Show the user the **exact stdout payload** the job will deliver — not a description or an invented example of it.
3. Create the job with `paused=True` and a `paused_reason` recording why it is parked.
4. Fire one verification run (`action='run'`) or, on the user's go-ahead, `resume` — so the first real delivery is observed, not assumed.

**Why:** a job armed before its payload has been reviewed can deliver wrong or sensitive content to a channel before anyone has seen it, and `paused=True` costs nothing. A `paused_reason` also makes the parked state self-explanatory when the user or a later session lists jobs. Fabricated example output presented as "what it will look like" is indistinguishable from a real result and destroys trust the moment the real run differs.

## Expected-failure handling in no_agent scripts

A `no_agent` script should treat any routine, expected condition — an expired API token, an unreachable bulb or other hardware, a dead network, a rate-limited endpoint — as a **nudge-and-exit-0**, not a failure.

- Correct: `Bulb 192.168.1.100 unreachable — skipping write (retries next tick)` on stdout, `exit 0`. Or `X session expired. Run: <login command>`, `exit 0`.
- Wrong: a full traceback, a stale cached figure, or `exit 1` for a condition that will likely resolve on the next tick.

**Why:** an expected condition repeats on every cron tick. Exiting non-zero turns it into a failure alert on every run until the user intervenes, which trains everyone to ignore the alerts. Reserve non-zero exits for genuine breakage (code bugs, missing files, permission errors). The corollary: the script must never print a remembered value when it cannot fetch fresh data — a stale number is worse than no number.

**Examples of expected conditions:** OAuth token expiry, WiZ bulb unreachable (subnet change, bulb powered off), sunrise-sunset/Open-Meteo API downtime, rate-limit 429.

## Job Management

Always list before modifying:
```python
cronjob_manage(action='list')
cronjob_manage(action='remove', job_id='<id>')
cronjob_manage(action='update', job_id='<id>', script='new_script.sh')
```

## Notes

- 3-minute hard interrupt per run
- `.tick.lock` prevents duplicate ticks across processes
- Empty stdout sends nothing (watchdog pattern)
- `wrap_response=False` is accepted at create time and suppresses the Cronjob Response header/footer in deliveries

For IoT/smart-device cron jobs (bulb discovery, graceful connection handling, IP changes), see [references/iot-hardware-cron.md](references/iot-hardware-cron.md).

## Cron Wrapper Scripts

When a cron job uses a `.sh` wrapper (Option B in Python script jobs), the wrapper must check the Python script's exit code and log accordingly. A wrapper that unconditionally logs "success" hides failures from both the cron output and the user.

```bash
#!/bin/bash
cd /path/to/script/dir
/interpreter/python3 script.py 2>&1
EXIT=$?
if [ $EXIT -eq 0 ]; then
    echo "$(date): OK (exit 0)" >> ~/.hermes/cron/logs/script.log
else
    echo "$(date): FAILED (exit $EXIT)" >> ~/.hermes/cron/logs/script.log
fi
```

**Pitfall — unconditional success logging:** A wrapper that runs `echo "done" >> log` regardless of exit code makes every run look successful in hindsight, even when the Python script crashed. The cron scheduler sees the wrapper's exit code (the last command in the script), so `exit $EXIT_CODE` at the end of the wrapper is what determines the cron job's `last_status`.

## Diagnosing a failing no_agent cron job

When a `no_agent` job shows `last_status=error` in `cronjob_manage(action='list')`:

1. **Read the error.** `last_error` shows the stderr/stdout from the last run. Common signals: `No such file or directory` (missing venv or wrong interpreter), `ModuleNotFoundError` (missing package), `ConnectionError`/`TimeoutError` (unreachable host), exit code 127 (command not found).
2. **Inspect the script/wrapper.** Read `~/.hermes/scripts/<script>` and any wrapper it calls. Check for stale venv paths, hardcoded IPs that may have changed, and wrappers that unconditionally log success.
3. **Fix manually.** Rebuild a wiped venv, update hardcoded IPs/hosts (use library discovery for smart devices — see references/iot-hardware-cron.md), patch error handling to exit 0 on expected conditions.
4. **Verify in foreground.** Run the wrapper/script manually. Confirm exit 0 and correct stdout.
5. **Verify via cron.** Wait for the next scheduled tick (or fire with `cronjob_manage(action='run', job_id='<id>')`), then check `~/.hermes/cron/output/<job_id>/` for the latest `.md` — confirm `status=ok`, not `script failed`.

**Pitfall:** a clean manual run does not guarantee the cron will work. Cron runs in a fresh session with a different `PATH` and environment — an interpreter found manually may not resolve under the scheduler. Prefer absolute interpreter paths in wrappers (e.g. `~/venv/bin/python3`) or the `.sh` wrapper basename pattern.

## Probabilistic Delivery

For tasks where you want irregular/surprise delivery rather than a fixed schedule, see [references/random-delivery.md](references/random-delivery.md) — daily cron with an internal probability check, silent exit on non-delivery days, and Gmail token refresh handling for cron jobs.

## Deadline Tracker (Multi-fire Daily)

For a persistent daily deadline tracker that reads a TSV master list and fires multiple times per day, see [references/deadline-tracker.md](references/deadline-tracker.md) — TSV data source, bash report script, 3×/day cron, auto-excludes past deadlines, highlights NEXT deadline with dashed boundary.

## Notion To-Do Reminder (Periodic Extraction)

For a recurring reminder that fetches unchecked to-do items from a Notion page (handling nested columns/toggles and filtering empty placeholder checkboxes), see [references/notion-reminder-pattern.md](references/notion-reminder-pattern.md) — Notion API data source, awk extraction, daily cron, Discord delivery.

## Response Wrapping Control

By default, cronjob deliveries are wrapped with a header (`Cronjob Response: <name>\njob_id: ...`) and footer (`To stop or manage this job, send me a new message ...`). To disable this wrapper:

**Global (all cronjobs):** Set in `config.yaml`:
```yaml
cron:
  wrap_response: false
```
Use `hermes config set cron.wrap_response false` to apply.

**Per-job:** Add `"wrap_response": false` to the job in `jobs.json`, or pass `wrap_response=False` when creating via the cron tool. Per-job value overrides the global setting.

**Key pitfall — config reload:** The gateway caches config by file signature and reloads on next tick. Changes take effect on the next cron fire, not immediately.
