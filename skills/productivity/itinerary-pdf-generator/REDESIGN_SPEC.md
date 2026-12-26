# Template Redesign Plan — Manali Student Budget Itinerary

## Current State Analysis

### Issues Identified (Vision Confirmed)
1. **Aspect Ratio Distortion**: `ImageOps.fit()` forces all images into fixed 4:3 boxes, distorting portrait Instagram (4:5) and variable Flickr images
2. **UI Artifacts**: Instagram story text overlays, location stickers (`📍 Vanvihar, Bhopal`), cut-off text at frame edges
3. **Wrong Images**: Hidimba shows Kedarnath, Van Vihar shows Bhopal (1000km away)
4. **Rigid Layout**: Fixed 2×3 grid in `design_tokens.json` doesn't accommodate variable aspect ratios
5. **No Visual Breathing Room**: Tight grids, no white space, no visual hierarchy

### Current Image Pipeline
```
Instagram/Flickr → browser_exec → download → photo() → ImageOps.fit(cover-crop) → fixed box
```

---

## Proposed Redesign

### Phase 1: Image Handling Overhaul

#### 1.1 Change Cover-Crop to Fit-Inside
**File**: `itinerary_generator.py` → `photo()` method (lines 91-120)

```python
# CURRENT (lines 101-107):
with Image.open(path) as im:
    im = ImageOps.exif_transpose(im).convert("RGB")
    im = ImageOps.fit(im, (int(w), int(h)), Image.LANCZOS, centering=tuple(focus))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)

# PROPOSED:
with Image.open(path) as im:
    im = ImageOps.exif_transpose(im).convert("RGB")
    # Fit inside box, preserve aspect ratio, center with letterbox/pillarbox
    im.thumbnail((int(w), int(h)), Image.LANCZOS)
    # Create canvas of box size, paste centered
    canvas = Image.new("RGB", (int(w), int(h)), (250, 245, 235))  # paper color
    cx = (int(w) - im.width) // 2
    cy = (int(h) - im.height) // 2
    canvas.paste(im, (cx, cy))
    buf = io.BytesIO()
    canvas.save(buf, "JPEG", quality=90)
```

#### 1.2 Add Image Pre-processing
**New module**: `scripts/image_preprocessor.py`
- Detect Instagram UI artifacts (text overlays, stickers) via edge detection
- Auto-crop to content area
- Remove location pins, timestamps, story UI
- Smart focal point detection for centering

#### 1.3 Aspect Ratio Metadata
Add to `credits.json`:
```json
{
  "aspect_ratio": 0.8,
  "original_width": 1080,
  "original_height": 1350,
  "processed": true
}
```

---

### Phase 2: Flexible Layout System

#### 2.1 Dynamic Places Layout
**File**: `design_tokens.json` → `places.layouts`

Replace fixed coordinate boxes with **layout engine** that:
- Takes list of images with aspect ratios
- Calculates optimal grid (CSS Grid-like)
- Outputs box coordinates per image

```json
"places": {
  "layouts": "auto",  // signals dynamic layout
  "grid": {
    "columns": 2,
    "gap": 40,
    "min_card_height": 300,
    "max_card_height": 600
  }
}
```

#### 2.2 Layout Engine Logic (new `layout_engine.py`)
```python
def compute_places_layout(images, page_width, columns=2, gap=40, margins=40):
    """
    images: [{'path': ..., 'aspect_ratio': 0.8, 'credit': ...}, ...]
    Returns: [{'box': [x0, y0, x1, y1], 'image': ...}, ...]
    """
    # 1. Group by similar aspect ratios
    # 2. Calculate row heights to fill page
    # 3. Allow variable row heights
    # 4. Handle orphan images (last row: 1 col full-width or 2 col)
```

#### 2.3 Day Page Image Flexibility
**Current**: Fixed boxes `[217, 663, 2128, 1389]` (landscape only)
**Proposed**: 
- Auto-detect image aspect ratio
- Portrait → left column, text right (magazine style)
- Landscape → full width above text
- Square → centered with generous margins

---

### Phase 3: Visual Design Modernization

#### 3.1 Typography Hierarchy
| Element | Current | Proposed |
|---------|---------|----------|
| Destination title | 54pt semibold blue | 64pt semibold blue + orange accent line |
| Credit | 22pt timeline | 20pt regular gray, smaller |
| Body text | 58pt | 54pt, looser leading (1.35) |
| Section title | 146pt | 160pt with stretch, more dramatic |

#### 3.2 Color & Accent System
- **Primary**: `#F76A12` (orange) — keep
- **Secondary**: `#08537B` (blue) — keep  
- **Accent**: `#F76A12` at 15% opacity for subtle backgrounds
- **Paper**: `#FAF6F0` (warmer off-white)
- **Ink**: `#1A1A1A` (softer than pure black)

#### 3.3 Layout Patterns (Inspired by Behance Luxury Travel)

**Places Page Options:**
```
Option A: Masonry Grid (Pinterest-style)
┌─────────┬─────────┐
│  Tall   │  Short  │
│  (4:5)  │ (16:9)  │
├─────────┼─────────┤
│  Short  │  Tall   │
│ (16:9)  │ (4:5)   │
└─────────┴─────────┘

Option B: Hero + Gallery
┌───────────────────┐
│     HERO (16:9)   │  ← Key destination
├─────────┬─────────┤
│  Card   │  Card   │
└─────────┴─────────┘

Option C: Editorial Spread
┌─────────┬─────────────────┐
│  Card   │     TEXT        │
│ (4:5)   │   (description) │
├─────────┼─────────────────┤
│  Card   │     Card        │
└─────────┴─────────────────┘
```

**Day Page Options:**
```
Landscape image:
┌─────────────────────────┐
│        IMAGE (16:9)     │
├─────────────────────────┤
│  Day 2: SOLANG VALLEY   │
│  • Bullet 1             │
│  • Bullet 2             │
└─────────────────────────┘

Portrait image:
┌──────────┬────────────────┐
│  IMAGE   │  Day 2: ...    │
│  (4:5)   │  • Bullet 1    │
│          │  • Bullet 2    │
└──────────┴────────────────┘
```

#### 3.4 White Space & Breathing Room
- Increase margins: 40 → 80px
- Increase card gaps: 40 → 60px  
- Section title padding: more space above/below
- Footer: more dramatic curve, larger brand name

---

### Phase 4: Template Configuration

#### 4.1 Brand Configuration
**File**: `assets/brands/trekshrek/brand.json`
```json
{
  "name": "TREK SHREK",
  "logo": "logo.png",
  "colors": {...},
  "templates": {
    "cover": "badge",
    "places": "masonry",
    "days": "adaptive",
    "brief": "timeline",
    "tables": "clean"
  },
  "layout": {
    "margins": 80,
    "card_gap": 60,
    "section_gap": 120
  }
}
```

#### 4.2 Per-Itinerary Override
Allow `trip.json` to specify:
```json
{
  "template_overrides": {
    "places_layout": "masonry",
    "day_image_style": "adaptive",
    "white_space": "generous"
  }
}
```

---

## Implementation Order

| Step | Task | Files | Est. Time |
|------|------|-------|-----------|
| 1 | Create design spec document | `REDESIGN_SPEC.md` | 30 min |
| 2 | Fix `photo()` to fit-inside | `itinerary_generator.py` | 1 hr |
| 3 | Add image pre-processor | `image_preprocessor.py` | 2 hr |
| 4 | Build layout engine | `layout_engine.py` | 3 hr |
| 5 | Update design_tokens.json | `design_tokens.json` | 1 hr |
| 6 | Refactor places/day sections | `itinerary_generator.py` | 4 hr |
| 7 | Visual polish (typography, colors) | `itinerary_generator.py` | 2 hr |
| 8 | Test with Manali + Dharamshala | `generate_itinerary.py` | 2 hr |
| **Total** | | | **~15.5 hr** |

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Layout engine produces bad grids | Fallback to current fixed boxes |
| fit-inside leaves too much whitespace | Add subtle paper-texture background |
| Breaking existing itineraries | Version templates, support both |
| Performance (dynamic layout) | Cache computed layouts |

---

## Questions for Review

1. **Keep Trek Shrek brand identity exactly?** (colors, fonts, wave footer, frame) → Yes/No
2. **Masonry vs Hero+Gallery for places?** → Preference?
3. **How aggressive on white space?** Current margins 40px → propose 80px
4. **Image credit styling?** Currently bottom-right on image → move below card?
5. **Backward compatibility?** Must old `trip.json` work without changes?

---

## Deliverables

1. **Updated `itinerary_generator.py`** with fit-inside, adaptive layouts
2. **New `layout_engine.py`** for dynamic places/day grids
3. **New `image_preprocessor.py`** for artifact removal
4. **Updated `design_tokens.json`** with flexible layout config
5. **Updated `brand.json`** with template options
6. **Regenerated PDFs** for Manali + Dharamshala as proof