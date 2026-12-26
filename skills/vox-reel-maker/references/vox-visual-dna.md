# Vox Visual DNA — Extracted from Reference Analysis

## Font
- **Primary:** [Extract exact font from your references — e.g., "Vox uses custom Gotham variant" or "BBC Reith Sans"]
- **Fallback:** Editorial sans-serif (Gotham, Inter, Helvetica Neue) — NO AI-default fonts (they cheapen the look)
- **Hierarchy:** Bold headlines (60-80pt), Regular body (24-32pt), Small caps for labels (18pt)

## Color Palette
| Role | Hex | Usage |
|------|-----|-------|
| Paper white | #F5F0E8 | Background base |
| Ink black | #1A1A1A | Primary text, linework |
| Editorial red | #C41E3A | Accent, highlights, key numbers |
| Muted blue | #3A5B8C | Secondary accents, diagrams |
| Sepia tone | #8B7355 | Vintage photos, texture overlay |
| Paper grain | #E8E0D8 | Subtle texture layer |

**Rule:** Muted editorial tones only. No saturated "AI colors" (neon cyan, magenta, lime).

## Animation Timing
| Element | Duration | Easing |
|---------|----------|--------|
| Cut/transition | 0.15–0.25s | Sharp, snappy (cubic-bezier(0.4, 0, 0.2, 1)) |
| Text reveal | 0.3–0.5s | Staggered (0.05s per word/char) |
| Parallax layer shift | 0.5–1.0s | Continuous, subtle (sinusoidal) |
| Grain/noise loop | 2–3s | Seamless loop |
| Ken Burns (slow zoom) | 4–8s | Imperceptible (easeInOutQuad) |

**Vox principle:** Every movement has purpose. No floating, no unnecessary motion.

## Layer Stack (Bottom → Top)
```
1. BACKGROUND PAPER
   - Subtle paper texture (scanned, not procedural)
   - Solid muted color or faint pattern
   - Static or imperceptible Ken Burns

2. SUBJECT (Green-screen cutout)
   - Person/object on #00FF00
   - Cut out cleanly in post
   - Positioned with rule-of-thirds

3. FOREGROUND PROPS
   - Overlapping elements for depth
   - Slightly larger scale than subject
   - Move at 1.2x subject speed (parallax)

4. TEXT LAYER
   - Headlines: Bold, large, high contrast
   - Labels: Small caps, tracking +50
   - Captions: Safe zone (center 90%)
   - Animation: Staggered reveal, per-word timing

5. TEXTURE OVERLAY
   - Paper grain (scanned, 5-10% opacity)
   - Halftone dots (subtle, 3-5% opacity)
   - Scratches/dust (very subtle, animated)

6. GRAIN/FILM NOISE (Top)
   - Animated film grain loop
   - 2-3% opacity, monochrome
   - 2-3s seamless loop
```

## Parallax Speed Ratios
| Layer | Speed Multiplier |
|-------|------------------|
| Background | 0.8x |
| Subject | 1.0x (reference) |
| Foreground | 1.2x |
| Text | 1.0x (locked to subject) |
| Texture | 0.9x |
| Grain | 1.0x (full frame) |

## Composition Rules
- **Rule of thirds** for subject placement
- **Clear hierarchy:** One dominant element per scene
- **Negative space:** 30-40% of frame for text/breathing room
- **Editorial margins:** 10% safe zone all sides (15% for Instagram)

## Texture Sources
- Scan real paper (watercolor, newsprint, cardstock)
- Halftone: Photoshop Filter → Pixelate → Color Halftone
- Grain: FilmConvert or scanned 16mm grain plate
- **Never** use procedural noise — it looks synthetic

## Reference Analysis Checklist
When analyzing a Vox reel frame-by-frame (every 0.25s):
- [ ] Font identified and matched
- [ ] Color palette extracted (5-6 colors max)
- [ ] Transition types cataloged (cut, push, zoom, fade)
- [ ] Layer count per scene noted
- [ ] Parallax speeds measured
- [ ] Text animation style documented
- [ ] Grain/texture behavior noted
- [ ] Audio-visual sync points marked