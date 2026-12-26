# Discord API: File Upload (multipart)

Use this when you need to attach a file (PDF, markdown, image, archive) to a Discord message. The Hermes `discord` tool has **no upload action** — it only supports `fetch_messages`, `search_members`, and `create_thread` — so upload via the REST API.

## ⚠️ Do not rely on a `MEDIA:` reply tag to deliver files

A `MEDIA:/abs/path` line in a normal reply can post its **text** while silently **dropping the attachment**. The message arrives with `attachments: []` and no error to the user. Two independent causes, both observed:

- **The gateway's media dispatcher is not connected.** `~/.hermes/logs/gateway.log` shows `Failed to send media (.pdf): Not connected` for every file, while the text of the same message posts fine. The Discord adapter returns `"Not connected"` when `self._client` is None (`plugins/platforms/discord/adapter_media.py`).
- **Content-hash dedup.** Re-sending the same file path can collapse to `[dedup:ref sha=...]` and drop the attachment.

**Always verify delivery** — do not assume the tag worked:

```python
# via the Hermes discord tool
fetch_messages(channel_id, limit=3)   # inspect "attachments" on YOUR sent message
```

If `attachments` is empty, stop retrying the `MEDIA:` tag and use one of the upload routes below. The `discord-api-posting` uploader script (`scripts/discord_upload.py`) is the fastest working path.

## Route A: raw REST multipart (may be blocked)

## Endpoint

```
POST /channels/{channel.id}/messages
Content-Type: multipart/form-data
```

Same endpoint as text messages, but with a `files[n]` field per attachment and a `payload_json` field carrying the message body.

## Request fields

| Field | Format | Notes |
|---|---|---|
| `payload_json` | raw JSON string | The message body: `content`, `embeds`, `files` array. **Not** a stringified nested JSON — pass the JSON text itself. |
| `files[0]`, `files[1]`, … | `@/path/to/file` | One part per file, **zero-indexed**. |
| `files[i].filename` | string in `payload_json` | **Discord IGNORES this and uses the on-disk basename.** To control the shown filename, copy/rename the file on disk first, then upload that path. |
| `files[i].description` | string in `payload_json` | The tooltip shown when hovering the attachment. This one *is* respected. |

## Working example

```bash
set -a; . ~/.hermes/.env 2>/dev/null; set +a
T="$DISCORD_BOT_TOKEN"

PAYLOAD='{"content":"**Report ready**","files":[{"id":0,"filename":"Report.pdf","description":"Full report"}]}'

curl -s -m 120 -X POST "https://discord.com/api/v10/channels/CHANNEL_ID/messages" \
  -H "Authorization: Bot $T" \
  -F "payload_json=${PAYLOAD}" \
  -F "files[0]=@/tmp/staged/Report.pdf"
```

## Route B: discord.py (the reliable route)

Raw REST can be rejected at the edge — a bare `urllib` POST/GET may return `403 {"message": "internal network error", "code": 40333}`, and a `403` with Cloudflare **code 1010** means the User-Agent was blocked (set a browser UA). `discord.py` from the Hermes gateway's own venv goes through the same route the gateway uses and is the path that works.

```python
import os, asyncio, discord

token = None
for line in open(os.path.expanduser("~/.hermes/.env")):
    if line.startswith("DISCORD_BOT_TOKEN="):
        token = line.split("=", 1)[1].strip().strip('"').strip("'")

async def main():
    client = discord.Client(intents=discord.Intents.default())
    await client.login(token)          # login() initialises the HTTP layer
    try:
        ch = await client.fetch_channel(CHANNEL_ID)   # fetch, not get_channel
        files = [discord.File(path, filename=os.path.basename(path)) for path in paths]
        msg = await ch.send(content=content, files=files)
        print("SENT", msg.id, [(a.filename, a.size) for a in msg.attachments])
    finally:
        await client.close()

asyncio.run(main())
```

**Which interpreter:** use the gateway's venv, not the system python — it is the one with `discord.py` installed.

```bash
VENV="~/.hermes/installs/67ba33e99c4533f3/environments/2b46ed25ece24eb5afcd7e6e818ee1c9/venv/bin/python"
```

**Three call-shape traps in `discord.py`**, each of which fails with a confusing error:

| Call | Result | Use instead |
|---|---|---|
| `await client.start(token)` | `RuntimeError: Client has not been properly initialised` (it is a coroutine; you must await it as the *context* of the event loop) | `await client.login(token)` |
| `async with client:` then `fetch_channel` | `AttributeError: '_MissingSentinel' object has no attribute 'is_set'` | `await client.login(token)` first |
| `client.get_channel(id)` | returns `None` for a thread/uncached channel | `await client.fetch_channel(id)` |

## Verify before you claim delivery

`msg.attachments` from the send call is the first check. Confirm independently with the Hermes `discord` tool — `fetch_messages` on the channel and look for a non-empty `attachments` array on the message you just sent. Only then report the files as delivered.

## Gotchas (all hit in practice)

1. **Filename comes from the filesystem, not `payload_json`.** Setting `"filename": "Nice_Name.pdf"` in `payload_json` while uploading `FINAL_GUIDE.pdf` results in the attachment showing as `FINAL_GUIDE.pdf`. Stage the file under the desired name first:
   ```bash
   mkdir -p /tmp/stage && cp ./FINAL_GUIDE.pdf /tmp/stage/Nice_Name.pdf
   ```
2. **A text-only `content` field is not required** — but a caption is nice, and it is what shows in the Discord notification.
3. **Delete a bot's own message** with `DELETE /channels/{id}/messages/{message_id}` — useful to clean up a mis-named upload without a `Manage Messages` permission.
4. **Attachment URLs are signed and expire** (`ex=`, `is=`, `hm=` query params). Always fetch fresh URLs from the API; never hardcode one from an earlier message body.
5. **Fetching a `cdn.discordapp.com` URL can hang** in a sandboxed shell even with `-m` set — it may also trip the terminal tool's network-probe guard. Prefer the `discord` tool's `fetch_messages` action to confirm the attachment exists, rather than downloading it back.

## Verify after upload

Use the `discord` tool:

```
discord(action="fetch_messages", channel_id=CHANNEL_ID, limit=5)
```

Check that `attachments[].filename`, `attachments[].size` and `attachments[].url` are present and the sizes match the source files.
