# GIPHY Fallback URLs — No API Key Required

## Known-Working GIPHY Media IDs

| Emotion/Reaction | GIPHY ID | Direct URL |
|------------------|----------|------------|
| Thumbs up | `3o7abKhOpu0NwenH3O` | `https://media.giphy.com/media/3o7abKhOpu0NwenH3O/giphy.gif` |
| Facepalm | `xT9IgG50Fb7Mi0prBC` | `https://media.giphy.com/media/xT9IgG50Fb7Mi0prBC/giphy.gif` |
| Shrug | `l0MYt5jPR6QX5pnqM` | `https://media.giphy.com/media/l0MYt5jPR6QX5pnqM/giphy.gif` |
| Clapping | `3oEjI6SIIHBdRxXI40` | `https://media.giphy.com/media/3oEjI6SIIHBdRxXI40/giphy.gif` |
| Eye roll | `3o7abB06u9bNzA8lu8` | `https://media.giphy.com/media/3o7abB06u9bNzA8lu8/giphy.gif` |
| Celebration | `xT0xeJpnrWC4XWblEk` | `https://media.giphy.com/media/xT0xeJpnrWC4XWblEk/giphy.gif` |
| Thinking | `3o7abAHdYvZdBNnGZq` | `https://media.giphy.com/media/3o7abAHdYvZdBNnGZq/giphy.gif` |
| Nope | `3o7abB06u9bNzA8lu8` | `https://media.giphy.com/media/3o7abB06u9bNzA8lu8/giphy.gif` |
| Sarcastic clap | `3oEjI6SIIHBdRxXI40` | `https://media.giphy.com/media/3oEjI6SIIHBdRxXI40/giphy.gif` |
| Whatever | `l0MYt5jPR6QX5pnqM` | `https://media.giphy.com/media/l0MYt5jPR6QX5pnqM/giphy.gif` |

## Download & Verify Script

```bash
#!/usr/bin/env bash
# download_gif.sh — Download GIPHY GIF, verify, output path

GIPHY_ID="${1:-3o7abKhOpu0NwenH3O}"
OUT="${2:-/tmp/reaction.gif}"

curl -sL "https://media.giphy.com/media/${GIPHY_ID}/giphy.gif" -o "$OUT"

if [[ ! -s "$OUT" ]]; then
    echo "ERROR: Empty download" >&2
    exit 1
fi

if ! file "$OUT" | grep -q "GIF image data"; then
    echo "ERROR: Not a valid GIF" >&2
    cat "$OUT" | head -c 200
    exit 1
fi

echo "$OUT"
```

## Usage in Discord Bot

```bash
# Download
/tmp/download_gif.sh 3o7abKhOpu0NwenH3O /tmp/thumbsup.gif

# Upload
GATEWAY_VENV="~/.hermes/installs/67ba33e99c4533f3/environments/0b64281931784c4c8c667812bfc5db02/venv/bin/python"
DISCORD_UPLOAD_CONTENT="👍" \
  "$GATEWAY_VENV" ~/.hermes/skills/discord-api-posting/scripts/discord_upload.py SNOWFLAKE_ID_PLACEHOLDER /tmp/thumbsup.gif
```