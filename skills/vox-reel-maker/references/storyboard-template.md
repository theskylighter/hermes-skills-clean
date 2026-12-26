# Storyboard Template — Vox Reel Scene Planning

## Input
- Final script with word-level audio timestamps
- Vox Visual DNA doc
- Reference analysis

## Output: Scene List (one rough frame per scene)

### Scene Structure
```
SCENE [N]: [Descriptive Name]
├── Duration: [seconds] / [frames @ 30fps]
├── Audio: [timestamp range] → [script segment]
├── Visual Concept: [1-sentence summary]
├── Layers (bottom→top):
│   ├── Background: [description + source]
│   ├── Subject: [green-screen cutout name]
│   ├── Foreground: [props/elements]
│   ├── Text: [exact copy + font specs]
│   ├── Texture: [paper/halftone type]
│   └── Grain: [film grain loop ref]
├── Animation:
│   ├── Entrance: [transition type + duration]
│   ├── Parallax: [speed ratios per layer]
│   ├── Text reveal: [stagger timing]
│   └── Exit: [transition type + duration]
├── Audio Sync Points:
│   ├── Cut at: [timestamp] on [word/beat]
│   ├── Emphasis: [timestamp] → [visual pop]
│   └── Duck music: [timestamp range]
└── Reference Frame: [which reference reel + timestamp]
```

---

## Example: Beethoven Reel (B&W)

### Scene 1: "The Genius Who Couldn't Hear"
```
SCENE 1: INTRO — BEETHOVEN PORTRAIT
├── Duration: 3.0s / 90 frames
├── Audio: 0.0–3.0s → "Ludwig van Beethoven changed music forever..."
├── Visual Concept: Dramatic reveal of Beethoven portrait, paper texture emerges
├── Layers:
│   ├── Background: Scanned watercolor paper (off-white), slow Ken Burns 0.8x
│   ├── Subject: Beethoven portrait cutout (green screen), centered rule-of-thirds
│   ├── Foreground: Music manuscript fragments (transparent PNGs), 1.2x parallax
│   ├── Text: "LUDWIG VAN BEETHOVEN" — Gotham Bold 72pt, editorial red #C41E3A
│   ├── Texture: Halftone dots 4% opacity, subtle animation
│   └── Grain: 16mm film grain loop 2.5s, 3% opacity
├── Animation:
│   ├── Entrance: Fade in 0.5s (paper) → Subject slide up 0.4s (stagger 0.1s) → Text reveal 0.3s per word
│   ├── Parallax: BG 0.8x, Subject 1.0x, FG 1.2x, Text 1.0x
│   ├── Text reveal: Stagger 0.08s per word, cubic-bezier(0.4,0,0.2,1)
│   └── Exit: Hard cut to Scene 2 at 3.0s
├── Audio Sync:
│   ├── Cut at 0.0s on "Ludwig"
│   ├── Emphasis at 1.2s on "forever" → text scale pop 1.05x
│   └── Duck music: 0.0–3.0s (narration priority)
└── Reference: Vox Beethoven explainer 0:00–0:03
```

### Scene 2: "The Silence Begins"
```
SCENE 2: HEARING LOSS TIMELINE
├── Duration: 4.5s / 135 frames
├── Audio: 3.0–7.5s → "At 26, he started losing his hearing..."
├── Visual Concept: Timeline animation with deteriorating paper quality
├── Layers:
│   ├── Background: Same paper, continues Ken Burns
│   ├── Subject: Beethoven silhouette (aging), positioned left
│   ├── Foreground: Timeline line + year markers (1796, 1801, 1814, 1818)
│   ├── Text: Year labels (small caps 18pt) + "HEARING LOSS" headline
│   ├── Texture: Paper progressively more distressed (tears, stains)
│   └── Grain: Continues
├── Animation:
│   ├── Entrance: Push transition from Scene 1 (0.2s)
│   ├── Timeline draws: 0.15s per segment, staggered
│   ├── Year markers pop: scale 0→1, 0.1s each, stagger 0.05s
│   ├── Text: "HEARING LOSS" reveals letter-by-letter 0.04s/char
│   └── Exit: Zoom into 1818 marker → Scene 3
├── Audio Sync:
│   ├── Cut at 3.0s on "At"
│   ├── Markers hit on "26", "31", "44", "48"
│   └── Duck music: 3.0–7.5s
└── Reference: Vox Beethoven explainer 0:03–0:07
```

---

## Storyboard Creation Workflow

1. **Script → Scenes**: Break script at natural paragraph/topic breaks
2. **Duration**: Estimate from word count (150 wpm = 2.5 words/sec)
3. **Visual Concept**: One per scene — what's the MAIN visual idea?
4. **Reference Match**: Tag each scene to a reference frame
5. **Layer Spec**: All 6 layers for every scene
6. **Audio Sync**: Mark exact timestamps for cuts/emphasis
7. **Review**: Show rough frames to user → approve before building

---

## Pro Editor Numbers (from @naometzger)
- **30–60 images** per short video
- **3–5 seconds** per scene average
- **4–8 scenes** per 30–60s reel
- **Word-level timestamps** for EVERY cut

---

## Template: Blank Scene Card
```
SCENE [N]: [NAME]
├── Duration: _____s / _____ frames
├── Audio: _____–_____s → "[script segment]"
├── Visual Concept: _______________
├── Layers:
│   ├── Background: _______________
│   ├── Subject: _______________
│   ├── Foreground: _______________
│   ├── Text: _______________
│   ├── Texture: _______________
│   └── Grain: _______________
├── Animation:
│   ├── Entrance: _______________
│   ├── Parallax: _______________
│   ├── Text reveal: _______________
│   └── Exit: _______________
├── Audio Sync:
│   ├── Cut at: _____ on _____
│   ├── Emphasis: _____ on _____
│   └── Duck music: _____–_____s
└── Reference: _______________
```