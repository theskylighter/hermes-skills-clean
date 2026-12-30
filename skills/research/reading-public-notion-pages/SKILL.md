---
name: reading-public-notion-pages
description: "Read public Notion pages when extraction misses the body."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  commands: [browser_exec, vision_analyze, terminal]
metadata:
  hermes:
    tags: [Notion, Public pages, Browser extraction]
    related_skills: [notion]
---

# Reading Public Notion Pages

## When to Use

A user links a public Notion share page (`app.notion.com/p/...` or `*.notion.site`) and static extraction (`web_extract`) returns only the page title/goal with no list items, links, or embedded content.

## Procedure

1. **Try static extraction first.** Run `web_extract` on the given URL. If it returns full content (sections + list items + links), report it and stop.
2. **Resolve the redirect.** `app.notion.com/p/...` shares render a "Continue to external site" interstitial whose only real link points to the custom-domain URL (`*.notion.site/<slug>-<id>`). Load that URL directly with `browser_exec` (`new_tab` + `wait_for_load`). Do not keep polling the `app.notion.com/p/...` URL.
3. **Render and read.** After load, run `js("document.body.innerText")`. Scroll the full height in steps (`window.scrollTo(0, document.body.scrollHeight)`, wait ~3s, repeat) to catch lazy-loaded blocks; capture innerText after each step and compare — when it stops changing, rendered content is exhausted.
4. **Read toggled content via Notion API.** Public shares hide list items inside Notion toggle blocks that do not render on the public page. If `innerText` and screenshots show section headers but no list items, use the Notion API to read the full block tree:
   - Configure the Notion API key before making API calls.
   - `GET /pages/{page_id}` confirms the page and returns its UUID.
   - Recursively `GET /blocks/{block_id}/children?page_size=100` starting at the page, following every block with `has_children: true` down the toggle tree.
   - Parse `rich_text` for item text and each `text.link.url` for link URLs.

5. **Distinguish collapsed content from absent content.** For each section header found, inspect matching elements for toggle affordances (`role="button"`, `onclick`, toggle classes). Plain `sub_sub_header` blocks with no children mean the section genuinely renders empty on the public view — it is not a collapsed toggle hiding items.

6. **Mine embedded content.** Parse `document.documentElement.outerHTML` with a URL regex to find embedded links (YouTube, etc.) that the text layer may not surface.

7. **If list items still do not appear, capture a screenshot** (`capture_screenshot`) and `vision_analyze` it for transcription.

8. **If vision fails (503 content-safety outage on the Nvidia Super VL endpoint)**, fall back to Codex CLI:
   `codex exec --skip-git-repo-check "Transcribe ALL text visible in the screenshot at <path> ... write to scratch file"`
   then check local Ollama vision (`curl -s localhost:11434/api/tags`) — Moondream2 only if a vision model is actually pulled.

9. **Report exactly what is there.** List every section header and flag which ones render empty with no list items visible in any extraction layer. Do not fabricate items or links.

## Pitfalls

- `web_extract` on public Notion shares returns only the header block (title, goal line) — JS-rendered list items never appear. Treat header-only as incomplete, not complete. [Mechanism: public share pages are client-side rendered.]
- `script[data-notion-json-block]` self-removes after parsing into `window.__notion_boot_data`; reading that variable may return null once consumed. Do not rely on it — go straight to `innerText` + screenshots.
- Scroll sweeps that stop changing `innerText` mean you reached the end of rendered content; empty sections are real, not lazy-loading stragglers waiting longer.
- A `vision_analyze` 503 is a provider outage, not evidence the page is empty — retry once, then fall back to Codex CLI transcription of the saved screenshot.

- Block creation via `POST /blocks/{id}/children` and block type conversion via PATCH (e.g., bullet → checkbox) are not supported by this Notion API token. Links inside existing blocks can be updated with PATCH, but new items cannot be inserted and existing blocks cannot change type.
- `DELETE /blocks/{id}` is irreversible — an accidentally archived block cannot be restored through the API.

## User preferences

- Concise output, no filler. State what sections exist and explicitly flag which sections render empty.
- If the user has direct access to the page, asking them to paste the missing list items is acceptable when every extraction layer fails.

## References

- `references/vision-fallback-chain.md` — distilled fallback chain when `vision_analyze` is unavailable (Codex CLI transcription of screenshots, local Ollama vision model checks).
