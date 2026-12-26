## Target Sites for Indian Hill Station Itineraries

| Site | Strengths | Selectors/Notes |
|------|-----------|-----------------|
| TripAdvisor | Attractions list, reviews, photos | `.attraction-element`, `.review-container` |
| Holidify | Day-wise itineraries, best time, how to reach | `.itinerary-day`, `.place-card` |
| MakeMyTrip | Package itineraries, hotel listings | `.itinerary-day-wrapper`, `.hotel-card` |
| Travel blogs (smitebhattacharya.com, onmycanvas.com, etc.) | Personal detailed accounts | Article content, `.post-content` |
| Tourism board sites (himachaltourism.gov.in) | Official info, permits, advisories | `.destinations`, `.advisories` |
| **Thrillophilia** | Premium travel platform with original photography, day-wise itineraries | `.blog-post`, `media2.thrillophilia.com` image URLs |
| **Flickr** | High-quality travel photos, CC BY-NC-SA 2.0, no rate limits | `live.staticflickr.com` URLs from search results |

## Browser Exec Pattern

```python
# Search for itinerary
tab = new_tab("https://duckduckgo.com/?q=Dharamshala+McLeodganj+Dalhousie+5+day+itinerary+detailed")
wait_for_load()

# Click first relevant result
js("document.querySelector('.result__snippet a').click()")
wait_for_load()

# Extract full page text
content = js("document.body.innerText")

# Or extract specific sections
itinerary = js("Array.from(document.querySelectorAll('.itinerary-day')).map(el => el.innerText)")
```

## Research Checklist for New Destination

1. **Attractions**: Top 10-15 places with descriptions, types (temple, viewpoint, lake, trek, waterfall, market, monastery)
2. **Day-wise flow**: Logical geographic grouping (minimize backtracking)
3. **Accommodation**: 3-5 options with ratings, areas (Mall Road, near temple, valley view)
4. **Transport**: Nearest airport (Gaggal/Kangra for Dharamshala), railway (Pathankot), road distance from Delhi
5. **Weather**: Best months, temperature ranges by season, snow/rain advisories
6. **Permits/Fees**: Wildlife sanctuary entry, restricted area permits, temple timings
7. **Local tips**: Altitude sickness, AC off in hills, road conditions, seasonal closures
8. **Images**: Note specific places needing photos (hero cover, day images, places grid)

## Converting to Trip JSON

After browser research, manually construct trip JSON matching the schema:
- `cover`: title_lines, duration, route, subtitle, image_query
- `places`: 5-8 entries with name, image_query
- `days`: day 0 (travel), days 1-N (activities), final day (return)
- `accommodation`: per-night with property, sharing, meals
- `pricing`: quad/triple/double with prices
- `inclusions`/`exclusions`: from template + destination-specific
- `info`: transport, weather, altitude, permits, pickup points
- `points_to_note`/`terms`: from brand.json + destination-specific

## Example: Dharamshala-McLeodganj-Dalhousie Research

Search queries used:
- "Dharamshala McLeodganj Dalhousie 5 day itinerary detailed"
- "Dharamshala best places to visit 3 days"
- "Dalhousie Khajjiar Kalatop Dainkund itinerary"
- "How to reach Dharamshala from Delhi road distance"
- "Dharamshala weather December temperature"
- "Dharamshala hotels McLeodganj Mall Road"

Key findings incorporated:
- Khajjiar = Mini Switzerland, en route to Dalhousie
- Dainkund = highest peak in Dalhousie (2,755m)
- Kalatop = wildlife sanctuary with deodar forests
- Kangra Fort = oldest/largest fort, on return route
- Masroor Temples = rock-cut, optional detour
- Tea Gardens = Narghota, near Dharamshala
- St. John's Church = 1852 neo-Gothic, Lord Elgin memorial
- Gyuto Monastery = tantric meditation center
- Norbulingka = Tibetan arts preservation
- Altitude: McLeodganj 2,082m, Dalhousie 1,970m, Dainkund 2,755m
- AC off in hills Nov-Mar (transport norm)

## Pitfalls

- **Bot detection**: Google/DuckDuckGo show CAPTCHAs — use direct site URLs instead
- **Dynamic content**: Some sites need JS rendering — `browser_exec` handles this
- **Rate limits**: Add delays between requests, rotate queries
- **Incomplete data**: Blog posts may miss practical details — cross-reference multiple sources
- **Outdated info**: Check publication dates, prefer 2024-2025 content

## Browser-Based Image Fetching (Instagram, Google Images, Wikimedia, Flickr, Thrillophilia)

### Flickr (Primary — Best All-Around)

**Best for**: High-quality travel photos, CC BY-NC-SA 2.0, no rate limits.

**Workflow**:
```python
# 1. Navigate to search
tab = new_tab("https://www.flickr.com/search/?text=PLACE+QUERY")
wait_for_load()
time.sleep(2)

# 2. Extract live.staticflickr.com URLs
html = js("document.documentElement.outerHTML")
urls = re.findall(r'https?://live\.staticflickr\.com/[^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*', html)

# 3. Download largest version
for url in urls:
    url = re.sub(r'w=\d+', 'w=1280', url) if 'w=' in url else url + '?w=1280'
    download(url)
```

**Credit**: "Photo: Flickr contributor / CC BY-NC-SA 2.0" (extract author from page if available)

**Note**: Many Flickr travel photos are portrait (<800px wide) — verifier L0 flags but they're usable for layout.

### Thrillophilia (Premium — Best for Hero/Cover Images)

**Best for**: Premium travel platform with original photography (often Shutterstock licensed). High-quality, correctly attributed.

**Workflow**:
```python
# 1. Navigate to destination page
tab = new_tab("https://www.thrillophilia.com/places-to-visit-in-DESTINATION")
wait_for_load()
time.sleep(3)

# 2. Extract media2.thrillophilia.com URLs
html = js("document.documentElement.outerHTML")
urls = re.findall(r'https?://media2\.thrillophilia\.com/images/photos/[^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*', html)

# 3. Download largest version (w=1280)
for url in urls:
    url = re.sub(r'w=\d+', 'w=1280', url) if 'w=' in url else url + '?w=1280'
    download(url)
```

**Credit**: "Photo: Thrillophilia / shutterstock_XXXXXX" (extract from URL)

**Advantage**: Original photography, high quality, correctly attributed to locations.

### Instagram (Logged-in Browser)

**Best for**: Authentic traveler photos of specific locations (waterfalls, temples, viewpoints, cafes).

**Workflow**:
```python
# 1. Navigate to hashtag/location page (user must be logged in browser)
tab = new_tab("https://www.instagram.com/explore/tags/TAG/")
wait_for_load()
time.sleep(5)  # let JS load images

# 2. Extract scontent URLs
images = js("""
Array.from(document.querySelectorAll('img')).map(img => ({
    src: img.src,
    alt: img.alt,
    width: img.naturalWidth,
    height: img.naturalHeight
})).filter(img => img.src && img.src.includes('scontent') && img.width > 400 && img.height > 400)
""")

# 3. Download with requests + proper User-Agent
import requests
headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
r = requests.get(url, headers=headers, timeout=30)
```

**Crediting**: "Photo: @username / Instagram" (extract from alt text or profile link)

**Limitations**: Public pages only show ~12 images; logged-in session yields more. No API access to full feed.

**Direct download fails (403)** — use browser canvas download:
```python
tab = new_tab(url)
wait_for_load()
img_data = js("""
const img = document.querySelector('img');
if (img) {
    const canvas = document.createElement('canvas');
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    return canvas.toDataURL('image/jpeg', 0.9);
}
return null
""")
```

### Google Images (Browser)

**Best for**: Broad coverage when specific POI photos unavailable.

**Workflow**:
```python
tab = new_tab("https://www.google.com/search?q=QUERY&tbm=isch")
wait_for_load()
time.sleep(2)
# Handle CAPTCHA if presented (visible browser)
images = js("""Array.from(document.querySelectorAll('img')).map(...)""")
```

### Wikimedia Commons (Browser — Avoids 429)

**Best for**: CC0/CC-BY licensed photos of landmarks, historical sites.

**Problem**: Direct `requests.get()` to `upload.wikimedia.org` returns 429 after ~3 requests.

**Fix**: Use browser to navigate to file page, then download:
```python
tab = new_tab("https://commons.wikimedia.org/wiki/File:FILENAME.jpg")
wait_for_load()
# Get full-size image URL
img_src = js("document.querySelector('#file img, .fullImageLink a, .mw-file-element').src")
# Download via browser context or use the URL with proper Referer header
```

Or add 5-10s delays between direct requests.

### Provider Priority for Missing Images

1. **Google Places API** (if key available) — specific POI, proper attribution
2. **Instagram** (logged-in browser) — authentic traveler photos
3. **Unsplash** (search page scrape) — hero/landscape shots
4. **Wikimedia Commons** (browser) — CC0/CC-BY landmarks
5. **Google Images** (browser) — fallback broad search

## Instagram Location Page Extraction (New — This Session)

### Best Approach: Direct Location Page Navigation

**Discovered**: Instagram location pages (`instagram.com/<location_handle>/`) work far better than hashtag search for extracting authentic photos of a specific place.

**Workflow**:
```python
# 1. Navigate to location page (format: instagram.com/<handle>/)
tab = new_tab("https://www.instagram.com/bhagsu_waterfall/")
wait_for_load()
time.sleep(3)

# 2. Click posts in the 3-column grid (posts start at ~x=302, y=319)
# Click first post (column 1, row 1)
click(x=500, y=400)
wait_for_load()
time.sleep(2)

# 3. Extract post URL from address bar (element_index 40 = browser address bar)
# URL format: instagram.com/p/<SHORTCODE>/
post_url = get_address_bar_url()

# 4. Use "Next" button in modal to cycle through posts
# In AT-SPI tree: element_index 68 = "Next" button in modal
press_button(element_index=NEXT_BUTTON_IDX)
wait_for_load()
time.sleep(1)

# 5. Repeat for 3-5 posts per location
```

**Location handles found this session**:
- `bhagsu_waterfall` → Bhagsu Waterfall, McLeodganj
- `naddi_view_point` → Naddi View Point, Dharamshala (need to verify exact handle)
- Search for others via Instagram explore search

**Extracted posts for Bhagsu Waterfall**:
1. `instagram.com/p/DUM8d5XicQc/` — "Photo by Archana in Bhagsu Waterfall, McLeodganj"
2. `instagram.com/p/DSO6V2Tkqze/` — "Photo shared by Rocky Dogra on Dec 13, 2025 tagging @himachaltourismofficial, @dharamshalatimeliners, @bhagsu_waterfall"
3. `instagram.com/p/DQYladpk5uR/?img_index=1` — Carousel post
4. `instagram.com/p/DPb_T-Yk-Cm/` — Video post
5. `instagram.com/p/DOahywQkYjQ/` — Video post

### Google Search + Instagram Posts (Alternative)

When location handle unknown:
```python
# 1. Search Google for Instagram posts of the place
tab = new_tab("https://www.google.com/search?q=site:instagram.com + \"PLACE NAME\"&tbm=isch")
wait_for_load()

# 2. Extract instagram.com/p/ URLs from image search results
post_urls = js("""
Array.from(document.querySelectorAll('a[href*="instagram.com/p/"]')).map(a => a.href)
""")

# 3. Navigate to each post via browser_exec
tab = new_tab(post_url)
wait_for_load()
# Extract full-res image via canvas or DOM
```

### Computer-Use AT-SPI Automation for Instagram (niri/Wayland)

**Use when**: Complex Instagram interactions requiring user's logged-in session:
- Location pages with infinite scroll
- Hashtag search requiring auth
- CAPTCHA handling
- File upload/download via native dialogs

**Workflow**:
```python
# 1. Activate user's Zen Browser window
activate_window(app_id="app.zen_browser.zen")

# 2. Activate address bar (element_index from get_app_state)
perform_action(action="activate", element_index=ADDRESS_BAR_IDX)

# 3. Type Instagram URL
press_key(key="Ctrl+a")
type_text(text="https://www.instagram.com/explore/")
press_key(key="Return")
wait(seconds=3)

# 4. Click search input (element_index 59 on explore page)
perform_action(action="activate", element_index=SEARCH_INPUT_IDX)
type_text(text="PLACE NAME")
press_key(key="Return")
wait(seconds=3)

# 5. Click Places tab result (coordinate click ~x=900, y=180)
click(x=900, y=180)
wait(seconds=3)

# 6. Navigate location page posts (same as browser_exec workflow)
```

**Key findings this session**:
- Explore page search input: element_index 59
- Browser address bar: element_index 40 (for extracting post URLs)
- Modal "Next" button: element_index 68
- Close modal: element_index 46 (Close button)
- Location page grid starts at ~x=302, y=319 (3-column, click at x=500/900/1300 for cols 1/2/3)
- Coordinate clicking on search results is unreliable — use AT-SPI element clicks instead
- Post URLs appear in address bar when modal opens
- CDN images hosted on `instagram.fdel29-1.fna.fbcdn.net` and `scontent.cdninstagram.com` with `stp=dst-jpg_e35_tt6` params
- Full resolution: 1440x1546 from post DOM

### Crediting Instagram Images

```python
credit = f"Photo: @{username} / Instagram"
source = post_url
license = "Instagram terms"
provider = "instagram"
```

Extract username from alt text, profile link in post, or post caption.

### Google Images (Browser)

**Best for**: Broad coverage when specific POI photos unavailable.

**Workflow**:
```python
tab = new_tab("https://www.google.com/search?q=QUERY&tbm=isch")
wait_for_load()
time.sleep(2)
# Handle CAPTCHA if presented (visible browser)
images = js("""Array.from(document.querySelectorAll('img')).map(...)""")
```

### Wikimedia Commons (Browser — Avoids 429)

**Best for**: CC0/CC-BY licensed photos of landmarks, historical sites.

**Problem**: Direct `requests.get()` to `upload.wikimedia.org` returns 429 after ~3 requests.

**Fix**: Use browser to navigate to file page, then download:
```python
tab = new_tab("https://commons.wikimedia.org/wiki/File:FILENAME.jpg")
wait_for_load()
# Get full-size image URL
img_src = js("document.querySelector('#file img, .fullImageLink a, .mw-file-element').src")
# Download via browser context or use the URL with proper Referer header
```

Or add 5-10s delays between direct requests.

### Provider Priority for Missing Images

1. **Google Places API** (if key available) — specific POI, proper attribution
2. **Instagram** (logged-in browser) — authentic traveler photos
3. **Unsplash** (search page scrape) — hero/landscape shots
4. **Wikimedia Commons** (browser) — CC0/CC-BY landmarks
5. **Google Images** (browser) — fallback broad search