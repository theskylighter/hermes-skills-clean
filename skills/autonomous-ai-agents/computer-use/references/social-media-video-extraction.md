# Social Media Video Content Extraction (Instagram Reels, TikTok, YouTube Shorts)

## When to Use

Use this reference when you need to extract text, captions, or visual information from short-form vertical video content (Instagram Reels, TikTok, YouTube Shorts) on social platforms where direct API/download is blocked, gated, or rate-limited. This covers privacy-gated content, login walls, cookie format issues, and vision API quota constraints.

## Core constraints

| Platform | Typical barrier | Workaround |
|---|---|---|
| Instagram Reels | Privacy-gated ("account has set limits"), login wall, no public embed | User's logged-in browser session via computer-use |
| TikTok | Region lock, login wall, watermarked downloads | browser_exec with residential proxy or user's session |
| YouTube Shorts | Usually public, but age-gated content exists | yt-dlp with cookies, or browser_exec |

## Frame-by-frame text overlay extraction (computer-use)

When video download fails (privacy gate, cookie format issues, rate limits), seek through the video in the user's logged-in browser and capture each text overlay frame.

**Pattern:**
```python
# 1. Ensure user's session is unlocked (lock screen blocks all automation)
# 2. Navigate to reel URL in user's logged-in browser
# 3. Pause video (Space key)
press_key(key="space")

# 4. Advance frame-by-frame to catch each text overlay
# Instagram Reels: Right arrow advances ~1 frame; hold for faster seek
for _ in range(10):
    press_key(key="right")
    screenshot()
    vision_analyze(image, "Extract any on-screen text, cafe names, numbers, locations")

# 5. Also expand caption (Tab to 'more' button, Enter)
for _ in range(4):
    press_key(key="tab")
press_key(key="enter")
screenshot()
vision_analyze(image, "Extract full caption text")
```

**Key findings from practice:**
- Instagram Reels show café/restaurant names as numbered overlays ("1. The Corner House")
- Each overlay visible for ~2-3 seconds; frame seek with right arrow catches them
- Caption is truncated with `...` — expand via "more" button (tab navigation)
- Vision API rate limits (20 req/day free tier) — batch screenshots, analyze selectively
- Screen coordinates for clicks are unreliable on multi-monitor; use keyboard navigation

## Vision API fallback: Codex CLI

When Gemini vision API quota exhausted (20 req/day free tier), use Codex CLI as vision fallback — it sends the image to OpenAI's API:

```bash
# Single image analysis
echo "Extract any on-screen text, numbered lists, cafe names" | codex exec --skip-git-repo-check --image /path/to/screenshot.png

# Batch multiple frames (more efficient)
echo "Extract all text overlays from these frames" | codex exec --skip-git-repo-check --image /path/frame1.png --image /path/frame2.png --image /path/frame3.png
```

**Key points:**
- Codex CLI must run with `--skip-git-repo-check` (not in trusted git directory)
- Reads screenshots from `~/.hermes/cache/images/`
- Uses OpenAI API (not local) — requires API access
- Faster than waiting 24h for Gemini quota reset

## Video download strategies (when direct download fails)

### 1. yt-dlp with authenticated cookies
```bash
# Firefox cookies work if profile is default
yt-dlp --cookies-from-browser firefox "https://www.instagram.com/reel/CODE/" -o "output.%(ext)s"

# Zen/Chrome: export cookies to Netscape format first
# SQLite cookies.sqlite → Netscape .txt via sqlite3 or browser extension
```

**Pitfall:** Zen Browser stores cookies in SQLite; yt-dlp only reads Netscape format. Export via:
- Browser extension "Get cookies.txt LOCALLY"
- Or `sqlite3 cookies.sqlite ".mode tabs" "SELECT host_key, 'TRUE', path, 'TRUE', expires_utc, name, value FROM cookies WHERE host_key LIKE '%instagram%';" > cookies.txt`

### 2. Public downloader sites via user's logged-in browser
```python
# Navigate to igram.io / savefrom.net / instadp.com in user's browser
# Paste reel URL → click download → verify file in ~/Downloads or /tmp
# Then: voxtype transcribe /path/to/video.mp4
```

**Verification:** Always check filesystem (`ls -lt ~/Downloads/`) not browser UI — downloads may land in unexpected locations.

### 3. Browser devtools network tab (last resort)
```python
# Open devtools (F12 or Ctrl+Shift+I)
# Filter Network tab for "video" or ".mp4"
# Play reel → video URL appears → copy URL → wget/curl with cookies
```
**Pitfall:** `copy()` in devtools console doesn't work via virtual keyboard. Use right-click context menu → Copy → paste into terminal.

## Vision API rate limit management

Free tier: 20 requests/day (Gemini Flash).

**Strategies:**
- Capture all frames first (screenshots are local, no API cost)
- Batch analyze: send 3-4 frames per vision call with "Extract all text from these frames"
- Prioritize frames with visible text overlays (skip transition frames)
- Cache results locally; resume next day if quota exhausted

## Local transcription fallback

If video file obtained:
```bash
voxtype transcribe /path/to/video.mp4
# Uses local whisper.cpp (fully offline)
# Output: timestamped transcript with all spoken content
```

**Advantage:** Gets audio content (creator narration) which often lists items not shown in text overlays.

## Decision flowchart

```
Reel URL → Try yt-dlp with Firefox cookies
    ↓ fails
Try yt-dlp with exported Netscape cookies
    ↓ fails
User logged-in browser + frame-by-frame seek + vision
    ↓ vision quota exhausted
Codex CLI vision fallback (OpenAI API)
    ↓ fails / no API
Public downloader (igram.io) in user's browser → download → voxtype transcribe
    ↓ fails
User plays video manually → tells you the list
```

## Anti-patterns (do not repeat)

| Anti-pattern | Why it fails | Correct approach |
|---|---|---|
| `browser_exec` fresh session for Instagram | Login wall + content limits | Use user's logged-in session via computer-use |
| `copy()` in devtools console via virtual keyboard | Virtual keyboard sends literal text, doesn't execute JS | Right-click context menu → Copy, or use browser_exec for DOM |
| Coordinate clicks on multi-monitor Wayland | Window-relative coords land on wrong monitor | Keyboard navigation (Tab, arrows, Enter) or AT-SPI element indices |
| Assuming download succeeded without filesystem check | Browser UI lies; file may not exist | `ls -lt ~/Downloads/` or `find /tmp -name '*.mp4'` |
| Repeating vision calls on similar frames | Burns quota | Batch frames per call; analyze selectively |
| Not clearing React input fields before typing | Appends instead of replaces | `Ctrl+a` → `BackSpace` → `type_text` (press_key for modifiers) |

## Tool mapping for this workflow

| Need | Tool |
|---|---|
| Frame seek + screenshot | `mcp__computer_use_linux__press_key` (space, arrows) + `screenshot` |
| Text extraction from frames | `vision_analyze` (batch frames) or Codex CLI (fallback) |
| Video download | `terminal` (yt-dlp) or computer-use on downloader site |
| Local transcription | `terminal` (`voxtype transcribe`) |
| DOM extraction (if page accessible) | `browser_exec` (js, wait_for_load) |

## Instagram Reel specific selectors (for browser_exec if accessible)

```javascript
// Video element
const video = document.querySelector('video');
video.src || video.currentSrc;

// Caption expansion
const moreBtn = document.querySelector('[role="button"]:has-text("more")');
moreBtn?.click();

// Full caption text
const caption = document.querySelector('h1, [data-testid="post-comment-root"]');
caption?.innerText;
```

**Note:** These only work if the reel is publicly accessible (no privacy gate). Privacy-gated reels return empty media response to unauthenticated requests.

## Environment notes

- **Terminal self-blocks** on outbound network probes (long curls) — keep probes tiny (curl -m 8) or use web_search/web_extract/browser_exec instead
- **browser_exec** runs fresh interpreter each call; workspace persists at `~/.hermes/cache/browser-use/workspace/`
- **Codex CLI** reads screenshots from `~/.hermes/cache/images/`
- **Desktop session must be unlocked** — lock screen blocks all automation (activate_window returns ok: false). User must unlock first; no tool bypasses OS lock screen.

## User preference

User gets frustrated with many failed attempts — prefers autonomous execution. When a method fails, pivot quickly to next approach in decision flowchart rather than retrying the same failed method multiple times.