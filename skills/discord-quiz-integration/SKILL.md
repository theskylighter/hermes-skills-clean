---
title: Discord Quiz Integration
name: discord-quiz-integration
description: "Add Discord poll+reveal to daily quiz cron scripts."
tags: [discord, quiz, cron]
related_skills: [cron-job-management]
---

# Discord Quiz Integration

## Context
Daily Interview Quiz cron posts to Telegram + Gmail. This skill documents adding Discord poll+reveal posting to `daily_quiz.py` and `daily_quiz_answers.py`.

## Discord Poll API gotchas
- `duration` is **required**; hard max is **768 seconds** (12m 48s) — cannot be disabled
- Each answer needs a `poll_media` object with `text` field (separate from display `text`)
- Emoji labels on answers are optional; use `{"emoji": {"name": "A"}, "text": "..."}`
- Discord polls have **no correct/incorrect mechanism** — unlike Telegram quiz polls
- Polls auto-expire at duration; no way to extend

## Option 3: Poll + immediate reveal
Since duration is capped, the pattern is:
1. Post poll (768s expiry)
2. Immediately post reveal message with correct answer + explanation + Notion link

This gives users the clickable vote UI but answers are known instantly.

## Script changes: `daily_quiz.py`

### 1. Add imports + config

```python
import json, os, sqlite3, random, requests, time
from datetime import datetime, timedelta
from net_utils import wait_for_internet
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/.hermes/.env"))

# After Telegram config block:
DISCORD_BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
DISCORD_CHANNEL_ID = "SNOWFLAKE_ID_PLACEHOLDER"  # #daily-quiz channel
DISCORD_API = "https://discord.com/api/v10"
```

### 2. Add three functions after `send_poll_with_retry`

**`send_discord_message(content)`** — plain text post with 5-retry exponential backoff. Returns `{"ok": True, "result": {...}}` or error dict.

**`send_discord_poll(question_text, options, correct_idx, duration_seconds=768)`** — posts a poll. Caps duration at 768. Returns result dict with `correct_option_id` attached (so caller can use it for reveal). Each answer needs `poll_media: {"text": opt}`.

**`send_discord_reveal(question_num, topic, question, options, correct_idx, notion_link="")`** — posts answer reveal. Formats as `✅ **Q{n} Answer: {label}) {text}**` with topic + question preview + optional Notion link. Uses `send_discord_message` internally.

### 3. Update `main()` loop

After the Telegram `send_poll_with_retry` call, add:

```python
if DISCORD_BOT_TOKEN:
    poll_q = f"{i+1}. [{topic}] {q['question']}"
    disc_poll = send_discord_poll(poll_q, options, q['correct_option'])
    if disc_poll.get('ok'):
        print(f"  ✅ Discord Q{i+1} poll posted (msg {disc_poll['result'].get('id')})")
        disc_reveal = send_discord_reveal(
            i+1, topic, q['question'], options, q['correct_option'], notion_link
        )
        if disc_reveal.get('ok'):
            print(f"  ✅ Discord Q{i+1} reveal posted (msg {disc_reveal['result'].get('id')})")
        else:
            print(f"  ❌ Discord Q{i+1} reveal failed: {disc_reveal.get('description')}")
    else:
        print(f"  ❌ Discord Q{i+1} poll failed: {disc_poll.get('description')}")
```

Also post the header to Discord right after the Telegram header send:

```python
if DISCORD_BOT_TOKEN:
    send_discord_message(header)
```

### 4. Topic resolution fix

In the loop, `topic = q['topic'] if q['topic'] else (q['topics'][0] if q.get('topics') else 'General')` — falls back to first element of `topics` array when `topic` is None.

## Script changes: `daily_quiz_answers.py`

### 1. Add imports + config

```python
from dotenv import load_dotenv
load_dotenv(os.path.expanduser("~/.hermes/.env"))

DISCORD_BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
DISCORD_CHANNEL_ID = "SNOWFLAKE_ID_PLACEHOLDER"
DISCORD_API = "https://discord.com/api/v10"
```

### 2. Add `send_discord_message(text)` function

Same pattern as `daily_quiz.py` version — 5-retry, plain text.

### 3. Update `main()` to send to both

```python
telegram_result = send_message(message)
discord_result = send_discord_message(message) if DISCORD_BOT_TOKEN else {"ok": False, "description": "no token"}

tele_ok = telegram_result.get("ok")
disc_ok = discord_result.get("ok")

if tele_ok:
    print(f"Sent answer recap for Day {quiz_day} to Telegram.")
if disc_ok:
    print(f"Sent answer recap for Day {quiz_day} to Discord (msg {discord_result['result']['id']}).")
if not tele_ok and not disc_ok:
    print(f"Failed: telegram={telegram_result}, discord={discord_result}")
```

## Cron schedule
- **Daily Interview Quiz**: `every day at 9:00` → delivers to Telegram (existing) + Discord (new)
- **Daily Quiz Answers**: `1 9 * * *` (9:01 AM), **enabled** → delivers to Telegram + Discord

## Testing

To test Discord posting manually before relying on cron:

```bash
BOT_TOKEN="$(grep DISCORD_BOT_TOKEN ~/.hermes/.env | cut -d= -f2)"
CHANNEL_ID="SNOWFLAKE_ID_PLACEHOLDER"

# Poll
curl -s -X POST "https://discord.com/api/v10/channels/${CHANNEL_ID}/messages" \
  -H "Authorization: Bot ${BOT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"poll":{"question":{"text":"Test"},"answers":[{"poll_media":{"text":"A"}}],"duration":768,"allow_multiselect":false}}'

# Reveal
curl -s -X POST "https://discord.com/api/v10/channels/${CHANNEL_ID}/messages" \
  -H "Authorization: Bot ${BOT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"content":"✅ Answer: A"}'
```

## Reminder: Quiz Reminder timeout fix

The `quiz_reminder.py` script had `wait_for_internet(max_wait_seconds=14400)` which blocks up to 4 hours but cron kills it at 1h. Patch to:

```python
if not wait_for_internet(max_wait_seconds=300, check_interval=10):
```

## Files involved
- `~/.hermes/scripts/quiz_engine/daily_quiz.py` — main quiz sender (Telegram + Gmail + Discord)
- `~/.hermes/scripts/daily_quiz_answers.py` — answer recap (Telegram + Discord)
- `~/.hermes/scripts/quiz_engine/quiz_reminder.py` — reminder cron (patch timeout)
- `~/.hermes/.env` — `DISCORD_BOT_TOKEN` + `DISCORD_ALLOWED_USERS` + `DISCORD_HOME_CHANNEL`
- `~/.hermes/cron/jobs.json` — cron job definitions (schedule via `cronjob_manage update`)
