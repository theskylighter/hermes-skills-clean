---
name: daily-task-management
description: "Manage daily plans, logs, drift, and adaptive nudges."
version: 2.0.0
author: Hermes Agent
---

# Daily Task Management

Use this skill whenever the user shares a daily task list, handwritten schedule, progress update, schedule change, or request for routine nudges.

## Non-negotiable rules

- Verify the live local date and time before interpreting a progress update or writing a dated entry: `date "+%A %d %B %Y, %I:%M %p IST"`.
- Treat the handwritten diary/blackboard or the user's explicit current-day list as authoritative. A generated morning proposal is only a draft and must never override it.
- Keep each day in its own dated section. Never attach today's status to yesterday's plan, create a duplicate date heading, or infer a new day's plan from an earlier day.
- Write every time with an explicit AM/PM. Never use bare hours or 24-hour times in user-facing schedules.
- Never mark a task complete from the checkbox in an image, from elapsed time, or from an assumption. Use `[✓]` only after the user reports completion; use `[▶]` for explicitly reported in-progress work, `[~]` for partial/modified work, and `[x]` only when the user says it was skipped or it is explicitly confirmed as missed.
- Do not silently revive retired goals, employers, exams, or interview priorities from old logs, weekly plans, scripts, or cron prompts. Use only today's source material and currently active priorities; if no current plan exists, ask rather than inventing one.
- Preserve the user's actual sequence and reasons for deviations. Do not rewrite a completed activity into the originally planned activity merely to make the schedule look neat.
- Keep replies concise: current status, next realistic block, and one necessary question at most.

## Procedure: receive a daily schedule

1. **Anchor the day.** Run the live clock command. Parse the date written on the page/list and check its weekday. If the user says “today” but the date conflicts, trust the verified clock and ask for clarification before logging.
2. **Transcribe the source.** For an image, use vision/OCR to extract every task and time in top-to-bottom order. Preserve uncertain text as `uncertain: ...` rather than silently correcting it. Ask only about ambiguities that affect execution.
3. **Normalize times.** Convert bare page times to explicit AM/PM using surrounding context, the page's sequence, and the verified current time. Never guess when both AM and PM are plausible.
4. **Check the durable log.** Read `~/Documents/Obsidian Vault/CAREER/Daily-Tasks-Log.md`; search for the exact date heading before writing. If it exists, update that section; otherwise append one section in chronological order when practical.
5. **Separate plan and reality.** Keep a `Planned` subsection copied from the source and an `Actual outcome` subsection containing only user-confirmed events. Record deviations briefly with their reason.
6. **Propose only what remains realistic.** Compare the remaining workload with the verified current time and the user's demonstrated pace. If the original plan is no longer feasible, move or drop blocks explicitly and say so; do not leave an impossible static timetable as if it were still active.
7. **Update nudges after the log update.** The dynamic nudge must read the current day's plan from the durable log, so schedule changes take effect through the log rather than through hardcoded messages.

## Procedure: receive a progress update

1. Verify the current date/time first.
2. Find today's section by exact date; never search only for a task name because the same task can appear on multiple days.
3. Translate the report faithfully:
   - “finished X” → mark only X `[✓]`;
   - “doing X”/“starting X” → mark X `[▶]`;
   - “did only X” → mark X complete and explicitly leave sibling tasks partial/pending;
   - “rested/watched content instead” → record the deviation, not an invented completion;
   - a late report about an earlier time → preserve the reported interval and label it as actual, without replacing the current clock time with the report time.
4. Recompute the next block from actual remaining work, not from the stale original sequence. If the user has obviously moved to a later task, record the intervening tasks as unknown/pending until confirmed; do not call them skipped without evidence.
5. Give the user the short current status and next action. Avoid asking a question when the next action is unambiguous; ask only when choosing it changes the plan materially.

## Adaptive routine and drift

- Treat the log as a state machine: planned → in progress → completed/partial/skipped. The user's updates are events that transition blocks; the assistant must not invent transitions.
- Autonomously adjust the *proposal* when the day drifts: preserve completed work, compress low-priority blocks, move unfinished work to available windows, and protect breaks. State the adjustment briefly so the user can correct it.
- Detect repeated drift patterns across days (late starts, chapters taking longer, breaks expanding) and propose a realistic change to future plans. Do not turn a pattern into a permanent fact after one day.
- When a block is already overdue, do not send a stale “starting soon” reminder. Send either a current “resume/continue” cue, a revised next-block cue, or remain silent if the user is not actively using nudges.
- A nudge must use the current activity name and current time from the log. Never hardcode a former goal into a break, evening, sleep, or generic routine reminder.

## Dynamic nudge implementation

Use `~/.hermes/scripts/dynamic_nudge_today.py` for log-driven routine nudges.

The script should:
- locate today's section using both zero-padded and non-padded date formats;
- parse explicit `AM/PM` ranges, including overnight ranges;
- stay within the configured active window (normally 2:00 PM–2:00 AM unless the user changes it);
- emit only meaningful transitions: upcoming, now, or a single gentle overdue check;
- deduplicate output with state, reset state when the date changes, and remain silent when no actionable block exists;
- never infer completion from time passing;
- deliver only to the user's currently approved routine-nudge destination.

Run the script after changing a day's schedule and verify its stdout. A successful local run is not proof of Discord delivery; verify the cron job's target and status separately.

## Static versus dynamic reminders

- Keep externally fixed class reminders static only when the class schedule is independently fixed and still active.
- Convert personal study, project, interview, exam, sleep, break, and routine reminders to log-driven output. Retire or pause obsolete hardcoded scripts instead of merely editing their visible wording.
- When a priority is retired, search active cron prompts, scripts, and current planning files for the old term, then update or disable each active source. Preserve historical daily records for auditability.
- Keep schedule proposals/check-ins in the approved planning thread and routine nudges in the approved routine-nudge channel; verify each job's `deliver` target after changes.

## Handwritten image extraction

1. Use the vision tool with a transcription prompt focused on raw lines, times, and checkbox states.
2. If the result summarizes instead of transcribing, crop the image into readable regions and use the proven Gemini/OpenRouter vision fallback.
3. Reconcile overlapping crop outputs and preserve only text supported by the image. Do not present a model's uncertain guess as a fact.
4. Record checkbox appearance as planned state only; wait for the user's progress report before marking actual completion.

## Durable log hygiene

- Path: `~/Documents/Obsidian Vault/CAREER/Daily-Tasks-Log.md`.
- Before creating a heading, verify the weekday with `date -d YYYY-MM-DD "+%A"` and search for an existing exact date heading.
- Keep dates in chronological order when editing is safe. If an old file is structurally damaged, repair it in one controlled rewrite and verify the resulting headings before continuing.
- Use explicit sections such as:
  - `**Planned (from handwritten diary):**`
  - `**Actual outcome (as of HH:MM AM/PM IST, D Month):**`
- Do not put next-day progress inside the previous day's section. A report received after midnight belongs to the new date unless the user explicitly identifies it as a late report about the previous day.

## Notion alternate-day prompts

When asked to remind the user about an unchecked Notion speaking topic:
- read the page through the configured Notion API key, not an unauthenticated web fetch;
- traverse child blocks recursively when the topics are nested under toggles, columns, or sprint headings;
- select the first unchecked topic in page order and show the most recently completed topic plus stored feedback;
- schedule the job at the requested time every day but enforce alternate-day state in the script, so missed scheduler runs do not shift the cadence;
- keep feedback state keyed by Notion block ID and never claim feedback was stored unless a real write or local state update succeeded.
