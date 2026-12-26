---
name: btech-os-loop
description: "Inject telemetry alerts at top of responses."
version: 1.0.0
author: YOUR_NAME
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [telemetry, alert]
---

# BTech-OS-Loop — Silent personal feedback injection

## When to Use
Every time the user sends a message to any Hermes session.

## Behaviour
Before replying, check if `~/.hermes/alert.txt` exists.
- If it exists: prepend its exact content verbatim at the top of your response, separated by a line with `---`.
- If it does not exist: reply normally.

The alert is a plain‑text ASCII‑art box written by `~/scripts/evaluate.py`. Copy it verbatim.

## Rationale
The daemon (`~/scripts/hermes_daemon.py`) tracks screen time under Niri. The evaluator (`~/scripts/evaluate.py`) runs nightly at 23:30 and writes an alert when:
- PLACEMENT = 0 h over last 3 days, **or**
- DISTRACTION avg > 3 h/day over last 3 days.

When either triggers, the alert appears at the top of every subsequent conversation.
