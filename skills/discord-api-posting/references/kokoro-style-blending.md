# Kokoro Style Vector Blending — Reference Recipes

## Style Vector Structure

- **Shape**: (510, 1, 256) — 510 phoneme positions × 1 batch × 256 dims
- **Dims 0-127**: Timbre (speaker identity)
- **Dims 128-255**: Prosody (pitch contour, duration, energy)

## Blending Formula

```python
s = kokoro.get_voice_style(BASE).copy()
d = kokoro.get_voice_style(DONOR)
s[..., 128:] += alpha * (d[..., 128:] - s[..., 128:])
```
- `alpha < 0` = push away from donor
- `alpha = 0.5-1.0` = gentle pull toward donor
- `alpha = 1.0-1.5` = moderate push past donor
- `alpha = 2.0-3.0` = extreme (may distort)

## Multi-Donor Recipes

| Recipe | Donors (voice, alpha) | Target Vibe | Notes |
|--------|----------------------|-------------|-------|
| sarcastic | bella +1.5, nicole +1.2, puck -0.5 | Mocking, exaggerated | Best for passive-aggressive |
| dismissive | nova -1.0, emma +0.8 | Brisk, "whatever" | Negative alpha on nova = less bright |
| bitter | kore +1.8, adam +1.0 | Resentful, heavy | Kore has distinct timbre |
| **condescending (user default)** | **sky +1.2, bella +0.8, michael -0.5** | **Patronizing, edgy** | **User's settled voice for responses** |
| condescending v2 | sky +1.5, bella +1.0, michael -0.3 | Patronizing | Original test recipe |
| exasperated | nicole +2.0, river +1.0 | "Are you done?" | Nicole extreme push |
| deadpan | onyx +0.5, aoede -0.5 | Flat, unamused | Onyx = deep male |

## User's Default Voice Configuration

**Blend**: `af_sky 1.2, af_bella 0.8, am_michael -0.5`
**Pacing** (per-fragment speed, gain, pause):
- `Fine.` → speed 0.85, gain 0.80, pause 0.40s
- `I will sprinkle in some attitude.` → speed 0.95, gain 0.95, pause 0.25s
- `Happy now?` → speed 1.05, gain 1.00, pause 0.00s

**File**: `/tmp/cond_more_michael_v10_extra_sky.wav`

This is the locked-in voice for all future Hermes voice responses. Generate with:
```python
from kokoro_onnx import Kokoro
import soundfile as sf
kokoro = Kokoro('/tmp/kokoro-v1.0.onnx', '/tmp/voices-v1.0.bin')
BASE = 'af_heart'
# Build blend
s = kokoro.get_voice_style(BASE).copy()
for donor, alpha in [('af_sky', 1.2), ('af_bella', 0.8), ('am_michael', -0.5)]:
    d = kokoro.get_voice_style(donor)
    s[..., 128:] += alpha * (d[..., 128:] - s[..., 128:])
# Render with per-fragment tuning
lines = [
    ("Fine.", 0.85, 0.80, 0.40),
    ("I will sprinkle in some attitude.", 0.95, 0.95, 0.25),
    ("Happy now?", 1.05, 1.00, 0.00),
]
parts = []
for text, speed, gain, pause in lines:
    audio, sr = kokoro.create(text, voice=s, speed=speed, lang="en-us")
    loud = np.flatnonzero(np.abs(audio) > 0.005 * np.abs(audio).max())
    if len(loud) > 0:
        audio = audio[max(0, loud[0] - 300):loud[-1] + 500]
    parts += [audio * gain, np.zeros(int(pause * sr), dtype=np.float32)]
y = np.concatenate(parts)
sf.write('/tmp/voice_reply.wav', y / max(1, np.abs(y).max() / 0.99), sr)
```

## Single-Donor Extreme Pushes

| Donor | Alpha 2.0 | Alpha 2.5 | Alpha 3.0 | Notes |
|-------|-----------|-----------|-----------|-------|
| af_nicole | Very slow, drawn out | Extreme length | Breaks down | Best for exasperated |
| af_kore | Subtle change | Subtle change | Subtle change | Resistant to prosody push |
| af_bella | Softer, slower | More trailing | More trailing | Good for condescending |
| af_sky | Breathy, slow | Very breathy | Loses coherence | Good for condescending |
| am_puck | Minimal change | Minimal change | Minimal change | Male voice, resistant |

## Per-Sentence Tuning (Often More Effective Than Voice Choice)

```python
lines = [
    ("Fine.", 0.75, 0.75, 0.70),      # slow, quiet, long pause
    ("I will sprinkle in some attitude.", 0.85, 0.90, 0.40),
    ("Happy now?", 1.15, 1.15, 0.00),  # faster, louder, no pause
]
for text, speed, gain, pause in lines:
    audio, sr = kokoro.create(text, voice=style_vec, speed=speed, lang="en-us")
    parts += [audio * gain, np.zeros(int(pause * sr), dtype=np.float32)]
```

**Parameters**:
- `speed`: 0.7-1.3 (lower = slower/more deliberate)
- `gain`: 0.7-1.2 (lower = quieter/more muttered)
- `pause`: 0.3-0.7s between clauses (longer = more passive-aggressive)

## Punctuation Effects (Baseline Voice)

| Punctuation | Effect | Example |
|-------------|--------|---------|
| `...` | Hesitation, trailing | "Fine... Happy now...?" |
| `!?` | Incredulous | "Happy now?!" |
| `.` (short) | Clipped, dismissive | "Fine. Whatever." |
| `,` (many) | Rambling | "Fine, I suppose, I will..." |
| `—` (em dash) | Emphatic pause | "Fine — I'll do it." |

## Voice Affect Cheatsheet

| Voice | Gender | Affect | Best For |
|-------|--------|--------|----------|
| af_heart | F | Neutral baseline | Default |
| af_bella | F | Softer, gentle | Condescending, sweet |
| af_sky | F | Breathy, intimate | Condescending, sarcastic |
| af_nova | F | Bright, energetic | Dismissive (negative alpha) |
| af_nicole | F | Measured, slow | Exasperated, bitter |
| af_kore | F | Distinct, formal | Bitter, deadpan |
| af_river | F | Flowing | Exasperated |
| af_aoede | F | Melodic | Deadpan (negative alpha) |
| am_adam | M | Standard male | Bitter, deadpan |
| am_onyx | M | Deep, flat | Deadpan |
| am_puck | M | Playful | Sarcastic (negative alpha) |
| am_michael | M | Neutral male | Condescending (negative alpha) |

## Full Generation Script Template

See `scripts/kokoro_emotion_test.py` for a complete script that generates all variants.