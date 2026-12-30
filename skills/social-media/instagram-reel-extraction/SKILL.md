---
name: instagram-reel-extraction
category: social-media
description: Extract Instagram reel content without an Instagram login.
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [instagram, reel, extraction, youtube, thumbnails, ocr, yt-dlp]
related_skills: [image-text-transcription, video-frame-text-extraction, youtube-content]
hermes:
  tags: [instagram, reel, extraction, youtube, thumbnails, ocr, yt-dlp]
  related_skills: [image-text-transcription, video-frame-text-extraction, youtube-content]
---

# Instagram Reel Extraction

Extract content (YouTube thumbnails, video titles, channel names) from Instagram reels when direct web access is blocked by Instagram's login wall.

## When to Use

User shares an Instagram reel URL and wants the reel's metadata (caption, author, thumbnail) or the video itself extracted without an Instagram login.

## Procedure (in order)

1. **Try Instagram oEmbed API first** — returns caption, author name, author ID, and thumbnail URL without auth:
   ```
   web_extract "https://www.instagram.com/api/v1/oembed/?url=<reel-url>"
   ```
   Parse the JSON response: `caption`, `author_name`, `author_url`, `author_id`, `thumbnail_url`. This alone may satisfy the user if they only need the reel's text or thumbnail.

2. **Try yt-dlp metadata** — works on public reels without auth:
   ```
   yt-dlp "<reel-url>" --print "%(title)s | %(uploader)s | %(description)s" --no-warnings
   ```
   This gives the reel's title, creator, and caption — often lists the skills/videos mentioned.

3. **Download the reel video locally** — try yt-dlp first:
   ```
   yt-dlp "<reel-url>" -o reel.mp4 --no-warnings
   ```
   If yt-dlp fails or is unavailable, use a browser-based downloader (e.g. igexport.com): paste the reel URL into the site's search input, click Download, extract the direct MP4 `src` from the page's `<video>` element, then:
   ```
   curl -s -m 15 -o reel.mp4 "<direct-video-url>"
   ```
   Then get duration and resolution:
   ```
   ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 reel.mp4
   ffprobe -v error -show_entries stream=width,height -of csv=p=0 reel.mp4
   ```

4. **Extract frames across the full duration — thumbnails may flash briefly. Use fine intervals (0.1s) for short reels (<15s):
   ```
   mkdir -p frames && for t in $(seq 0 0.1 <duration>); do
     ffmpeg -v error -ss $t -i reel.mp4 -frames:v 1 -q:v 2 frames/frame_$(printf "%.1f" $t).jpg 2>/dev/null
   done
   ```

5. **OCR every frame with tesseract — YouTube thumbnail text is small and stylized; try multiple PSM modes:
   ```
   tesseract frame_X.jpg stdout --psm 3
   tesseract frame_X.jpg stdout --psm 11
   ```
   Search results for YouTube-related keywords: youtube, subscribe, channel, watch, hooked, editing, script, branding, social media, views.

6. **If OCR on video frames yields nothing, ask the user for a screenshot — user-uploaded screenshots are higher resolution and OCR cleanly:
   ```
   tesseract <screenshot-path> stdout --psm 3
   ```

7. **Search YouTube for identified titles — use web_search with the exact title from OCR:
   ```
   web_search "<exact title from OCR>"
   ```
   Confirm via yt-dlp:
   ```
   yt-dlp --print "%(title)s | %(channel)s | %(duration)s | https://i.ytimg.com/vi/%(id)s/maxresdefault.jpg" --no-warnings "<youtube-url>"
   ```

8. **Download the YouTube thumbnail:**
   ```
   curl -s -m 15 -o thumb_<slug>.jpg "https://i.ytimg.com/vi/<video-id>/maxresdefault.jpg"
   ```
   Fall back to `hqdefault.jpg` or `mqdefault.jpg` if maxres is unavailable.

## Pitfalls (standing rules)

- **Instagram direct page access is blocked.** The full reel page and `/embed/` return login-wall content; go straight to yt-dlp or a third-party downloader for the video. However, the **oEmbed API (`/api/v1/oembed/?url=...`) does work without auth** — it returns caption, author, and thumbnail URL. Use it first for metadata.

## Verified working method: igexport.com browser downloader

When yt-dlp is unavailable or fails, igexport.com reliably extracts public reels:
1. Navigate to `https://igexport.com/en/reels-download/`.
2. Fill the reel URL into `<input name="q" placeholder="Paste Instagram reel link…">` (type `search`).
3. Click the `<button>` with text `Download`.
4. Wait ~5–8s, then extract the direct MP4 `src` from `document.querySelector('video').src` — it's an Instagram CDN URL (`scontent-*.cdninstagram.com/...mp4`).
5. `curl -s -m 15 -o reel.mp4 "<direct-video-url>"`.

Confirmed working Dec 30, 2026 on reel `Dhg0WqIxqjI` (1.56 MB MP4).
- **Third-party viewers (imgsed, imginn, etc.) are blocked by Cloudflare.** Do not use them.
- vision_analyze frequently returns 503** (NVIDIA content-safety screening unavailable). Do not retry — use tesseract OCR instead.
- If vision_analyze is rate-limited for screenshots, save the image then use `codex exec` (pty) with the image path to transcribe it — Codex is authed via `~/.codex/auth.json`.
- **Codex CLI hits usage quotas.** Do not use as a vision fallback.
- **Never pull/download local vision models (Moondream2, etc.).** The user has explicitly forbidden this — it wastes disk space and time. Use tesseract OCR on frames/screenshots instead.
- **OCR at video resolution (720×1280) often fails on stylized thumbnail text.** If frame OCR returns nothing, request a user screenshot instead of upscaling frames repeatedly.
- **Reel descriptions often reference YouTube videos without linking them.** The caption may say videos are linked but comments are rarely accessible via yt-dlp — expect to identify videos by OCR'd titles and search YouTube manually.

## User preferences

- Concise, direct responses — no filler, no restating the request.
- Deliver extracted thumbnails as downloadable media files with titles and channel names.
- If you cannot complete extraction, tell the user exactly what blocked it and what they can provide (screenshot) to unblock.

## References

- `references/yt-thumbnail-urls.md` — YouTube thumbnail URL patterns and fallback chain.