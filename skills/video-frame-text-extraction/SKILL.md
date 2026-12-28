---
title: Video Frame Text Extraction
name: video-frame-text-extraction
description: "Use when user wants text read from video frames."
version: 1.0.0
author: YOUR_NAME
license: MIT
tags: [ocr, video, transcription]
---

# Video Frame Text Extraction

**Trigger:** User wants text read from a video/reel — "read text in every frame," "transcribe on-screen text," "OCR the video." Applies to Instagram reels, TikTok, YouTube Shorts, local video files, screen recordings.

**User preferences (always-on):** Concise, direct output; present consolidated sections (time → text), not raw per-frame dumps; save raw per-frame OCR to a scratch file for reference; no filler or narrating tool calls; report gaps honestly rather than fabricating text; do not attempt moondream/Ollama vision model pulls (user declined).

---

## When to Use

Any request to extract text that appears on screen in a video. Use this when the text changes over time (scrolling cards, slides, captions, section headers). Use `image-text-transcription` instead when a single static image would suffice.

---

## Procedure

### Step 1 — Get the video file
- Instagram reels / TikTok / YouTube Shorts: download via `yt-dlp` binary (not python import). `yt-dlp --no-update -f best -o <file> "<url>"`. Do NOT use `browser_exec` for Instagram — the SPA shell never renders body text and the CDP daemon times out waiting for it.
- Local files: skip download, use the file directly.

### Step 2 — Probe video properties
`ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,duration,nb_frames -of default=noprint_wrappers=1 <file>`
Record fps and duration.

### Step 3 — Extract every frame at native fps
`ffmpeg -v error -i <file> -vf "fps=<fps>" -qscale:v 2 frames/f_%04d.jpg`
Save frames to the scratch dir (`~/.hermes/cache/scratch/`), never system `/tmp`.

**Optional pre-filter for short or repetitive videos:** If the video is under ~15s or has long static sections, compute a pixel-difference score between consecutive frames (e.g., via PIL: resize each frame to 80×142 grayscale, sum absolute pixel differences vs. the first frame). Skip frames below a threshold (e.g., <30 avg pixel diff) — they're near-duplicates and won't add new text. This can cut OCR workload by 50–80% without losing content.

**Interval sampling alternative:** For short videos where you need to catch brief visual events (overlays that flash for <1s), sample at regular intervals (e.g., every 0.1s) instead of native fps:
  `for t in $(seq 0 0.1 <duration>); do ffmpeg -v error -ss $t -i <file> -frames:v 1 -q:v 2 frames/frame_$(printf "%.1f" $t).jpg; done`

### Step 3.5 — Map frames to timestamps
Frame n at native fps: t = (n−1) / fps seconds. Frame 1 is at t=0.
Interval sampling: timestamp is the `-ss` value used.

### Step 4 — OCR each frame with tesseract
`tesseract <frame> stdout -l eng --psm 6` (single uniform block of text).
Map frame n to timestamp: t = (n−1) / fps seconds. Frame 1 is at t=0.
If text is scattered rather than block-oriented, try `--psm 11`.
**Small / table text:** if a frame shows a grid, scorecard, tracker, or small card text, upscale 3x before OCR:
  `ffmpeg -v error -i <frame> -vf "scale=iw*3:ih*3:flags=lanczos" -qscale:v 1 <frame>_big.jpg`
  then OCR both `--psm 6` and `--psm 11` on the upscaled frame and merge the outputs.
  **Still illegible:** run ImageMagick contrast preprocessing on the upscaled frame, then re-OCR both PSMs:
    `convert <frame>_big.jpg -colorspace Gray -contrast-stretch 2%x2% -sharpen 0x1 <frame>_proc.png`
    `tesseract <frame>_proc.png stdout -l eng --psm 6` and `--psm 11`
  Cell text too small at source may still be illegible after upscale + contrast — report the grid structure + known headers as known, mark cell contents unrecoverable, don't guess.

**Vision fallback unavailable:** before escalating to the vision tool, check local model availability (`curl -s localhost:11434/api/tags` — empty means no local vision model). If the vision endpoint returns external errors (503 content-safety screening, model not loaded) and OCR can't read the cell contents, report the gap honestly: section header + column headers as known, cell text as unrecoverable. Don't guess cell values, don't fabricate table rows.

### Step 5 — Consolidate and present
- Dedupe repeated taglines/cards across consecutive frames.
- Group by timestamp ranges; present sections in chronological order.
- For each section: time range + text.
- Surface only the clean consolidated result; save raw per-frame OCR to a scratch file (e.g., ocr_all.txt) for reference.

---

## Pitfalls

- **Instagram reels need yt-dlp, not browser_exec.** The Instagram SPA renders via JS; the CDP daemon times out while the page shell loads and never renders body text/video. yt-dlp extracts the direct .mp4 URL and downloads it without login.
- **yt-dlp binary vs python package.** The `yt-dlp` CLI may be installed while the `yt_dlp` python module is absent. Call the binary directly (`yt-dlp ...`); never `python -c "import yt_dlp"`.
- **Frame-to-timestamp mapping is (n−1)/fps.** Frame 1 lands at t=0, not t=1/fps. Off-by-one shifts every timestamp.
- **Noise characters are normal in OCR.** Consolidate by semantic card/section, not literal per-frame output. Don't report every garbage line as distinct text.
- **Don't fabricate text OCR couldn't read.** If a card is illegible (blur, stylized font, low contrast), report the gap rather than guessing.
- **720p source cap.** Table cell text in a 720×1280 source may stay illegible even after 3× upscale + contrast. If cell contents can't be recovered, surface the section header + column headers as known and flag cell text as unrecoverable — never invent cell values.
- **Never assume content from metadata or captions.** The yt-dlp description may mention YouTube videos, skills, or links that only exist in the comments section — not in the video frames themselves. Always OCR/analyze the actual frames before reporting what visual content (thumbnails, screenshots, overlays) appears in the reel. If the visual content doesn't match the user's expectation, report what's actually there rather than what the caption implies.

---

## Support files

None initially. Add `references/` files only when a topical depth need recurs across sessions (e.g., a reusable PSM/preprocessing recipe). Do not create per-session or per-incident files.
