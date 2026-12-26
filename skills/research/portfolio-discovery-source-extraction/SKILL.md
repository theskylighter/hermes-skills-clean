---
description: Extract portfolios from social posts and find GitHub source.
name: portfolio-discovery-source-extraction
version: 1.0.0
author: Hermes Agent
license: MIT
tags:
  - portfolio
  - social-media
  - github
  - research
  - x-twitter
related_skills:
  - github-readme-automation
  - web-form-automation
  - blocked-page-recovery
---
# Portfolio Discovery & Source Code Extraction

## When to use
- User shares a social media post (tweet, LinkedIn post, etc.) asking for portfolio inspiration
- Need to compile a list of portfolio URLs from comments/replies
- Need to find GitHub source code for discovered portfolios

## Procedure

### 1. Extract portfolio URLs from social media post
**Tool: browser_exec with anonviewer.net** (works for X/Twitter without login)
```python
new_tab("https://anonviewer.net/")
wait_for_load()
fill_input("#viewer-input-v2", "<tweet-url>")
js("document.querySelector('.viewer-input-submit').click()")
wait_for_load()
# Click "Load More Comments" if present
js("document.querySelector('.result-shell-cta-btn')?.click()")
wait_for_load()
content = js("document.body.innerText")
```
- Parse the content for URLs (look for `.com`, `.dev`, `.xyz`, `.netlify.app`, `.vercel.app`, `.github.io`, etc.)
- Extract handle + URL pairs from reply format: `@handle

@original-poster url`

### 2. Find GitHub source code for each portfolio
**Tool: web_search** with targeted queries

**Search patterns (in order of effectiveness):**
1. `"<domain>" github portfolio source code`
2. `"<twitter-handle>" github portfolio`
3. `site:github.com "<domain>"`
4. `"<twitter-handle>" site:github.com`
5. Check `github.com/<twitter-handle>` directly
6. Check `github.com/<twitter-handle>/<twitter-handle>.github.io`
7. Check `github.com/<twitter-handle>/portfolio`

**Platform detection (no custom source):**
- `fueler.io/*` → Fueler platform (no repo)
- `*.canva.site` → Canva platform (no repo)
- `*.wordpress.com` or `/hello-world` → WordPress (no repo)
- `notion.site` → Notion (no repo)

### 3. Compile results
Output format:
| Portfolio | GitHub Source | Status |
|-----------|---------------|--------|
| domain | repo-url | Found/Platform/Not found |

## Pitfalls
- **X/Twitter blocks direct access** — Always use anonviewer.net or nitter instances (nitter.net is offline as of Oct 2026)
- **Load More Comments button** — Selector is `.result-shell-cta-btn` on anonviewer.net; click via JS not CSS `:contains()`
- **GitHub username ≠ Twitter handle** — Try variations: lowercase, hyphens removed, firstnamelastname
- **Platform portfolios** — Detect Fueler/Canva/WordPress/Notion early to avoid wasted searches
- **Rate limits** — Batch web_search calls; anonviewer.net has no rate limit
- **Vercel/Netlify/GitHub Pages** — Source often at `github.com/<user>/<user>.github.io` or `github.com/<user>/portfolio`

## Output preferences (user)
- Concise table format
- Group by: Found / Platform (no source) / Not found
- Include direct GitHub links
- Note search pattern that worked for future reference
