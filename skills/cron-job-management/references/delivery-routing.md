# Delivery routing: channels, verification, secrets

## This user's Discord channels

| Purpose | Channel ID |
|---|---|
| `#logs-and-configs` — operational logs, config changes, failures | `SNOWFLAKE_ID_PLACEHOLDER` |
| `daily-briefs` — daily research brief content | `SNOWFLAKE_ID_PLACEHOLDER` |
| `routine-nudges` — habit/class/study nudges, daily task check-ins | `SNOWFLAKE_ID_PLACEHOLDER` |
| `#workspace` — general | `DISCORD_CHANNEL_ID_PLACEHOLDER` |

Guild `SNOWFLAKE_ID_PLACEHOLDER`.

**Routing rule (standing preference):** operational logs go to `#logs-and-configs`, content briefs go to `daily-briefs`. Stop routing logs and config messages to Telegram — the user raised this repeatedly. Telegram stays for the quiz system only.

**Digits transcribe easily.** `SNOWFLAKE_ID_PLACEHOLDER` vs `SNOWFLAKE_ID_PLACEHOLDER` differ by two transposed digits and the typo one produces a clean `404 Unknown Channel` that looks exactly like a deleted channel. Always echo the ID back digit-grouped before using it.

## Verify a channel ID before touching the user

```bash
cd ~/.hermes/scripts && python3 - <<'EOF'
import os, requests
from dotenv import load_dotenv
load_dotenv(os.path.expanduser("~/.hermes/.env"))
H = {"Authorization": f"Bot {os.environ.get('DISCORD_BOT_TOKEN','')}"}
for cid in ["<candidate-ids>"]:
    r = requests.get(f"https://discord.com/api/v10/channels/{cid}", headers=H, timeout=15)
    j = r.json()
    print(cid, "OK" if r.status_code==200 else r.status_code,
          j.get("name", j.get("message")))
EOF
```

`200` with a `name` = real, reachable channel. `404 Unknown Channel` = the ID is wrong or gone. `403` = token can't see it (distinct failure: permissions, not existence).

Same shape for Telegram — confirm the token resolves before blaming the chat:

```bash
requests.get(f"https://api.telegram.org/bot{tok}/getMe", timeout=15).json()
```

`ok=True` means the token is live. `Not Found` on `getMe` means the **token** is malformed, not the chat id. A Telegram token truncated to just its numeric bot id (`1234567890:` with no secret) fails exactly this way.

## Hardcoded credentials in scripts

Scripts carry hardcoded `BOT_TOKEN = "..."` and channel IDs; these rot silently and break every send at once with no config error to point at them.

- Read both tokens from `.env` at runtime — `os.environ.get("TELEGRAM_BOT_TOKEN", "")` / `DISCORD_BOT_TOKEN`, after `load_dotenv(os.path.expanduser("~/.hermes/.env"))`.
- When replacing a hardcoded token with `os.environ`, **confirm the file imports `os`**. Substituting a call for a literal silently introduces a `NameError` at import time in files that never needed `os` before.
- **The cron runner injects env; a bare shell does not.** Replacing a hardcoded literal with `os.environ.get()` can look fine for days on the schedule while every manual run resolves to `""` and posts to an empty bot URL — so the retry ladder reports `Not Found` and nothing points at the real cause. Any file reading `.env` needs BOTH `import os` and an explicit `load_dotenv(...)` at module top.
- **Test credential resolution with the variable stripped from the environment**, not by reading the source: `env -u TELEGRAM_BOT_TOKEN python3 -c "import mod; assert mod.TOKEN"` then `getMe`. That reproduces the manual-run path the cron path never exercises.
- **An unset env var is not an opt-out for a script that calls `load_dotenv()`** — `.env` refills it. To disable a channel, set an explicit flag after the load (`if os.environ.get("FEATURE", "0") == "0": os.environ["DISCORD_BOT_TOKEN"] = ""`) and have the senders already skip on an empty token, so re-enabling is a config flip rather than a code edit.
- Hardcoding a *channel id* is more defensible than hardcoding a *secret* — channel ids don't expire — but a deleted channel breaks it with no signal. Prefer a named channel constant with a comment, and sweep for stale ones after any channel rename.
- After a token/channel repair, verify end to end: import the module, confirm the token resolves and the channel name comes back, then make one real low-cost send. A compile check alone does not prove delivery.

## Distinguishing a working send from a swallowed failure

Retry ladders print `attempt N: <reason>` then `exhausted retries`. Both channels failing identically means the fault is shared (a shared token), not per-channel. One channel failing means that channel's ID. Check whether a job's `last_status` is `ok` while its output file contains those ladders — `ok` covers the script's exit code and says nothing about its sends.