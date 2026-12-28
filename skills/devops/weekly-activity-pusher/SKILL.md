---
title: Weekly Activity Pusher Agent
name: weekly-activity-pusher
description: "Maintain the weekly event-nudge cron agent."
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [events, scraper, cron, discord]
related_skills: [cron-scheduler, video-frame-text-extraction]
metadata:
  hermes:
    tags: [events, scraper, cron, discord]
    related_skills: [cron-scheduler, video-frame-text-extraction]
---

# Weekly Activity Pusher Agent

## When to Use

When Shivam mentions the activity pusher, event nudge agent, weekend events cron, or asks to debug/modify it (sources, schedule, delivery, reels pipeline). Also when a source breaks or the Friday nudge fails to arrive.

**What it does:** Every Friday 12:00 IST, discovers upcoming events (30-day window) near Shivam's cities (Mathura/Agra/Delhi-NCR/Jaipur) and posts a markdown nudge to the origin Discord thread.

**Cron job:** `b04e03bd2220` (Weekly Activity Pusher), no_agent script-only, deliver=origin, wrap off, TZ Asia/Kolkata.

## Files

- `~/.hermes/scripts/activity_pusher/discover.py` — all sources + dedupe + nudge format
- `~/.hermes/scripts/activity_pusher_cron.sh` — cron wrapper (must stay chmod +x)
- `~/.hermes/scripts/activity_pusher/state.json` — seen-event dedup state (auto)
- `~/.hermes/scripts/activity_pusher/seeds.json` — user-maintained venue/series watch-list
- `~/.hermes/scripts/activity_pusher/reel_urls.txt` — Instagram reel URLs to transcribe
- `~/.hermes/scripts/activity_pusher/bms_scraper/` — vendored BookMyShow scraper (needs curl_cffi)
- Venv: `~/.hermes/venvs/activity-pusher/` (curl_cffi, bs4, pydantic, fastapi deps)

Run manually: `~/.hermes/venvs/activity-pusher/bin/python ~/.hermes/scripts/activity_pusher/discover.py` (stderr logs, stdout nudge). Reset dedup with `echo '{"seen": []}' > state.json`.

## Sources (ranked)

1. **gigsnshows.com** — PRIMARY. Aggregates BookMyShow/District/Skillbox/venues, daily refresh, server-rendered cards: `<a class="t" href="/shows/SLUG">TITLE</a><p>date · venue · price</p>`. City pages: /jaipur/, /delhi/, /agra/ (no Mathura page). ~50 shows/city. Dates lack year — infer (current year, bump to next if < today-2d).
2. **AllEvents.in** — `<city>/all` page (NOT the homepage — homepage shows only ~9 FAQ cards). Event cards: `<li class="event-card" data-eid data-link data-name>` with inline text "Thu, 31 Dec, 2026 - 06:30 PM NAME VENUE N+ Interested | INR 999". Parse date, venue (text after name before "N+ Interested"), price (INR N / Free).
3. **BookMyShow** — vendored curl_cffi scraper (plain requests gets Cloudflare-blocked; curl_cffi chrome impersonation works). Venue field is often empty (all Delhi events) — do NOT drop empty-venue events; city-venue filter only when venue is populated (BMS mixes cities on small-city pages: the Mathura page shows Mumbai/Delhi events).
4. **Orbit** — jaipurorbit.com / delhiorbit.com have clean JSON at `/events/api/get_events` (title, venue, address, start_date, price_type, slug). Small catalogs (~12 events), filter city-name-in-venue-or-address.
5. **Instagram Reels + STT** — reel_urls.txt queue → yt-dlp (public reels work; hashtag/anonymous discovery BLOCKED by IG) → ffmpeg WAV 16k mono → `voxtype transcribe` (local whisper) → tesseract OCR frames at 1fps. Appears as "needs manual parse" in nudge.
6. **seeds.json** — manual watch-list, passes through unfiltered.

## Dead / blocked sources (do not retry blindly)

- **Townscript** — platform SHUT DOWN ("services no longer operational")
- **insider.in** — 502 to scripted clients
- **Unstop** — headless Playwright times out (bot wall)
- **Reddit JSON API** — 403 anonymous (needs OAuth)
- **Instagram hashtag/location discovery** — yt-dlp extractor fails without login cookies; user has no IG cookies in any browser (Zen ×2, Chrome checked)

## Dedupe semantics

- `state.json` marks only SHOWN events (12/city cap) as seen — events beyond the cap resurface in later weeks
- Cross-source title dedupe per city: normalize title to [a-z0-9], first fetcher wins (gigsnshows runs first)

## Nudge format

Grouped by city (Mathura → Agra → Delhi-NCR → Jaipur), date-sorted, 12/city cap with "+N more", event link per line, footer reminding to verify before heading out.

## Maintenance tips

- Probe sources with the venv python + curl_cffi before editing discover.py
- Manual nudge anytime: run discover.py, or fire the cron job via cronjob_manage action=run
- Mathura has effectively no listing sources — only seeds.json, reel_urls.txt, and BookMyShow's (junky) Mathura page; Agra is the fallback city (user travels)
- Known stray: gigsnshows city pages occasionally list multi-city tours (e.g. Assam events on the Jaipur page) — tolerated, nudge footer says verify before heading out
