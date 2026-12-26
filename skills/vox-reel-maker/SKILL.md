---
name: vox-reel-maker
version: 1.1
description: "Create Vox-style animated reels with Claude using the @naometzger workflow: reference study → layered scenes → green-screen cutouts → nano banana images → audio-first editing → project manager pattern"
author: Hermes Agent (based on @naometzger X.com article)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [motion-graphics, vox-style, reels, explainer-video, claude-code, fable, opus]
    category: creative
    related_skills: [claude-remotion-skill, anything2explainer, video-talkcraft]
---

## When to Use

- Creating **Vox-style short-form reels** (Instagram Reels, TikTok, YouTube Shorts) with layered collage aesthetic
- Building **explainer videos** with audio-first editing and layered parallax scenes
- Producing **hand-inked history shorts** (Opus 5.5, zero AI image gen, pure code pipeline)
- Making **UGC-style talking-head videos** with consistent AI creator face (free tools only)
- Building **faceless channel automation** with Remotion/GSAP/Three.js + ComfyUI assets
- Need **audio-first workflow** where cuts land perfectly on words/beats
- Want **deterministic, editable motion graphics** — pure code, no generative video models

**Do NOT use for:**
- Long-form documentaries (>5 min) — use anything2explainer
- Real-time interactive animations — use GSAP/Three.js directly
- 3D character animation — use Blender MCP + Three.js

---

# Vox Reel Maker — @naometzger Workflow Skill

**Source:** [@naometzger X.com article](https://x.com/naometzger/status/SNOWFLAKE_ID_PLACEHOLDER) — 154K views on last 2 reels, 600+ "how??" comments

**Tools:** Opus (primary), Fable (research-heavy), nano banana API (images), Manuscripter (paid accelerator)

---

## 🎯 What This Skill Produces

- **Vox-style short-form reels** (Instagram Reels, TikTok, YouTube Shorts)
- **Layered collage aesthetic**: background + subject + foreground + text + texture + grain
- **Audio-first editing**: cuts land perfectly on beats/words
- **Clean green-screen cutouts** for paper-collage look
- **Instagram safe-zone captions**

---

## 📋 The 10-Step Workflow

### Step 1: Study Your References First
```
Feed tutorials → "what have you learned you can actually use?"
Feed reference reels → analyze frame every 0.25s
Extract: font, color palette, animation timing, layer structure, grain/texture style
```
**Pro tip:** Check YouTube descriptions for shared After Effects project files — Claude can read AE files without opening After Effects.

### Step 2: Pick Your Own Story
**Rule:** Don't let AI pick the topic. You provide the story angle; AI executes the visual language.

### Step 3: Feed Real Sources → Fact-Check
- Primary sources: BBC articles, FBI documents, podcasts, academic papers
- Research agent (Fable excels here)
- Cross-check with Grok bot or independent verification

### Step 4: Use a 'Project Manager' Pattern
**Problem:** Single chat maxes out, loses context, ignores references.
**Solution:** Two-chat architecture:
- **Chat 1 (Project Manager):** You ↔ PM. PM tracks reference compliance, plans tasks, batches feedback.
- **Chat 2 (Builder):** PM ↔ Builder. Builder only receives clear, scoped tasks from PM.

### Step 5: Audio Before Visuals
**Why:** Cuts land perfectly on words/beats.
- Generate/record narration FIRST
- Get word-level timestamps (WhisperX, FireRed ASR, or manual)
- Build visual timeline AROUND audio

### Step 6: Plan Scenes in Layers
**Vox layer stack (bottom → top):**
1. Background (paper texture, solid color, subtle pattern)
2. Subject (main character/object — green screen cutout)
3. Foreground elements (props, overlays)
4. Text (headlines, labels, captions)
5. Texture overlay (paper grain, halftone dots)
6. Grain/film noise (subtle, animated)

**Parallax rule:** Each layer moves at slightly different speeds → depth illusion.

**Pro editors use 30–60 images per short.** Ask Claude for scene list → storyboard (one rough frame per scene).

### Step 7: Make the Images
- **Green screen rule:** Every person/object on **flat solid green background** (#00FF00) for clean cutouts
- Use **nano banana API** (Flux) — ~$0.11/image, $5 credit = ~45 images
- Claude writes prompts from references
- Batch generate in Claude Code

### Step 8: Start from Good, Not Perfect
- **First render: LOW QUALITY** (minutes, not 30+ mins)
- If you like a version: "Keep this version, only change [specific notes]"
- **Avoid:** Asking for changes that trigger full rebuilds (caused 9 versions in author's first reel)

### Step 9: Send All Notes at Once
- Watch full render, pause when something looks off
- **No timestamps needed** — just describe what you see
- **Batch all fixes in ONE message** → PM chat (not builder chat)
- PM converts notes → clear steps for builder
- Stuck on one scene? Screenshot it + reference → "What's different? What's missing?"

### Step 10: Render Final
- When all notes fixed → full quality render
- **Instagram safe zone:** Ask for captions/text in safe zone (center 90%)

---

## 🤖 Model Selection: Opus vs Fable

| Model | Best For | Usage Impact |
|-------|----------|--------------|
| **Opus** | Following steps precisely, building, editing | Low (5hr plan barely dented) |
| **Fable** | Research, reading references, complex analysis | High (35% weekly usage for 1 reel) |

**Strategy:** Start with Opus. Get flow down. Switch to Fable for research-heavy reels.

---

## 💰 Cost Breakdown (Author's Numbers)

| Item | Cost |
|------|------|
| Claude Code plan | $100/mo (5hr usage) |
| Nano banana images | ~$0.11 each (30 images ≈ $3) |
| Opus reel (Beethoven) | <5% of 5hr usage |
| Fable reel (Binance) | 35% of weekly usage, full day |
| Manuscripter (paid skill) | Accelerates — black/white look ready, color coming |

---

## 🎨 Vox Visual DNA (Extracted from References)

**Font:** Find the EXACT font in references — AI fonts cheapen the look
**Color palette:** Muted editorial tones, not saturated "AI colors"
**Animation:** Snappy, purposeful, not floaty
**Texture:** Paper grain + halftone dots + subtle film noise
**Composition:** Editorial layout principles (rule of thirds, clear hierarchy)

---

## 🔧 Required Tools & Setup

```bash
# Core
claude-code (Opus + Fable access)
ffmpeg (rendering)

# Image generation
nano banana API key (Flux) — load $5 credit

# Audio timing
whisperX or FireRed ASR (local CPU) for word-level timestamps

# Optional accelerator
manuscripter skill (naomimetzger.com/manuscripter)
```

---

## 📝 PM/Builder Prompt Templates

### Chat 1: Project Manager Prompt
```
You are the Project Manager for a Vox-style reel production.
Your job: track reference compliance, plan tasks, batch user feedback, 
delegate clear scoped tasks to the Builder (Chat 2).

References: [attach reference analysis doc]
Story: [user provides]
Audio: [user provides narration + timestamps]

Workflow:
1. User gives feedback → you batch it → create task list for Builder
2. Builder returns render → you verify against references → report to user
3. Repeat until user approves final render

Never let Builder see raw user feedback — only your clean task list.
```

### Chat 2: Builder Prompt
```
You are the Builder for a Vox-style reel.
You receive ONLY clear, scoped tasks from the Project Manager (Chat 1).
You have access to: reference analysis, storyboard, audio timestamps, 
generated images (green screen), Vox visual DNA doc.

Your output: Remotion/After Effects composition code or render instructions.
You do NOT decide creative direction — only execute PM's tasks.
```

---

## ⚡ Quick-Start Checklist

- [ ] Collect 3–5 Vox reference reels + 1–2 tutorials
- [ ] Run reference analysis (font, palette, timing, layers)
- [ ] Write your story/script (you, not AI)
- [ ] Gather primary sources (BBC, docs, podcasts)
- [ ] Record/generate narration → get word-level timestamps
- [ ] Set up PM + Builder chats (or use Manuscripter)
- [ ] Storyboard: list scenes → rough frame per scene
- [ ] Generate images (green screen, nano banana)
- [ ] Low-quality render v1 → review → batch notes → PM
- [ ] Iterate (v2, v3...) until approved
- [ ] Full-quality render + Instagram safe zone captions

---

## 🚨 Common Mistakes to Avoid

| Mistake | Fix |
|---------|-----|
| Letting AI pick story | You provide the angle |
| Skipping reference frame-by-frame analysis | Analyze every 0.25s |
| Visuals before audio | Audio FIRST, always |
| Flat single-layer images | 6-layer stack with parallax |
| Sending feedback one-by-one | Batch all notes per round |
| Asking for changes that trigger full rebuild | "Keep this version, only change X" |
| Using AI-default fonts | Extract exact font from references |
| Ignoring Instagram safe zones | Request safe-zone captions in final render |
| Using Fable for everything | Opus for building, Fable for research |

---

## 🔄 Alternative Workflows & Techniques

### @tuanle Viral Content Strategy — 3-Layer Framework
**Source:** @tuanle X post (Dec 2026) | **Video:** "The Art of Going Viral (Without Being Creative)" | **Core Thesis:** Most viral videos aren't original. Creativity is a trap. The algorithm pushes familiarity. You need observation, not invention.

**The 3 Layers of Viral Content:**

| Layer | Description | Key Rule |
|-------|-------------|-----------|
| **Topic** | What people already care about | Pick proven topics |
| **Format** | Proven structure (tour, reaction, listicle, Q&A) | Copy the structure |
| **Hook** | Audience-first opening | Address viewer's pain, not your product |

**Copy-Adapt Framework:**
1. **Find** viral formats in your niche
2. **Drop** into your brand (keep format, change subject)
3. **Hook** for audience ("How much do you pay for rent?" not "Our office is great")

**Case Studies:**
- **"Hey Chef" Restaurant** → copied street interview format → 200 views → millions
- **Buldak (Spicy Noodles)** → dropped copied food challenge formats into brand
- **Stan (Finance App)** → "How much do you pay for rent?" office tour format

**Key Mindset Shift:**
> **Social media = community building, not broadcasting**

- Cleaning company → posts hacks → builds trust → gets hired
- Dentist → explains myths → shows behind-scenes → patients book

**Application to Your Pipeline:**
| Your Work | Apply This |
|-----------|------------|
| Motion graphics explainers | Hook: "Why your [tool] is slow" vs "Our new feature" |
| Faceless/stickman videos | Format: "How X works in 60s" + counter-intuitive hook |
| UGC-style AI creator | Format: "I tried X for 7 days" + "Stop doing [mistake]" |

---

### DamianoNotes Viral Format — 4-Act Structure (36M+ views)
**Source:** @DamianoNotes X post (Dec 2026) | **Video:** 36M+ views in first days | **Format:** 3D satellite/globe data visualization, cinematic thermal heat maps

**4-Act Structure (77 seconds):**

| Act | Time | Technique | Key Frame |
|-----|------|-----------|-----------|
| **1. Hook** | 0:00–0:12 | "Just imagine" + macro satellite + curiosity gap | Frame 1: Americas satellite + "Just imagine" |
| **2. Mechanism** | 0:12–0:40 | Visual metaphors (thermometers, particle streaks) + data viz | Frame 50: Thermometers +1.0°, +0.3° |
| **3. Consequence** | 0:40–1:05 | Hyper-specific stats + universal symbols (red X) | Frame 84: "39,106,628 people" + red crop X |
| **4. Climax** | 1:05–1:17 | Future date + apocalyptic visual + open loop | Frame 154: "2027" + "ever recorded" |

**Visual Language Rules Extracted:**
| Rule | Implementation |
|------|----------------|
| **Single accent color** | Navy base + electric orange heat |
| **Universal icons > charts** | 3D thermometer, red prohibition signs |
| **Particle streaks for motion** | Wind/current flow visualization |
| **Open-loop captions** | "Just imagine", "ever recorded" |
| **Hyper-specific stats** | "39,106,628" not "39 million" |
| **Ominous lighting** | Single dramatic top-down flare |

**Caption Strategy:**
| Position | Timing | Purpose |
|----------|--------|---------|
| **Lower third** | Continuous | Auto-generated subtitles matching narration |
| **Center** | Key moments only | Shock statistics ("39,106,628") |
| **Open loop** | End of segments | "Just imagine", "ever recorded" |

**Replication Checklist:**
- [ ] Pick a "What If" climate/geopolitical topic
- [ ] Find hyper-specific statistic (e.g., "39,106,628 people")
- [ ] Identify universal symbols (thermometer, red X, calendar)
- [ ] Write 4-act script with open-loop captions
- [ ] Base: 3D globe/satellite (Blender/Google Earth Studio/After Effects GEOlayers)
- [ ] Accent color: Single electric hue (orange/red/purple)
- [ ] Icons: 3D thermometer, prohibition signs, particle streaks
- [ ] Lighting: Single dramatic top-down source
- [ ] Text: White bold sans-serif, lower third, synced to narration
- [ ] Auto-captions synced to narration (WhisperX → caption sync)
- [ ] Beat-synced cuts (drop on key stat reveals)
- [ ] Open-loop final caption ("ever recorded", "just imagine")
- [ ] Export: 720×1280, 30fps, H.264, <60 seconds for Shorts

---

### @0x_rody Motion Engineering — 4-Bot Team & Render Loop
**Source:** @0x_rody X article "Motion Engineering with Grok Bot: The Full Setup"

**Core Principle:** Motion is code. Bots can't drag keyframes in After Effects, but they can write `render(t)` — a pure function that draws any frame for time `t`. Deterministic, version-controllable, diffable.

**The 4-Bot Team (Files, Not Chat):**

| Bot | Job | Handoff |
|-----|-----|---------|
| **Director** | Creative direction, shot planning | Writes `shots.md` |
| **Animator** | Writes scene code (HTML/JS, `render(t)`) | Reads `shots.md` → writes `/scenes/*.html` |
| **Renderer** | Headless Chrome → FFmpeg | Reads `/scenes/` → outputs MP4 |
| **Modeler** | Blender headless for 3D | Scripts → PNG sequences → fed to Animator |

**Communication:** They hand work through **files**, not chat. Director writes `shots.md`, Animator reads it, Renderer reads `/scenes`. Nobody forwards a whole chat.

**The `render(t)` Contract:**
```javascript
// Every scene exposes ONE function — pure, deterministic
function render(t) {
  // Compute every value from t — NO CSS transitions
  // No browser-clock animations; everything derived from t
  return { /* frame data */ };
}
```

**Why this matters:**
- `render(7.4)` returns identical frame every time → deterministic
- Jump to any second, check it, re-render one scene
- Change one number → new cut
- No CSS transitions (they run on browser clock, break on frame jumps)

**Helper Function (Shared Across Scenes):**
```javascript
// between(t, start, end) → 0 before, 1 after, smooth ramp inside
function between(t, start, end) {
  if (t <= start) return 0;
  if (t >= end) return 1;
  return smoothstep((t - start) / (end - start));
}
// Most scenes = stack of between() calls
```

**Beat Detection & Music Sync:**
1. **Renderer analyzes audio first** — finds the drop (biggest jump in loudness)
2. **Writes drop time into `shots.md`**
3. **Director moves main cut to that exact second**
4. **Music gets trimmed** so drop lands exactly on cut
> "A cut half a second off the drop looks like a mistake."

**3D with Blender (Modeler Bot):**
```python
# Modeler runs Blender headless on cloud computer
import bpy
bpy.context.scene.render.filepath = "/output/frame_####.png"
bpy.ops.render.render(animation=True)
# PNG frames → fed back to Animator as image sequence
# 3D and HUD live in SAME render(t)
```
**Critical:** Renderer waits for image to decode before screenshot, otherwise blank frames appear.

**Pinning Graphics to Real Footage (OpenCV):**
1. **Animator uses OpenCV optical flow** → tracks hands/faces in footage
2. **Outputs `tracks.json`** with tracked points per frame
3. **`tracks.json` goes into the page**
4. **`render(t)` draws boxes/lines at tracked points for that frame**
> HUD videos track real hands and faces — labels stick to footage.

**Contact Sheet Review (Before Full Render):**
**Nobody renders 450 frames to find a typo.**
1. **Renderer grabs frames where most is happening** (key moments)
2. **Glues them into one contact sheet image**
3. **Human reviews ONE image** → says what's wrong
4. **Animator fixes** → only then full render starts
**Catches:** overlapping text, label off edge, panel that never fades in.

**Revision Economics:**
```
render_time = fps × seconds × time_per_frame
           = 30 × 15 × 0.15s
           = 67.5s per full render
Ten rounds of feedback = ~11 minutes of rendering
Single scene change = seconds (only that scene re-renders)
```

**Common Mistakes to Avoid:**
- CSS transitions instead of `t`-based computation
- Not waiting for 3D image decode before screenshot
- Hardcoding timing in chat instead of `shots.md`
- Full render to find a typo (use contact sheet)
- One bot doing everything (split into 4 specialists)

---

### @0xnicc0 18-Repo Video Editing Pipeline (Fable 5.2 / Opus 5.5)
**Source:** @0xnicc0 X post (Dec 2026, 26.9K views) | **18 repos** | **Pipeline:** Download → Cut → Reframe → Polish → Render → Post

**Core Philosophy:** "Never edit a video by hand again." Complete automated edit pipeline for Fable 5.2 and Opus 5.5 creators. Clips, captions, tracking, faces, voice, upscale — all automated.

**18 Tools by Pipeline Stage:**

| # | Stage | Tool | Repo | Purpose |
|---|-------|------|------|---------|
| **1** | **Download** | `yt-dlp` | `yt-dlp/yt-dlp` | Grab any video in full quality |
| **2** | **Cut** | `PySceneDetect` | `Breakthrough/PySceneDetect` | Finds every cut for you |
| **3** | **Cut** | `auto-editor` | `WyattBlue/auto-editor` | Deletes every boring second |
| **4** | **Cut** | `AI Shorts Generator` | `Anil-matcha/AI-Youtube-Shorts-Generator` | Finds the viral moment for you |
| **5** | **Captions** | `WhisperX` | `m-bain/whisperX` | Captions that hit every word |
| **6** | **Captions** | `faster-whisper` | `SYSTRAN/faster-whisper` | Transcripts 4x faster |
| **7** | **Tracking** | `MediaPipe` | `google-ai-edge/mediapipe` | Keeps the face in frame, always |
| **8** | **Tracking** | `Ultralytics YOLO` | `ultralytics/ultralytics` | Follows every person on screen |
| **9** | **Tracking** | `SAM 2` | `facebookresearch/sam2` | Cut out anyone in one click |
| **10** | **Polish** | `ProPainter` | `sczhou/ProPainter` | Erase anything from the shot |
| **11** | **Polish** | `CodeFormer` | `sczhou/CodeFormer` | Blurry faces, sharp again |
| **12** | **Upscale** | `Real-ESRGAN` | `xinntao/Real-ESRGAN` | Any frame, upscaled to 4K |
| **13** | **Upscale** | `RIFE` | `hzwer/ECCV2022-RIFE` | Smooth 120fps slow-mo |
| **14** | **Voice** | `Demucs` | `facebookresearch/demucs` | Voice and music, split apart |
| **15** | **Voice** | `DeepFilterNet` | `Rikorose/DeepFilterNet` | Studio voice from a noisy room |
| **16** | **Voice** | `Chatterbox` | `resemble-ai/chatterbox` | A voiceover from one line of text |
| **17** | **Render** | `OpenCut` | `OpenCut-app/OpenCut` | A free editor, no subscription |
| **18** | **Render** | `FFmpeg` | `FFmpeg/FFmpeg` | The final MP4, ready to post |

**Pipeline Flow:**
```
Download → Cut → Reframe → Polish → Render → Post
  │         │        │        │       │       │
  ▼         ▼        ▼        ▼       ▼       ▼
yt-dlp → PySceneDetect → SAM 2 → ProPainter → OpenCut → FFmpeg
        auto-editor    YOLO    CodeFormer   (editor)
        AI Shorts      MediaPipe Real-ESRGAN
        Generator      SAM 2   RIFE
        WhisperX       PySceneDemucs
        faster-whisper Detect DeepFilterNet
        MediaPipe      Chatterbox
        Ultralytics YOLO
```

**Key Insight:** "Download → cut → reframe → polish → render → post. Then check the guide below and never edit a video by hand again."

**Fable 5.2 Note (from @seeconvm reply):** "Fable 5.2 can make a film from one line. It just won't be your film. One line gets you Fable's taste. A director's brief gets you yours."

---

### stickman-video-director Dual Engine
**Two engines, one skill — choose per project:**

| | **A · Model Engine** | **B · Code Engine (FREE)** |
|---|---|---|
| **Runs on** | Video models (Google Flow, etc.) | Local code render — writes animation code, renders locally |
| **Cost** | Video model credits | Zero video model credits — uses Codex/Claude Code quota |
| **Best for** | Cinematic fluid motion | Stable characters, precise control, free |
| **Styles** | 7 cinematic styles | 7 code styles (Minimal Line Art, Cozy Storytelling, Survival Thriller, Historical Cartoon, Character Explainer, Dynamic Meme Animation, Pixel Theater) |

**Code Engine workflow:** Approve script + 20s preview → agent auto-handles assets, code, animation, captions, audio, local render. Thumbnail & Publishing Kit included.

---

### AI LABS 4-Skill Workflow (from AI LABS video)
**Four modular skills prevent usage burn and generic output:**

| Skill | Purpose | Key Rule |
|-------|---------|----------|
| **Video Brief Skill** | Writes `VIDEO.md` plan before building | 3 modes: Detailed (many Qs), General Direction (few Qs), Auto (Claude decides) |
| **Banned Slop Patterns Skill** | Prevents "generic AI video" look | Lists patterns to avoid: tiny corner labels, fake timecodes, bad shot layouts, poor transitions |
| **Video Build Skill** | Writes motion graphics as code only (no rendering) | Templates, build scripts, strict rules, step-by-step process |
| **Fixer Agent + Review Skill** | Targeted fixes without full rebuilds | Sonnet-based fixer for small changes; browser-based review (plays code, not render); contact sheet for whole-video QA |

**Workflow:** `/video-brief` → VIDEO.md → clean session → Video Build Skill → Review Skill (browser viewer + contact sheet) → batch notes → Fixer Agent (Sonnet) for small edits → main model for big changes → Approve → Render final.

**Model settings:** Opus with High effort (Medium works but less polish). Fable for research only.

### Opus 5.5 Hand-Inked History Shorts (@fuckscales — 8M views / 12 shorts)
**Core philosophy:** Zero AI image/video generators. Every character, prop, set drawn in code (SVG → rasterize → FFmpeg). Original cast per story. Historical caricatures OK; no living persons or copied characters.

**5 Intake Questions (asked together upfront):**
1. Story? (true event / legend / "what if" / topic → pitch 5 ideas)
2. Length? (default 60–90s, or 10s test scene)
3. Voice? (upload VO / record script / captions only)
4. SFX pack uploaded?
5. Reference frames uploaded?

**3 Approval Gates (explicit yes each):**
1. **Script + 3 titles** — present-tense hook → who/what/change/twist → landing line. 3.5 words/sec (210 words/60s). Titles: "He [did X] for [Y]" or "How [someone] [outcome]."
2. **Visual design sheet** — cast, sets, locked palette
3. **Shot list + contact sheet** — one representative still per shot, in order

**Art Direction Spec:**
- **INK:** 1080px, 3–5px dip-pen lines, pressure swell, tapered ends, slight wobble. Warm sepia-black #170b08 main, translucent dark red #4d140a finest marks.
- **COLOUR:** Lock 4–5 base colours: one blue (cobalt/periwinkle), one skin (hot pink/salmon/orange-red), one pale cream/lilac, 1–2 accents. Flat fills.
- **CAST:** Silhouette + defining feature readable across room. Large lumpy heads, small centered features. Age/weight in outline.
- **FACES/HANDS:** 5+ heads per lead (neutral, blink, anger, smug/joy, shock ± grief/fear). Shock = lilac discs + pinprick pupils.
- **TEXTURE:** Ticks, dots, dash rows. Actual plaid/florals/brocade/medallions. Stone: broken course lines, branching cracks.
- **SETS/PROPS:** Sky/back/middle/foreground layers. Split light/shadow = two flat tones, hard diagonal edges.

**Shots & Acting:** Break script into clauses → one shot per clause. Cycle: close-up → wide → prop insert → reaction. Visible 2nd-char reaction in ≥25% shots. Change picture ~every 2.3s. Camera: pushes, drifts, parallax orbits. No hard cuts. Bridge locations: 4–6 frame zoom-whip.

**Captions:** Bold rounded yellow #ffe21a + dark outline, 1–3 words, lower middle, dim 3 frames → full brightness.

**Build Pipeline (Python-only):** SVG → rsvg-convert → Pillow/NumPy composite → FFmpeg (libx264 CRF 17). One ink function (Catmull–Rom, pressure modulation, tapered ends, wobble). NEVER use SVG stroke. Rig leads as jointed cut-outs at 2× on transparent layers. Per frame: pose joints → combine transforms + camera matrix → draw layers with affine transform. Depth layers at different rates for parallax. Finish frame → soften ink ~1px → unsharp pass (radius 5, 60%) → subtle drifting mottling → blur chroma > luminance, offset colour channels ~2px → gentle bloom, warmth, lifted deep-brown blacks, light vignette, fine luminance-only grain. Burn captions LAST. SFX: ~8 effects/10s, peak aligned to impact frame, under voice.

**Final Check:** Watch encoded video. Check: shimmering ink, repeated silhouettes, cropped gestures, exposed edges, obscured grins, drifting captions, mistimed sound. Side-by-side pixel comparison + honest match % + visible differences.

### @Heatscales Free AI UGC Kit — 5-Step Free Pipeline
**Source:** @Heatscales X post / PDF Guide (Dec 2026) | **Tools:** 100% free (phone or PC) | **Style:** UGC talking-head with AI creator

**Core Philosophy:** AI "creator" talks to camera, shows product, feels like real person posting. Zero paid tools. Works on phone or PC.

**5-Step Pipeline:**

| Step | Tool/Action | Key Details |
|------|-------------|-------------|
| **1. Consistent AI Creator Face** | Gemini / Leonardo AI / Dreamina (free tiers) | Generate 4 images → pick **one** → reuse as reference for **every** video so face never changes |
| **2. UGC Script Formula** | Claude | Hook (2s) → Problem → What I tried → Result → Soft CTA. Casual, contractions, ≤55 words, 3 hook options |
| **3. Voice** | ElevenLabs (10k free/mo, non-commercial) / TTSMaker (commercial OK) | Voice direction: "telling a friend, relaxed, excited, short pauses, no announcer voice" |
| **4. Animate + Lip-sync** | **Free route:** There's An AI For That (theresanaiforthat.com) → Video Generator (Free mode) → 100 vids/day, commercial use tag. **Backups:** Google Flow, Kling, PixVerse. **Lip-sync from MP3:** Dreamina, Hedra, Magic Hour | Stacked fallback strategy — never blocked by one tool's queue/limits |
| **5. Edit in CapCut** | Free | Cut pauses >0.5s → word-highlighted captions (current word bright) → 2-3 product close-ups → 10% bg music → 1080×1920 |

**Copy-Paste Prompt Templates:**

**Image:** `Candid selfie photo of [age]-year-old [woman/man], [hair], casual [hoodie/tee], sitting in [bedroom/kitchen/car]. Soft window light, phone at arm's length, imperfect framing, real skin texture, looking into camera. Vertical 9:16. Not studio, not glossy.`

**Motion:** `The person talks to camera, small natural head movements, blinks, lifts product toward lens at end. Slight handheld shake. No camera cuts. Keep face identical to reference.`

**Script-style:** `SCENE: [place, lighting, mood]. A [age] [person] looks into phone camera. PERSON: "[one line]" [camera: slow push in]. They lift [product] and smile. CUT TO BLACK.`

**UGC Script Formula (to Claude):** `Write a 20 second UGC script for [product] aimed at [audience]. Structure: hook in first 2 seconds, the problem, what I tried, the result, a soft call to action. Use casual spoken language with contractions, no ad-speak, max 55 words. Give me 3 different hooks to choose from.`

**Voice Direction:** `Talk like you're telling a friend about something you just found. Relaxed, a little excited, short pauses, no announcer voice.`

**Motion Prompt (free route):** `The person in the image talks to the camera, small natural head movements, blinks, lifts product toward the lens at the end. Slight handheld phone shake. No camera cuts. Keep face identical to reference.`

**Script-Style Prompt:** `SCENE: [place, lighting, mood]. A [age] [person] looks into phone camera. PERSON: "[one line]" [camera: slow push in]. They lift [product] and smile. CUT TO BLACK.`

**Budget Strategy:**
- **$0:** Rotate free tools daily, batch on reset days
- **$10:** Upgrade **one** bottleneck (video credits OR voice)
- **$20:** Fix two weak spots OR watermark removal (makes UGC "look real")

**Compliance:** Enable AI-content label on TikTok/IG/YT/X. Never make unverified claims. Check tool terms (ElevenLabs free = non-commercial only).

**Hook Library (copy-paste):**
- Skincare: "I was skeptical about [product] until day 5." / "Nobody warns you about this when your skin gets [problem]."
- Fashion: "This [item] is under [price] and everyone asks where it's from." / "I wore the same [item] 5 ways, tell me which one wins."
- Food: "I found the easiest [dish] and it takes 10 minutes." / "This is the only [snack] I keep buying."
- Gadgets: "I bought this on a whim and now I use it every day." / "This [gadget] replaced three things on my desk."
- Fitness: "I did this for 14 days, here's what I noticed." / "The beginner mistake that stalls most people."

**Budget Advice (to Claude):** `I have about $10/$20 to spend this month. The free tools I use are [list]. Tell me which single upgrade would improve my AI UGC videos the most, and plan the videos I should batch while it's active.`

### @0xnicc0 18-Repo Video Editing Pipeline (Fable 5.2 / Opus 5.5)
**Source:** @0xnicc0 X post (Dec 2026, 26.9K views) | **18 repos** | **Pipeline:** Download → Cut → Reframe → Polish → Render → Post

**Core Philosophy:** "Never edit a video by hand again." Complete automated edit pipeline for Fable 5.2 and Opus 5.5 creators. Clips, captions, tracking, faces, voice, upscale — all automated.

**18 Tools by Pipeline Stage:**

| # | Stage | Tool | Repo | Purpose |
|---|-------|------|------|---------|
| **1** | **Download** | `yt-dlp` | `yt-dlp/yt-dlp` | Grab any video in full quality |
| **2** | **Cut** | `PySceneDetect` | `Breakthrough/PySceneDetect` | Finds every cut for you |
| **3** | **Cut** | `auto-editor` | `WyattBlue/auto-editor` | Deletes every boring second |
| **4** | **Cut** | `AI Shorts Generator` | `Anil-matcha/AI-Youtube-Shorts-Generator` | Finds the viral moment for you |
| **5** | **Captions** | `WhisperX` | `m-bain/whisperX` | Captions that hit every word |
| **6** | **Captions** | `faster-whisper` | `SYSTRAN/faster-whisper` | Transcripts 4x faster |
| **7** | **Tracking** | `MediaPipe` | `google-ai-edge/mediapipe` | Keeps the face in frame, always |
| **8** | **Tracking** | `Ultralytics YOLO` | `ultralytics/ultralytics` | Follows every person on screen |
| **9** | **Tracking** | `SAM 2` | `facebookresearch/sam2` | Cut out anyone in one click |
| **10** | **Polish** | `ProPainter` | `sczhou/ProPainter` | Erase anything from the shot |
| **11** | **Polish** | `CodeFormer` | `sczhou/CodeFormer` | Blurry faces, sharp again |
| **12** | **Upscale** | `Real-ESRGAN` | `xinntao/Real-ESRGAN` | Any frame, upscaled to 4K |
| **13** | **Upscale** | `RIFE` | `hzwer/ECCV2022-RIFE` | Smooth 120fps slow-mo |
| **14** | **Voice** | `Demucs` | `facebookresearch/demucs` | Voice and music, split apart |
| **15** | **Voice** | `DeepFilterNet` | `Rikorose/DeepFilterNet` | Studio voice from a noisy room |
| **16** | **Voice** | `Chatterbox` | `resemble-ai/chatterbox` | A voiceover from one line of text |
| **17** | **Render** | `OpenCut` | `OpenCut-app/OpenCut` | A free editor, no subscription |
| **18** | **Render** | `FFmpeg` | `FFmpeg/FFmpeg` | The final MP4, ready to post |

**Pipeline Flow:**
```
Download → Cut → Reframe → Polish → Render → Post
  │         │        │        │       │       │
  ▼         ▼        ▼        ▼       ▼       ▼
yt-dlp → PySceneDetect → SAM 2 → ProPainter → OpenCut → FFmpeg
        auto-editor    YOLO    CodeFormer   (editor)
        AI Shorts      MediaPipe Real-ESRGAN
        Generator      SAM 2   RIFE
        WhisperX       PySceneDemucs
        faster-whisper Detect DeepFilterNet
        MediaPipe      Chatterbox
        Ultralytics YOLO
```

**Key Insight:** "Download → cut → reframe → polish → render → post. Then check the guide below and never edit a video by hand again."

**Fable 5.2 Note (from @seeconvm reply):** "Fable 5.2 can make a film from one line. It just won't be your film. One line gets you Fable's taste. A director's brief gets you yours."

---

### stickman-video-director Dual Engine
**Two engines, one skill — choose per project:**

| | **A · Model Engine** | **B · Code Engine (FREE)** |
|---|---|---|
| **Runs on** | Video models (Google Flow, etc.) | Local code render — writes animation code, renders locally |
| **Cost** | Video model credits | Zero video model credits — uses Codex/Claude Code quota |
| **Best for** | Cinematic fluid motion | Stable characters, precise control, free |
| **Styles** | 7 cinematic styles | 7 code styles (Minimal Line Art, Cozy Storytelling, Survival Thriller, Historical Cartoon, Character Explainer, Dynamic Meme Animation, Pixel Theater) |

**Code Engine workflow:** Approve script + 20s preview → agent auto-handles assets, code, animation, captions, audio, local render. Thumbnail & Publishing Kit included.

---

## 📚 Reference Files (in `references/`)

- `vox-visual-dna.md` — extracted font, palette, timing, layer rules
- `reference-analysis-template.md` — how to analyze a reference reel
- `pm-builder-prompts.md` — full prompt templates for both chats
- `storyboard-template.md` — scene planning format
- `green-screen-guide.md` — nano banana prompting for clean cutouts
- `instagram-safe-zones.md` — dimensions and positioning
- `ugc-hook-library.md` — @Heatscales hook library, UGC prompt templates, budget advice
- `fuckscales-spec.md` — @fuckscales detailed art direction spec & Python build pipeline
- `realmarvelx-18-repo-stack.md` — @RealMarvelX 18-repo pipeline with quick-start by use case

---

## 🎬 Example: Beethoven Reel (Black & White)

**Reference:** Vox Beethoven explainer
**Look:** High-contrast B&W, paper texture, editorial typography
**Layers:** 6 (bg paper → subject → fg props → text → texture → grain)
**Images:** ~40 green-screen cutouts
**Time:** <1 hour first render, 9 versions total
**Cost:** <5% Opus usage, ~$4 images

---

*Skill version 1.0 — based on @naometzger's public workflow. Update as Manuscripter evolves.*