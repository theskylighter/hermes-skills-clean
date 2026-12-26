# Reference Analysis Template — Frame-by-Frame Vox Deconstruction

## Input
- 3–5 reference reels (Vox, Johnny Harris, Cleo Abram, etc.)
- 1–2 tutorial videos (After Effects breakdowns)
- YouTube description links (often contain project files)

## Process

### Phase 1: Tutorial Ingestion
```
1. Feed tutorial to Claude
2. Ask: "What have you learned from this tutorial that you can actually use?"
3. Document: specific techniques, expressions, workflows
```

### Phase 2: Reference Reel Analysis (Every 0.25s)
For EACH reference reel:

| Timestamp | Frame Description | Transition | Layers Visible | Text Treatment | Audio Sync |
|-----------|-------------------|------------|----------------|----------------|------------|
| 0.00s | | | | | |
| 0.25s | | | | | |
| 0.50s | | | | | |
| ... | | | | | |

**Tool tip:** Use browser dev tools or ffmpeg to extract frames:
```bash
ffmpeg -i reference.mp4 -vf "fps=4" frames/frame_%04d.png
```

### Phase 3: Synthesis — What Makes Vox Look Like Vox

#### Font
- Exact font name: _______________
- Weights used: _______________
- Sizes: Headline _____ Body _____ Label _____
- Tracking/kerning: _______________

#### Color Palette (5-6 colors)
1. _______________ (Role: _______________)
2. _______________ (Role: _______________)
3. _______________ (Role: _______________)
4. _______________ (Role: _______________)
5. _______________ (Role: _______________)
6. _______________ (Role: _______________)

#### Transition Types
- [ ] Hard cut
- [ ] Push (direction: _____)
- [ ] Zoom (in/out)
- [ ] Crossfade (duration: _____)
- [ ] Match cut
- [ ] Other: _______________

#### Layer Count per Scene
| Scene | Layer Count | Layer Types |
|-------|-------------|-------------|
| 1 | | |
| 2 | | |
| 3 | | |

#### Parallax Speeds (relative to subject = 1.0x)
- Background: _____x
- Subject: 1.0x
- Foreground: _____x
- Text: _____x
- Texture: _____x
- Grain: _____x

#### Text Animation
- Reveal style: _______________
- Stagger: _____s per word/char
- Entrance duration: _____s
- Exit duration: _____s

#### Grain/Texture
- Type: _______________ (paper, film, halftone, procedural)
- Opacity: _____%
- Animation: Static / Loop (_____s) / Ken Burns

#### Audio-Visual Sync
- Cuts on: Beat / Word / Phrase / Breath
- Music ducking: Yes/No (ratio: _____)
- SFX: Yes/No (types: _______________)

## Phase 4: Create Your Visual DNA Doc
Copy findings into `vox-visual-dna.md` — this becomes your style bible for the project.

## Pro Tips from @naometzger
- "At first it skimmed and grabbed the wrong frames. So I made it go through every reel, a frame every quarter second. That's what got the look."
- "Ask it to find the font in your references. AI-looking fonts can cheapen the look."
- "Check YouTube descriptions. Loads of editors share their project files, and Claude can read After Effects files without you ever opening After Effects."