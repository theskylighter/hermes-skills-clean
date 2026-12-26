---
name: design-resource-curation
description: Extract design resources from social media into Obsidian.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [design, resources, social-media, obsidian, curation]
    category: productivity
    related_skills: [obsidian, multi-source-research]
---

# Design Resource Curation

Use when collecting design/development tools, libraries, components, and references from social media posts into a consolidated Obsidian vault note.

## When to Use

- User shares Instagram Reel, X/Twitter post, or similar social media link referencing design resources
- Task is to extract all mentioned resources (websites, GitHub repos, tools, libraries) and organize them
- Deliverable is a structured markdown file in the Obsidian vault
- User wants a single consolidated file that grows over time

## Prerequisites

- `obsidian` skill loaded (vault path: `~/Documents/Obsidian Vault/`)
- `web_extract` for static content extraction
- `browser_exec` for JS-heavy pages (Instagram, X/Twitter)
- `web_search` for resolving shortened/t.co links to canonical URLs

## Procedure

**① Extract raw content from the social media URL**

| Platform | Primary tool | Fallback |
|----------|--------------|----------|
| Instagram Reel | `browser_exec` (JS rendering required) | `web_extract` (often returns login wall) |
| X/Twitter post | `web_extract` (returns text + t.co links) | `browser_exec` if logged in |
| Other | `web_extract` first | `browser_exec` if needed |

- For Instagram: use `browser_exec` with `new_tab(url)`, `wait_for_load()`, then `js()` to read `document.body.innerText` or `meta[property="og:description"]`
- For X/Twitter: `web_extract` usually returns the post text with t.co links; resolve each t.co via `web_search` or `web_extract`
- **If X/Twitter returns 403 (login wall)**: Immediately invoke `blocked-page-recovery` script, then `web_search` for tweet text/author context. Do not retry `web_extract` or `browser_exec` on x.com — they will continue to 403.

**② Parse resources from extracted content**

- Identify all URLs (t.co, direct links, github.com, website domains)
- Extract resource names from context (captions, lists, "1. Name - description" patterns)
- Categorize: websites, GitHub repos, libraries, component libraries, design systems, vocabularies
- Resolve t.co/shortened links to canonical URLs via `web_search` or `web_extract`

**③ Structure the consolidated note**

**Deliverable type A: Resource Collection** (tools, libraries, components, links)
- **Single file per collection theme** (e.g., `AI Design Resources.md`) — user explicitly prefers one consolidated file over multiple files
- **Use tables** for resource lists with columns: #, Name, Type, Link, Description
- **Group by source** (Instagram, X/Twitter - author) with clear headings
- **Include source metadata**: author, platform, post URL, date, key quote/advice
- **Add Quick Reference section** at end with all links grouped by category
- **Use LaTeX delimiters** (`$...$`, `$$...$$`) for any math — never backticks (user preference)
- **Add tags** at top for Obsidian linking: `#ai-design #threejs #web-design #ui-components #claude-skills #design-engineering`

**Deliverable type B: Knowledge Base / Framework Document** (concepts, frameworks, strategies from thought-leader posts)
- **Single file per topic** (e.g., `AI Agent Marketing Skills.md`)
- **Table of Contents** at top (required for >5 sections)
- **Structured sections**: Overview, Core Framework, Workflows/Procedures, Tool Stack, Case Studies, References
- **Tables for comparisons** (mental models, tool matrices, channel payoff tables)
- **Mermaid diagrams** for architectures and loops
- **Image extraction section** with placeholder entries + recovery instructions when images blocked
- **Maintenance log** table at bottom

**④ Write to Obsidian vault**

- Target path: `~/Documents/Obsidian Vault/<Collection Name>/<Collection Name>.md`
- Use `write_file` for new files, `patch` for anchored appends to existing consolidated file
- **Never write outside the vault** — hard rule from `obsidian` skill
- Create directory if needed: `mkdir -p` via `terminal` before `write_file`

**⑤ Update workflow for incremental additions**

- Read existing consolidated file first (`read_file`)
- Append new source as new "Part N" section using `patch` (anchor after last Part section)
- Update Quick Reference links table to include new resources
- Update Notes section with new source's advice/quotes

## Pitfalls

- **Instagram login wall**: `web_extract` hits login page; must use `browser_exec` with JS rendering. The blob: video src is not downloadable; extract caption from `og:description` meta tag or `document.body.innerText`.
- **X/Twitter t.co links**: `web_extract` returns shortened t.co URLs. Must resolve each via `web_search` (query the t.co URL) or `web_extract` the t.co link to get canonical destination.
- **X/Twitter 403 blocking (critical)**: As of late 2026, `x.com` returns HTTP 403 for all automated access — `web_extract`, `browser_exec`, and unauthenticated API endpoints (syndication, oEmbed) all fail. Frontend proxies (nitter.net, fxtwitter.com, vxtwitter.com) are largely shut down or return 403. **Fallback chain**: (1) Try `blocked-page-recovery` script (Wayback, archive.today, Jina Reader) → (2) `web_search` for tweet text/author to find quoted content, threads, or articles referencing it → (3) Manual browser download for images → (4) `gallery-dl` CLI for media extraction → (5) Twitter API v2 with bearer token (requires auth setup).
- **Twitter API unauthenticated endpoints dead**: `cdn.syndication.twimg.com/tweet-result` and `publish.twitter.com/oembed` return empty `{}` or 401 without bearer token.
- **Patch corrupts LaTeX**: `patch` strips backslashes from LaTeX commands. For math-heavy notes, prefer `write_file` full replacement. For simple appends to non-math sections, `patch` is acceptable but verify after.
- **Duplicate resources**: Same resource may appear across multiple sources. Deduplicate in Quick Reference table by canonical URL; keep first mention as primary source.
- **Missing source code**: Many showcase posts (e.g., "Endless Panels") don't publish source. Note "Source not public" and link to author's profile for future reference.
- **Obsidian vault path with spaces**: Path contains spaces (`Obsidian Vault`). Always use `write_file`/`read_file` with absolute path — never shell commands with unquoted paths.

## User Preferences (Standing)

- **Single consolidated file** per theme — user corrected from multiple files to one file in directory
- **Tables over lists** for resource enumeration
- **LaTeX delimiters only** — no backtick-wrapped math symbols
- **Vault path**: `~/Documents/Obsidian Vault/` (never `~/`)
- **Concise responses** — no filler, no process narration, just the deliverable
- **Tags at top** for Obsidian graph linking

## Quick Reference: Canonical URL Patterns

| Shortened | Canonical resolution |
|-----------|---------------------|
| `t.co/...` | `web_search` the t.co URL or `web_extract` it |
| `instagram.com/reel/...` | Direct — use `browser_exec` |
| `x.com/.../status/...` | Direct — use `web_extract` first |
| `github.com/...` | Direct — no resolution needed |

## Quick Reference: X/Twitter Media Extraction (When Blocked)

| Method | Command / Tool | When to Use |
|--------|----------------|-------------|
| Manual browser | Right-click → Save image | 1-10 images, one-off |
| `gallery-dl` CLI | `gallery-dl "https://x.com/user/status/ID"` | Batch download, all media |
| Twitter API v2 | `GET /2/tweets/{id}?expansions=attachments.media_keys&media.fields=url` | Programmatic, requires bearer token |
| `blocked-page-recovery` script | `python3 scripts/recover_page.py "URL" --json` | Try first — checks Wayback, archive.today, Jina Reader |
| `web_search` for context | Search tweet text + author | Fallback when all extraction fails — finds quoted content, threads, articles |

> **Rule**: When X/Twitter returns 403, do not retry. Immediately run `blocked-page-recovery`, then `web_search` for context. Document image placeholders with pbs.twimg.com URL patterns and recovery instructions in the output note.

## Example Structure

### Type A: Resource Collection (Tools, Libraries, Links)

```markdown
# AI Design Resources — Consolidated Collection

## Tags
#ai-design #threejs #web-design #ui-components #creative-coding #claude-skills #design-engineering

---

## Part 1: Instagram Reel — 4 Websites for 3D Interactive Web Experiences
**Source:** [codvyn on Instagram](https://www.instagram.com/reel/Dd35bp-q_Cv/) — *September 29, 2026*

### 1. ThreeUI
- **Website:** [threeui.com](https://threeui.com)
- **GitHub:** [MengTo/threeui](https://github.com/MengTo/threeui)
- **Description:** ...

---

## Part 2: X/Twitter — 10 Skills That Kill AI Slop
**Source:** [BenjaminUIX on X](https://x.com/BenjaminUIX/status/SNOWFLAKE_ID_PLACEHOLDER) — *November 16, 2026*

### The 10 Skills
| # | Skill | Type | Link |
|---|-------|------|------|
| 1 | Anti UI Slop | Website | [uizze.com](http://uizze.com) |

---

## Quick Reference: All Links
### From Instagram (3D/WebGL Focus)
- https://threeui.com
- https://github.com/MengTo/threeui

### From X/Twitter — Design Engineering Skills (BenjaminUIX)
- http://uizze.com

---

## Notes
- **Source author** offered/advice quote
- Combined focus: ...
```

### Type B: Knowledge Base / Framework Document (Concepts, Strategies)

```markdown
# AI Agent Marketing Skills — Knowledge Base

> **Source:** [@Author on Platform](URL) — "Key quote"
> **Post:** [ID](URL) | Views | Date
> **Core Thesis:** "Central insight from the post"

---

## Table of Contents
1. [Overview](#overview)
2. [Core Framework](#core-framework)
3. [Workflows](#workflows)
4. [Tool Stack](#tool-stack)
5. [Case Studies](#case-studies)
6. [Extracted Media](#extracted-media)

---

## Overview
...

## Core Framework
| Concept | Traditional | New Paradigm |
|---------|-------------|--------------|
| ... | ... | ... |

## Workflows
### Workflow 1: Name
```mermaid
graph TD
  A[Input] --> B[Process] --> C[Output]
```

## Tool Stack
| Category | Tools | Notes |
|----------|-------|-------|

## Case Studies
...

## Extracted Media
| # | Media URL Pattern | Description |
|---|-------------------|-------------|
| 1 | `https://pbs.twimg.com/media/KEY?format=jpg&name=large` | Description |

> ⚠️ **Note**: Images blocked by platform. Recovery: manual download, `gallery-dl`, or authenticated API.

---

## Maintenance Log
| Date | Action | By |
|------|--------|----|
```
