# RailRadar Free Tier Limitations (for Indian trip planning)

**Scope:** `rg_...` keys are sandbox accounts with 100 requests/month. Use only for **schedule verification** and **status checks** — never for seat availability.

## What works (free tier)
- `GET /v1/trains/{number}` — full timetable, route geometry, current status.
- `GET /v1/trains/{number}/seats` — **403 PLAN_UPGRADE_REQUIRED** (paid tier only).
- Authorization: Bearer `rg_...` OR `rr_live_rg_...`.

## What to do instead (seat availability)
- IRCTC: open `https://www.irctc.co.in/nget/train-search?trainNo=19411&from=JP&to=CDG&class=SL&date=2026-10-18` in your logged-in browser.
- ConfirmTkt / Ixigo: scrape from your own device (they hit IRCTC for you).
- Shared-taxi fallback: if a bus misses, budget ₹300–400 for a private taxi from Bhuntar to Kasol.

## Critical workflow rule
Spend **zero RailRadar quota on seat queries**. Use the free tier only for schedule confirmation and current running status. The 100-request limit is for **production verification**; treat it as a precious resource.

## Pitfall (generalizable)
`rg_...` keys look like real API keys but are **restricted to sandbox**. Always test a single endpoint first (train schedule) before using the key for any production workflow. The 403 error is the definitive indicator that the key is a free-tier sandbox account.