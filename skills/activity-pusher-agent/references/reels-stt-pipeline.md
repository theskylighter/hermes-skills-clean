# Instagram Reels → STT Pipeline

Download a public Instagram Reel, transcribe the audio, OCR on-screen text, and extract event details.

## Pipeline

```
yt-dlp download (public reel, no login)
    → ffmpeg extract audio WAV 16kHz mono
    → voxtype transcribe (local Whisper engine)
    → ffmpeg extract frames at 1fps
    → tesseract OCR each frame (--psm 6)
    → combine transcript + OCR text
    → parse what/where/when/price
```

## Commands

```bash
# Download reel
yt-dlp --no-update -f bestaudio/best -o reel.mp4 <reel_url>

# Extract audio WAV 16kHz mono
ffmpeg -y -i reel.mp4 -ar 16000 -ac 1 reel.wav

# Transcribe (local Whisper, offline)
voxtype transcribe reel.wav

# Extract frames at 1fps for OCR
ffmpeg -y -i reel.mp4 -vf "fps=1" frames/f_%04d.jpg

# OCR each frame
tesseract frames/f_0001.jpg stdout -l eng --psm 6
```

## Limitations

- **Anonymous hashtag discovery blocked.** `yt-dlp` on `instagram.com/explore/tags/<tag>/` returns `Unable to extract data`. User must paste reel URLs into `reel_urls.txt`.
- **STT accuracy degrades** with background music, fast talkers, Hindi-English mix. Whisper handles Hinglish decently but not perfectly.
- **OCR on stylized reel text** (cursive, neon, low contrast) is unreliable. Report gaps, don't guess.
- **Each reel costs ~2-4 minutes** (download + transcribe + OCR). Limit reels per cron run to avoid the 3-minute hard interrupt.

## Parse Output

The script should flag each Reel result as "needs manual parse" unless an LLM parse step is wired. Store raw transcript + OCR in `state.json` or a scratch file for review.