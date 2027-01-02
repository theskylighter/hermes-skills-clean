---
title: Cron Job Management
name: cron-job-management
description: "Debug Hermes cron jobs: status, logs, testing."
version: 1.0.0
author: YOUR_NAME
license: MIT
tags: [cron, debugging, automation, monitoring]
related_skills: [product-price-monitor]
---

# Cron Job Management

## When to Use

Use when you need to inspect, debug, or maintain any Hermes cron job — checking its current status, triaging failures from logs, testing the underlying script directly, or editing the script and verifying the fix. Covers both one-off status queries and the full debug loop (log → script → patch → verify).

## Status check workflow

1. **Job config** — read `~/.hermes/cron/jobs.json`, find the job by name/id. Key fields: `script`, `schedule`, `last_run_at`, `last_status`, `last_error`, `failure_streak`, `next_run_at`, `enabled`.
2. **Logs** — `~/.hermes/cron/logs/<job_name>.log` (if it exists). Tail the last ~30 lines for the recent failure pattern.
3. **executions.db** — `~/.hermes/cron/executions.db` holds full run history; query when logs are too compressed.

## Triage a delivery failure

A cron can fail at two independent layers. Establish which one broke before patching anything.

**Layer 1 — the job's `deliver` target** (Hermes gateway posts the output). Symptom lives in the job record:
```bash
python3 -c "import json;d=json.load(open('~/.hermes/cron/jobs.json'));[print(j['id'],j['name'],j.get('deliver'),j.get('last_delivery_error')) for j in d['jobs']]"
```
Note: the key in `jobs.json` is `id`, not `job_id`. A non-null `last_delivery_error` is layer 1.

**Layer 2 — the script's own send calls** (it POSTs to Telegram/Discord itself). Symptom appears in stdout of the run output under `~/.hermes/cron/output/<job_id>/<timestamp>.md`, and `last_status` may read `ok` because the *script* exited cleanly. Retry ladders printed as `attempt N: ...` are layer 2.

Both layers can be broken at once. Fix both or the job still silently delivers nothing.

**Layer 3 — a pinned model that has gone away.** `last_status` reports `error` with an HTTP 4xx naming a model that no longer serves (a free tier whose period ended, a deprecated id). This is invisible while you are reading delivery fields, because the job still generates a correct proposal and writes it to the log — only the send never happens. Fix with `pinned: false` so the job follows the main agent model instead of a stale pin. Audit sibling jobs for the same pin while you are in there; pins are usually applied to a group at once, so one dead tier takes out several jobs at the same moment.

**Do not report a delivery fix as verified until a fire has actually landed.** A job that 404s at delivery still shows a correct `next_run_at` and a healthy-looking schedule, so reading the record back proves only that the target changed. Ask for the next scheduled fire to come back `ok`, or fire it manually and confirm the message is in the channel.

**Verify Discord delivery by checking the channel, not the job record.** A `no_agent` script that exceeds Discord's 2000-char limit returns `last_status: ok` and `last_delivery_error: null` — the failure is at the Discord API layer, not the Hermes gateway. The only reliable verification is fetching recent messages in the target channel and confirming the brief appears.

**Verify before blaming the environment.** `404 Unknown Channel` and `404 Not Found` mean the ID you sent is not reachable — which includes a typo you introduced, not only a deleted channel. Confirm the ID against the API before telling the user their channel is broken or asking them to re-copy it. See [references/delivery-routing.md](references/delivery-routing.md) for the verification snippet and this user's channel map.

- **Sweep the whole script tree, not just the failing script.** A stale channel ID or token is usually copy-pasted across siblings. `grep -rn "<stale-value>" ~/.hermes/scripts/` and patch every hit; fixing only the one file that logged an error leaves the same bug latent in the others.
- **The cron path and the manual path differ.** Cron injects env vars; a bare shell does not. A script that reads `.env` values must call `load_dotenv()` itself, or it works on schedule and fails every manual run. Reproduce the manual path with `env -u VAR python3 ...` before declaring a fix good — otherwise you are testing the runner, not the script.
- **Do not describe DB state you have not re-read.** A dry run that calls `commit()` before `rollback()` persists the write; the rollback reverts nothing. After any simulated mutation, re-query the invariants (row counts, the marker column) and only then tell the user the state is unchanged. `SELECT`-only dry runs, or a copy of the DB in the scratch dir, avoid this entirely.

## Triage a failing job

1. Check the execute bit on the **actual script file** the cron calls — not the wrapper, not the interpreter. `ls -la <script>`. A `Permission denied` in the logs almost always means the target .py/.sh is missing `+x`. Fix: `chmod +x <script>`.
2. Test the script **directly** with the **same interpreter cron uses**, not through the cron wrapper and not just your preferred venv. A wrapper `bash script.sh` that calls `venv/bin/python3 real.py` — test with that exact path directly. If cron runs system `/usr/bin/python3` but you test in a venv, dead imports (e.g. `from google.auth.transport.requests import Request` needing `requests` only in the venv) crash at import time before business logic runs. Remove unused dead imports rather than installing packages into the wrong interpreter.
3. Verify the **wrapper path matches the actual script location**. A wrapper may reference `cc_analysis/cc_due_reminders.py` while the script actually lives at `cc_due_reminders.py` in the parent directory — `ls -la` on the exact path the wrapper calls; grep the script tree for the script name if the wrapper path fails.
3. If the script has a long-blocking init (network wait, auth flow, 4-hour timeouts), **do not run the full script in foreground** — it will hit your terminal timeout. Extract and test the core logic function in isolation instead.
4. Check whether the failure is a real problem or an expected fallback. E.g. a sunrise API returning 403 may be handled by a local-fallback path that still produces correct output — read the script's exception handling before declaring the job broken.

## Pitfalls

- **Permission denied → check the target, not the wrapper.** The cron log showed `Permission denied` on `circadian_light.py` while the wrapper `circadian_light_control_wrapper.sh` had correct perms. The .py was 644 (no execute). `chmod +x` on the .py fixed it. The wrapper's perms are a red herring — the cron shell tries to exec the final target.
- **Long-blocking init in foreground tests.** A `wait_for_internet(max_wait_seconds=14400)` call blocks up to 4 hours. Fine in cron (background), times out in a foreground `terminal()` call. When testing, bypass the blocking init and call the core function directly.
- **`UnboundLocalError` after if/elif/else refactoring.** When restructuring a function that assigns a variable in some branches and uses it after the branch block, every path must assign it — or the post-block use must be guarded. A daylight-locked brightness refactor introduced exactly this: `t` was assigned in transition branches but not in the night branch, then `max(0.0, min(1.0, t))` crashed. Fix: separate the variable's assignment scope from its use, or guard the use with the same condition.
- **Cached module imports in test snippets.** When testing a patched function via a heredoc Python snippet, Python may use a cached version of the module from before the patch. Force a fresh import by clearing `sys.modules` entries for the module before importing, or run the actual script file directly.
- **Wrapper scripts must use the Hermes venv Python, not system `python3`.** A wrapper like `run_notion_digest.sh` that invokes `python3 script.py` picks up the system Python, which lacks the venv's installed packages (google-api-python-client, google-auth, etc.) and runs a different Python version. The cron environment uses `~/.hermes/hermes-agent/venv/bin/python3`. Hardcode the venv path in the wrapper or source the venv's activate. Verify by running the wrapper directly and confirming imports resolve — a `ModuleNotFoundError` in the cron log that doesn't appear in a manual venv run is this pitfall.
- **OAuth refresh tokens die every ~7 days for Testing-status OAuth clients.** Re-consent only resets the clock; the same client ID will fail again within a week. Permanent fix: App Password SMTP (no expiry), or eliminate the OAuth dependency entirely and deliver via `no_agent: true` stdout so the cron gateway handles delivery without a token.
- **`no_agent: True` stdout IS the message.** The script's stdout goes directly to the target channel. Don't wrap core output in external API calls (Gmail API, SMTP) that can fail silently and kill the whole run. Print results to stdout; make external dependencies non-fatal best-effort so the nudge still lands even if email delivery fails.
- **Discord 2000-char limit on `no_agent` script stdout.** When `no_agent: true`, the script's stdout IS the message delivered to Discord. If output exceeds 2000 characters, Discord rejects it silently — the job shows `last_status: ok` and `last_delivery_error: null` but nothing arrives in the channel. Always trim script output to <2000 chars for Discord targets. Test with `bash script.sh 2>/dev/null | tail -n +3 | wc -c` before declaring delivery fixed.
- **Agent-mode character limits.** For agent-based jobs (`no_agent: false`), the agent's final response text is delivered. If the prompt allows verbose output, the agent will exceed Discord's 2000-char limit silently. Fix: enforce hard character limit in prompt (≤140 for one-liners, ≤1900 for multi-line) with explicit counting instruction: "Count characters. If over X, CUT IT."
- **Full clickable URLs required.** Links in agent responses must be `https://youtu.be/...` or `https://www.youtube.com/watch?v=...` — bare `youtu.be/...` is NOT clickable in Discord. Prompt must specify: "FULL https://youtu.be/... link."
- **Gateway connection errors are not fatal.** Cron runs may show "Gateway connection failed; no local fallback" or "Fire claim ownership lost" but the message may still be delivered. Verify by fetching messages in the target channel (`discord` tool `fetch_messages`), not by job status alone. If message appears, the run succeeded.
- **Delivery target format for Discord.** Use `deliver='discord:<channel_id>'` (e.g., `discord:SNOWFLAKE_ID_PLACEHOLDER`) for explicit channel delivery. This survives thread archival/renaming. `deliver='origin'` pins to the creation thread which breaks if archived.
- **Agent-mode vs script-mode delivery differ.** Agent-mode jobs (`no_agent: false`) deliver the agent's final response text; script-mode jobs (`no_agent: true`) deliver the script's raw stdout. A script that works when run manually (printing full markdown) will fail silently on Discord if it exceeds the char limit. The fix is a separate concise output block for cron delivery, not the full file content.

## Durable logs: never write a record a later job reads to scratch

`~/.hermes/cache/scratch/` is a temp directory; entries idle past the cleanup window are
pruned. A file that daily jobs append to, and that a weekly review reads back to find
patterns, is a durable artifact and belongs in the user's vault or another persistent
location.

**Put a shared log in a user-visible vault, not just any persistent path.** A log that
feeds a weekly review should be something the user can open and read themselves — the Obsidian
vault is the default when they use one, at a path that matches their existing folder
conventions (e.g. `CAREER/Daily-Tasks-Log.md`). A persistent-but-obscure location satisfies
the pruning constraint while leaving the user unable to audit or correct the record the
system reasons about them from.

When the log is both the agent's memory and the user's record, store the user's standing
conventions **in the file's header** — routing decisions, time-format rules, which artefact
outranks which. A convention living only in a skill will be lost the moment the log is
consulted by a job with no skill context, and re-litigating a settled convention costs more
than writing it down once.

- When a cron prompt names a log path, treat the path as part of the job's contract —
  moving it means repointing **every** job that writes or reads it (proposals, check-ins,
  the weekly review), in the same change. Partial repointing leaves two logs diverging.
- Migration is three steps, in order: create the new file with the full existing content
  merged and its headings corrected, repoint every job, then delete the old file. Deleting
  first leaves a window where a firing job recreates an empty scratch log that nothing reads.
- Repair the headings during the move. A log whose date headings are wrong or which carries
  never-filled `pending` entries makes the weekly review's pattern analysis read noise as
  signal, and those entries are usually the fingerprint of jobs that were firing into a
  broken delivery target the whole time.
- Job prompts must say **append, do not overwrite**, and name where new entries go
  chronologically. A prompt that says "write the log" against an existing file will
  clobber history the first time it runs.
- **Multiple jobs appending to one file will duplicate headings unless told not to.** A
  proposal job and a check-in job that each open their own `## <date>` heading produce two
  same-day sections, and everything written between them ends up filed under the wrong day
  — the weekly review then reads Friday's outcomes as Saturday's. State in every writing
  prompt: *if a heading for that date already exists, append under it; never open a second
  one for the same date.*
- **Verify the day-of-week before writing a date heading.** `date -d 2026-09-30 "+%A"` is
  instant, and a mislabelled weekday corrupts every chronological read of the file without
  any other symptom.
- When several jobs write to one log, audit the file for **orphaned sections** — content
  filed under the wrong day's heading — as part of any maintenance pass. Duplicated headings
  are the tell.

## Editing a job's delivery

- Prefer the CLI when the `cronjob_manage` tool rejects a payload — `tool_call` requires `job_id` as a **string**, so a job id that looks numeric must be quoted or the call fails schema validation before running.
- The subcommand is `edit`, not `update`: `hermes cron edit <job_id> --deliver discord:<id>`. The tool's action name is `update`; the CLI's is `edit`.
- **`deliver=origin` pins the chat the job was created from.** If that channel later dies, the job keeps "succeeding" while every send 404s. When a channel is recreated, repoint every `origin` job explicitly — never assume `origin` re-resolves.
- **Archiving a thread is a delivery outage for every job pointing at it.** A `PATCH {"archived": true}` succeeds and the job record still shows `deliver: origin`, so nothing in the job's own state signals the break. Treat every archive/delete of a chat as a paired operation: list jobs whose `deliver` resolves to that chat and repoint them in the same change.
- **Point agent-based jobs at an explicit `discord:<thread_id>` target once the thread is stable.** `origin` re-resolves to wherever the job was created; an explicit target survives a thread being renamed and is visible in the job record.
- Confirm an edit landed by reading `jobs.json` back; the CLI prints "Updated job" without echoing the new target.

## Consolidating onto a single chat

When the user names one thread or channel as the single place, that is a whole-job migration,
not a one-off fix. Script-based and agent-based jobs usually point at different targets and
have to be found separately:

```bash
python3 -c "import json;d=json.load(open('~/.hermes/cron/jobs.json'));[print(j['id'],'|',j['name'],'|',j.get('deliver')) for j in d['jobs']]"
```

Enumerate **all** jobs and their `deliver` values, group by target, then repoint every job in
the groups that are moving — including `no_agent` script nudges, which carry no reference to
the old channel and so are the easiest to leave behind. A migration that moves the agent jobs
but leaves script nudges on the old channel has produced a split, and the user's first
complaint will be that the nudges "aren't coming here".

Verify by fetching recent messages in the new target and confirming the next scheduled fire
lands, not by reading `jobs.json` — a stale `deliver` looks healthy in the job record.

## Script editing

- Edit the .py/.sh in place with `patch` or `write_file`. After editing, verify with a direct interpreter run of the core logic (not the full cron script if it has long-blocking init).
- The cron job picks up changes on its next scheduled run automatically — no restart needed.

## Resumable multi-agent research watchdog (pattern)

For a long-running multi-subagent research task where a workstream can silently stall or be killed by a model-connection failure, keep the work auto-resumable with three crons sharing one working dir:

1. Watchdog (agent-mode, ~12 min): run a status script counting output files present vs live delegation logs touched in the last ~15 min. Rules: if ALL output files + FINAL_GUIDE.md+pdf exist -> DONE, no-op; if a workstream file is missing AND its live log is stale (>25 min) -> RE-DISPATCH only that one subagent (never the still-active ones, never overwrite an existing file); if all 8 files present but FINAL missing -> assemble FINAL_GUIDE.md, convert PDF (weasyprint -> pandoc fallback), copy to Obsidian vault.
2. Progress ticker (no_agent, ~4 min): a script whose stdout IS the message, delivered to the origin thread so the user sees progress without polling.
3. Kill the ticker and pause the watchdog once FINAL_GUIDE.pdf exists.

Pitfalls to bake into the agent prompt: each subagent must write its file as its LAST action and never overwrite an existing research file; a re-dispatched workstream must be told 'do not redo work already written to <file>'. Route the ticker via deliver=discord:<home>:<thread>.

## Agent-Based Research Cron (rate-limited, single-agent, long-running)

For single-agent research requiring 100s of API calls over days/weeks with periodic status updates. Uses `no_agent=False` agent with `web_search`/`web_extract` tools, persists state to Obsidian vault, delivers status via cron delivery layer.

```python
cronjob_manage(action='create',
  name='<Project> Research',
  schedule='every 30m',
  deliver='origin',
  no_agent=False,
  prompt='<agent prompt from cron-scheduler/references/agent-research-cron.md>',
  wrap_response=False)
```

Key differences from multi-agent watchdog:
- Single agent (no delegation), simpler state
- Rate-limited batches (3 queries, 8-15s delays, 48 runs/day max)
- State in Obsidian vault: `research_state.json`, `research_results.json`, `research_log.md`
- Agent prompt handles query rotation, daily limits, extraction, status formatting
- Manual status checker: `check_status.py` reads vault state

See [cron-scheduler/references/agent-research-cron.md](../cron-scheduler/references/agent-research-cron.md) for full prompt template, state schema, pitfalls, and extension patterns.

## Auto-Sync Skills Repo (pattern)

A cron job that syncs `~/.hermes/skills/` to a public GitHub repo daily with sanitization, validation, and notifications. Combines the **skills-publishing** reference with cron scheduling.

**Cron config:**
```bash
cronjob_manage action=create \
  name="auto-sync-hermes-skills-repo" \
  script="auto_sync_hermes_skills.py" \
  schedule="0 2 * * *" \
  timezone="Asia/Kolkata" \
  no_agent=true \
  deliver="origin" \
  failure_deliver="origin"
```

**Script** (`~/.hermes/scripts/auto_sync_hermes_skills.py`):
1. Runs `sync_publishable_from_runtime.py --apply` (sanitized copy from runtime)
2. Runs `validate_skills.py` (must pass with 0 errors)
3. If changes: `git add -A && git commit -m "auto-sync: YYYY-MM-DD" && git push`
4. Sends Discord notification to origin chat with stats (skills count, categories, commit)

See [hermes-agent/references/skills-publishing.md](../autonomous-ai-agents/hermes-agent/references/skills-publishing.md) for full sync script, sanitization rules, validation, CI setup, and clean repo creation.

## Weekly Content Reminder (pattern)

A reusable pattern for a cron job that fetches YouTube transcripts, generates summaries, and delivers a weekly digest to Discord. Combines `youtube-content`, `discord-api-posting`, and `cron-scheduler` skills. See [references/weekly-content-reminder.md](references/weekly-content-reminder.md) for full architecture, cron config, script requirements, data format, CLI usage, testing, and pitfalls.

