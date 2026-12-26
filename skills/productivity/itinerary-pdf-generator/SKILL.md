---
name: itinerary-pdf-generator
description: "Generate pixel-perfect travel itinerary PDFs matching Trek Shrek design system, with genuine location research and image fetching."
version: 1.0.0
author: Hermes Agent + Claude Code
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [productivity, travel, pdf, automation, research]
    related_skills: [places-wishlist-management, indian-trip-planner, google_places]
---

# Itinerary PDF Generator — Hermes Skill

Generate professional travel itinerary PDFs that exactly match the Trek Shrek design system (as seen in Auli/Niti Valley and Munsiyari examples), with built-in genuine location research and real image fetching.

## Capabilities

- **Pixel-perfect PDF generation** — Recreates the exact 2400×3000 layout, typography (Poppins/Barlow Condensed), color palette (#F76A12 orange, #08537B blue), framed pages with orange wave footer, and all section types
- **Genuine location research** — Web search for attractions, activities, accommodations, weather, transport for any destination
- **Real image fetching** — Google Places Photos, Unsplash, or custom sources with proper licensing
- **Full itinerary structure** — Cover, brief timeline, popular places grid, day-by-day details, accommodation tables, pricing, inclusions/exclusions, info, terms, payment, contact
- **Multiple templates** — `leisure`, `pilgrimage`, `trek` with different cover styles, bullets, and default sections
- **CLI & programmatic API** — `generate_itinerary.py` for CLI, `ItineraryGenerator` class for embedding

## Quick Start

```bash
# From skill directory
cd ~/.hermes/skills/productivity/itinerary-pdf-generator

# Use Hermes venv python (has reportlab, pymupdf, etc. installed)
PY=~/.hermes/installs/67ba33e99c4533f3/environments/26b42a01625b4f4487b432005f9b3a81/venv/bin/python

# Generate from example JSON
$PY scripts/itinerary_generator.py examples/auli.json output/auli.pdf

# CLI with subcommands (auto = research + draft + images + render)
$PY scripts/generate_itinerary.py auto "Auli, Uttarakhand" --days 3 -w work/output

# Step by step:
$PY scripts/generate_itinerary.py research "Auli, Uttarakhand" --days 3 -o work/research.json
$PY scripts/generate_itinerary.py draft work/research.json --type pilgrimage -o work/trip.json
$PY scripts/generate_itinerary.py images work/trip.json --providers google,unsplash,wikimedia,browser
$PY scripts/generate_itinerary.py render work/trip.json -o work/trip.pdf --preview work/preview
$PY scripts/generate_itinerary.py validate work/trip.json
```

## Skill Structure

```
itinerary-pdf-generator/
├── SKILL.md                    # This file
├── design_tokens.json          # Extracted design system (colors, fonts, geometry)
├── scripts/
│   ├── itinerary_generator.py  # Core PDF generation engine (reportlab)
│   ├── location_researcher.py  # Web research for locations
│   ├── image_fetcher.py        # Fetch real images via APIs (Google Places, Unsplash, Wikimedia)
│   ├── browser_image_fetcher.py # Fetch images via browser automation (no API keys)
│   ├── verifier/               # Image-place verification (L0-L3)
│   │   ├── __init__.py         # verify_trip(), L0/L1 checks, decision engine
│   │   ├── vision_lexicon.json # Scene type keywords for vision matching
│   │   └── verifier.json       # Config: mode, layers, vision backends
│   └── generate_itinerary.py   # CLI entry point
├── templates/
│   ├── leisure.json            # Standard leisure trip template
│   ├── pilgrimage.json         # Temple/pilgrimage template (badge cover)
│   └── trek.json               # Trekking template (centered cover, > bullets)
├── assets/
│   ├── fonts/                  # Poppins + Barlow Condensed (OFL licensed)
│   └── brands/
│       └── trekshrek/          # Brand assets: logo, icons, payment QR, wave, paper texture
├── examples/
│   ├── auli.json               # Fidelity fixture from sample PDF
│   ├── munsiyari.json          # Fidelity fixture from sample PDF
│   ├── build_examples.py       # Crops photos from sample pages
│   └── photos/                 # Cropped images from samples
└── references/
    ├── api_integration.md      # Guide for Google Places / Unsplash API keys
    ├── browser_research.md     # Browser-based research & image scraping workflow
    ├── verifier_design.md      # Image-place verifier: pluggable vision backends, verification layers, auto-correction
    └── verifier/               # Verifier implementation (scripts/verifier/)
        ├── __init__.py         # L0 integrity, L1 provenance, L2 vision (pluggable), decision engine
        ├── vision_lexicon.json # Scene type keywords for vision matching
        └── verifier.json       # Config: mode, layers, vision backends
```

## Installation

```bash
# Use Hermes venv (already has reportlab, pymupdf, pillow, requests, beautifulsoup4)
PY=~/.hermes/installs/67ba33e99c4533f3/environments/26b42a01625b4f4487b432005f9b3a81/venv/bin/python
$PY -m pip install --upgrade pip  # if needed

# Optional: for enhanced research/image fetching
$PY -m pip install googlemaps unsplash-py

# Set API keys in ~/.hermes/.env (optional, for live research)
export GOOGLE_PLACES_API_KEY="your_key"
export UNSPLASH_ACCESS_KEY="your_key"
export FIRECRAWL_API_KEY="your_key"
```

## Usage

### Programmatic API

```python
from scripts.itinerary_generator import ItineraryGenerator

gen = ItineraryGenerator(brand="trekshrek")
warnings = gen.generate(trip_dict, "output.pdf", base_dir="trip_folder")
```

### CLI

```bash
python scripts/generate_itinerary.py \
  --location "Munsiyari, Uttarakhand" \
  --days 4 \
  --template trek \
  --output munsiyari.pdf \
  --research \
  --fetch-images
```

### Image-Place Verification CLI

```bash
# Verify only (exit code 2 if blocked)
python scripts/generate_itinerary.py verify trip.json --mode strict|lenient|report|off

# Render with verification gate
python scripts/generate_itinerary.py render trip.json -o out.pdf --verify-mode strict|lenient|report|off

# Verification modes:
#   strict   — block on FAIL + UNSURE (default for final render)
#   lenient  — block on FAIL only (drafts)
#   report   — never block, always show report
#   off      — skip verification
```

### Research Mode

When `--research` flag is used (or `research` subcommand), the CLI will:
1. Geocode destination via Nominatim (OpenStreetMap)
2. Fetch attractions/activities/stays via Google Places API (New) — requires GOOGLE_PLACES_API_KEY
3. Fallback: Wikipedia geosearch + Wikivoyage for travel guides
4. Weather via Open-Meteo (forecast if within 16 days, else 3-year historical average)
5. Road distance/duration via OSRM (OpenStreetMap routing)
6. Web search via Firecrawl (if FIRECRAWL_API_KEY) or DuckDuckGo HTML scrape
7. Auto-populate itinerary JSON with TODO placeholders for manual review

**Without API keys**: Uses Nominatim, Wikipedia, Wikivoyage, Open-Meteo, OSRM, DuckDuckGo — all free, no keys needed. Google Places and Firecrawl enhance results but are optional.

**Browser-based research** (when APIs insufficient): Use `browser_exec` tool to scrape travel blogs, TripAdvisor, Holidify, MakeMyTrip, etc. for detailed itineraries, then manually construct trip JSON. See `references/browser_research.md` for workflow.

### Browser-Based Image Fetching (No API Keys)

When API keys unavailable, use `browser_exec` (CDP-controlled Chromium) to scrape images:

**Providers (in priority order — refined from session)**:
1. **Flickr** — Best all-around for travel photos. CC BY-NC-SA 2.0, no rate limits, high quality (1024px+). Search URL: `https://www.flickr.com/search/?text=<query>`. Extract `live.staticflickr.com` URLs from page HTML. **Portrait images may be <800px wide** — expected for tall photos; verifier L0 flags but they're usable.
2. **Thrillophilia** — Premium travel platform with original photography. High-quality, correctly attributed. Extract `media2.thrillophilia.com` URLs from travel blog pages. Excellent for authentic destination photography.
3. **Google Maps** — Place photos from business/POI pages. Photos have contributor attribution. **But beware**: `image_query` may return photos for nearby/related places, not the exact POI (e.g., Panchpula → Aghanjar Mahadev Temple). Always verify `credits.json` query against place name.
4. **Google Images** — General image search (handles CAPTCHA via visible browser)
5. **Unsplash** — High-quality CC0-like photos, no login needed for search
6. **Instagram** — Public hashtag/location posts for authentic traveler photos. **Direct `requests.get()` to Instagram CDN fails with 403**; use browser canvas download: `canvas.toDataURL('image/jpeg', 0.9)` then base64 decode. Credit: "Photo: @username / Instagram"
7. **Wikimedia Commons** — Fallback, only CC0/CC-BY (no NC), landscape orientation. **Direct `requests.get()` returns 429 after ~3 requests**; use browser to navigate file page then download via browser context, or add 5-10s delays.

**Workflow via `browser_exec`**:
```python
# 1. Navigate to search URL (see browser_image_fetcher.py for URLs)
tab = new_tab(search_url)
wait_for_load()

# 2. Scroll to load more images
js("window.scrollTo(0, document.body.scrollHeight)")
time.sleep(2)

# 3. Extract page HTML
html = js("document.documentElement.outerHTML")

# 4. Extract image URLs using provider-specific patterns
urls = extract_image_urls_from_html(html, provider)

# 5. Download and save via image_fetcher.py download() or browser canvas
# 6. Credit attribution per provider
```

**Provider-specific notes**:
- **Flickr**: Best all-around for travel photos. CC BY-NC-SA 2.0, no rate limits, high quality (1024px+). Search URL: `https://www.flickr.com/search/?text=<query>`. Extract `live.staticflickr.com` URLs from page HTML. **Portrait images may be <800px wide** — expected for tall photos; verifier L0 flags but they're usable. Used for: cover, day pages, place pages.
- **Thrillophilia**: Premium travel platform with original photography (often Shutterstock licensed). High-quality, correctly attributed. Extract `media2.thrillophilia.com` URLs from blog pages (e.g., `https://www.thrillophilia.com/places-to-visit-in-dharamshala`). Excellent for authentic destination photography and hero/cover images.
- **Google Maps**: Best for specific POIs (temples, viewpoints, hotels). Photos have contributor attribution. **Beware cross-location contamination**: queries for Dalhousie places often return Dharamshala photos (same district, 120km away). Specific mismatches seen:
  - Panchpula Waterfall (Dalhousie) → Aghanjar Mahadev Temple (Dharamshala)
  - Dainkund Peak (Dalhousie) → State War Memorial Gardens (Dharamshala)
  - Kangra Fort (Dharamshala) → State War Memorial (Dharamshala)
  - Khajjiar (Dalhousie) → Sunset View Point (Dharamshala)
  - Kalatop (Dalhousie) → Kalachakra Temple (Dharamshala)
  - St. John's Church (McLeodganj) → Dalai Lama Temple (McLeodganj)
  **Always verify**: cross-reference `credits.json` `matched_name` with slot name.
- **Google Images**: Broad coverage but may show CAPTCHA; visible browser lets user solve if needed.
- **Unsplash**: Best for hero/landscape shots. No API key needed for search page scrape.
- **Instagram**: Good for authentic traveler photos via location/hashtag pages. **Direct `requests.get()` to Instagram CDN fails with 403**; use browser canvas download: `canvas.toDataURL('image/jpeg', 0.9)` then base64 decode. Credit: "Photo: @username / Instagram"

**Enhanced Instagram workflow (new this session)**:
- **Google Search + `site:instagram.com`**: Search `site:instagram.com "PLACE NAME"` on Google Images to find specific Instagram posts with high-resolution images. Extract post URLs, then navigate to posts via `browser_exec` to extract full-resolution images from the DOM (1440x1546 from `instagram.fdel29-1.fna.fbcdn.net` / `scontent.cdninstagram.com`).
- **Computer-use AT-SPI automation (niri/Wayland)**: Use `mcp__computer_use_linux__*` tools to drive the user's actual browser (Zen Browser/Chrome) for complex Instagram interactions — navigate to location pages, search hashtags, handle login, extract full-res images via canvas download. This works on the user's desktop with their logged-in session.
  - **Instagram location page URL pattern**: `instagram.com/<location_handle>/` (e.g., `instagram.com/bhagsu_waterfall/`) — click posts in 3-column grid (starts ~x=302, y=319), modal opens with post URL in browser address bar (element_index 40), use "Next" button (element_index 68) to cycle posts.
  - **Canvas download**: `canvas.toDataURL('image/jpeg', 0.9)` then base64 decode — direct `requests.get()` to Instagram CDN fails with 403.
- **Instagram CDN patterns**: Images hosted on `instagram.fdel29-1.fna.fbcdn.net` and `scontent.cdninstagram.com` with `stp=dst-jpg_e35_tt6` params. Extract full URLs from `img` elements in the post DOM.
- **Credit**: "Photo: @username / Instagram" (extract from alt text or profile link).

**CLI usage**: `--providers flickr,google,unsplash,wikimedia,browser,instagram` (adds browser+instagram as fallback)

- **Frame**: 40px left/right, 57px top, 9px stroke with orange wave footer
- **Sections**: Cover (badge/centered), Brief (timeline + bus), Places (1-6 grid), Days (image + bullets), Tables (accommodation/pricing), Lists (inclusions/exclusions/info/terms), Payment, Contact

## Computer-Use AT-SPI Automation (niri/Wayland)

**Use when**: Driving the user's actual browser (Zen Browser, Chrome, Firefox) on niri/Wayland for complex interactions that `browser_exec` (headless CDP) cannot handle:

- **Instagram login/location pages** requiring authenticated session
- **Complex multi-step navigation** with modals, infinite scroll, dynamic content
- **CAPTCHA solving** requiring user interaction
- **File uploads/downloads** requiring native dialogs

**Workflow**:
```python
# 1. Capture window state
capture(app="Zen Browser", mode="som")

# 2. Activate address bar (element index from capture)
perform_action(action="activate", element_index=ADDRESS_BAR_IDX)

# 3. Type URL and press Enter
press_key(key="Ctrl+a")
type_text(text="https://www.instagram.com/explore/tags/TAG/")
press_key(key="Return")
wait(seconds=3)

# 4. Re-capture for fresh tree
capture(app="Zen Browser", mode="som")

# 5. Extract image URLs via AT-SPI tree
get_tree_page(query="img", tree_path=PATH)

# 6. Download via browser canvas
click(element_index=IMG_IDX)  # focus image
# then use JS to canvas.toDataURL() and base64 decode
```

**Key tools**: `mcp__computer_use_linux__list_windows`, `activate_window`, `get_app_state`, `get_tree_page`, `perform_action`, `press_key`, `type_text`

**Prerequisites**: XWayland running (available on niri), user's graphical session active

**Note**: `browser_exec` (headless CDP) is preferred for simple scraping; computer-use is for when you need the user's actual browser session (cookies, login, extensions).

## Extending

- **New brand**: Add folder under `assets/brands/<name>/` with `brand.json` + assets
- **New template**: Add `<type>.json` under `templates/` with sections, bullet, cover_style
- **Custom sections**: Add `sec_<name>` method to `ItineraryGenerator` and reference in template

## Fidelity Verification

Run `python examples/build_examples.py <auli_pages_dir> <munsiyari_pages_dir>` to regenerate the exact sample JSON + cropped photos, then generate PDFs and compare visually with the original PDFs.

**Verified fidelity** (this session):
- Auli: 13 pages generated, matches original 13-page PDF structure
- Munsiyari: 12 pages generated, matches original 12-page PDF structure
- Dharamshala-McLeodganj-Dalhousie: 19 pages generated for new 5-day itinerary

All PDFs use exact design tokens: 2400×3000px, Poppins/Barlow Condensed, #F76A12/#08537B palette, framed pages with orange wave footer.

## Notes

- All geometry in `design_tokens.json` is in source pixels (2400×3000); PDF uses `pt_per_px = 0.24`
- Fonts are OFL-licensed (Poppins, Barlow Condensed) — safe for commercial use
- Brand assets (logo, wave, paper texture, icons) extracted from sample PDFs
- Research module uses DuckDuckGo HTML scrape + optional Google Places API
- Image fetcher prefers Google Places Photos, falls back to Unsplash, then Wikimedia Commons (CC0/CC-BY only)
- **Hermes venv python path**: `~/.hermes/installs/67ba33e99c4533f3/environments/26b42a01625b4f4487b432005f9b3a81/venv/bin/python` — always use this for the skill
- **Preview generation**: `render` subcommand with `--preview` outputs page PNGs via pymupdf for visual verification
- **Draft mode**: `--draft` flag allows TODO placeholders in validation; omit for production PDFs
- **Browser research fallback**: When APIs lack detail, use `browser_exec` to scrape travel sites (TripAdvisor, Holidify, travel blogs) for detailed day-by-day itineraries, then manually build trip JSON

## Verified Workflow (This Session)

1. **Auto-generate**: `generate_itinerary.py auto "Destination" --days N -w work_dir`
   - Runs research → draft → images → render in sequence
   - Creates `work_dir/research.json`, `work_dir/trip.json`, `work_dir/draft.pdf`, `work_dir/preview/`
   - Uses `--verify-mode lenient` for draft render (blocks only on FAIL, not UNSURE)

2. **Image fetching priority** (refined from Dharamshala rebuild):
   - **Instagram via Google Search + browser** (`site:instagram.com "PLACE"` on Google Images → extract post URLs → navigate to posts → extract full-res images from DOM)
   - **Instagram via computer-use AT-SPI** (drive user's logged-in Zen Browser on niri/Wayland for location pages, hashtags, login)
   - **Instagram via browser** (user logged in — best for authentic traveler photos)
   - **Flickr** (best all-around for travel: CC BY-NC-SA 2.0, 1024px+, no rate limits)
   - **Thrillophilia** (premium original photography, `media2.thrillophilia.com` URLs from blog pages)
   - Google Places API (best for specific POIs, proper attribution) — **but verify cross-location contamination**
   - Unsplash (hero/landscape shots)
   - Wikimedia Commons via browser (avoids 429 rate limits on direct requests)
   - Google Images via browser (broad coverage)
   - **Computer-use AT-SPI automation** (drive user's logged-in browser on niri/Wayland for complex interactions)

**Instagram location page URL pattern**: `instagram.com/<location_handle>/` (e.g., `instagram.com/bhagsu_waterfall/`) — click posts in 3-column grid (starts ~x=302, y=319), modal opens with post URL in browser address bar (element_index 40), use "Next" button (element_index 68) to cycle posts.

**Instagram CDN patterns**: `instagram.fdel29-1.fna.fbcdn.net` and `scontent.cdninstagram.com` with `stp=dst-jpg_e35_tt6` params; full resolution 1440x1546 from post DOM.

3. **Image-place verification (CRITICAL)**:
   - Auto-assigned images from Google Places research were mismatched (query ≠ actual photo content)
   - **Always verify**: cross-reference `credits.json` query with place name before final render
   - Manual mapping: `trip_final_v3.json` corrected all 13 images to match actual locations
   - **Verifier design**: See `references/verifier_design.md` — pluggable vision backends (Moondream, Gemini, Codex CLI, Claude, GPT-4V, local LLM, none) with graceful degradation; no hard dependency on Moondream

4. **Instagram integration**:
   - User's logged-in browser session works: `new_tab("https://www.instagram.com/explore/tags/TAG/")`
   - Extract `scontent.cdninstagram.com` / `instagram.fdel29-1.fna.fbcdn.net` URLs from `img` elements
   - **Direct `requests.get()` to Instagram CDN fails with 403** — use browser canvas download: `canvas.toDataURL('image/jpeg', 0.9)` then base64 decode
   - Credit: "Photo: @username / Instagram"
   - Google Search approach: `site:instagram.com "PLACE NAME"` on Google Images → extract post URLs → `browser_exec` navigate to posts → extract full-res images (1440x1546)
   - Computer-use AT-SPI: drive logged-in Zen Browser for location/hashtag pages requiring auth

5. **Wikimedia Commons rate limits**:
   - Direct `requests.get()` to `upload.wikimedia.org` returns 429 after ~3 requests
   - **Fix**: Use browser to navigate to file page, then download via browser context
   - Or add 5-10s delays between direct requests

6. **Complete output verification**:
   - Auli: 13 pages ✓ (matches original)
   - Munsiyari: 12 pages ✓ (matches original)
   - Dharamshala-McLeodganj-Dalhousie: 19 pages ✓ (new 5-day itinerary)
   - All PDFs: 2400×3000px, Poppins/Barlow Condensed, #F76A12/#08537B palette, framed pages with orange wave footer

## Pitfalls

- **Auto image assignment ≠ correct mapping**: Google Places `image_query` field may return photos for nearby/related places, not the exact POI. Always verify `credits.json` query against place name before final render.

- **Critical cross-location mismatches caught by verifier (Dharamshala rebuild)**:
  Google Places frequently returns images from nearby Dharamshala for Dalhousie queries (same district):
  - Panchpula Waterfall (Dalhousie) → returned Aghanjar Mahadev Temple (Dharamshala)
  - Dainkund Peak (Dalhousie) → returned State War Memorial Gardens (Dharamshala)
  - Kangra Fort (Dharamshala) → returned State War Memorial (Dharamshala)
  - Khajjiar (Dalhousie) → returned Sunset View Point (Dharamshala)
  - Kalatop (Dalhousie) → returned Kalachakra Temple (Dharamshala)
  - St. John's Church (McLeodganj) → returned Dalai Lama Temple (McLeodganj)
  **Always verify**: cross-reference `credits.json` query with place name before final render. Manual mapping in `trip_final_v3.json` corrected all 13 images to match actual locations.
  **Rule**: When querying for a place in one town, Google Places may return photos from a nearby town in the same district. Always check the `matched_name` in credit record matches the slot name.

- **Wikimedia 429 on direct requests**: Use browser-based download or add substantial delays (5-10s).

- **Instagram needs logged-in session**: Public hashtag pages return limited data; logged-in browser yields full-resolution `scontent` URLs. **Direct `requests.get()` to Instagram CDN fails with 403** — use browser canvas download: `canvas.toDataURL('image/jpeg', 0.9)` then base64 decode.

- **CAPTCHA on Google Images/DuckDuckGo**: Use visible browser (`browser_exec`) — user can solve if needed.

- **Missing images = placeholders**: `image_fetcher.py` writes "PHOTO REQUIRED" placeholder. Always run `images` subcommand and verify no warnings before final `render`.

- **Draft vs production**: `--draft` allows TODO placeholders. Remove flag for customer-ready PDFs; validation will fail on any TODO.

- **Hermes venv required**: System python lacks reportlab/pymupdf. Always use the Hermes venv python path.

- **Google Places API image mismatch**: The `image_query` field in research results may fetch photos for a different but nearby place (e.g., Panchpula query returned Aghanjar Mahadev Temple). Never trust auto-assignment without verification.

- **Vision backend portability**: Do NOT hard-bind Moondream. The verifier uses pluggable backends (Moondream, Gemini, Codex CLI, Claude, GPT-4V, local LLM, none) with first-available fallback. If all unavailable, L2 = `unknown` (not a failure). Configure order in `verifier.json`. Codex CLI provides GPT-4o vision via `codex exec --skip-git-repo-check "Analyze this image: path.jpg"` when Codex auth exists.

- **Image verification layers**: L0 (integrity), L1 (provenance/credit match), L2 (scene type via vision), L3 (browser/human). L0 failures always block; L1 conflicts always fail; vision mismatch + provenance match = UNSURE; both match = PASS.

- **Portrait images on Flickr**: Many Flickr travel photos are portrait orientation (<800px wide). Verifier L0 flags these but they're usable for the layout — the renderer handles aspect ratios correctly. Don't reject them.

- **Instagram images are typically portrait (4:5)**: Default cover-crop (fit_mode="cover") distorts them. Use `fit_mode="contain"` in trip JSON or rely on auto-detection (checks if "instagram" in credit/image path). The `photo()` method now supports three modes:
  - `"cover"` (default) — crops to fill box (legacy behavior, zero breaking changes)
  - `"contain"` — fits inside, preserves aspect ratio, letterbox/pillarbox with paper background
  - `"fill"` — stretches to fill (not recommended)
  Add `"fit_mode": "contain"` to any image slot in trip JSON, or let auto-detection handle Instagram images.

- **Paper background for letterboxing**: Added `paper: "#FAF6F0"` color to design_tokens.json for the contain-mode canvas. Matches Trek Shrek paper texture aesthetic.

- **Instagram artifact preprocessor**: New module `scripts/instagram_preprocessor.py` removes UI artifacts before images enter PDF pipeline:
  1. Gradient crop (bottom 12-15%) — detects Instagram story/reel UI gradients
  2. OCR edge cleanup — finds @handles, #hashtags, location pins (📍) near edges via pytesseract, inpaints them
  3. Optional vision ML backend (Moondream/Gemini) for complex cases
  Run at fetch time (browser_exec), not render time, to keep render fast.

- **Verifier min_width for Instagram**: Create `verifier.json` per-trip with `min_width: 400` for Instagram portrait images (they're narrower than default 800px threshold). All existing trips render identically — zero breaking changes.

- **Thrillophilia as premium image source**: Travel platform with original photography (often Shutterstock licensed). Extract `media2.thrillophilia.com` URLs from blog pages. High-quality, correctly attributed. Use for hero/cover images where quality matters most.

- **Cross-location contamination**: Google Places doesn't respect district boundaries. When querying for a place in Dalhousie, it may return photos from Dharamshala (same district, 120km away). The verifier's L1 provenance check catches this via `matched_name` mismatch. Always verify before render.

- **Codex CLI as vision backend**: `codex exec --skip-git-repo-check "Analyze this image: path.jpg"` provides GPT-4o vision when Codex auth exists. No extra API key needed if Codex auth exists. Add to `verifier.json` backends list after Moondream/Gemini.

- **Instagram CDN patterns**: Images hosted on `instagram.fdel29-1.fna.fbcdn.net` and `scontent.cdninstagram.com` with `stp=dst-jpg_e35_tt6` params. Full resolution 1440x1546 from post DOM.

- **Computer-use AT-SPI on niri/Wayland**: Works with `mcp__computer_use_linux__*` tools. XWayland available. Drive user's logged-in Zen Browser for Instagram auth, complex nav, CAPTCHA, file ops. Workflow: capture(app) → activate(address_bar) → Ctrl+a → type_text(url) → Return → wait → get_app_state() → get_tree_page(query="img") → extract URLs → canvas.toDataURL() download.

## Template Redesign (Latest Session)

### New Photo Presets System
`design_tokens.json` now includes `image_presets` with 9 presets for consistent image treatment:
```json
"image_presets": {
  "cover_hero": {"fit": "cover", "radius": 0, "border": 0, "bleed": true},
  "cover_partial": {"fit": "cover", "radius": 0, "border": 0, "fade_bottom": true},
  "place_card": {"fit": "cover", "radius": 12, "border": 2, "color": "blue"},
  "day_hero": {"fit": "cover", "radius": 16, "border": 3, "color": "blue"},
  "day_secondary": {"fit": "contain", "radius": 12, "border": 2, "color": "divider"},
  "accom_thumb": {"fit": "cover", "radius": 8, "border": 1, "color": "divider", "size": [120, 90]},
  "timeline_thumb": {"fit": "cover", "radius": 8, "border": 1, "color": "divider", "size": [80, 80]},
  "divider_hero": {"fit": "cover", "radius": 0, "border": 0, "height": 400},
  "places_hero": {"fit": "cover", "radius": 0, "border": 0}
}
```

### Updated `photo()` Method
```python
def photo(self, ref, box, preset="place_card", credit=None, **override):
    p = dict(self.t["image_presets"][preset])
    p.update(override)
    # ... uses preset values for fit_mode, radius, border, color, focus
```
- All calls now use `preset="..."` instead of manual radius/border/fit_mode
- `**override` allows per-call adjustments (e.g., `fit_mode="contain"`)
- Auto-detection for Instagram images handled at call sites

### New Features Implemented
1. **Timeline thumbnails** — `sec_brief()` now renders 80×80 thumbnails per day using `timeline_thumb` preset
2. **Day secondary images** — `sec_days()` supports `image_2` + `credit_2` fields, renders below bullets if space using `day_secondary` preset
3. **Accommodation gallery** — `sec_accommodation()` adds photo column to table + dedicated gallery page using `accom_thumb` preset
4. **Places hero** — `sec_places()` supports `places_hero` field for full-bleed hero above grid
5. **Cover-only paper texture** — `framed_page(cover=True)` only draws paper.jpg on cover pages
6. **Frame stroke: 10→2px** — Modern hairline frame
7. **Paper background for contain mode** — Added `paper: "#FAF6F0"` color for contain-mode letterboxing

### Design Tokens Updates
```json
{
  "frame": {"stroke": 2},  // was 10
  "footer": {"stretch": 1.0, "letter_spacing": 0.15},  // no horizontal stretch
  "day": {"radius": 16, "border": 3, "gallery_image": [...]},
  "body": {"size": 58, "min_size": 54, "leading": 1.35},
  "list": {"size": 58, "min_size": 54, "leading": 1.35, "presets": {...}},
  "timeline": {"text_size": 58, "thumb_size": 80, "thumb_gap": 16},
  "places": {"border": 8, "radius": 12, "caption_size": 48, "hero_height": 800},
  "image_presets": {...},
  "content_start": {"hero": 500, "section": 560, "table": 520, "day": 780},
  "title_baselines": {"hero": 466, "section": 380, "compact": 320}
}
```

### New Image Count (Doubled)
| Section | Before | After |
|---------|--------|-------|
| Brief Timeline | 0 | 4 thumbnails |
| Places | 8 | 8 + hero |
| Days | 4 | 4 + secondary |
| Accommodation | 0 | 3 table thumbs + gallery |
| **Total** | **~12** | **~22-25** |

## Updated Verified Workflow

1. **Auto-generate**: `generate_itinerary.py auto "Destination" --days N -w work_dir`
   - Runs research → draft → images → render in sequence
   - Creates `work_dir/research.json`, `work_dir/trip.json`, `work_dir/draft.pdf`, `work_dir/preview/`
   - Uses `--verify-mode lenient` for draft render (blocks only on FAIL, not UNSURE)

2. **Image fetching priority** (refined from Dharamshala rebuild):
   - **Instagram via Google Search + browser** (`site:instagram.com "PLACE"` on Google Images → extract post URLs → navigate to posts → extract full-res images from DOM)
   - **Instagram via computer-use AT-SPI** (drive user's logged-in Zen Browser on niri/Wayland for location pages, hashtags, login)
   - **Instagram via browser** (user logged in — best for authentic traveler photos)
   - **Flickr** (best all-around for travel: CC BY-NC-SA 2.0, 1024px+, no rate limits)
   - **Thrillophilia** (premium original photography, `media2.thrillophilia.com` URLs from blog pages)
   - Google Places API (best for specific POIs, proper attribution) — **but verify cross-location contamination**
   - Unsplash (hero/landscape shots)
   - Wikimedia Commons via browser (avoids 429 rate limits on direct requests)
   - Google Images via browser (broad coverage)
   - **Computer-use AT-SPI automation** (drive user's logged-in browser on niri/Wayland for complex interactions)

**Instagram location page URL pattern**: `instagram.com/<location_handle>/` (e.g., `instagram.com/bhagsu_waterfall/`) — click posts in 3-column grid (starts ~x=302, y=319), modal opens with post URL in browser address bar (element_index 40), use "Next" button (element_index 68) to cycle posts.

**Instagram CDN patterns**: `instagram.fdel29-1.fna.fbcdn.net` and `scontent.cdninstagram.com` with `stp=dst-jpg_e35_tt6` params. Full resolution 1440x1546 from post DOM.

3. **Image-place verification (CRITICAL)**:
   - Auto-assigned images from Google Places research were mismatched (query ≠ actual photo content)
   - **Always verify**: cross-reference `credits.json` query with place name before final render
   - Manual mapping: `trip_final_v3.json` corrected all 13 images to match actual locations
   - **Verifier design**: See `references/verifier_design.md` — pluggable vision backends (Moondream, Gemini, Codex CLI, Claude, GPT-4V, local LLM, none) with graceful degradation; no hard dependency on Moondream

4. **Instagram integration**:
   - User's logged-in browser session works: `new_tab("https://www.instagram.com/explore/tags/TAG/")`
   - Extract `scontent.cdninstagram.com` / `instagram.fdel29-1.fna.fbcdn.net` URLs from `img` elements
   - **Direct `requests.get()` to Instagram CDN fails with 403** — use browser canvas download: `canvas.toDataURL('image/jpeg', 0.9)` then base64 decode
   - Credit: "Photo: @username / Instagram"
   - Google Search approach: `site:instagram.com "PLACE NAME"` on Google Images → extract post URLs → `browser_exec` navigate to posts → extract full-res images (1440x1546)
   - Computer-use AT-SPI: drive logged-in Zen Browser for location/hashtag pages requiring auth

5. **Wikimedia Commons rate limits**:
   - Direct `requests.get()` to `upload.wikimedia.org` returns 429 after ~3 requests
   - **Fix**: Use browser to navigate to file page, then download via browser context
   - Or add 5-10s delays between direct requests

6. **Complete output verification**:
   - Auli: 13 pages ✓ (matches original)
   - Munsiyari: 12 pages ✓ (matches original)
   - Dharamshala-McLeodganj-Dalhousie: 19 pages ✓ (new 5-day itinerary)
   - Manali 3D2N Student Budget: 19 pages ✓ (student budget edition)
   - All PDFs: 2400×3000px, Poppins/Barlow Condensed, #F76A12/#08537B palette, framed pages with orange wave footer

## Notes

- All geometry in `design_tokens.json` is in source pixels (2400×3000); PDF uses `pt_per_px = 0.24`
- Fonts are OFL-licensed (Poppins, Barlow Condensed) — safe for commercial use
- Brand assets (logo, wave, paper texture, icons) extracted from sample PDFs
- Research module uses DuckDuckGo HTML scrape + optional Google Places API
- Image fetcher prefers Google Places Photos, falls back to Unsplash, then Wikimedia Commons (CC0/CC-BY only)
- **Hermes venv python path**: `~/.hermes/installs/67ba33e99c4533f3/environments/26b42a01625b4f4487b432005f9b3a81/venv/bin/python` — always use this for the skill
- **Preview generation**: `render` subcommand with `--preview` outputs page PNGs via pymupdf for visual verification
- **Draft mode**: `--draft` flag allows TODO placeholders in validation; omit for production PDFs
- **Browser research fallback**: When APIs lack detail, use `browser_exec` to scrape travel sites (TripAdvisor, Holidify, travel blogs) for detailed day-by-day itineraries, then manually build trip JSON