---
name: random-delivery
description: Probabilistic daily delivery pattern for cron jobs — run every day, only fire with some chance so it feels like a surprise.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [cron, probabilistic-delivery, gmail-api, token-refresh]
    related_skills: [cron-scheduler]
---

# Probabilistic Daily Delivery

Use when you want a cron job to fire irregularly — daily at a fixed time, but only with some probability, so the user experiences it as a pleasant surprise rather than a predictable notification.

## Pattern

Run the cron job every day at a fixed time. Inside the script, flip a coin:

```python
import random

# ~20% chance = roughly once a week
if random.random() > 0.2:
    sys.exit(0)  # silent exit — cron delivers nothing

# ... send the email / deliver the message ...
```

## Probability Cheat Sheet

| Chance | Expected frequency |
|---|---|
| 0.05 | ~once every 20 days |
| 0.10 | ~once every 10 days |
| 0.15 | ~once every 7 days |
| 0.20 | ~once every 5 days |
| 0.25 | ~once every 4 days |
| 0.50 | Every other day |

## Critical: stdout must be empty on non-delivery days

The Hermes cron scheduler delivers **stdout verbatim** in `no_agent` mode. If your script prints anything on days when nothing fires, the user gets an empty or misleading notification.

**Rule:** All logging/debug output goes to stderr. Only the actual delivery content goes to stdout.

```python
import sys

# Debug/logging → stderr (never delivered)
print("Loading...", file=sys.stderr)

# Non-delivery day → silent exit
if random.random() > 0.2:
    sys.exit(0)

# Delivery day → stdout (delivered by cron)
print("Here's your surprise!")
```

## Gmail API token refresh in cron

Gmail API access tokens expire in ~1 hour. A cron job running hours or days after the last manual session will have an expired token.

**Always refresh before using:**

```python
import pickle
from google.auth.transport.requests import Request

with open(TOKEN_PATH, "rb") as f:
    creds = pickle.load(f)

if not creds.valid and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN_PATH, "wb") as f:
        pickle.dump(creds, f)

# Now safe to use
service = build("gmail", "v1", credentials=creds)
```

**Pitfall:** If the token was never refreshed since the last manual OAuth, the first cron fire may fail with `invalid_grant` because the refresh token itself needs the original auth context. Fix: run the script manually once to refresh, then cron will work.

## When to use this pattern

- "Email me a random thing from this file sometimes"
- "Nudge me about this occasionally, not every day"
- "I want to discover this content, not be reminded of it on a schedule"

## Gmail API failure triage for cron jobs

When a cron job that sends Gmail fails, diagnose in this order before assuming the worst:

### 1. Token expired but refreshable (most common)

```python
import pickle
from google.auth.transport.requests import Request

with open(TOKEN_PATH, "rb") as f:
    creds = pickle.load(f)

print(f"valid={creds.valid} expired={creds.expired} has_refresh={creds.refresh_token is not None}")

if not creds.valid and creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN_PATH, "wb") as f:
        pickle.dump(creds, f)
    print("Refreshed and saved")
```

**Symptom:** `creds.valid == False`, `creds.expired == True`, `creds.refresh_token` is not None. Fix = refresh + save. The refresh token lives for months; the access token lives ~1 hour. A cron job firing long after the last manual run will always hit this.

**Pitfall — refresh without saving:** `creds.refresh(Request())` updates the in-memory object but does NOT write to disk. If you don't `pickle.dump(creds, f)` after refreshing, the next run reads the same expired token and fails again. Always refresh + save atomically.

**Pitfall — valid but service calls still fail:** If `creds.valid == True` but Gmail API calls return 403, the token's SCOPES may be too narrow for what the script tries to do. A token cannot be scope-upgraded in place — adding scopes (e.g. Calendar alongside Gmail) requires a fresh OAuth consent URL with the full scope list and user re-approval. Check `creds.scopes` before assuming access.

### 2. Token unrefreshable (PKCE / invalid_grant)

**Symptom:** `creds.refresh(Request())` raises `google.auth.exceptions.RefreshError` / `invalid_grant`. This means the refresh token itself is invalid — usually because the PKCE verifier was lost between the auth-URL generation and the token exchange (different processes, verifier not persisted). Fix: re-run the OAuth flow from scratch.

### 3. Delivery failures vs. send failures

**Distinguish:**
- **Script error** (`last_fire_error`): the Python script itself threw — token issue, import error, exception. Check `~/.hermes/cron/output/<job_id>/stdout` for the traceback.
- **Delivery error** (`last_delivery_error`): the script ran and produced output, but Hermes couldn't deliver it to the target platform. Recent pattern: `httpx.ConnectError: [Errno -3] Temporary failure in name resolution` = DNS failure at delivery time, not script failure. Network was down/unreachable when the cron tried to deliver to Telegram/WhatsApp.

**Pitfall — conflating delivery failure with script failure:** A `delivery_failed` cron status with a DNS-resolution error does NOT mean the script broke. The script may have run fine; Hermes just couldn't reach the platform to post the result. Re-running the script manually (not re-creating the cron) is the right diagnostic.

### 4. DNS / network blips

The Hermes cron gateway delivering to Telegram/WhatsApp can hit transient DNS resolution failures (`httpx.ConnectError: [Errno -3]`). These are platform-delivery issues, not script issues. If the script's own API calls (Gmail, Telegram Bot API via requests) succeeded but delivery to the platform failed, the script is fine — the delivery channel was briefly unreachable.

- Time-sensitive reminders (appointments, deadlines) — use deterministic schedules
- Anything where missing a day matters — probabilistic delivery will skip days
- Daily status reports — the user needs to see these every time
