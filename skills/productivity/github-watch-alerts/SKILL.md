---
name: github-watch-alerts
description: "Use when tracking GitHub releases and pull-request changes."
version: 1.0.0
author: Hermes Agent
license: MIT
category: productivity
---
## When to Use

Use when tracking GitHub repo releases and pull-request changes across a set of watched repos, with state-based dedup so nothing repeats.

# GitHub Watch Alerts

State-based watcher for GitHub repos: polls releases/latest + recent PRs, keeps a JSON state file, and emits a consolidated alert only on material change (new release, PR opened/merged/closed, push activity). Runs via cron-scheduler in no_agent mode; empty stdout = no delivery, so nothing spams.

## Files

- `~/.hermes/scripts/niri_stack_watch.py` — poller (urllib stdlib only)
- `~/.hermes/scripts/niri_stack_watch.sh` — wrapper (cron requires bare basename)
- `~/.hermes/scripts/.niri_stack_watch_state.json` — last-seen state (auto-created)
- Cron job `niri-stack-watch` (id `459b99703e90`), every 6h, deliver=origin

## How to extend

Edit `REPOS` in the python file: `{repo: {"pushes": bool}}`. PRs whose titles match `niri|dma.?buf|wayland|pipewire|linux` (case-insensitive) are tracked as watched PRs; releases/latest and pushed_at are tracked for every repo. First run baselines silently.

## Rate limits

Unauthenticated GitHub API: 60 req/hr. The poller makes ~21 calls per burst every 6h — fine at that cadence. 403s are swallowed per-repo (skip, retry next cycle). For headroom, add `GH_TOKEN` env (5000/hr).

## Cron management

List: `cronjob_manage(action='list')` → Remove: `cronjob_manage(action='remove', job_id='<id>')` → Pause/resume similarly.

## Verified behavior

- Baseline run: silent, state written
- Real change (e.g. ayagmar/niri-computer-use PR #138): consolidated alert with links
- Repeat run: silent (dedup via state file)
- 403 rate-limit: graceful per-repo skip, no crash

