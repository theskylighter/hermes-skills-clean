---
name: folder-metadata-generator
description: "Navigate or generate per-folder .okf metadata for agents."
version: 1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [context-files, folder-metadata, agent-navigation, okf, agents-md]
    category: software-development
---

# Folder Metadata Generator

## When to use

Navigate or generate per-folder metadata files (`.okf`, `AGENTS.md`, or similar) when working in a tree that has `.okf` sidecars (e.g., Obsidian Vault/Hermes/, ~/.hermes/scripts/) — read root `.okf` first, then descend into `<dir>/.okf` only on touch; or generate them where agents navigate without re-reading every file each turn. The metadata gives agents a flat, one-level index per directory: what's inside, what each file is about, and a content hash for staleness detection.

Do not use for: single-file tasks, flat file lists without subdirectories, or cases where the agent already has strong native file-system navigation (frontier coding agents gain little — see `references/prior-art.md`).

## Procedure

**1. Research prior art (if user hasn't specified a format).** Check whether the project already uses `AGENTS.md`, `CLAUDE.md`, `llms.txt`, or a `.hermes/` context file. If so, extend that format instead of inventing a new extension. An invented extension needs a loader; `AGENTS.md` is read natively by Claude Code, Codex, Cursor, Copilot, Gemini CLI.

**2. Find working local code to adapt.** Look for an existing script in the user's tree that already lists directories, reads files, and writes files safely. In this user's environment, `ai-agent-boot-dev/functions/get_files_info.py`, `get_file_content.py`, and `write_file.py` are the reference patterns: path-safety via `os.path.commonpath`, first-line content descriptors, safe `os.makedirs` + `write`.

**3. Write the generator — root map + lazy per-folder indexes (pivot).** Per mschwar/context-project's Phase 27.1 benchmark, per-directory LLM sidecars lost to raw grep; a single root structural map won. Follow the adapted patterns:
   - Scan bottom-up (post-order) so child directories are processed before parents
   - Child-dir rows inherit the child's **structural hash** and subtree file count, so any deep change propagates to every ancestor — the root `.okf` is always a fresh map
   - Exclude the metadata file itself from its own scan (self-referential output changes its own hash → infinite update churn)
   - Hash file contents (sha256 first 12 chars) for change detection
   - Extract a one-line content descriptor from each file (first non-empty line, comment markers stripped); binary files → "(binary)"

**4. Generate the metadata file content.** Per directory:
   - `# .okf — {dir_name}` header
   - `**Parent:**` / `**Hash:**` / `**Updated:**` lines
   - `## Purpose` — from `README.md` first line, else directory name
   - `## Children` — table: Name | Type | Size | Hash | About (dir size = recursive file count, hash = child's structural hash)
   - Root directory only: `## Navigation` — "read this file first; descend into `<dir>/.okf` only when you touch `<dir>`"
   - Footer note: flat one level, deterministic, no LLM

**5. Test iteratively on a small subtree.**
   - Run 1 (fresh): expect `[created]` for every directory
   - Run 2 (no changes): expect `[skipped]` for every directory — idempotency gate
   - Run 3 (modify one file): expect only the modified file's directory and its parent to `[updated]`; siblings skipped — incremental gate

**6. Write the script.** Save as a statically re-runnable script the user can invoke directly (`scripts/okf_gen.py`).

**7. Arm the trial cron job.** Build gate — never arm before manual verification:
   - Run `okf_gen.py` and `okf_bench.py` manually in the foreground first; show the user the exact stdout payload.
   - Create the cron job with `paused=True` and a `paused_reason` (why it is parked).
   - On the user's go-ahead, flip `enabled: true` / `state: scheduled`.
   - If `cronjob_manage` refuses (tool-call framing failure), use the documented escape hatch: edit `~/.hermes/cron/jobs.json` directly, matching the existing job schema exactly, validate the JSON parses, then resume via the tool once it accepts calls again.

## User preferences

- Output as markdown tables (readable in Obsidian, not backtick-math)
- Flat one level only — never recursive always-on summaries
- Content hash + timestamp for staleness detection, never hand-maintained metadata
- If the target is coding agents, prefer `AGENTS.md` naming so existing tools read it natively
- Concise report: what changed, what's verified, what's left — no process replay

## Measurement — 7-day trial

Per-folder metadata only earns its keep if it actually saves iterations/context. The trial wires the generator to a paired A/B benchmark (`okf_bench.py`) run daily for 7 days via cron job `okf-week-trial` (09:35 IST, deliver to origin thread):

- **okf_gen.py** (`--stats-json`): refreshes `.okf` on both target trees; logs created/updated/skipped dirs + tree size as maintenance records
- **okf_bench.py**: paired RAW vs OKF workflows on generated tasks — `locate_name` (filename routing), `locate_content` (deep phrase search), `inventory` (cached directory listing with abouts); cost = steps + bytes read (context proxy)
- **okf_verdict.py**: aggregates the JSONL — median bytes per task type, recall for content search, maintenance dirs/day; prints verdict (MADE A DIFFERENCE / NO / MIXED) with explicit pass/fail criteria once ≥7 days are logged

Verdict criteria: inventory bytes saving ≥50%; content recall OKF ≥50% of RAW; maintenance ≤15% of dirs rewritten per day.

**Trial scripts:** `scripts/okf_gen.py`, `scripts/okf_bench.py`, `scripts/okf_verdict.py`, `scripts/okf_trial_run.sh`; results in `scripts/okf_trial/results.jsonl`.

## Pitfalls

- **Never index the metadata file itself.** A `.okf` that lists itself changes on every rewrite (timestamp), invalidating its own hash and causing infinite update churn. Always add the metadata filename to the ignore set before scanning.
- **Don't split on colon to parse the hash line.** `**Hash:** abc123` contains a colon in the field name — use `removeprefix("**Hash:**")` not `split(":", 1)`.
- **Folder-purpose index pages backfire.** Benchmarks show LLM-generated "what this folder is for" pages per folder explode token use and drop accuracy. Describe contents (filenames, first lines, hashes), not intent.
- **Hierarchical always-on indexes lose.** Keeping every child's description always-on in parent context overwhelms models at scale. One flat level, lazy-loaded on touch, is the sweet spot.
- **mschwar/context-project Phase 27.1 benchmark** (3 repos, ~800 files): per-directory `CONTEXT.md` (the closest analogue to `.okf`) had the **lowest mean recall (0.5854)** and **surface recall (0.1750)** — worse than raw grep (0.7354 / 0.9493) — while costing 6,311 modeled maintenance tokens/commit. The winner: a single root structural map + on-demand impact analysis. This repo even ships `ctx reset` to delete legacy per-directory `CONTEXT.md` files. Implication: keep `.okf` deterministic and lightweight (no LLM generation), root-level map first, per-folder indexes as lazy detail.
- **Benefit is inversely proportional to agent strength.** Frontier coding agents improvise their own retrieval (grep raw files) and gain little. The payoff is largest for local/small models and document vaults (Obsidian).

## Support files

- `scripts/okf_gen.py` — statically re-runnable generator (root map + per-folder indexes)
- `scripts/okf_bench.py` — paired RAW vs OKF navigation benchmark (locate_name, locate_content, inventory)
- `scripts/okf_verdict.py` — aggregates trial JSONL into MADE A DIFFERENCE / NO / MIXED verdict
- `scripts/okf_trial_run.sh` — daily wrapper: refresh → bench → append → verdict
- `references/format.md` — `.okf` file format specification
- `references/prior-art.md` — benchmark findings and related systems (AGENTS.md, llms.txt, repo map, Charter, mschwar/context-project Phase 27.1)
