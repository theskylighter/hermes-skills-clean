---
name: sysaudit
description: "Use when the user asks about system health, what's broken/failing on the laptop, crash-looping services, silent errors, disk space, or 'last night's audit'. Reads the nightly sysaudit report."
version: "1.0.0"
author: YOUR_NAME
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [devops, systemd, maintenance, health, journal, audit]
    related_skills: [systemd-user-daemons, oom-gpu-memory-guard]
---

# sysaudit — nightly system health audit

## What it is

A systemd user timer runs `~/.local/bin/sysaudit` nightly (~03:30, or on next wake).
It collects read-only health facts, hands them to an AI agent (you, Hermes, are first
in line), and saves a triaged report. The user gets a desktop notification with the
one-line verdict.

## Where things are

| Thing | Path |
|---|---|
| Latest report | `~/.local/state/sysaudit/latest.md` |
| Per-day folders (30 days) | `~/.local/state/sysaudit/YYYY-MM-DD/` → `facts.md` (raw), `report.md`, `agent-used`, `agent.err` |
| Fact collector (no AI) | `~/.local/bin/sysaudit-collect` |
| Runner | `~/.local/bin/sysaudit` |
| Agent fallback chain | `~/.config/sysaudit/agents` (one CLI per line, prompt on stdin; first success wins) |
| Triage prompt | `~/.config/sysaudit/prompt.md` |
| Units | `~/.config/systemd/user/sysaudit.{service,timer}` |

## When the user asks "is anything broken?" / "what did the audit find?"

1. Read `~/.local/state/sysaudit/latest.md`. Check its date folder: if it's older than
   ~2 days, say so and offer a fresh run.
2. For a fresh look without AI cost: run `sysaudit-collect` (takes ~15s) and triage it yourself.
3. Summarize "Needs attention" items first. Compare with earlier days' `report.md` to tell
   the user whether a problem is new, recurring, or resolved.
4. **Verify before recommending.** The nightly report is written by an LLM and can be wrong
   (e.g. it once misidentified `dsearch` — DankSearch — as GNOME tracker, and suggested
   deleting caches). Confirm with `systemctl status`, `journalctl -u`, `ls` before advising.
5. **Never apply fixes on your own.** Propose exact commands, and run them only after the
   user explicitly says yes. Anything with `sudo`, `rm`, `disable`, or `snap remove` needs
   explicit confirmation per command.

## Operating it

```bash
systemctl --user start sysaudit            # run now (~1 min)
systemctl --user list-timers sysaudit.timer
journalctl --user -u sysaudit -n 30        # which agent ran, failures
systemctl --user disable --now sysaudit.timer   # turn off
```

- If `agent-used` is `none`, every agent failed — the report is raw facts; check `agent.err`.
- To change agent order or add one, edit `~/.config/sysaudit/agents` only.
- To tune what's flagged, edit `prompt.md`; to collect new kinds of facts, add a
  `section` block to `sysaudit-collect`.

## Known baseline (as of 2026-12-01)

Recurring items that already have context — don't re-alarm without new evidence:
- `soupawhisper.service`: was crash-looping (deleted Poetry venv); stopped manually 2026-12-01.
- Disks: root ~90%, /mnt/OS ~92%.
- logrotate.service failed; /var/log/syslog.1 ~284 MB.
- canonical-livepatch snap failing; `dsearch.service` restarting occasionally.
