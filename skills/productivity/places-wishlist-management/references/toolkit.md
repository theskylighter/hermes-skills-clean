# Places Lure Toolkit Reference

Unified Python module at `~/.hermes/scripts/places_lure_toolkit.py` providing external data access for the lure agent.

## Import
```python
import sys
sys.path.insert(0, "~/.hermes/scripts")
import places_lure_toolkit as t
```

## Available Functions

### Flights (Skyscanner reverse-engineered API)
```python
t.search_flights(
    origin: str,           # e.g., "JAI", "Jaipur", "DEL"
    destination: str,
    depart_date: str,      # YYYY-MM-DD
    return_date: str | None = None,
    adults: int = 1,
    currency: str = "INR",
    locale: str = "en-IN",
    market: str = "IN"
) -> Dict
```
Returns: origin/destination codes, itineraries, or mock with estimated_price_range_inr on API failure.

### YouTube Shorts
```python
t.search_youtube_shorts(query: str, max_results: int = 10) -> List[Dict]
# Returns: id, title, channel, duration, view_count, url

t.get_youtube_shorts_metadata(urls: List[str]) -> List[Dict]
# Returns: id, title, channel, view_count, like_count, duration, transcript, hashtags, description
```
Uses yt-dlp. Search filters for duration ≤120s.

### Indian Festivals
```python
t.get_upcoming_festivals(days_ahead: int = 90) -> List[Dict]
# Returns: date, name, type, month, days_until
```
Static 2025 calendar (Makar Sankranti, Holi, Diwali, etc.).

### Workation / Nomad Data
```python
t.get_workation_scorecard(city: str) -> Dict
# Returns: overall_score, scores dict (cost, internet, community, timezone, visa, etc.), monthly_budget_usd, recommendation

t.get_nomad_city_info(city: str) -> Dict
```
Cached data for 23 cities (Bangkok, Chiang Mai, Bali, Lisbon, Tbilisi, Delhi, Bangalore, Goa, Jaipur, etc.). Fuzzy matches city name.

### Budget Tiers
```python
t.generate_budget_tiers(destination: str, duration_days: int = 3, origin: str = "Jaipur") -> Dict
# Returns: tiers[backpacker/comfort/experience] with daily_inr, flight_inr, total_inr, breakdown dict
```
Flight estimates from Jaipur domestic/international mapping.

### Travel Style Analysis
```python
t.analyze_travel_style(destination: str, duration_days: int = 4, budget_tier: str = "comfort") -> Dict
# Returns: solo/couple/group_3_4 with cost_per_person, pros, cons, best_for, recommendation
```

### Monsoon Magic
```python
t.get_monsoon_magic(destination: str) -> Dict
# Returns: monsoon_peak, highlights, discount_range, pros, cons, packing_essentials, best_for, avoid_if
```
10 destinations with monsoon data (Kerala, Goa, Himachal, Uttarakhand, Meghalaya, Maharashtra, Rajasthan, Andaman, Ladakh, Coorg).

### Hidden Gems Queries
```python
t.get_hidden_gems_queries(destination: str) -> List[str]
# 10 search patterns for Reddit/blog/Instagram/Google Maps hidden gems
```

### Local Friend Guide Structure
```python
t.get_local_guide_structure(destination: str) -> Dict
# Returns: sections list + 7 search queries for tourist traps, local food, transport, etiquette, emergency
```

### Image Search (Instagram-focused)
```python
t.search_travel_images(destination: str, count: int = 3) -> Dict
# Returns: destination, suggested_queries list, count, note
# Agent executes web_search for each query (site:instagram.com/reel, site:instagram.com/p/),
# extracts Instagram post/reel URLs, fetches each to find direct CDN image URLs
# (instagram.fxxx-xxx.fbcdn.net/...), embeds 2-3 as markdown: ![Alt](direct_cdn_url)
```
Queries:
- `site:instagram.com {destination} travel reels`
- `site:instagram.com {destination} travel photography`
- `site:instagram.com {destination} hidden gems`
- `site:instagram.com {destination} adventure` (or activity-specific)
- `site:instagram.com {destination} food travel`
- `site:instagram.com/p/ {destination} travel`
- `site:instagram.com/reel/ {destination} travel`

## Dependencies
- `yt-dlp` (pip install yt-dlp)
- `skyscanner` (local editable install from `~/.hermes/scripts/skyscanner-lib`)
- `curl_cffi`, `typeguard`, `orjson` (for skyscanner)

## Pitfalls
- **Skyscanner anti-bot**: Reverse-engineered API hits redirects; toolkit returns mock with estimated_price_range_inr + note to use web_search fallback
- **yt-dlp transcript**: Only available if video has captions; handle missing gracefully
- **City matching**: `get_workation_scorecard` uses fuzzy substring match; returns error with available_cities list if no match
- **Static festivals**: Calendar is 2025 only; update annually or scrape live
- **State isolation**: Toolkit is stateless; adaptation logic lives in `lure_state.json` managed by prep script