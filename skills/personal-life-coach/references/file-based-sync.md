# File-Based State Synchronization Patterns

For single-host cron-based systems with multiple independent jobs reading/writing shared state files (TSV, JSON). No message broker, no daemon — just files and cron.

## Core Problem

Multiple cron jobs (deadline tracker 3×/day, daily nudge every 30min, weekly review, monthly, quarterly, proactive check-in) read/write:
- `goals.tsv` — goal definitions and status
- `deadlines.tsv` — deadline list
- `state.json` — runtime state (drift patterns, engagement, coaching)
- `proactive_state.json` — proactive check-in state
- `Obsidian Daily-Tasks-Log.md` — authoritative daily log

Jobs run independently on overlapping schedules. Race conditions:
- Stale reads (job A reads, job B writes, job A writes stale data)
- Corrupted writes (two jobs write simultaneously)
- Partial reads (job reads file mid-write)

## Pattern 1: Atomic Writes (POSIX `rename`)

**Rule**: Never write directly to the target file. Write to a temp file in the same directory, then `os.replace(tmp, target)` (Python) or `mv tmp target` (bash). This is atomic on POSIX.

```python
# Python helper — use in all scripts that write JSON
import json, tempfile, os
from pathlib import Path

def atomic_write_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, suffix='.tmp') as f:
        json.dump(data, f, indent=2)
        tmp = f.name
    os.replace(tmp, path)  # atomic

def atomic_read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default
```

```bash
# Bash equivalent — use in all shell scripts
atomic_write() {
    local target="$1"
    local content="$2"
    local tmp="${target}.tmp.$$"
    printf '%s' "$content" > "$tmp"
    mv "$tmp" "$target"
}
```

**Why**: `rename(2)` is atomic on Linux — readers never see a half-written file.

## Pattern 2: File Locking (`flock`)

**Rule**: Wrap critical read-modify-write sections in `flock` to serialize concurrent access.

```bash
# In each cron script:
exec 9>~/.hermes/scripts/life_coach/.state.lock
flock -n 9 || exit 0  # skip this run if lock held
# ... read state.json, compute, write state.json ...
flock -u 9
```

**Why**: Prevents two cron instances from clobbering each other's writes. `-n` (non-blocking) means overlapping runs skip cleanly rather than queue — acceptable for idempotent nudges.

## Pattern 3: Append-Only Event Log (JSONL)

**Rule**: For audit trail and "what changed since last run" queries, append structured events to a log file. Never mutate past entries.

```jsonl
# ~/.hermes/scripts/life_coach/events.jsonl
{"ts": "2026-12-03T10:10:00+05:30", "event": "deadline_updated", "source": "deadlines.tsv", "key": "2026-12-05"}
{"ts": "2026-12-03T10:15:00+05:30", "event": "goal_progress", "source": "goals.tsv", "horizon": "1yr", "status": "active"}
{"ts": "2026-12-03T10:20:00+05:30", "event": "nudge_fired", "type": "block_transition", "block": "Morning Routine"}
```

**Query with jq**:
```bash
# Events since last run timestamp
jq -s --arg since "2026-12-03T09:00:00" 'map(select(.ts > $since))' events.jsonl
```

**Why**: Cheap, durable, human-readable, enables incremental processing without polling full state files.

## Pattern 4: State Snapshot Aggregator (Optional)

If stale reads become painful, add a lightweight aggregator cron (every 5 min) that:
1. Reads all source files (`goals.tsv`, `deadlines.tsv`, `Daily-Tasks-Log.md`)
2. Computes derived state (next deadline, current block, drift metrics)
3. Atomically writes unified `snapshot.json`

Other jobs read ONLY `snapshot.json` — single source of truth, eliminates read races.

## When to Escalate Beyond Files

- Sub-minute coordination needed → APScheduler in-process daemon
- Multi-host → Redis + Celery or PostgreSQL advisory locks
- Complex dependency DAGs → Dagster/Prefect/Temporal
- **Stay with files** for: single host, <20 jobs, minute-level granularity, human-debuggable state

## Pitfalls to Avoid

- ❌ Direct `echo '{}' > state.json` — readers see partial writes
- ❌ `read; compute; write` without lock — lost updates under concurrency
- ❌ No atomic write helper — every script reinvents it wrong
- ❌ Mutating event log entries — breaks audit trail
- ❌ Adding message queue for 6 cron jobs — complexity not justified