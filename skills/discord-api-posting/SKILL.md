---
title: Discord API Posting
name: discord-api-posting
description: "Send Discord messages via API when Hermes tools lack send."
version: 1.0.0
author: YOUR_NAME
license: MIT
tags: [discord, messaging, api, curl]
metadata:
  hermes:
    tags: [discord, messaging, api, curl]
    related_skills: [cron-job-management]
---

# Discord API Posting

## When to Use

Use when you need to send a message to a Discord channel and the Hermes `discord` tool cannot (it only supports `fetch_messages` and `create_thread` — no send capability). Also use when you need to send a message programmatically outside the tool's supported actions.

## Quick start

For a full API reference including embeds, components, and error codes, see [references/create-message.md](references/create-message.md). To **attach a file** (PDF, image, archive) to a message, see [references/file-upload.md](references/file-upload.md).

**Prefer the uploader script over hand-rolled curl** — it handles the multipart payload, the `discord.py` call-shape traps, and the attachment-count check:

```bash
# Discover the working gateway venv (discord.py installed):
GATEWAY_VENV=$(find ~/.hermes/installs -name "venv" -path "*/bin/python" -exec {} -c "import discord; print(discord.__version__)" \; 2>/dev/null | head -1)
# Or use the known-working path:
GATEWAY_VENV="~/.hermes/installs/67ba33e99c4533f3/environments/0b64281931784c4c8c667812bfc5db02/venv/bin/python"
DISCORD_UPLOAD_CONTENT="**Report ready**" \
  "$GATEWAY_VENV" "$(dirname "$0")/scripts/discord_upload.py" CHANNEL_ID /path/a.pdf /path/b.zip
```

**Never assume a file was delivered.** A `MEDIA:` reply tag can post its text while dropping the attachment, and dedup can collapse a resend. Verify with the `discord` tool's `fetch_messages` and check that the message you sent has a non-empty `attachments` array before telling the user the files are there.

## Procedure

### 1. Get the bot token

Read from `~/.hermes/.env`:

```bash
grep DISCORD_BOT_TOKEN ~/.hermes/.env | cut -d= -f2
```

The token is masked in the file (`DISCORD_BOT_TOKEN=...`); the shell expands it at runtime.

### 2. Post a message to a channel

```bash
BOT_TOKEN="$DISCORD_BOT_TOKEN"
CHANNEL_ID="<channel-id>"

curl -s -X POST "https://discord.com/api/v10/channels/${CHANNEL_ID}/messages" \
  -H "Authorization: Bot ${BOT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"content": "your message here"}'
```

For formatted output, pipe through `python3 -m json.tool` or `python3 -c "import json,sys; d=json.load(sys.stdin); print(d['id'])"`.

### 3. Post a poll

Polls use the same endpoint as messages but with a `poll` object. See [references/polls.md](references/polls.md) for the full schema, the `poll_media` requirement, and the 768s duration cap.

Quick example:

```bash
curl -s -X POST "https://discord.com/api/v10/channels/${CHANNEL_ID}/messages" \
  -H "Authorization: Bot ${BOT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d @poll_payload.json
```

Where `poll_payload.json` contains the poll structure (see [references/polls.md](references/polls.md)).

### Channel-Specific Routing Rules (User Preference)

**Dedicated channels must only receive their assigned content type.** Do not forward unrelated messages to purpose-specific channels.

| Channel ID | Purpose | Allowed Content |
|---|---|---|
| `SNOWFLAKE_ID_PLACEHOLDER` | YouTube Watch Later weekly reminders | Only YouTube Watch Later digest posts (weekly cron) |
| `DISCORD_CHANNEL_ID_PLACEHOLDER` (DISCORD_HOME_CHANNEL) | General Hermes output | All other bot responses, research results, general notifications |

**Before posting**, verify the channel ID matches the content type. Sending Ori-Mnemos setup instructions or fashion advice to the YouTube reminders channel violates this rule.

---

## 4. Home channel fallback

The configured home channel ID is in `~/.hermes/.env` as `DISCORD_HOME_CHANNEL`. Use it when no specific channel is given:

```bash
grep DISCORD_HOME_CHANNEL ~/.hermes/.env | cut -d= -f2
```

## Python scripts

When posting from a Python cron/script (not shell), load the token from `.env` with `python-dotenv`:

```python
from dotenv import load_dotenv
import os

load_dotenv(os.path.expanduser("~/.hermes/.env"))
BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
```

Never hardcode a secret. The token goes in `.env` and is read at runtime, so a rotated token needs no code edit. Hardcoding a channel id is tolerated for dedicated channels, but the id silently breaks if the channel is recreated — put it in a named constant with a comment, and verify it still resolves after any channel rename or move.

For this user's channel ids and the routing rule, see the `cron-job-management` skill's `references/delivery-routing.md`.

### Verify before you send

Resolve the channel before posting, so a bad id surfaces as a name instead of a bare `404`:

```bash
python3 -c "
import os, requests
from dotenv import load_dotenv
load_dotenv(os.path.expanduser('~/.hermes/.env'))
H={'Authorization':'Bot '+os.environ['DISCORD_BOT_TOKEN']}
r=requests.get('https://discord.com/api/v10/channels/<ID>', headers=H, timeout=15)
print(r.status_code, r.json().get('name', r.json().get('message')))
"
```

Read the result before attributing a failure: `404 Unknown Channel` is an id problem (typo included), `403 Forbidden` is a permissions problem, and neither means the token is invalid. Confirm the token itself with `GET /users/@me` before suspecting it.

## Message format

- **`content`** — plain text or markdown. Discord renders **bold**, *italic*, `code`, and ~~strikethrough~~ natively.
- **Embeds** — for richer messages, add an `embeds` array to the JSON payload (Discord API docs for schema).
- **Thread creation** — the `discord` tool's `create_thread` action works when you need a thread anchored on an existing message.

## Pitfalls

- **Bot vs user token** — use `Authorization: Bot <token>` (capital B, space, token). A user token uses `Authorization: <token>` without the `Bot` prefix — these are different and the bot token is what `.env` provides.
- **Channel permissions** — the bot must have `Send Messages` permission in the target channel. If you get a `403 Forbidden`, the bot lacks permission, not that the token is wrong.
- **Rate limits** — Discord API enforces per-channel rate limits. Rapid successive posts may return `429 Too Many Requests`. Space posts by at least a few seconds in a loop.
- **Variation selectors in content** — emoji and special characters can trigger security scanners in some shell environments. If curl is flagged, write the JSON payload to a file first and reference it with `--data @file`.
- **2000 character limit** — Discord rejects messages longer than 2000 characters with `BASE_TYPE_MAX_LENGTH`. For long content (daily briefs, reports), split into logical chunks and send as separate messages. Write each chunk to a temp JSON file and POST sequentially; a 2-3 second delay between posts avoids rate limits.
- **`discord` tool cannot send** — do not attempt `send_message` or similar on the `discord` tool; it does not exist. The tool only has `fetch_messages` and `create_thread`.
- **A `404` is not proof the channel is gone.** Long numeric ids are transcribed by hand and a two-digit transposition produces the same error as a deleted channel. Re-verify the id against the API — and re-check your own earlier copy of it — before telling the user their channel no longer exists.
- **`1010 Unknown Account`** on `/@me` means the bot token itself is invalid or revoked, not a permissions problem. Reissue the token rather than re-inviting the bot or editing permissions.
- **`DISCORD_UPLOAD_CONTENT` is a bash double-quoted string**: backticks and `$(...)` in the content execute as commands (noise like "`command not found`" per filename line) and unescaped quotes abort the send. For rich markdown bodies, POST via the curl JSON route with `jq -n --arg c "$TEXT" '{content: $c}'` instead. `discord_upload.py` needs ≥1 file argument — for a text-only message, always use the curl route.
- **10-attachment limit**: Discord rejects >10 attachments per message (400 `Must be 10 or fewer in length`). Batch uploads in groups of ≤10.

---

## Voice Responses (Kokoro TTS)

**When the user wants voice replies**, generate audio with Kokoro TTS and upload via `discord_upload.py`.

### Setup (once)
```bash
# Install kokoro-onnx
pip install kokoro-onnx --break-system-packages
# Download models
cd /tmp && wget -q https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
wget -q https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

### Generate & Upload
```bash
PYTHONPATH=~/.local/lib/python3.14/site-packages /usr/bin/python3 -c "
from kokoro_onnx import Kokoro
import soundfile as sf
kokoro = Kokoro('/tmp/kokoro-v1.0.onnx', '/tmp/voices-v1.0.bin')
audio, sr = kokoro.create('Your text here', voice='af_heart')
sf.write('/tmp/voice_reply.wav', audio, sr)
"
GATEWAY_VENV="~/.hermes/installs/67ba33e99c4533f3/environments/0b64281931784c4c8c667812bfc5db02/venv/bin/python"
DISCORD_UPLOAD_CONTENT="Voice reply 🎙️" \
  "$GATEWAY_VENV" ~/.hermes/skills/discord-api-posting/scripts/discord_upload.py CHANNEL_ID /tmp/voice_reply.wav
```

**Voice selection**: 54 voices available (`af_heart`, `af_bella`, `af_sky`, `af_nova`, `am_adam`, etc.). List with:
```bash
PYTHONPATH=~/.local/lib/python3.14/site-packages /usr/bin/python3 -c "
from kokoro_onnx import Kokoro
kokoro = Kokoro('/tmp/kokoro-v1.0.onnx', '/tmp/voices-v1.0.bin')
print(kokoro.voices)
"
```

### Tonality Control (Kokoro Limitations)

Kokoro **does not support** SSML, emotion tags (`[happy]`), or ALL CAPS — it reads them literally.

**Working levers**:
- **Punctuation**: `...` (hesitation/passive-aggressive), `!?` (incredulous), trailing `...` (reluctant), short/clipped sentences (dismissive)
- **Voice swap**: Different voices carry different affect (af_sky=breathy, af_bella=softer, af_nova=bright, am_adam=male/flatter)
- **Voice blending**: NOT supported in kokoro-onnx (syntax like `af_heart,af_bella` fails)
- **Style vector blending (advanced)**: Direct manipulation of the 256-dim style vector (first 128=timbre, last 128=prosody). See `references/kokoro-style-blending.md` for recipes.
- **kokoro_hack (PSO)**: Emotion steering via style-vector optimization — needs `torch` + CUDA; network installs often time out

### Advanced Style Vector Blending (Prosody Manipulation)

Kokoro's style vector is 256-dim: `[:128]` = timbre, `[128:]` = prosody (pitch, duration, energy). Blending works by pushing the prosody half toward/away from donor voices.

**Quick test**:
```bash
PYTHONPATH=~/.local/lib/python3.14/site-packages /usr/bin/python3 -c "
from kokoro_onnx import Kokoro
import soundfile as sf
kokoro = Kokoro('/tmp/kokoro-v1.0.onnx', '/tmp/voices-v1.0.bin')
BASE = 'af_heart'
s = kokoro.get_voice_style(BASE).copy()
d = kokoro.get_voice_style('af_bella')
s[..., 128:] += 1.5 * (d[..., 128:] - s[..., 128:])  # push prosody toward bella
audio, sr = kokoro.create('Fine. I will sprinkle in some attitude. Happy now?', voice=s, speed=0.85)
sf.write('/tmp/test_blend.wav', audio, sr)
"
```

**Per-sentence tuning** (speed, gain, pause) often matters more than voice choice:
```python
lines = [
    ("Fine.", 0.75, 0.75, 0.70),
    ("I will sprinkle in some attitude.", 0.85, 0.90, 0.40),
    ("Happy now?", 1.15, 1.15, 0.00),
]
for text, speed, gain, pause in lines:
    audio, sr = kokoro.create(text, voice=style_vec, speed=speed, lang="en-us")
    # concatenate with pauses
```

**Multi-donor recipes** (see `references/kokoro-style-blending.md`):
- `sarcastic`: bella +1.5, nicole +1.2, puck -0.5
- `dismissive`: nova -1.0, emma +0.8
- `bitter`: kore +1.8, adam +1.0
- `condescending`: sky +1.5, bella +1.0, michael -0.3
- `exasperated`: nicole +2.0, river +1.0
- `deadpan`: onyx +0.5, aoede -0.5

**Alpha values**: < 1.0 = pull toward donor (softer); > 1.0 = push past donor (exaggerated). Alpha 2.0-3.0 = extreme but may distort.

**User's locked default voice — do not re-tune unprompted**: the condescending blend
`(af_sky, 1.2), (af_bella, 0.8), (am_michael, -0.5)` rendered with the `v10_extra_sky` pacing — one
render per sentence at natural speeds, ~0.2-0.45s silence between fragments (fragment speeds
0.85 / 0.95 / 1.05, gains 0.8 / 0.95 / 1.0). It was picked from a 50-variant grid search and the user
settled on it; keep alphas ≤ 1.5 and fragment speeds in the 0.75–1.15 range — beyond that the voice
slows noticeably, distorts and cracks.

### kokoro_hack (PSO Emotion Steering)

Repo: `/tmp/kokoro_hack` (cloned from github.com/eryawww/kokoro_hack)

**Requirements**: Python 3.12 (not 3.14), PyTorch, speechbrain, auraloss, misaki

**Emotions supported**: `amused`, `anger`, `disgust`, `neutral`, `sleepiness`

**Usage** (once deps installed):
```bash
cd /tmp/kokoro_hack
python main.py --text "Your text" --emotion disgust --iters 80
```
Produces baseline + steered versions. PSO searches 128-dim style space; 80 iters × 48 particles ≈ 3840 syntheses per phrase.

**Blocker**: Network installs of torch/speechbrain time out. Need cached wheels or offline install.

### GIFs — Send Actual Files, Not Links

**Discord does not unfurl GIF URLs reliably in bot messages.** Download the GIF first, then upload as attachment:
```bash
# Download actual GIF file
curl -sL "https://media.giphy.com/media/3o7abKhOpu0NwenH3O/giphy.gif" -o /tmp/reaction.gif
# Verify it's a real GIF
file /tmp/reaction.gif  # should show "GIF image data"
# Upload via discord_upload.py
GATEWAY_VENV="~/.hermes/installs/67ba33e99c4533f3/environments/0b64281931784c4c8c667812bfc5db02/venv/bin/python"
DISCORD_UPLOAD_CONTENT="Reaction GIF" \
  "$GATEWAY_VENV" ~/.hermes/skills/discord-api-posting/scripts/discord_upload.py CHANNEL_ID /tmp/reaction.gif
```

**Tenor API** (gif-search skill) requires `TENOR_API_KEY` in `~/.hermes/.env`. Without it, use known-working GIPHY URLs or search manually.

### Pitfalls (Voice & GIF)
- **Model path**: Kokoro models must be at `/tmp/kokoro-v1.0.onnx` and `/tmp/voices-v1.0.bin` (or update paths in script)
- **Python path**: kokoro-onnx installed in user site-packages — use `PYTHONPATH=~/.local/lib/python3.14/site-packages /usr/bin/python3`
- **GIF URL vs file**: Sending a GIF URL as message content produces a link, not an embedded GIF. Always download → upload.
- **Attachment verification**: After upload, check `fetch_messages` for non-empty `attachments` array before confirming delivery.
- **Gateway venv path changes** across Hermes restarts — discover it dynamically or verify the hardcoded path still works.
- **Tuning ceiling**: post-hoc pitch bends (resampling the tail of a fragment) and extreme blend alphas (>1.5) / slow speeds (<0.75) make Kokoro's output distort and crack — the user rejects these. Prefer per-fragment speed/gain/pause and prosody-half blending within the safe range.
- **`DISCORD_UPLOAD_CONTENT` is a bash double-quoted string**: backticks and `$(...)` in the content execute as commands (noise like "`command not found`" per filename line) and unescaped quotes abort the send. For rich markdown bodies, POST via the curl JSON route with `jq -n --arg c "$TEXT" '{content: $c}'` instead. `discord_upload.py` needs ≥1 file argument — for a text-only message, always use the curl route.
- **10-attachment limit**: Discord rejects >10 attachments per message (400 `Must be 10 or fewer in length`). Batch uploads in groups of ≤10.

---

## Incoming Voice Messages (Transcription)

**Pipeline:** Discord voice (Opus/OGG) → ffmpeg → WAV 16kHz mono → STT → text.

**Convert to WAV** (both engines need 16 kHz mono PCM):
```bash
ffmpeg -y -loglevel error -i input.ogg -ar 16000 -ac 1 /tmp/voice.wav
```

**Choose the engine:**
| Clip type | Engine | Pack / config | Notes |
|---|---|---|---|
| English | voxtype (whisper large-v3-turbo) | `language=en` | Best English proper nouns (Zerodha, Kite, Nifty). 1.6 GB model; ~15 s/clip. |
| Hindi / Hinglish | tinyasr | `hi-mr-ur` pack | Correct Devanagari + Hinglish mixed script. ~32 MiB pack; ~1 s/clip after 7–9 s load. |
| English + Indic mixed | tinyasr | `en-es-it-pt` | Garbles proper nouns — avoid for English-heavy clips. |

**voxtype (whisper):**
```bash
voxtype transcribe /tmp/voice.wav
```
Pitfall: voxtype's default config is `language=en` — it transcribes Hindi as English translation rather than Devanagari text. Check `voxtype config` before transcribing non-English clips; it won't emit the original script.

**tinyasr** (Telegram's on-device ASR, ~60M-param INT4 Zipformer per language):
```bash
/usr/bin/python3 -c "
from tinyasr import Model
m = Model('hi-mr-ur')   # model ID is the regional bundle, not a single language code
r = m.transcribe('/tmp/voice.wav')
print(r.text)
"
```
- Install: `/usr/bin/python3 -m pip install --user --break-system-packages --only-binary=:all: tinyasr` (PEP 668 on this system).
- First load downloads the pack (~32 MiB) + Silero VAD and checksum-verifies the cache; later runs reuse it. Use `offline=True` / `--offline` to block downloads.
- Model IDs are regional bundles (`en-es-it-pt`, `hi-mr-ur`, `bn`, `ta-te-kn-ml`, …), not bare language codes — `Model('en')` fails; list them with `tinyasr models`.
- Streaming API (`Model.stream`) accepts raw 16 kHz mono PCM chunks (≤1 s per push, 5 min per session); `transcribe` handles full files. No microphone capture, no remote URLs, no translation or diarization.

**Accuracy:** tinyasr matches whisper on Hindi/Hinglish but garbles English proper nouns ("Zerodha Kite" → "Zirotha Kai"). whisper still wins English names; tinyasr wins Indic and size/speed.

**Delivery:** voice replies go to the same Discord thread as a Kokoro TTS audio attachment (see Voice Responses above), not played locally.
