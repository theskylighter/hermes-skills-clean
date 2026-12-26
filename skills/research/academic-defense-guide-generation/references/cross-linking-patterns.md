---
title: Cross-Linking Patterns for Defense Guides
tags: [cross-linking, obsidian, wiki-links, documentation]
---

# Cross-Linking Patterns for Defense Guides

## Purpose
Connect a defense guide (reference/cheat sheet) with a companion story document (narrative) using Obsidian wiki-links for bidirectional navigation.

## Pattern 1: Story Reference Column in Paper Table
Add a "Story Reference" column to the paper mapping table with wiki-links to story chapters:

```markdown
| # | Paper | Core Concept | Mechanism | File:Lines | Story Reference |
|---|-------|--------------|-----------|------------|-----------------|
| 1 | ELMo | Contextual embeddings | Resolver alias mapping | `resolver.py:21-117` | [[LLM_Evolution_Story.md#chapter-1-the-context-revolution-elmo-2018]] |
```

## Pattern 2: Story Reference Lines in Deep Dives
Add a "Story:" line after the Papers list in each Deep Dive section:

```markdown
### 1. Initial Planning (`generate_plan()`) — `planner.py:328-478`
**Papers:** GPT-3 (ICL), T5, PICL, MoE
**Story:** [[LLM_Evolution_Story.md#chapter-4-the-scaling-breakthrough-gpt-3-icl-2020]] | [[LLM_Evolution_Story.md#chapter-3-the-unification-attempt-t5--bart-2019]]
```

## Pattern 3: Top-Level Story Link
Add a prominent link at the top of the defense guide:

```markdown
## 📖 Read the Full Story First

> **Before the defense, read the complete narrative:**  
> **[[LLM_Evolution_Story.md]]** — A continuous 9-chapter story from ELMo to GLM-5, with `🔗 Your Project:` boxes in every chapter linking papers to your code.
```

## Pattern 4: Chapter Anchor Format
Story document chapters must use `## Chapter N: Title` format for wiki-links to work:

```markdown
## Chapter 4: The Scaling Breakthrough — GPT-3 & ICL (2020)
```

Then link with: `[[LLM_Evolution_Story.md#chapter-4-the-scaling-breakthrough-gpt-3-icl-2020]]`

## Pattern 5: Your Project Callout Boxes
In story document, add explicit project connections:

```markdown
### 🔗 Your Project: The Resolver
```python
# resolver.py:21-117 — contextual column mapping
def map_columns(text: str, profile: DatasetProfile) -> list[str]:
    # Context = DatasetProfile. Same word, different mapping per dataset.
```
```

## Obsidian Wiki-Link Syntax
- Same vault: `[[Document_Name.md#section-anchor]]`
- Section anchors: lowercase, spaces→hyphens, special chars removed
- Example: `## Chapter 4: The Scaling Breakthrough` → `#chapter-4-the-scaling-breakthrough`

## Mermaid Cross-Document Export
```mermaid
flowchart TD
    A[Defense Guide] -->|wiki-link| B[[Story Document]]
    B -->|section link| C[Chapter 4]
```

## Validation Checklist
- [ ] Story document has `## Chapter N: Title` headings
- [ ] Defense guide has Story Reference column in paper table
- [ ] Each Deep Dive has Story: line with wiki-links
- [ ] Top-level story link at top of defense guide
- [ ] All wiki-links resolve in Obsidian (test by clicking)
- [ ] Section anchors match (lowercase, hyphens, no special chars)