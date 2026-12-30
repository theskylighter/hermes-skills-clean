# Notion Markdown PATCH — replace_content pattern

## The correct body shape

`PATCH /v1/pages/{page_id}/markdown` requires this exact body:

```json
{
  "type": "replace_content",
  "replace_content": {"new_str": "<full markdown>"}
}
```

## What fails

| Body | Result | Why |
|------|--------|-----|
| `{"markdown": "..."}` | 400 `body.type should be defined` | Missing required `type` field |
| `{"type": "replace_content", "replace_content": "..."}` | 400 `replace_content should be an object` | `replace_content` must be an object with `new_str` |
| `{"type": "replace_content", "replace_content": {}}` | 400 `replace_content.new_str should be defined` | Missing `new_str` key |

## Behavior

- Replaces **all** blocks on the page — get the current markdown with `GET /v1/pages/{id}/markdown`, edit it locally, then PATCH back.
- Anything omitted from `new_str` is deleted from the page.
- Works with tables, `<callout>`, `<details>`, `<columns>`, and other complex Notion-flavored markdown blocks.
- `ntn api v1/pages/{id}/markdown -X PATCH` does **not** support this body shape — use raw curl/HTTP instead.

**URL normalization:** Notion stores page URLs without the title slug — `[Title](https://app.notion.com/p/Page-Title-<id>)` is read back as `[Title](https://app.notion.com/p/<id-no-dashes>)`. When find-and-replacing on fetched markdown, match the short `/p/<id>` form; slugged-form matches silently no-op.

## Cross-session page discovery

Save page IDs to a local JSON index so future sessions don't need to re-search:

```json
{
  "Page Title": {
    "id": "44452a9c-5a3d-81xx-xxxx-xxxxxxxxxxxx",
    "url": "https://app.notion.com/p/Page-Title-xxx",
    "icon": "📄"
  }
}
```

Store at `~/.hermes/scripts/life_coach/master_plan_pages.json` (or similar) and reference it by title in subsequent sessions.

## Markdown vs blocks

- `POST /v1/pages` with `markdown` body — works with tables and callouts when creating.
- `PATCH /v1/pages/{id}/markdown` with `replace_content` — works with tables and callouts when replacing.
- `PATCH /v1/blocks/{id}/children` — append structured blocks one at a time (heading_2, bulleted_list_item, etc.) without replacing existing content.
