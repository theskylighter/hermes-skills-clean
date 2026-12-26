# Discord API: Create Message endpoint

## Endpoint

```
POST /channels/{channel.id}/messages
https://discord.com/api/v10/channels/{channel.id}/messages
```

## Required headers

| Header | Value |
|--------|-------|
| Authorization | `Bot <token>` |
| Content-Type | `application/json` |

## Request body (JSON)

| Field | Type | Notes |
|-------|------|-------|
| content | string | Max 2000 chars. Empty content + embeds is allowed. |
| embeds | array | Max 10 embed objects. See Embeds below. |
| components | array | Action rows with buttons/select menus. |
| nonce | string | Optional — used for deduplication. |
| tts | boolean | True = text-to-speech message. |
| allowed_mentions | object | Controls @everyone, @roles, @users. |

## Response

Returns the created message object on 200/201. Key fields:
- `id` — message snowflake
- `channel_id` — channel it was posted to
- `author` — bot user object
- `content` — message content (escaped)
- `timestamp` / `edited_timestamp` — ISO 8601 timestamps
- `attachments` / `embeds` / `components` — arrays as sent

## Error codes

| Code | Meaning |
|------|---------|
| 400 | Bad request — malformed JSON or missing required fields |
| 401 | Unauthorized — token invalid or missing |
| 403 | Forbidden — bot lacks `Send Messages` in channel |
| 429 | Rate limited — retry after `Retry-After` header seconds |
| 50013 | Bot missing permission (returns 403 with this code) |

## Embeds (common fields)

```json
{
  "embeds": [{
    "title": "Title text",
    "description": "Longer description",
    "color": 5814783,
    "fields": [
      {"name": "Field 1", "value": "Value", "inline": true}
    ],
    "footer": {"text": "Footer text"},
    "image": {"url": "https://..."}
  }]
}
```

- `color` — decimal integer (not hex). `5814783` = Discord blurple (#5865F2).
- `fields` — max 25, each `value` max 1024 chars.
- `title` max 256, `description` max 4096, `footer.text` max 2048.
- Total embed character count max 6000.

## Known-good payload example

```bash
curl -s -X POST "https://discord.com/api/v10/channels/CHANNEL_ID/messages" \
  -H "Authorization: Bot BOT_TOKEN" \
  -H "Content-Type: application/json" \
  -d @payload.json
```

Where `payload.json`:

```json
{
  "content": "**Title**\\nDescription here\\n\\n🔹 Option A\\n🔹 Option B\\n\\n*Reply with A or B*",
  "tts": false
}
```

Note: escape newlines as `\\n` in the JSON string (two backslashes in shell, one in JSON).
