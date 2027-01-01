# Prior art and benchmark findings for folder metadata files

version: 1.0

## Related systems

- **AGENTS.md** (OpenAI → Linux Foundation AAIF, Dec 2025): nested per-folder agent context files. Codex walks root→cwd loading one per directory; Claude Code loads subfolder files lazily on first touch; nearest file wins. Microsoft's wiki-agents-md skill auto-generates one per folder (purpose, key-files table, subdirectory table).
- **llms.txt** (Mintlify, Sep 2024 → v2 Aug 2026): root index capped at 100k chars; over-budget sections spill into child directory-level files (`/docs/llms.txt`, most specific wins). Measured: 52.1% faster agent tasks, 44.8% fewer tokens (1.74M → 960k) across 200 tasks on 10 docs sites.
- **Aider repo map**: computed never stored — tree-sitter symbols + PageRank ranking, ~1k tokens, auto-refreshed on file change. Zero staleness risk.
- **Charter** (Stackbilt-dev): `manifest.adf` declares always-loaded vs trigger-activated modules with token budgets; compiled into Claude/Codex/Cursor/Gemini formats; `--check` gates CI on drift.

## Benchmark findings

**Folder-purpose index pages backfire.** Tested as "Group Page" baseline on EnterpriseRAG-Bench: tokens exploded 206k → 423k, correctness dropped 62.1% → 48.8%. Folder trees mirror team structure, not query structure. What worked: entity pages with cross-folder backlinks (−57% tokens, correctness 62.1% → 73.8%).

**Flat beats hierarchical.** Keeping every child's description always-on in parent context performed worse than a flat one-level index; at scale the always-on descriptions overwhelmed models. One level, lazy-loaded on touch, is the sweet spot.

**Benefit is inversely proportional to agent strength.** Frontier coding agents improvise their own retrieval (grep raw files) and gain little. Payoff is largest for local/small models (e.g. Qwen-7B class) and document vaults (Obsidian).

**Incremental updates save 69–71%** of tokens vs full rebuilds while preserving quality (entity-map paper).

**mschwar/context-project (PyPI `ctx-tool`, MIT)**: deterministic, zero-LLM analyzer that generates `.ctx/` tiered structural maps (`CONTEXT-0.md` architecture/entrypoints, `CONTEXT-1.md` dependency flows, `CONTEXT.md` file-level signatures) + `capsule.json`, with `ctx impact <target>` for reverse-dependency blast radius — stored in a single `.ctx/` dir, **not** per-folder sidecars. Ships `ctx reset` to delete legacy per-directory `CONTEXT.md` files.

**Phase 27.1 benchmark** (3 repos: 136/133/509 files) — per-dir `CONTEXT.md` vs raw grep vs `.ctx/` maps + impact:

| Condition | Mean Recall | Surface Recall | Mean Tokens | Maint. Tokens/commit |
|---|---|---|---|---|
| raw_grep (no context files) | **0.7354** | **0.9493** | 26,510 | 0 |
| per-dir `CONTEXT.md` (closest to `.okf`) | 0.5854 | 0.1750 | 3,075 | 6,311 |
| `.ctx/` root maps + `ctx impact` | **0.9052** | **1.0000** | 3,217 | 0 |

Per-directory `CONTEXT.md` had the **lowest mean recall (0.5854)** and **lowest surface recall (0.1750)** — worse than raw grep — burning 6,311 modeled maintenance tokens per commit. Winner: single root-level structural map plus on-demand impact analysis.

**Taxonomy contract** (Filesystem-Based Memory paper, arXiv 2607.26637): sibling distinction by name alone, sibling relatedness, parent-child coverage, tree-wide proximity, structural economy. Folder metadata must let children be distinguished without opening them.

## Design implications

- Ship as `AGENTS.md` (or compile `.okf` into it) so existing agents read it natively.
- Flat one level: parent = purpose + flat table of children with entity-dense descriptions + links to child metadata files.
- Describe contents (filenames, first lines, hashes), not folder intent.
- Cross-link entities across folders so agents can jump without re-reading intermediate summaries.
- Auto-generate, cache by path+mtime hash, regenerate only dirty subtrees.
- Lazy loading: read parent first, then descend on touch — never blanket injection.
