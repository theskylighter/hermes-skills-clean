# Discord API: Create Poll endpoint

## Endpoint

```
POST /channels/{channel.id}/messages
https://discord.com/api/v10/channels/{channel.id}/messages
```

Same endpoint as create-message — the difference is the `poll` object in the request body.

## Request body (poll)

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| poll.question | object | Yes | `{ "text": "question string" }` |
| poll.answers | array | Yes | 2–10 answer objects (see below) |
| poll.duration | integer | Yes | Seconds until poll auto-closes. **Hard max: 768** (12 min 48 s). Values above 768 are rejected with `NUMBER_TYPE_MAX`. |
| poll.allow_multiselect | boolean | No | Default `false`. When `true`, voters may pick multiple answers. |

### Answer object

Each entry in `poll.answers`:

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| poll_media | object | **Yes** | `{ "text": "option text" }`. **Missing this field is the most common error** — the API returns `BASE_TYPE_REQUIRED` per answer slot. |
| emoji | object | No | `{ "name": "A" }` or similar. Used as the answer's emoji label. |
| text | string | Yes | Display text for the option (may differ from poll_media.text). |

## Full working payload

```json
{
  "content": "🎯 4 options — tap to answer ⬇️",
  "poll": {
    "question": { "text": "Q1. [DSA] Time complexity of binary search?" },
    "answers": [
      { "poll_media": { "text": "O(n)" }, "emoji": { "name": "A" }, "text": "O(n)" },
      { "poll_media": { "text": "O(log n)" }, "emoji": { "name": "B" }, "text": "O(log n)" },
      { "poll_media": { "text": "O(n²)" }, "emoji": { "name": "C" }, "text": "O(n²)" },
      { "poll_media": { "text": "O(1)" }, "emoji": { "name": "D" }, "text": "O(1)" }
    ],
    "duration": 768,
    "allow_multiselect": false
  }
}
```

## Response

Returns the message object with a `poll` field containing:
- `poll.question.text`
- `poll.answers[]` — each with `answer_id` (integer) and `poll_media.text`
- `poll.expiry` — ISO timestamp when poll auto-closes
- `poll.allow_multiselect`
- `poll.layout_type` — `1` = stacked, `2` = (larger polls)
- `poll.results.answer_counts[]` — live vote counts (empty until votes arrive)

## Key pitfalls

- **`poll_media` is required on every answer.** Omitting it (e.g. only sending `text` and `emoji`) produces `BASE_TYPE_REQUIRED` per answer slot. The error is per-slot, so you get one error entry per malformed answer — check all of them.
- **Duration cap is 768 seconds, not 3600.** Passing `3600` returns `NUMBER_TYPE_MAX`. Use 768 for a 12-minute window, or less for shorter polls.
- **Discord polls have no correct-answer mechanism.** Unlike Telegram quiz polls, Discord polls cannot mark one answer as correct or show ✅/❌ feedback. For quiz flows, post a separate reveal message after the poll (or after expiry) with the correct answer.
- **Answers capped at 10.** More than 10 answers returns a validation error.
- **Same rate limits as messages.** Rapid poll creation hits the same per-channel limits as regular messages.

## Python (requests)

```python
import requests

BOT_TOKEN = "..."
CHANNEL_ID = "..."
DISCORD_API = "https://discord.com/api/v10"

def send_discord_poll(question, options, correct_idx=None, duration=768):
    emoji_labels = ["A", "B", "C", "D", "E", "F", "G", "H"]
    answers = []
    for i, opt in enumerate(options[:10]):
        answers.append({
            "poll_media": {"text": opt},
            "emoji": {"name": emoji_labels[i]} if i < len(emoji_labels) else None,
            "text": opt,
        })
    payload = {
        "content": f"🎯 {len(options)} options — tap to answer ⬇️",
        "poll": {
            "question": {"text": question},
            "answers": answers,
            "duration": min(duration, 768),
            "allow_multiselect": False,
        },
    }
    resp = requests.post(
        f"{DISCORD_API}/channels/{CHANNEL_ID}/messages",
        headers={"Authorization": f"Bot {BOT_TOKEN}"},
        json=payload,
        timeout=15,
    )
    return resp.json()
```

## Reply/to-field

Polls (like messages) support a `channel_id` and optionally a `message_reference` to reply to an existing message. For quiz workflows, the poll and its reveal are separate messages — no threading required.
