# Resumable Parallel Agent Sweep

Recipe for a multi-agent research sweep that must survive rate limits, upstream
model connection failures, and a user who wants progress visibility.

## Why this shape

A single `delegate_task` call with N children is fire-and-forget: if the provider
rate-limits, or the connection drops, or the parent session is interrupted, the
child transcripts are lost and the work must be redone from zero. Binding each
child's output to a file on disk plus a watchdog cron turns the sweep from a
single point of failure into a resumable pipeline.

## 1. Workspace first, before dispatch

```bash
mkdir -p ~/project-name
```

Write a `README.md` in it holding the shared brief (budgets, room, usage,
constraints) AND the numbered output-file map. Every child and the watchdog read
the same brief from one place, so a re-dispatched child gets identical context
without you re-typing it.

```
README.md          # shared brief + output file map
01_<workstream>.md # child 1 output
02_<workstream>.md # child 2 output
...
FINAL_GUIDE.md     # assembled deliverable
```

## 2. Child brief contract — put these five lines in every task's `context`

1. **Self-contained brief.** The child knows nothing of the parent conversation.
   Include budget, room, usage, brand constraints, location, and the exact
   questions to answer. "Read the README" is not enough — inline it.
2. **Write the output file as the LAST action.** Then the file's existence
   implies the workstream completed. A child that dies mid-write leaves a
   partial file, which the watchdog treats as incomplete (see staleness rule).
3. **Retry policy.** "On tool failure (rate limit / timeout / connection
   error), wait 20–60s and retry up to 3x, then continue with what you have and
   note the gap." Without this, children burn their turn budget on a single
   transient 429 and report nothing.
4. **Never fabricate.** Prices, URLs, review counts, and quotes must come from
   a page you actually retrieved. Mark anything unverified as `UNVERIFIED`.
   A single invented price destroys the whole deliverable's credibility.
5. **Compact summary.** "Final chat summary: <=250 words, don't repeat the
   file." The child's chat summary is what lands in the parent context; the
   file is what lands in the artifact.

## 3. Status probe — a script, not an ad-hoc shell command

```bash
#!/usr/bin/env bash
DIR=~/project
EXPECTED="01_a 02_b 03_c"
missing=""; present=""
for f in $EXPECTED; do
  if [ -s "$DIR/$f.md" ]; then present="$present $f"; else missing="$missing $f"; fi
done
recent=$(find ~/.hermes/cache/delegation/live/ -name 'task-*.log' -mmin -5 2>/dev/null | wc -l)
echo "present:${present}"
echo "missing:${missing}"
echo "recent_activity_5min:${recent}"
echo "assembly_exists:$([ -f "$DIR/FINAL_GUIDE.md" ] && echo yes || echo no)"
```

Live child transcripts live under `~/.hermes/cache/delegation/live/<delegation_id>/task-N.log`.
Their mtime is the liveness signal — a log untouched for 25+ minutes means that
child is dead or wedged, even though `delegate_task(action='list')` may still
report it `running`.

## 4. Watchdog cron — the auto-resume mechanism

Create a cron job (every 10–15 min) whose prompt is a small state machine:

- **(a) DONE** — final `.md` AND `.pdf` exist and the guide has its ranked
  section: do nothing.
- **(b) READY** — all research files exist but the final guide is missing:
  assemble it, render the PDF, copy to the vault, stop.
- **(c) STALLED** — some research files missing: check the matching child log
  mtimes. Log touched < 15 min → the child is alive, report and wait. Log stale
  > 25 min or no log → re-dispatch ONLY that workstream, with the same brief,
  seeding any partial findings from the dead child's transcript.

Three rules make the watchdog safe to leave running unattended:

- Never re-dispatch a child whose log is fresh.
- Never overwrite an existing research file.
- The prompt must be self-contained — cron runs in a fresh session with no
  chat context, so embed the brief, the file names, the vault path, and the
  PDF command inline.

## 5. Report progress proactively

For a sweep that runs 15+ minutes, give the user a short status message at
dispatch (what is running, where output lands, how auto-resume works) and
answer "status?" with one line of concrete state — files written so far, live
children, next step. Do not make them ask twice.

## Pitfalls

- **Do not block the sweep on a clarify form.** On chat platforms the clarify
  modal can be cancelled; if the user answers the same questions as free text
  in chat, accept that and proceed. Put genuinely unanswered items into the
  child briefs as "cover both interpretations" rather than re-asking.
- **Do not poll children with `delegate_task(action='list')` in a loop.** It
  returns immediately with the same result and burns turns; read log mtimes.
- **Do not run network probes that can block on approval** while children are
  running — a blocked tool call stalls the parent and the user sees nothing.
  Keep parent-side diagnostics short and non-interactive.
