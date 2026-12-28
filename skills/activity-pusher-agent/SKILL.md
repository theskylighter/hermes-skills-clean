---
name: activity-pusher-agent
version: 1.0.0
description: "Weekly local activity discovery and nudge agent."
author: Hermes Agent
platforms: [linux]
license: MIT
metadata:
  hermes:
    tags: [cron, events, discovery, instagram, discord]
    related_skills: [cron-scheduler, video-frame-text-extraction]
---

# Activity Pusher Agent

Builds a recurring agent that discovers upcoming events near the user (and cities they travel to), filters them, and delivers a weekly nudge message to a Discord thread.

## When to Use

User wants a recurring weekly agent that finds local events/activities and nudges them to attend. Covers multi-source ingestion (ticketing sites, Orbit API, Instagram Reels + STT), date/venue filtering, dedupe, and Discord delivery via Hermes cron.

## Always-On Rules

1. **Build gate — paused first.** Never arm a live schedule in the same turn the job is built. Build the script, run it manually in the foreground, show the user the exact stdout payload, create the cron job with `paused=True` and a `paused_reason`, then resume on explicit approval.
2. **Script must be a basename.** The cron `script` field takes a basename under `~/.hermes/scripts/` only (e.g. `activity_pusher_cron.sh`). Absolute paths, inline code, `~`-relative paths, and shebang-prefixed multi-line strings are rejected — the scheduler glues the whole string onto `~/.hermes/scripts/` and fails.
3. **no_agent=True for script-only jobs.** A discovery script that prints markdown to stdout needs no LLM. Set `no_agent=True`, `wrap_response='off'`, `deliver='origin'`. Empty stdout sends nothing (watchdog pattern).
4. **Dedupe by event code.** Every event gets a stable code (BookMyShow event code, AllEvents slug ID, Orbit `id`, or `seed:title`). Maintain `state.json` with a `seen` set; never emit an event whose code is already seen.
5. **Future-date filter only.** Keep events within `today <= date <= today + 30 days`. Drop past events and cross-city junk listings (e.g. Mathura's page returning Mumbai events).
6. **Venue/city matching.** Match event venue/address against the target city keyword before emitting. This drops BookMyShow's cross-city contamination.
7. **Default cadence Friday 12:00 IST** (weekend-preview timing) unless the user specifies otherwise.

## Procedure

### Step 1 — Probe sources for scrapability

For each candidate source, fetch the city page and check:
- Is it server-rendered HTML with event cards in the body? → parse directly with `requests` + `BeautifulSoup`.
- Is it a JSON API? → call it with `Accept: application/json`.
- Is it a JS SPA shell (no event text in initial HTML)? → drop it (headless browser will time out or hit bot protection).

Verified sources:
- **BookMyShow** — `in.bookmyshow.com/explore/events-<city>`. Needs `curl_cffi` Chrome impersonation; plain `requests` returns 0 events (Cloudflare). Returns `EventSummary` with `title`, `venue_name`, `date_display`, `price_display`, `detail_url`, `code`.
- **AllEvents.in** — `allevents.in/<city>`. Server-rendered `<li>` cards with `<a class="ghref">`. Text pattern: `Title is happening on DATE from TIME onwards at VENUE`. Event code = last path segment of the link.
- **Orbit** — `<city>orbit.com/events/api/get_events`. JSON API returning `events.data[]` with `title`, `venue`, `address`, `start_date`, `end_date`, `start_time`, `price_type`, `slug`, `short_url`. City names: Jaipur, Delhi.
- **Instagram Reels** — anonymous hashtag discovery is blocked by IG. Use a `reel_urls.txt` queue (user pastes public reel URLs). Pipeline: `yt-dlp` download → `ffmpeg` audio → `voxtype transcribe` (Whisper) → `tesseract` OCR on 1fps frames → parse what/where/when/price.

Dropped sources (verified non-viable): **Townscript** (platform shut down), **Unstop** (headless browser times out, bot protection).

### Step 2 — Write the discovery script

Create `~/.hermes/scripts/activity_pusher/discover.py`:
- Import `BookMyShowScraper` from vendored `bms_scraper` package (copy from GitHub `m0han-r/bookmyshow-mcp-webscraper`).
- Use `curl_cffi`-backed scraper (install `curl_cffi`, `beautifulsoup4` into a dedicated venv; system pip is PEP 668-blocked).
- For each city × category, fetch events, filter by venue keyword + date range, dedupe against `state.json`.
- Append manual seeds from `seeds.json` (user-maintained watch-list).
- Append Instagram Reel candidates from `reel_urls.txt` (download audio, STT transcribe, OCR frames).
- Sort by date, write updated `state.json`, print markdown nudge to stdout.

### Step 3 — Test manually, capture real stdout

Run `venv/bin/python discover.py` and show the user the exact output before scheduling. Do not fabricate example output.

### Step 4 — Create cron job paused

```python
cronjob_manage(action='create',
  name='Weekly Activity Pusher',
  schedule='every friday 12:00',
  timezone='Asia/Kolkata',
  deliver='origin',
  script='activity_pusher_cron.sh',
  no_agent=True,
  wrap_response='off',
  paused=True,
  paused_reason='<why it is parked>')
```

Create a bash wrapper `~/.hermes/scripts/activity_pusher_cron.sh` that calls the venv Python and the discover script, propagating the exit code.

### Step 5 — Arm on approval

On the user's go-ahead: `cronjob_manage(action='resume', job_id='<id>')`. Verify `next_run_at` is set and `enabled=true`.

## Pitfalls

- **BookMyShow needs `curl_cffi`.** Plain `requests` gets Cloudflare-challenged pages and returns zero events. Install `curl_cffi>=0.7.0` and use Chrome impersonation.
- **PEP 668 blocks system pip.** Do not `pip install` into system Python. Create a venv (`python3 -m venv <path>`), install deps there, and invoke the venv Python via the cron wrapper.
- **AllEvents card parsing.** The `<li>` contains `<a class="ghref">` for the title/link, and the `li` text contains `is happening on DATE from TIME onwards at VENUE`. Parse with regex on the `li` text, not just the anchor.
- **Orbit date range.** Orbit events can span long ranges (e.g. `start_date: 2026-02-25`, `end_date: 2027-02-28`). Filter by `start_date` for upcoming events; don't emit events whose start is in the past.
- **Instagram Reels: no anonymous hashtag discovery.** `yt-dlp` on `instagram.com/explore/tags/<hashtag>/` fails. Require user-provided reel URLs in `reel_urls.txt`.
- **Unconditional success logging in cron wrapper hides failures.** The wrapper must `exit $EXIT_CODE` from the Python script, not echo "done" regardless. The scheduler sees the wrapper's last exit code.
- **No connector tools in cron agent.** If `no_agent=False`, the cron agent has no Discord/Telegram credentials. The agent's final response text = the delivery; never instruct it to call connector tools.

## References

- `references/sources.md` — source coverage matrix by city, viability notes, and URL patterns.
- `references/reels-stt-pipeline.md` — Instagram Reels download → audio → Whisper STT → OCR → event parse pipeline.

## Support files

None initially.

---

### Quick command reference

BookMyShow scraper repo: `git clone https://github.com/m0han-r/bookmyshow-mcp-webscraper.git`
Venv: `python3 -m venv <venv> && <venv>/bin/pip install curl_cffi beautifulsoup4`
Cron create (paused): `cronjob_manage(action='create', ..., paused=True, paused_reason='...')`
Cron arm: `cronjob_manage(action='resume', job_id='<id>')`



