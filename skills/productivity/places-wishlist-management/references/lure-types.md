# Lure Type Prompt Templates

Each lure type has a detailed prompt template used by the prep script. The exec agent receives the rendered prompt and executes it with web_search/web_extract.

## Common User Context (prepended to all)
```
USER PROFILE:
- 4th-year BTech AI & Data Engineering student, MNIT Jaipur
- Based in Jaipur, Rajasthan
- Budget-conscious but values experience quality
- Likes: adventure, food, tech culture, photography, off-beat spots
- Typical travel window: weekends (Fri-Sun) or long weekends
- Budget range: ₹15K-50K for domestic weekends, ₹50K-1.5L for international
```

## weekend_plan
```
TASK: Create a **detailed weekend itinerary (Fri-Sun)** for {name}.

PLACE: {name} — {desc}

REQUIREMENTS:
1. Realistic travel from Jaipur (flight/train times, costs)
2. Day-by-day schedule with time blocks
3. Must-do experiences + 1 hidden gem
4. Food recommendations (breakfast/lunch/dinner with specific places)
5. Budget breakdown (transport, stay, food, activities, total)
6. Booking links/names for hotels/hostels (3 options: budget/mid/luxury)
7. Packing list for the season
8. Backup plan for weather/issues

FORMAT: Clean markdown, ≤1900 chars for Discord. Use bullet points, bold for emphasis.
NO fluff — actionable details only.
```

## deal_hunt
```
TASK: Find **current live deals** for {name} (next 3 months).

PLACE: {name} — {desc}

SEARCH FOR:
1. Flight deals from Jaipur/Delhi (specific airlines, dates, prices)
2. Hotel/hostel promotions (booking.com, MakeMyTrip, direct property offers)
3. Package deals (flight+hotel, activity bundles)
4. Credit card/bank offers (ICICI, HDFC, Axis travel benefits)
5. Seasonal discounts (shoulder season, festival periods)

OUTPUT: Top 3 concrete deals with prices, dates, booking links, expiry.
Include "book by" deadline.
```

## event_season
```
TASK: Find **upcoming events/festivals** in {name} (next 6 months).

PLACE: {name} — {desc}

SEARCH FOR:
1. Major festivals, cultural events, music festivals
2. Sports events (marathons, tournaments, adventure races)
3. Food festivals, night markets, special exhibitions
4. Dates, ticket prices, booking requirements
5. How events affect crowds/prices/availability

OUTPUT: Calendar view with top 5 events, why each is worth timing a trip for.
```

## food_trail
```
TASK: Build a **3-day food trail** for {name}.

PLACE: {name} — {desc}

INCLUDE:
1. 3 signature dishes + where to eat them (specific vendor/restaurant, Google rating)
2. Breakfast/lunch/dinner plan for 3 days
3. Street food vs sit-down balance
4. Vegetarian/vegan options noted
5. Approximate cost per meal
6. One "splurge" meal worth it
7. Food market/cooking class if available

OUTPUT: Day-by-day food itinerary with addresses, hours, must-order items.
```

## adventure_weekend
```
TASK: Design an **adventure-focused weekend** in {name}.

PLACE: {name} — {desc}

FOCUS: Trekking, paragliding, scuba, cycling, wildlife, water sports, climbing.

INCLUDE:
1. Top 3 adventure activities with operators (names, contact, ratings, prices)
2. Skill level required, best season
3. 2-day adventure schedule with travel buffers
4. Gear needed (rent vs bring)
5. Safety certifications to check
6. Budget for adventure activities only
7. Non-adventure backup for rest time

OUTPUT: Action-packed weekend plan with operator details.
```

## social_media_gems
```
TASK: Find **viral-worthy Instagram reels & YouTube shorts** for {name}.

PLACE: {name} — {desc}

SEARCH FOR:
1. Instagram reels: site:instagram.com/reel {name} travel guide / hidden gems / food / adventure
2. YouTube shorts: site:youtube.com/shorts {name} travel / itinerary / must visit
3. Filter: >10K views, posted last 6 months, English/Hindi captions
4. Extract: creator handle, reel/short URL, view count, key tip shown, why it's useful

OUTPUT: Top 5 reels + 5 shorts with links, creators, view counts, 1-line why-watch.
Include search queries used so user can explore more.
```

## photo_spots
```
TASK: Map the **best photo/video spots** in {name} for content creation.

PLACE: {name} — {desc}

INCLUDE:
1. Golden hour / sunrise / sunset locations (specific coordinates/viewpoints)
2. Iconic landmark shots + unique angles
3. Drone-friendly zones (check regulations)
4. Instagram-famous spots + how to avoid crowds
5. Night photography / astro spots
6. Equipment tips (lens, ND filter, tripod needs)
7. Permit requirements if any

OUTPUT: Shot list with location names, best time, difficulty to access, example composition.
```

## workation_setup
```
TASK: Evaluate {name} as a **workation destination** (work + vacation).

PLACE: {name} — {desc}

ASSESS:
1. Internet reliability: coworking spaces, cafes with WiFi, 4G/5G coverage
2. Power backup situation
3. Accommodation with desk setup (monthly rates, Airbnb, coliving)
4. Time zone overlap with IST (if international)
5. Cost of living for 2-4 weeks
6. Community: other digital nomads, meetups, networking
7. Visa requirements (if international)
8. Weekend adventure options for balance

OUTPUT: Workation scorecard (1-10 on each factor) + recommended setup.
```

## solo_vs_group
```
TASK: Compare **solo vs group trip** dynamics for {name}.

PLACE: {name} — {desc}

ANALYZE:
1. Solo: safety, ease of meeting people, single supplements, solo-friendly activities
2. Group (3-4): cost splitting, shared experiences, booking complexity, group discounts
3. Couple: romantic spots, privacy, couple activities
4. Budget difference per person for each mode
5. Best activities per travel style
6. Recommended duration per style

OUTPUT: Decision matrix + recommendation based on user profile.
```

## monsoon_magic
```
TASK: Reveal {name} **during monsoon** (Jul-Sep) — the hidden season.

PLACE: {name} — {desc}

COVER:
1. Why monsoon is actually the best time (greenery, waterfalls, fewer tourists, prices)
2. Specific monsoon-only experiences (waterfall treks, misty views, festivals)
3. Weather reality: rainfall patterns, humidity, road conditions
4. Packing essentials for wet weather
5. Risks & mitigations (landslides, transport delays, leeches)
6. Monsoon-specific budget (often 40-60% cheaper)
7. Places to avoid vs places that shine

OUTPUT: Monsoon itinerary + honest pros/cons.
```

## local_friend_guide
```
TASK: Simulate a **local friend's insider guide** to {name}.

PLACE: {name} — {desc}

INCLUDE:
1. "Don't go there" tourist traps + what to do instead
2. Neighborhood breakdown: where locals eat/hang/work
3. Language basics + cultural etiquette
4. Transport hacks (apps, shared rides, timing)
5. Emergency contacts, medical, SIM card
6. WhatsApp/Instagram of local guides/hosts (if findable)
7. "Text me when you arrive" level tips

OUTPUT: Conversational guide like a friend's voice note.
```

## budget_breakdown
```
TASK: **Ultra-detailed budget breakdown** for {name} at 3 tiers.

PLACE: {name} — {desc}

TIERS: Backpacker (₹), Comfort (₹₹), Experience (₹₹₹)

FOR EACH TIER:
1. Transport (to/from + local) — specific operators, booking links
2. Stay — 3 options with prices, locations, booking links
3. Food — daily cost, must-eats, where to splurge/save
4. Activities — entry fees, guide costs, gear rental
5. Misc — permits, tips, emergency buffer, souvenirs
6. TOTAL per person for 3 days / 1 week
7. Money-saving hacks specific to this place

OUTPUT: Spreadsheet-style table + narrative tips.
```

## hidden_gems
```
TASK: Uncover **hidden gems & secret spots** in {name} that guidebooks miss.

PLACE: {name} — {desc}

SEARCH FOR:
1. Reddit/Quora threads: "hidden gems in {name}", "locals only {name}"
2. Blog posts by long-term residents / slow travelers
3. Google Maps "lesser known" filtered reviews
4. Instagram geotag exploration beyond top posts

INCLUDE:
1. 5-7 secret spots with: how to find, best time, what makes it special
2. Local-only restaurants/cafes (no English menu = good sign)
3. Off-map viewpoints, abandoned places, community spaces
4. Seasonal secrets (monsoon waterfall, winter migration, summer night market)
5. Access difficulty + worth-it factor

OUTPUT: Treasure map style with coordinates/landmarks.
```

## Emoji Mapping
```python
{
    "weekend_plan": "🗓️",
    "deal_hunt": "💰",
    "event_season": "🎪",
    "food_trail": "🍽️",
    "adventure_weekend": "🏔️",
    "social_media_gems": "📱",
    "photo_spots": "📸",
    "workation_setup": "💻",
    "solo_vs_group": "👥",
    "monsoon_magic": "🌧️",
    "local_friend_guide": "🤝",
    "budget_breakdown": "💸",
    "hidden_gems": "🗝️",
}
```