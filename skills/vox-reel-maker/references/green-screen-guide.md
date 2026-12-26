# Green Screen Guide — Nano Banana (Flux) Prompting for Clean Cutouts

## The Golden Rule (from @naometzger)
> "One rule saves hours: every person and object on a flat solid green background so the cut-outs come out clean."

## Background Color
- **Exact hex:** `#00FF00` (pure green)
- **RGB:** (0, 255, 0)
- **No gradients, no shadows, no texture** — flat solid only
- **Padding:** 10-15% around subject (don't crop tight)

## Prompt Template for Nano Banana (Flux)

### People/Portraits
```
[Subject description], full body or [waist-up/headshot], centered, 
isolated on FLAT SOLID PURE GREEN BACKGROUND #00FF00, 
no shadows, no gradient, no texture, studio lighting, 
high resolution, clean edges for chroma key, 
[style: Vox editorial / paper collage / black and white / color],
[pose: standing / sitting / specific action]
```

**Examples:**
```
"Ludwig van Beethoven, waist-up portrait, wild hair, intense gaze, 
isolated on FLAT SOLID PURE GREEN BACKGROUND #00FF00, 
no shadows, studio lighting, high resolution, clean edges for chroma key, 
style: Vox editorial paper collage, black and white, high contrast"
```

```
"Modern data scientist, diverse woman, standing at desk with laptop, 
isolated on FLAT SOLID PURE GREEN BACKGROUND #00FF00, 
no shadows, no gradient, studio lighting, clean edges for chroma key, 
style: Vox editorial, muted color palette, paper texture aesthetic"
```

### Objects/Props
```
[Object description], [angle: front/side/3/4 view], centered,
isolated on FLAT SOLID PURE GREEN BACKGROUND #00FF00,
no shadows, no reflection, no texture, clean edges for chroma key,
style: [Vox editorial / paper cutout / diagram / vintage]
```

**Examples:**
```
"Vintage microphone, 1940s ribbon mic, front view, centered,
isolated on FLAT SOLID PURE GREEN BACKGROUND #00FF00,
no shadows, clean edges for chroma key, style: Vox editorial paper cutout"
```

```
"Stack of paper documents, top-down view, slightly fanned,
isolated on FLAT SOLID PURE GREEN BACKGROUND #00FF00,
no shadows, clean edges for chroma key, style: paper collage prop"
```

### Background Plates (for layer 1)
```
[Texture description], full frame, no subject,
[paper type: watercolor / newsprint / cardstock / parchment],
subtle texture, muted editorial colors, high resolution,
suitable for Ken Burns slow zoom
```

---

## Batch Generation Strategy

### 1. Create Prompt List
```
SCENE 1:
- Beethoven portrait (waist-up)
- Music manuscript fragment 1
- Music manuscript fragment 2
- Quill pen

SCENE 2:
- Beethoven silhouette (aging)
- Timeline line (vector, separate)
- Year markers (1796, 1801, 1814, 1818)
- Ear trumpet prop

SCENE 3:
- Piano keyboard (top-down)
- Sheet music pages (3 variations)
- Candle (for lighting reference)
...
```

### 2. Batch in Claude Code
```
"Generate all images for the Beethoven reel using nano banana API.
Here are the prompts: [list]. 
Save each as: scene[N]_[description]_green.png
Use consistent seed for style consistency."
```

### 3. Verify Cutout Quality
```bash
# Quick check: sample edges
python -c "
from PIL import Image
img = Image.open('scene1_beethoven_green.png')
# Check green purity at edges
edge_pixels = [img.getpixel((x, 0)) for x in range(img.width)]
green_purity = sum(1 for r,g,b in edge_pixels if g>250 and r<10 and b<10) / len(edge_pixels)
print(f'Green edge purity: {green_purity:.1%}')
"
```

---

## Post-Processing (After Generation)

### 1. Chroma Key in Remotion/After Effects
```typescript
// Remotion: use chroma key shader
<ChromaKey 
  color="#00FF00" 
  similarity={0.15} 
  blend={0.1}
/>
```

### 2. Edge Cleanup
- **Similarity:** 0.1–0.2 (tight)
- **Blend:** 0.05–0.1 (soft edges)
- **Despill:** Yes (remove green fringe)

### 3. Alpha Channel Export
- Export as WebM VP9 with alpha OR PNG sequence
- Verify: no green fringe, clean hair/fine details

---

## Cost Optimization

| Item | Cost | Quantity | Total |
|------|------|----------|-------|
| Nano banana (Flux) | ~$0.11/image | 30–60 images | $3–$7 |
| **Tip:** Generate all in one session to reuse style context |
| **Tip:** Use `--seed` for consistency across batches |
| **Tip:** Reuse background plates across scenes |

---

## Common Mistakes

| Mistake | Result | Fix |
|---------|--------|-----|
| "Green background" (not #00FF00) | Uneven keying | Specify exact hex |
| Shadows on green | Fringe artifacts | "No shadows" in prompt |
| Gradient green | Spill on subject | "Flat solid" in prompt |
| Subject too close to edge | Cropped cutout | 10-15% padding |
| Complex poses (crossed arms) | Difficult keying | Simpler poses, separate elements |
| Text on subject | Must rotoscope separately | Generate text as separate layer |

---

## Style Consistency Prompts

### For Series Consistency
```
"Style reference: [attach previous generated image]
Match: lighting direction, contrast, paper texture aesthetic, 
color palette, line weight. Only change: [subject/pose]"
```

### Vox Editorial Style Keywords
```
"Vox editorial style, paper collage aesthetic, muted editorial colors,
high contrast, scanned paper texture, halftone dots, 
clean vector edges, editorial typography integration"
```

### Black & White (Beethoven Look)
```
"Black and white, high contrast, Vox editorial paper collage,
scanned newsprint texture, dramatic lighting, 
clean edges for chroma key, no color"
```