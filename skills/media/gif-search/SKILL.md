---
name: gif-search
description: "Search/download GIFs from Tenor via curl + jq."
version: 1.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  env_vars: [TENOR_API_KEY]
  commands: [curl, jq]
metadata:
  hermes:
    tags: [GIF, Media, Search, Tenor, API]
---

# GIF Search (Tenor API)

Search and download GIFs directly via the Tenor API using curl. No extra tools needed.

## When to use

Useful for finding reaction GIFs, creating visual content, and sending GIFs in chat.

## Setup

Set your Tenor API key in your environment (add to `${HERMES_HOME:-~/.hermes}/.env`):

```bash
TENOR_API_KEY=your_key_here
```

Get a free API key at https://developers.google.com/tenor/guides/quickstart — the Google Cloud Console Tenor API key is free and has generous rate limits.

## Prerequisites

- `curl` and `jq` (both standard on macOS/Linux)
- `TENOR_API_KEY` environment variable

## Search for GIFs

```bash
# Search and get GIF URLs
curl -s "https://tenor.googleapis.com/v2/search?q=thumbs+up&limit=5&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.gif.url'

# Get smaller/preview versions
curl -s "https://tenor.googleapis.com/v2/search?q=nice+work&limit=3&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.tinygif.url'
```

## Download a GIF

```bash
# Search and download the top result
URL=$(curl -s "https://tenor.googleapis.com/v2/search?q=celebration&limit=1&key=${TENOR_API_KEY}" | jq -r '.results[0].media_formats.gif.url')
curl -sL "$URL" -o celebration.gif
```

## Get Full Metadata

```bash
curl -s "https://tenor.googleapis.com/v2/search?q=cat&limit=3&key=${TENOR_API_KEY}" | jq '.results[] | {title: .title, url: .media_formats.gif.url, preview: .media_formats.tinygif.url, dimensions: .media_formats.gif.dims}'
```

## API Parameters

| Parameter | Description |
|-----------|-------------|
| `q` | Search query (URL-encode spaces as `+`) |
| `limit` | Max results (1-50, default 20) |
| `key` | API key (from `$TENOR_API_KEY` env var) |
| `media_filter` | Filter formats: `gif`, `tinygif`, `mp4`, `tinymp4`, `webm` |
| `contentfilter` | Safety: `off`, `low`, `medium`, `high` |
| `locale` | Language: `en_US`, `es`, `fr`, etc. |

## Available Media Formats

Each result has multiple formats under `.media_formats`:

| Format | Use case |
|--------|----------|
| `gif` | Full quality GIF |
| `tinygif` | Small preview GIF |
| `mp4` | Video version (smaller file size) |
| `tinymp4` | Small preview video |
| `webm` | WebM video |
| `nanogif` | Tiny thumbnail |

## Notes

- URL-encode the query: spaces as `+`, special chars as `%XX`
- For sending in chat, `tinygif` URLs are lighter weight
- GIF URLs can be used directly in markdown: `![alt](url)`

## Discord Bot Delivery — Upload Files, Not Links

**Discord does not reliably unfurl GIF URLs in bot messages.** The URL renders as a plain link, not an embedded GIF. Always download the GIF first, then upload as an attachment via `discord_upload.py`:

```bash
# 1. Search Tenor (requires TENOR_API_KEY)
URL=$(curl -s "https://tenor.googleapis.com/v2/search?q=thumbs+up&limit=1&key=${TENOR_API_KEY}" | jq -r '.results[0].media_formats.gif.url')

# 2. Download the actual GIF file
curl -sL "$URL" -o /tmp/reaction.gif

# 3. Verify it's a real GIF (not HTML/error page)
file /tmp/reaction.gif  # should show "GIF image data"

# 4. Upload via discord_upload.py (from discord-api-posting skill)
GATEWAY_VENV="~/.hermes/installs/67ba33e99c4533f3/environments/0b64281931784c4c8c667812bfc5db02/venv/bin/python"
DISCORD_UPLOAD_CONTENT="Reaction GIF" \
  "$GATEWAY_VENV" ~/.hermes/skills/discord-api-posting/scripts/discord_upload.py CHANNEL_ID /tmp/reaction.gif
```

## GIPHY Fallback (No API Key Needed)

If `TENOR_API_KEY` is not set, use known-working GIPHY URLs:

```bash
# Known GIPHY IDs that work reliably
curl -sL "https://media.giphy.com/media/3o7abKhOpu0NwenH3O/giphy.gif" -o /tmp/thumbsup.gif
curl -sL "https://media.giphy.com/media/xT9IgG50Fb7Mi0prBC/giphy.gif" -o /tmp/facepalm.gif
curl -sL "https://media.giphy.com/media/l0MYt5jPR6QX5pnqM/giphy.gif" -o /tmp/shrug.gif

# Then upload via discord_upload.py as above
```

**Always verify with `file`** — some GIPHY URLs return empty files or HTML error pages.

## Pitfalls

- **Empty downloads**: GIPHY/Tenor URLs can return 0-byte files. Check `ls -la` and `file` before uploading.
- **URL vs attachment**: Sending a GIF URL as message `content` produces a link. Upload via `discord_upload.py` for inline display.
- **Attachment limit**: Discord allows max 10 attachments per message. Batch large sets.
- **Tenor API key**: Without `TENOR_API_KEY` in `~/.hermes/.env`, Tenor search returns 400. Use GIPHY fallback or set the key.
- **Gateway venv path**: The discord_upload.py script requires the Hermes gateway venv with discord.py. Path may change on restart — verify or discover dynamically.
