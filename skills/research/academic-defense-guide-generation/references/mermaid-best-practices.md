---
name: mermaid-best-practices
description: Valid Mermaid syntax, dark mode colors, diagram types for defense guides
---

# Mermaid Best Practices for Defense Guides

## Valid Diagram Types
- `flowchart` / `graph` — general flows, pipelines
- `timeline` — chronological progression (replaces invalid `journey`)
- `mindmap` — hierarchical concept maps
- `graph LR/TB` — left-to-right or top-bottom layouts

## Invalid: `journey`
- `journey` is NOT valid Mermaid — use `timeline` instead

## Dark Mode Colors
Always add explicit `color:` property to `classDef` and `style`:
```mermaid
classDef core fill:#e8f5e9,stroke:#2e7d32,stroke-width:3px,color:#1b5e20;
style A fill:#e3f2fd,stroke:#1565c0,color:#0d47a1;
```

## Color Palette (works in light/dark)
| Theme | Fill | Stroke | Text |
|-------|------|--------|------|
| Blue (foundational) | #e3f2fd | #1565c0 | #0d47a1 |
| Green (core) | #e8f5e9 | #2e7d32 | #1b5e20 |
| Orange (unification) | #fff3e0 | #ef6c00 | #e65100 |
| Pink (emergence) | #fce4ec | #c2185b | #880e4f |
| Purple (position) | #f3e5f5 | #7b1fa2 | #4a148c |
| Teal (alignment) | #e0f2f1 | #00695c | #004d40 |
| Light Green (modern) | #f1f8e9 | #558b2f | #33691e |
| Violet (survey) | #ede7f6 | #6a1b9a | #4a148c |

## Edge Labels
- Avoid quotes, colons, semicolons in edge labels
- Use simple text: `A -->|Conceptual ancestor| B`
- Use `-.->` for conceptual/dotted edges
- Use `-->` for direct lineage

## Edge Styles
- `A --> B` = direct architectural lineage
- `A -.-> B` = conceptual/complementary
- `A ==> B` = causal evolution (strongest link)

## Common Pitfalls
- `journey` diagram → use `timeline`
- Missing `color:` → text invisible in dark mode
- Quotes in edge labels → parse error
- Long edge labels → wrap with `<br/>` not `\n`
