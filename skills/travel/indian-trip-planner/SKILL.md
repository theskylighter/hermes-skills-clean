---
name: indian-trip-planner
description: "Evidence-based Indian trip planner: multi-dest itineraries, IRCTC/state-bus transit, google_places + google_weather verification, and commonly-ignored factors (camping bans, cash, altitude, road status)."
version: 1.1.0
author: Hermes Agent
tags: [travel, india, itinerary, transit, places, weather, budget, solo]
platforms: [linux, macos, windows]
scripts:
  google_places: "../google_places/google_places.py"
  google_weather: "../google_weather/google_weather.py"
---

# Indian Trip Travel Planner

Orchestration skill for planning Indian trips end-to-end. Used when the user asks to plan a trip anywhere in India (multi-city itineraries, transit, places, weather, budget). It leans on two sibling skills for **live, verified** data and a web-extract fallback for the legs that have no free API.

## Sibling skills (installed alongside this one, under `~/.hermes/skills/travel/`)
- `google_places` → live POIs/restaurants/stays with ratings, open-now, Maps links. Needs `GOOGLE_PLACES_API_KEY`.
- `google_weather` → live current conditions + monsoon/heat alerts; geocodes any Indian place via Places. Needs `GOOGLE_WEATHER_API_KEY` (falls back to `GOOGLE_PLACES_API_KEY`).
- Keys live in `~/.hermes/.env`; both scripts auto-load it if not set in the environment (no `pip install`, stdlib only).

## When to use
- User wants a multi-destination Indian itinerary with real transit (train/bus), POIs, weather, and a budget.
- "Student budget", "solo", "couple", "family" — all routes covered.
- Works best when the trip origin is a major Indian city with IRCTC/HRTC/RedBus connectivity.

## What to do NOT use this for
- Real-time seat availability that must be guaranteed within seconds of a deadline (IRCTC Tatkal window) — the live API path is advisory; the authoritative booking is always IRCTC's own site/app or HRTC ePASS.
- **RailRadar free tier** (`rg_...` keys) — only returns train schedules and status. Live seat availability requires a paid Developer/Growth/Scale subscription (403 PLAN_UPGRADE_REQUIRED). The free tier has a hard 100-request/month limit; treat it as schedule verification only.
- Real-time seat availability that must be guaranteed within seconds of a deadline (IRCTC Tatkal window) — the live API path is advisory; the authoritative booking is always IRCTC's own site/app or HRTC ePASS.
- **RailRadar free tier** (`rg_...` keys) — only returns train schedules and status. Live seat availability requires a paid Developer/Growth/Scale subscription (403 PLAN_UPGRADE_REQUIRED). The free tier has a hard 100-request/month limit; treat it as schedule verification only.
- Real-time seat availability that must be guaranteed within seconds of a deadline (IRCTC Tatkal window) — the live API path is advisory; the authoritative booking is always IRCTC's own site/app or HRTC ePASS.

## Procedure (the agent's runbook)

### 1. Capture constraints
Ask once, then reuse: origin city, **dates (today = session date)**, duration, budget tier (Budget / Mid / Luxury), group size + ages, interests (trekking, food, culture, beaches), and any mobility/dietary needs.

### 2. Lock the transit spine (the cheap/long leg)
- Trains: search IRCTC via web_extract on `https://www.irctc.co.in` or `https://www.goibibo.com/trains` / `https://www.confirmtkt.com`. For a **Jaipur-origin example**: Jaipur→Chandigarh (overnight SF/Jan Shatabdi) SL ≈ ₹370–550, 3A ≈ ₹750–1,500; ~11h. [rome2rio/confirmtkt/goibibo Oct 2026]
- State/long-distance buses: HRTC ePASS (`https://hrtcbus.in`) and RedBus/AbhiBus for private Volvos. For the same Jaipur leg, Jaipur→Bhuntar Volvo ≈ ₹1,999 (Goibibo, drops at Bhuntar; ~14h25m) OR Jaipur→Kasol via Kashmiri Gate ₹868–1,600 (15–18h). [Goibibo, rome2rio]
- **Cheapest reliable Jaipur→Kasol**: overnight train Jaipur→Chandigarh (SL) + HRTC Chandigarh→Kasol bus (₹150–300, ~6h). Round-trip ≈ ₹1,400–1,800. **Book the bus 24–48h ahead — HRTC runs only ~2–3 direct Chandigarh→Kasol buses/day.**
- **Commonly-ignored**: a single missed bus = shared taxi from Bhuntar (₹300–400) or being stranded. Always have the Bhuntar→Kasol shared-taxi fallback queued.

### 3. Live-verify places + weather at each stop
Run the sibling scripts (they auto-read keys from `~/.hermes/.env`):
```bash
# Replace "Destination" with each city; use --open for cafes/food open right now.
python ~/.hermes/skills/travel/google_places/google_places.py search "top rated cafes in Destination" --open --top 5
python ~/.hermes/skills/travel/weather/google_weather.py lookup "Destination"
```
Example output captured live for **Kasol (session date 2026-10-18)**:
```
Places: Evergreen Kasol  4.3★ (6050 reviews)  🟢 OPEN NOW  Manikaran Rd — verified live.
Weather: Kasol 10.4°C (feels 9.6°C), mostly sunny, 0% rain, 32% humidity, wind 6 km/h WSW.
         Today: high 11.4°C, low -1.2°C.  → nights are sub-zero; pack 4-season warmth.
```
→ The cold-nights signal (low = −1.2°C) is exactly why the plan below budgets a sleep-sack liner even in the "budget" tier.

### 4. Assemble, then surface the ignored factors
Write a Markdown itinerary to scratch (`~/.hermes/cache/scratch/<route>_<date>.md`) and summarize. Before finishing, run the checklist in §6.

---

## Worked example — Jaipur → Kasol, 3D/2N, student budget (Oct 2026)
> Evidence: IMD Kullu highway forecast 17 Oct 2026 = all routes **DRY** for 17–21 Oct; Open-Meteo 14-day = day 23–26°C, night 3–5°C; live weather above.

**Transit (per 2):**
- D0 night: Train Jaipur→Chandigarh (SL, ~₹400, 11h).
- D1 morning: HRTC bus Chandigarh→Kasol (~₹200, 6h). Land mid-morning.
- D3 evening: shared taxi Bhuntar→Chandigarh (₹200) + HRTC/own bus → overnight train Chandigarh→Jaipur (SL).

**Stay (2N):** hostel dorm (Zostel/Hosteller/Nomads/goSTOPS) ₹400–900/night → ₹1,500. [hostelz/hostelworld Aug 2026]

**Food:** dhaba meals ₹80–120, one café splurge ₹300–400. ~₹1,050 for 2.5 days. [Dheeraj Jul 2026]

**Budget total ≈ ₹4,650–5,750** (round-trip SL + shared taxis; matches Dheeraj's ₹4,500–9,250 five-day baseline scaled to 3D/2N).

### Day-by-day
- **Day 1 — travel + settle.** Train → bus → check-in, rest (Kasol ≈ 1,640 m). Light activity only. Parvati river walk + siddu (The Happy Uncle, Chalal Rd). Early night — no alcohol first night, hydrate (AMS precaution).
- **Day 2 — Chalal + Manikaran.** Chalal riverside forest walk (30 min, free) + café hop (Evergreen/German Bakery, live-verified). Shared taxi Manikaran (~₹100–150, 10 km): Gurudwara + hot springs, free langar. Shared taxi back (fill a shared cab — commonly ignored: don't expect a cab at 18:30; go at 15:00).
- **Day 3 — Kheerganga day-trek OR rest + exit.**
  - A) Kheerganga (12 km RT, 5–6h, 3,050 m): register at **Barshaini checkpost <10:00, descend by 14:00**. Camping **banned** (2024 order, status conflicting 2026) — verify with Forest Dept day before. DIY or guide ₹800–1,200/group. Pack gloves + beanie (3–5°C nights).
  - B) Rest + Old Kasol market → Bhuntar (shared taxi ₹200) → bus to Chandigarh → overnight train Jaipur.

## Commonly-ignored factors (use always)
- 🔹 **Sleep-sack liner** — budget hostels don't provide sheets; Oct nights hit −1.2 °C (live).
- 🔹 **HRTC bus scarcity** — only ~2–3 direct Chandigarh→Kasol buses/day; book 24–48h ahead.
- 🔹 **Malana** — strict no-camera/no-touch rules; fines/denial at gate. Treat as photo from the gate only.
- 🔹 **Kheerganga camping ban** — day-trek only; confirm with Forest Dept before overnight plans.
- 🔹 **Upper-valley roads** (Barshaini/Tosh) are landslide-prone — recheck District Kullu notices even when the highway forecast is "DRY".
- 🔹 **Cash king** — ATMs flakey in villages; withdraw in Kasol/Bhuntar.
- 🔹 **Altitude/AMS** — no alcohol first night; hydrate; pace Day 1 light.
- 🔹 **Shared-taxi fill-order** — go by 15:00 to catch Manikaran/Kasol return; late = ₹200–400 taxi-only.
- 🔹 **Plastic ban** — HP restricts single-use plastic; carry a reusable bottle (refill at Manikaran).
- 🔹 **Permits** — Indian citizens: free entry in Parvati core. Foreign nationals: need Protected/Unrestricted area permits for some upper villages.
- 🔹 **Network** — BSNL wins in upper valley; save key locations offline.
- 🔹 **Kullu Dussehra** (15 Oct 2026) adds crowds/congestion — adjust Chandigarh/Kullu legs by ±1 day if it overlaps.

## Packing checklist (Oct, 8–20 °C days / −1–6 °C nights)
- Thermals + fleece + 4-season jacket; beanie, gloves, warm socks; sleep-sack liner.
- Trekking shoes (grip), slippers for hostel/dorm.
- Rain shell (sudden showers); 2 L water bottle; power bank; offline maps (Maps.me/Locus).
- Reusable bottle, dry bag for electronics, basic first-aid ( Diamox not self-medicated), cash.
- Valid DL + ID (driving licence) — required for two-wheelers.

## Sources (all fetched Oct 2026 unless noted)
1. IMD Kullu highway forecast PDF — mausam.imd.gov.in (issued 17 Oct 2026, all DRY 17–21 Oct).
2. Open-Meteo 14-day forecast — exa.ai.
3. travelcoffee.in: *Kasol trip cost 2026*, *Kasol in October 2026*.
4. discoverwithdheeraj: *Budget trip to Kasol under Rs 5000* (Jul 2026 fares).
5. rome2rio / confirmtkt / goibibo: Jaipur↔Chandigarh train ₹370–2,400 (SL 3A), bus legs.
6. himtrails.in: October weather, road landslide notes, Kheerganga camping 2024–2026 status.
7. hostelz / hostelworld / tripadvisor: Kasol hostel ₹400–1,000/night (Aug 2026).

## Runbook for a new trip
1. `/indian-trip-planner` (this file) → load when user says "plan a trip to X" in India.
2. Capture constraints (§1).
3. Lock transit spine (§2) + live-verify with `google_places`/`google_weather` (§3).
4. Write scratch itinerary + summarize (§4).
5. Confirm §6 (ignored factors) and §7 packing before the summary.
