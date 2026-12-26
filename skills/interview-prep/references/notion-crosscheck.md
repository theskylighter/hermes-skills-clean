---
topic: cross-checking Notion-enhanced interview content against existing prep files
---

# Notion Cross-Check Workflow

## When to use

When the user provides a Notion page URL for an enhanced version of a project, internship, or experience that already exists in the interview prep documents (deep-dive.md, canvas, etc.). The user wants you to:
1. Read the Notion page properly
2. Check for contradictions with existing files
3. Identify missing content
4. Add only after user confirmation

## Procedure

### Step 1: Fetch the Notion page content

**Authentication:** Check for `NOTION_API_KEY` in environment first. If not set, check `${HERMES_HOME:-~/.hermes}/.env`. Verify the page is shared with the integration (otherwise API returns 404).

**Pagination is required — do not stop at the first page.**

```python
import json, os, urllib.request

api_key = os.environ.get("NOTION_API_KEY", "")
page_id = "<extracted from URL or provided>"
all_blocks = []
next_cursor = None

while True:
    url = f"https://api.notion.com/v1/blocks/{page_id}/children?page_size=100"
    if next_cursor:
        url += f"&start_cursor={next_cursor}"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {api_key}",
        "Notion-Version": "2022-06-28",
        "Accept": "application/json"
    })
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read())
    all_blocks.extend(data.get("results", []))
    next_cursor = data.get("next_cursor")
    if not next_cursor or not data.get("has_more"):
        break

# Parse blocks into readable text
for block in all_blocks:
    btype = block.get("type", "")
    content = block.get(btype, {})
    # Extract text from rich_text or title fields
    # Handle headings, paragraphs, bullets, quotes, dividers, toggles, code blocks
```

**Common block types:** `heading_1`, `heading_2`, `heading_3`, `paragraph`, `bulleted_list_item`, `numbered_list_item`, `quote`, `divider`, `callout`, `toggle`, `code`.

**Extract text:** For each block, read `content["rich_text"]` (or `content["title"]` for headings) and join `r.get("plain_text", "")` for each run.

### Step 2: Read the existing prep files

Read the relevant sections from:
- `interview-deep-dive.md` (the project/experience section in question)
- `interview-tree.canvas` (the corresponding nodes)

### Step 3: Cross-check

For each substantive claim in the Notion page, check:

| Check | What to look for |
|-------|------------------|
| **Contradictions** | Does the Notion say something that conflicts with what's in the deep-dive/canvas? (e.g., different tech stack, different role, different timeline) |
| **Missing from deep-dive** | Details in Notion that aren't in the prep files at all |
| **Missing from canvas** | Notion content that should have corresponding canvas nodes |
| **Strengths of Notion version** | Things the Notion explains better (e.g., evolution story, decision rationale, evaluation approach) |

### Step 4: Present findings to user

Format as:
- **What's already covered** (no changes needed)
- **Missing from current files** (specific items with their Notion source)
- **Potential contradictions** (ask user to clarify)
- **Recommendation** (what to add, what to leave alone)

**Stop here. Do NOT add anything until the user confirms.**

### Step 5: Apply user-approved additions

For each item the user approves:
- **Deep-dive:** Append to the relevant Part section (new subsections or expanded sections)
- **Canvas:** Add new nodes and edges, or expand existing node content

## Common Notion API pitfalls

- **Block endpoint URL:** Use `/blocks/{page_id}/children` — NOT `/pages/{page_id}/blocks` (400 error) and NOT `/blocks?page_id=...` (400 error).
- **Pagination:** Always follow `next_cursor` + `has_more`. A single call returns at most 100 blocks — long pages need multiple calls.
- **Block extraction:** Read both `rich_text` and `title` fields depending on block type. `heading_*` blocks use `title`, others use `rich_text`.
- **Dividers/empty blocks:** Some blocks (divider, callout without text) produce no readable text — skip them gracefully.
- **Rate limits:** ~3 requests/second. Add small delays between paginated calls if the page has hundreds of blocks.
- **Notion-Version header:** Required on all requests. `2022-06-28` is widely compatible.

## Output format for findings

```
## Cross-Check: Notion IOCL Intern vs Deep-Dive Part D

### Already covered (no changes needed)
- X, Y, Z

### Missing from current files
1. **Item name** — Notion says: "..." — Not in deep-dive or canvas
2. ...

### Potential contradictions (need user clarification)
- ...

### Recommendation
- Add: items 1, 3, 5
- Discuss: items 2, 4 (contradictions)
- Leave: items 6, 7 (already covered adequately)
```
