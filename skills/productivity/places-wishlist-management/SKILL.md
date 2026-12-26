---
description: Sync travel places from Notion to Obsidian wishlist.
name: places-wishlist-management
version: "1.0"
author: Hermes Agent
license: MIT
tags:
  - productivity
  - travel
  - notion
  - obsidian
  - sync
related_skills: []
---

# Places Wishlist Management

## When to Use

Maintaining a running list of places to visit (travel, food, experiences) with Notion as the editable source and Obsidian as a read-only mirror for querying.

## Workflow

### 1. Initial Setup
- Create structured markdown in Obsidian vault at `Hermes/Places_Wishlist.md` with sections:
  - Travel Destinations (Domestic/International)
  - Food & Cafe Spots
  - Experiences & Activities
  - Quick Capture
  - Visited/Done table
- Use checkboxes (`- [ ]`) for trackable items
- Add YAML frontmatter if using Dataview

### 2. Notion → Obsidian Sync
- **Notion is source of truth** — never write to Notion from Hermes
- Connect Notion via `hermes connectors connect notion`
- Share target page with "Hermes Capabilities" integration
- Fetch page: `connectors__notion__GET_PAGE_MARKDOWN` with page ID
- Extract places from "Places to go" section (Domestic/International)
- Update Obsidian file: append new items only, preserve existing, skip duplicates
- Run sync via script: `~/.hermes/scripts/sync_places.sh`

### 3. Obsidian Querying (Dataview)
- Add Dataview queries to the wishlist file for filtering:
  - `LIST WHERE type = "international" AND budget < 100000`
  - `LIST WHERE status = "planned" AND country = "Japan"`
- Use YAML frontmatter per item for structured queries:
  ```yaml
  ---
  name: "Tokyo"
  type: "international"
  country: "Japan"
  budget: 150000
  status: "planned"
  tags: ["tech", "culture"]
  ---
  ```

### 4. Adding Ad-hoc Items
- Screenshots → vision_analyze → extract places → append to Obsidian
- Quick capture section for fleeting ideas
- Move to Visited/Done table with date when completed

### 5. Intelligent Lure System (Agent-Based)
- **Two-cron-job pattern**: prep job (`no_agent=True`, every 3 days at 09:30, script `places_lure_agent_prep.sh`) selects travel destination + lure_type, writes detailed prompt to `next_prompt.json`; exec job (`no_agent=False`, every 3 days at 10:00, prompt in cron config) reads prompt, uses `web_search`/`web_extract` + **Places Lure Toolkit**, builds itinerary, delivers to Discord
- **Lure types** (13, rotating, travel-only):
  - `weekend_plan` — Fri-Sun itinerary with travel, stay, food, budget
  - `deal_hunt` — live flight/hotel deals with booking links, expiry
  - `event_season` — festival/events calendar next 6 months
  - `food_trail` — 3-day food itinerary with specific vendors/ratings
  - `adventure_weekend` — operators, skill levels, gear, safety certs
  - `social_media_gems` — **top 5 Instagram reels + 5 YouTube shorts** with links, creators, view counts, why-watch (search: `site:instagram.com/reel`, `site:youtube.com/shorts`)
  - `photo_spots` — golden hour locations, drone zones, night/astro spots, gear tips, permits
  - `workation_setup` — internet, coworking, coliving, visa, timezone scorecard
  - `solo_vs_group` — decision matrix for solo/group/couple with budgets
  - `monsoon_magic` — monsoon-only experiences, honest pros/cons, 40-60% cheaper
  - `local_friend_guide` — tourist traps to avoid, neighborhood breakdown, transport hacks
  - `budget_breakdown` — 3-tier spreadsheet (backpacker/comfort/experience) with links
  - `hidden_gems` — 5-7 secret spots from Reddit, blogs, Maps reviews
- **Prep script** (`~/.hermes/scripts/places_lure_agent_prep.py`): loads wishlist (categorized: travel/food/coffee), selects from travel destinations via weighted random, picks lure_type favoring unexplored, writes prompt + metadata to vault
- **Exec agent prompt** (in cron config): reads `next_prompt.json`, executes prompt field, **uses `places_lure_toolkit` functions** (flights, YouTube, festivals, workation, budget, travel style, monsoon, hidden gems, local guide), saves full response to `itineraries/`, updates status to completed, returns formatted markdown ≤1900 chars
- **Brainstorming**: agent appends `💡 Next lure ideas for this place:` with 3 creative suggestions; system uses these to evolve lure types
- **State files** in vault: `lure_state.json` (tracking), `lure_log.md` (human log), `next_prompt.json` (handoff), `itineraries/` (saved plans)
- **Adaptation**: `lure_state.json` tracks `places_lured[place] = {last_lured, lure_count, last_lure_type}` and `lure_history[]`; selection weights never-lured > old > less frequent; lure_type favors unexplored per place
- **Deterministic every-3-days schedule** — prep runs every 3 days (no probabilistic exit); exec agent runs same schedule, only processes when prompt status=pending
- **Daily run cap**: `MAX_RUNS_PER_DAY=8` in state; prep increments `runs_today`, resets on date change
- **Manual reset**: `python3 -c "import json; f='~/Documents/Obsidian Vault/Hermes/Places_Lure_Agent/lure_state.json'; d=json.load(open(f)); d['runs_today']=0; d['last_reset_date']='2026-12-03'; json.dump(d, open(f,'w'), indent=2)"`

## Pitfalls & Rules

- **Never write to Notion** — user edits Notion directly; Hermes only reads
- **Preserve user's Notion formatting** — don't risk damaging their personal page structure
- **Deduplicate on sync** — match by normalized name (lowercase, trimmed)
- **Keep sync script simple** — one-shot Hermes prompt that fetches, extracts, updates
- **Obsidian file is read-only mirror** — user doesn't open it directly; it's for agent queries
- **Use absolute vault path** — `~/Documents/Obsidian Vault/Hermes/Places_Wishlist.md`
- **Sync on demand only** — no cron; user triggers when Notion changes
- **State lives in vault, not scratch** — persistent state (lure history, adaptation) goes to `Hermes/Places_Lure_Agent/` in the Obsidian vault; scratch dir is pruned after 24h
- **Deterministic every-3-days schedule** — no probabilistic exit; prep and exec both run every 3 days via cron; prep only writes prompt, exec only processes when status=pending
- **Weighted place selection** — never-lured places get 5× weight, >30 days since lure 3×, >14 days 2×, >7 days 1×; divide by (1 + lure_count × 0.3) to decay frequent lures
- **Lure type rotation** — track lure_type per place; favor unexplored types (70% chance) to force variety across deal_hunt, event_season, food_trail, adventure_weekend, weekend_plan
- **Wishlist parsing is section-aware** — parse_wishlist() returns categorized dict {travel, food, coffee, all}; only travel destinations used for lure system; food/coffee spots separated for future use
- **Toolkit functions return structured mocks on API failure** — e.g., Skyscanner anti-bot redirects return mock with estimated_price_range_inr + note to use web_search fallback; agent handles gracefully
- **Agent brainstorming drives lure type evolution** — exec agent's `💡 Next lure ideas:` section feeds back into prep script's lure_types list
- **Instagram-worthy images** — exec agent searches **Instagram only** (`site:instagram.com/reel`, `site:instagram.com/p/`) via web_search, extracts post/reel URLs, fetches each to find direct CDN image URLs (`instagram.fxxx-xxx.fbcdn.net/...`), includes 2-3 as markdown images (`![Alt](direct_cdn_url)`) in Discord response
- **Glanceable output format** — response uses compact template:
  ```
  🎯 [Lure Type] → [Place]
  
  ![Image](url)
  ![Image](url)
  
  **Key Details:**
  • [3-5 bullets with prices, links, names]
  
  **💡 Next Lure Ideas:** [Type 1], [Type 2], [Type 3]
  ```
  Maximum 1900 chars for Discord
- **Two-cron handoff via vault JSON** — prep writes next_prompt.json with status=pending; exec reads, executes, updates status=completed; no shared memory needed

## Sync Script Template

```bash
#!/usr/bin/env bash
PROMPT="
Fetch Notion page ID '1de52a9c-5a3d-80e6-bf54-cdf27d61dc3d'.
Extract Domestic/International places from 'Places to go' section.
Update '~/Documents/Obsidian Vault/Hermes/Places_Wishlist.md'.
Add new items only, skip duplicates, preserve existing.
Report additions.
"
hermes -z "$PROMPT"
```

## Cron Jobs

```python
# Prep job — every 3 days at 09:30
cronjob_manage(action='create',
  name='Places Lure Agent Prep',
  schedule='every 3 days',
  deliver='origin',
  script='places_lure_agent_prep.sh',
  no_agent=True,
  wrap_response=False)

# Exec job — every 3 days at 10:00
cronjob_manage(action='create',
  name='Places Lure Agent Exec',
  schedule='every 3 days',
  deliver='origin',
  no_agent=False,
  prompt='<agent prompt from skill>',
  wrap_response=False)
```