---
name: twitter-x-content-extraction
category: research
description: Extract tweets/replies from X/Twitter via anonviewer.net.
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [twitter, x, social-media, extraction, anonviewer]
related_skills: [web-extraction, browser-automation]
---

## When to Use

- Extract replies from a public X/Twitter post
- Read a tweet thread without an X account
- Get portfolio URLs, links, or references shared in tweet replies
- Monitor public conversations for research

# Twitter/X Content Extraction

Use when you need to read public X/Twitter posts, replies, or profiles without an X account.

## Working Frontend (as of Dec 2026)

**anonviewer.net** — the only reliable anonymous viewer currently operational.
- URL: `https://anonviewer.net/`
- No login required, no rate limits observed
- May interpose a human-verification wall ("Quick verification… Verifying…") that returns only homepage boilerplate instead of the tweet — detection and fallback under Pitfalls
- Supports tweet URLs, usernames, hashtags
- Renders replies in chronological order
- Has "Load More Comments" pagination

## Dead/Unreliable Frontends

- **nitter.net** — project received C&D from X Corp Aug 2026, instances shutting down
- **nitter.privacydev.net** — connection refused
- **Direct x.com/twitter.com** — returns HTTP 403 without auth

## Extraction Workflow

1. **Navigate to anonviewer.net**
   ```python
   new_tab("https://anonviewer.net/")
   wait_for_load()
   time.sleep(3)
   ```

2. **Fill tweet URL and submit**
   ```python
   fill_input("#viewer-input-v2", tweet_url)
   time.sleep(1)
   js("document.querySelector('.viewer-input-submit').click()")
   wait_for_load()
   time.sleep(8)  # allow replies to render
   ```

3. **Extract content**
   ```python
   content = js("document.body.innerText")
   ```
   Parse for URLs, usernames, timestamps from the text output.

4. **Load more replies (if needed)**
   ```python
   js("document.querySelector('.result-shell-cta-btn').click()")
   wait_for_load()
   time.sleep(8)
   content = js("document.body.innerText")
   ```
   Repeat until button disappears or no new content.

## Pitfalls

- **Wait adequately after navigation** — replies render client-side; 8s minimum after submit, 8s after each "Load More"
- **Selector stability** — `#viewer-input-v2` and `.viewer-input-submit` are stable IDs/classes on anonviewer; `.result-shell-cta-btn` for load more
- **Content parsing** — anonviewer returns plain text with format: `username\n@handle\n·\ntimestamp\n\n@ansy☆ URL` — extract URLs with regex after each reply block
- **Starlink/ads appear in replies** — filter out known promotional accounts (Starlink, Interactive Brokers, PlayBookTrades, LunaRoute)
- **Rate limits** — none observed on anonviewer, but respect the service
- **Verification wall fallback.** anonviewer sometimes serves a "Quick verification / Verifying…" human check; the page then returns only homepage boilerplate (FAQ and feature text, no tweet content). Detect it by grepping the extracted `innerText` for homepage-only markers ("What is AnonViewer", "How to Use") with no tweet handle present. Once confirmed, do not retry in the same session — fall back to `web_search` with `site:x.com <query>` to collect post URLs plus snippet text (snippets carry the post's opening lines, usually enough to mine use cases), or use `xurl search` if the xurl CLI is authed.

## Output Format

Return list of extracted URLs with author handles. For portfolio/site threads, filter to personal domains (exclude vercel.app, netlify.app, github.io unless user wants all).

## Related Skills

- `web-extraction` — general web content extraction via web_extract tool
- `browser-automation` — CDP browser control for complex interactions