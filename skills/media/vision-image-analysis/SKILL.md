---
name: vision-image-analysis
description: "Analyze images via vision models, retry on limits."
version: 0.1.0
author: Shivam, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [vision, image-analysis, retry, model-switching]
    related_skills: [image-text-transcription, video-frame-text-extraction]
---

# Vision Image Analysis Skill

Analyze an image (screenshot, photo, diagram, profile page) using a vision model through Hermes's `vision_analyze` tool, switching providers/models when one is blocked and retrying on rate limits. Never fabricate an analysis when all vision paths are unavailable — ask the user to describe the image instead.

## When to Use

- You need to rate, assess, or extract details from an image using a vision model
- The configured vision model returns 429 (rate-limited) or 503 (provider outage)
- You need to switch the vision model via `hermes config set auxiliary.vision.model <model-id>`
- A user asks for a visual rating or critique of a screenshot/photo

Don't use for: reading text from images (use `image-text-transcription`), reading text from video frames (use `video-frame-text-extraction`), desktop control via computer use (use `niri-computer-use`).

## Prerequisites

- `vision_analyze` tool available
- `hermes config` command available for switching vision models
- OpenRouter-backed vision provider configured (default `auxiliary.vision.provider = openrouter`)

## Procedure

1. **Call `vision_analyze`** with the image path/URL and a specific analysis question. Give the model one clear task — don't bundle unrelated questions.
2. **If 429 rate-limited:** wait a constant 30 seconds, then retry the same call. Do not use exponential backoff — the user prefers constant waits. Retry up to 6 times. If 429 persists after 6 retries, switch the vision model via `hermes config set auxiliary.vision.model <model-id>` and retry the new model (up to 6 constant-wait retries each).
3. **If 503 provider error:** switch the vision model with `hermes config set auxiliary.vision.model <model-id>` (e.g. `google/gemma-4-31b-it:free`), then retry `vision_analyze`. Do not route through OmniRoute gateway — use native OpenRouter via `vision_analyze`.
4. **If all vision paths blocked:** stop. Do not fabricate a rating, score, or description. Ask the user to describe the image (profile photo, bio, grid contents, highlights, their own read) and analyze from that description.
5. **Never use Ollama/Moondream as a vision fallback** — the user removed this path. Do not suggest downloading local vision models.

## Pitfalls

- **Constant waits, not exponential backoff.** Increasing wait times on repeated 429s is not what the user wants — use fixed 30s intervals.
- **Native OpenRouter over OmniRoute.** The OmniRoute gateway (`localhost:20128`) can return 503 resource pressure even for no-image test calls. Use `vision_analyze` directly, which routes through OpenRouter natively.
- **Don't hardcode Nvidia Super VL.** The default model may be out (503 content-safety screening). Switch via `hermes config set auxiliary.vision.model` before declaring vision unavailable.
- **No fabrication.** A failed vision call is not permission to invent an analysis. Missing pixels ≠ missing data you can fill in.
- **Ollama fallback removed.** Do not recommend `ollama pull moondream` or local vision models as an alternative path.

## Verification

- `hermes config get auxiliary.vision.model` returns the expected model ID
- `vision_analyze` returns either a successful analysis or a clear, honest error
- When vision is fully blocked, the response asks the user to describe the image rather than inventing details
