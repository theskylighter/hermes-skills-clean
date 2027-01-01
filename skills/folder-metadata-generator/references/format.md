# .okf file format specification

Each directory contains at most one `.okf` markdown file. Flat one level only — child directories carry their own `.okf`.

version: 1.0

## Header

```
# .okf — {dir_name}

**Parent:** {relative path to parent .okf, or 'root'}
**Hash:** {sha256 first 12 chars of child records concatenated}
**Updated:** {ISO 8601 UTC timestamp}
```

- `Parent` enables hierarchical navigation upward through the tree.
- `Hash` changes when any child's name/type/size/hash changes. Used for staleness detection — skip rewrite when unchanged.
- `Updated` is informational only; never used for invalidation (timestamps cause churn).

## Purpose

One line describing what the directory contains. Taken from `README.md` first line if present, else the directory name. Describe contents, not intent.

## Children table

| Name | Type | Size | Hash | About |
|------|------|------|------|-------|
| main.py | file | 749 B | 94a0b2abba98 | calculator/main.py |
| pkg/ | dir | - | - | pkg |

- `About` = first non-empty line of the file, comment markers stripped (`# `, `//`, `/*`, `--`, `* `).
- Directories get `size: -`, `hash: -`; their hash is computed recursively.

## Footer

> Regenerate when any child's mtime or hash changes. Flat one level only — child directories carry their own `.okf`.

## Staleness rule

Compare `**Hash:**` against a fresh hash of current children. If equal, skip. If different, rewrite. Never use mtime alone — a touched-but-unchanged file should not trigger a rewrite.
