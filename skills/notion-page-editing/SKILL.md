---
name: notion-page-editing
description: "Edit existing Notion page content via the Notion API."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  commands: [terminal]
metadata:
  hermes:
    tags: [Notion, API, edit]
    related_skills: [reading-public-notion-pages]
---

# Editing Notion Pages via the API

## When to Use

A user wants to fix links, update text, or otherwise modify existing blocks on a Notion page they own or have API access to. Use when browser-based editing is not available or the page needs programmatic updates.

## Credentials

The Notion API key is configured in the environment. Source it before every API call.

## Procedure

1. **Resolve the page UUID.** Public share URLs like `app.notion.com/p/<slug>-<id>` contain the page ID without dashes. Convert to UUID format (`8-4-4-4-12`) and confirm:
   ```bash
   curl -s "https://api.notion.com/v1/pages/<PAGE_ID>" \
     -H "Authorization: Bearer $NOTION_API_KEY" \
     -H "Notion-Version: 2025-09-03"
   ```

2. **Read the block tree.** Recursively `GET /blocks/{block_id}/children?page_size=100` for the page and every block with `has_children: true` to find the blocks to edit. Capture each block's `id`, `type`, and `rich_text` structures.

3. **Update link URLs with PATCH.** For `bulleted_list_item`, `paragraph`, and similar text blocks, PATCH the block with the same `rich_text` structure but the corrected `text.link.url`. Preserve the full `rich_text` array — only change the `link.url` field. Dropping other text runs will delete content.
   ```bash
   curl -s -X PATCH "https://api.notion.com/v1/blocks/<BLOCK_ID>" \
     -H "Authorization: Bearer $NOTION_API_KEY" \
     -H "Notion-Version: 2025-09-03" \
     -H "Content-Type: application/json" \
     -d '{"bulleted_list_item":{"rich_text":[{"type":"text","text":{"content":"...","link":{"url":"https://..."}}}]} }'
   ```

   **Version fallback:** if `PATCH /pages/{id}/markdown` returns `invalid_request_url` with `Notion-Version: 2025-09-03`, retry with `Notion-Version: 2022-06-28`. Database writes (`/databases/{id}/query`, `/pages`) also require `2022-06-28` on this token.

4. **Verify.** Re-read the block with `GET /blocks/{block_id}` and confirm the URL changed.

5. **Extend a status property's options.** To add new options to a status (or select) property without replacing existing ones, `PATCH /databases/<DB_ID>` with `{"properties": {"<Prop Name>": {"status": {"options": [{"name": "<existing>"}, {"name": "<existing>"}, {"name": "<new>"}]}}}`. Omitting an existing option drops it.

6. **Delete a row/page.** `DELETE /blocks/<PAGE_ID>` removes a Notion database row or page. It is irreversible.

## Pitfalls

- Block creation via `POST /blocks/{id}/children` is not supported by this token (returns `invalid_request_url`). You cannot insert new bullets, checkboxes, or any new blocks through the API.
- Block type conversion is not supported. PATCH cannot change a `bulleted_list_item` to a `to_do` (checkbox) or any other type — Notion returns `Block type mismatch`. Bullets cannot become checkboxes via API.
- `DELETE /blocks/{id}` is irreversible. An accidentally archived block cannot be restored through the API — re-add it manually in Notion.
- Page markdown `PATCH` may return `invalid_request_url` with `Notion-Version: 2025-09-03`; retry with `2022-06-28` before treating it as a hard failure.
- Database operations (`/databases/{id}/query`, creating rows via `POST /pages`) require `Notion-Version: 2022-06-28`; `2025-09-03` returns `invalid_request_url` for those endpoints on this token.
