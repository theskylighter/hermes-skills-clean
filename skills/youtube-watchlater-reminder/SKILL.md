---
name: youtube-watchlater-reminder
description: "Weekly YouTube Watch Later playlist digest to Discord."
version: 1.0.0
author: Hermes Agent
tags: [youtube, watch-later, discord, cron, reminder]
platforms: [linux]
license: MIT
metadata:
  hermes:
    tags: [youtube, watch-later, discord, cron, reminder]
    related_skills: [discord-api-posting, cron-scheduler]
---

# YouTube Watch Later Weekly Reminder

Automated weekly digest of YouTube Watch Later playlist posted to a dedicated Discord channel.

## When to use

- User wants a weekly summary of their Watch Later playlist
- User wants to review saved videos without opening YouTube
- Set up as a cron job for recurring delivery

## Required environment variables (in ~/.hermes/.env)

```bash
YOUTUBE_API_KEY=your_youtube_data_api_v3_key
WATCH_LATER_PLAYLIST_ID=WLxxxxxxxxxxxxxxx  # or set YOUTUBE_CHANNEL_ID=UCxxxxxxxxxxxxxxx
DISCORD_BOT_TOKEN=your_discord_bot_token
```

**Get YouTube API key:** Google Cloud Console → APIs & Services → Credentials → Create API Key → Restrict to YouTube Data API v3

**Get Watch Later playlist ID:** Go to `https://www.youtube.com/feed/watch_later` → URL shows `list=WL...` → copy that value

## Script

Location: `~/.hermes/scripts/youtube_watchlater_reminder.py`

```python
#!/usr/bin/env python3
# Fetches Watch Later playlist and posts to Discord channel SNOWFLAKE_ID_PLACEHOLDER
```

## Cron Setup

```bash
# Weekly on Sunday 9 AM
0 9 * * 0 ~/.hermes/scripts/youtube_watchlater_reminder.py >> ~/.hermes/cron/logs/youtube_watchlater.log 2>&1
```

## Discord Channel

**Fixed channel:** `SNOWFLAKE_ID_PLACEHOLDER` (YouTube Watch Later reminders only)

**Transcript fallback:** Try without `--language` flag first (gets auto-generated captions), then `--language en` fallback, then stored `transcript_summary` from state as last resort. Log failures rather than leaving videos with no summary.

- **API quota:** YouTube Data API v3 has 10,000 units/day. PlaylistItems.list costs 1 unit per request. 20 videos = 1 request. Well within limits.
- **Playlist ID format:** Must be `WL` + channel_id[2:] (removing `UC` prefix). If using channel ID, script auto-converts.
- **Private playlist:** Watch Later is private by default. API key must belong to the same Google account that owns the playlist, or use OAuth (not implemented).
- **2000 char limit:** Script truncates at 15 videos to stay under Discord limit.
- **Rate limits:** Discord API allows ~5 messages/sec per channel. Single weekly post is fine.
- **Stored transcript fallback:** `~/.hermes/scripts/weekly_reminder/data.json` stores `transcript_summary` per video from the engagement agent — use it when live fetch fails.

## Automated Playlist Sync (v2 — live, preferred)

**Cron job `b692979fe3fe` ("Watch Later Playlist Sync")** runs daily 08:30 IST (no_agent, delivers to channel SNOWFLAKE_ID_PLACEHOLDER) and syncs both playlists against data.json:

- **Auto-add:** new playlist videos → data.json as `unwatched`
- **Auto-restore:** removed/pending videos that reappear in a playlist → back to `unwatched`
- **Discrepancy → ask user:** unwatched queue videos no longer in either playlist → status `pending_removal`, stored in `data['pending_playlist_discrepancies']`, reported to Discord as a numbered list asking Shivam to resolve
- **Quiet when clean:** empty stdout → cron sends nothing (watchdog pattern)
- **Safety:** a playlist that fails to fetch / returns 0 videos is skipped, never treated as mass-removal; all failing → sync aborts

Playlists (hardcoded in the script's PLAYLISTS dict):
- Watch Later 1: `PLNO1iTTxMJ44`
- Watch Later 2: `PLKJx-CSsAuj0`

Script: `~/.hermes/scripts/weekly_reminder/reingest_playlists.py`, run with `/usr/bin/python3`:
- `sync` (default): the automated flow above
- `status`: list pending discrepancies
- `resolve watched|keep|drop <video_id|all|1,2,3>`: apply Shivam's answer
  - `watched` → status `watched` · `keep` → back to `unwatched` (stays in queue) · `drop` → status `removed`

When Shivam says e.g. "wl watched all" / "wl keep 2" in chat, run the `resolve` subcommand accordingly.

Statuses in data.json: `unwatched` (active queue) · `watched` · `removed` (confirmed out) · `pending_removal` (discrepancy — excluded from nudges until resolved).

Playlists are the source of truth for membership; local state only tracks watch status.

## Legacy one-off ingestion (superseded — do not use)

`add_playlist.py` / `add_playlist2.py` merge hardcoded stale video lists. The v1 reingest marked missing videos `removed` silently. Both are replaced by the v2 automated sync above.

## Common Pitfalls

- **API quota:** YouTube Data API v3 has 10,000 units/day. PlaylistItems.list costs 1 unit per request. 20 videos = 1 request. Well within limits.
- **Playlist ID format:** Must be `WL` + channel_id[2:] (removing `UC` prefix). If using channel ID, script auto-converts.
- **Private playlist:** Watch Later is private by default. API key must belong to the same Google account that owns the playlist, or use OAuth (not implemented).
- **2000 char limit:** Script truncates at 15 videos to stay under Discord limit.
- **Rate limits:** Discord API allows ~5 messages/sec per channel. Single weekly post is fine.
- **Transcript fetch fails:** Try without `--language` flag first (gets auto-generated captions), then English fallback, then stored `transcript_summary`
- **State file not read before write:** stale data overwrites. Fix: load state at start of every run
- **Multiple actions per run:** unfocused output. Fix: prompt enforces "pick ONE action"
- **Bare youtu.be/... links:** not clickable. Fix: prompt requires FULL https://youtu.be/...
- **Using `deliver='origin'`:** breaks if thread archived. Fix: explicit channel ID
- **`attach_to_session=True`:** creates a new thread per delivery. Fix: set `attach_to_session=False` for fire-and-forget channel delivery
Max hooks limit: stops nudging after 3 hooks. Fix: set max_hooks_per_video: 999 for unlimited evolution

## Support Files

- scripts/reingest_playlists.py — dynamic playlist reingestion script (see Method B under Adding Playlist Items). Copy into ~/.hermes/scripts/weekly_reminder/ if you want to run it from there; the skill-local copy is the canonical version.
