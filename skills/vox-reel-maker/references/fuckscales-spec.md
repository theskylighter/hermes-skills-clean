# @fuckscales Opus 5.5 Hand-Inked History Shorts — Detailed Spec

**Source:** @fuckscales X post (8M views / 12 shorts)
**Model:** Opus 5.5 in Claude Code
**Style:** Hand-inked cartoon cel (vertical 1080×1920)

---

## Core Philosophy
- Zero AI image/video generators
- Every character, prop, set drawn in code (SVG → rasterize → FFmpeg)
- Original cast per story
- Historical caricatures OK; no living persons or copied characters

---

## 5 Intake Questions (Asked Together Upfront)

1. **Story?** — true event / legend / "what if" / topic → pitch 5 ideas
2. **Length?** — default 60–90s, or 10s test scene
3. **Voice?** — upload VO / record script / captions only
4. **SFX pack uploaded?**
5. **Reference frames uploaded?**

---

## 3 Approval Gates (Explicit Yes Required Each)

### Gate 1: Script + 3 Titles
- Present-tense hook → who/what/change/twist → landing line
- 3.5 words/sec (210 words/60s)
- Title formats: "He [did X] for [Y]" or "How [someone] [outcome]."

### Gate 2: Visual Design Sheet
- Cast, sets, locked palette

### Gate 3: Shot List + Contact Sheet
- One representative still per shot, in order

---

## Art Direction Spec

### INK
- 1080px wide, 3–5px dip-pen lines
- Pressure swell, tapered ends, slight wobble
- Warm sepia-black #170b08 main, translucent dark red #4d140a finest marks
- No thick uniform outlines

### COLOUR
- Lock 4–5 base colours: one blue (cobalt/periwinkle), one skin (hot pink/salmon/orange-red), one pale cream/lilac, 1–2 accents
- Flat fills
- Skin: 1 darker tone (cast shadows), 1 lighter (raised bone)

### CAST
- Silhouette + defining feature readable across room
- Varied builds: huge, thin, short
- Large lumpy heads, small centered features
- Age/weight in outline (jowls, folds, eye bags, wrinkles)
- Small hooded eyes, lilac whites, heavy upper lash line
- Facial hair = solid shape, barbed edges
- Extras = same ink treatment with fewer marks

### FACES & HANDS
- 5+ heads per lead: neutral, blink, anger, smug/joy, shock ± grief/fear
- Shock = lilac discs + pinprick pupils
- Anger = brows down, pupils shrink, nostrils flare
- Jaw drop moves chin, jowls, beard together
- Lip rim, dark mouth interior, tongue, individual teeth
- Gums visible in grin, smile readable around facial hair
- Hands: padded joints, knuckle bumps, crease ticks, short dark nails ending at fingertips
- Ring if it suits character

### TEXTURE
- Ticks, dots, dash rows
- Skin pores, stubble bristles, fur/knit directional patterns
- Actual plaid, florals, brocade scrolls, medallions on cloth
- Stone: broken course lines, branching cracks
- Wood: grain ticks, plank seams
- Avoid long hatching

### SETS & PROPS
- Sky/back/middle/foreground layers
- Split light/shadow = two flat tones, hard diagonal edges
- Night: salmon/pink light, cobalt shadow, pale moon + soft halo
- Day: pale blue sky, warm sunlit surfaces, blue-violet shadows
- Indoors: one warm shaft from window/doorway across cool room
- Single sparkle glint on lamp/coin/blade
- Defocus set behind close-ups
- Every noun in script gets a visual (letters, money, food, animals, weapons)

---

## Shots, Acting, Captions

### Shot Structure
- Break script into clauses → one shot per clause (subject, expression, body action, camera move)
- Rewrite any clause you cannot stage
- Cycle: close-up → wide → prop insert → reaction (no back-to-back repeats)
- Visible 2nd-character reaction in ≥25% of shots

### Timing
- Change picture ~every 2.3 seconds
- New action/beat roughly every second
- Movement in ≥95% of frames

### Camera Movement
- Pushes, drifts, parallax orbits, reveal punch-ins
- Avoid hard cuts
- Bridge location changes: 4–6 frame zoom-whip or blur-whip
- Clamp camera inside set
- Widen framing when gesture needs room
- Background motion: smoke, water, flags, birds, crowd

### Acting
- Snap pose changes in one frame, then settle with spring overshoot
- Calm = breathe and blink
- Smug = lift chin, cock head, silent chuckle
- Shock = throw head/torso back, hands off held objects
- Anger = raise fist, push head forward, heave chest
- Grief = lower head, let shoulders sink slowly
- Face change every 0.3–0.8s while visible
- Separate part per silhouette change

### Captions
- Bold rounded yellow #ffe21a + dark outline
- 1–3 words at a time, lower middle, clear of faces/hands
- Dim 3 frames → full brightness

---

## Build & Render Pipeline (Python-only, No AI Image Gen)

### 1. Generate SVG → rsvg-convert rasterise → Pillow/NumPy composite → FFmpeg encode
- Output: 1080×1920 @ 30fps

### 2. Voiceover Timing
- Time every word (Whisper or exact transcript)
- No VO: ~1.1s per caption chunk

### 3. One Ink Function
- Point list → filled variable-width polygon (Catmull–Rom, pressure modulation, tapered ends, wobble)
- **NEVER use SVG stroke**

### 4. Reusable Drawing Functions
- Ticks, dash rows, fur, cracks, masonry, scrolls, medallions, fingers, teeth, hooded eyes, jaw-drop
- Jitter polygon edges for hand-cut feel
- Reseed each body part with fixed seed for stable stationary details

### 5. Rig Leads as Jointed Cut-Outs
- Body, arms, collar/shoulders, expression heads, hands, silhouette poses
- Render each at 2× on transparent layer with pivot + padding
- Extras = single drawing + breathing bob

### 6. Per Frame Rendering
- Pose joints → combine transforms + camera matrix → draw each layer at output size with one affine transform
- Depth layers at different rates for parallax

### 7. Post-Processing
- Soften ink ~1px → unsharp pass (radius 5, 60%) for pale rim
- Subtle drifting mottling
- Blur chroma > luminance, offset colour channels ~2px
- Gentle bloom, warmth, lifted deep-brown blacks, light vignette, fine luminance-only grain
- Burn crisp captions LAST

### 8. Encoding
- Each shot MP4 (libx264 CRF 17) with transition frames
- FFmpeg concat demuxer + stream copy
- Add final audio with video stream copied

### 9. SFX
- ~8 effects/10s
- Match event: whoosh/whip, sting/shock, hit/impact, chime/reveal
- Peak aligned to impact frame, under voice

---

## Final Check & Delivery

Watch encoded video. Check for:
- Shimmering ink
- Repeated silhouettes
- Cropped gestures
- Exposed set edges
- Obscured grins
- Drifting captions
- Mistimed sound

If references supplied: side-by-side pixel comparison + honest match % + visible differences.

Deliver MP4 + brief note on what came out weaker than planned.

---

## Why It Works
- 8M views / 12 shorts = ~667K avg
- Pure code pipeline = deterministic, editable, zero generative AI cost
- Opus 5.5 handles the complex drawing logic

---

*From @fuckscales X post — detailed prompt/skill specification*