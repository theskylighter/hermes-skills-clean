---
name: niri-computer-use
description: Use when controlling a Niri Wayland compositor session via terminal + vision. Combines Niri IPC, grim + vision_analyze (Gemini for text), and Hermes computer_use (cua-driver) into a tiered workflow.
category: devops
---

# Niri Wayland Computer-Use Skill (Tiered)

Controls a Niri Wayland session using a **tiered workflow**: Niri IPC for window discovery/focus → grim + vision_analyze for observation → Hermes `computer_use` (cua-driver) as primary input, ydotool as fallback. **Never use X11 tools** (`scrot`, `xdotool`).

## Prerequisites

- `grim` installed (`sudo apt install -y grim`)
- `ydotool` installed and running (`sudo apt install -y ydotool`)
- ydotool socket at `/run/user/1000/.ydotool_socket`
- Niri socket at `/run/user/1000/niri.wayland-1.<PID>.sock` — find with `ls /run/user/1000/niri.wayland-1.*.sock`, export as `NIRI_SOCKET`
- `WAYLAND_DISPLAY=wayland-1` and `XDG_RUNTIME_DIR=/run/user/1000` for grim
- Hermes `computer_use` tool available (cua-driver backend)

---

## TIER 1 — Window Discovery & Focus (Always Niri IPC)

**CRITICAL: Always verify window exists via `niri msg --json windows` before acting.** Window IDs change when windows close/open.

**AT-SPI empty for some apps:** Electron/Zen Browser and similar apps do not expose AT-SPI accessibility roots. `mcp__computer_use_linux__get_app_state` returns an empty tree ("No AT-SPI application root matched"). For these apps:
- Do not rely on `include_tree`, `get_tree_page`, or `element_index` actions.
- Use `mcp__computer_use_linux__screenshot` + `vision_analyze` for observation.
- Use `mcp__computer_use_linux__click` with coordinates for input.

Use `terminal` with `NIRI_SOCKET` to get exact window state before any interaction.

| Action | Command |
|--------|---------|
| List all windows (JSON) | `NIRI_SOCKET=/run/user/1000/niri.wayland-1.<PID>.sock niri msg --json windows` |
| Get focused window (JSON) | `NIRI_SOCKET=... niri msg --json focused-window` |
| Focus window by ID | `NIRI_SOCKET=... niri msg action focus-window --id <ID>` |
| Close window by ID | `NIRI_SOCKET=... niri msg action close-window --id <ID>` |

**Find socket PID once per session:**
```bash
SOCK=$(ls /run/user/1000/niri.wayland-1.*.sock 2>/dev/null | head -1)
export NIRI_SOCKET="$SOCK"
```

Then use `$NIRI_SOCKET` in all niri commands.

---

## TIER 2 — Screen Observation (grim + vision_analyze with Gemini)

**Moondream (local) is NOT suitable for text extraction — it hallucinates and gives only vague scene descriptions.** For ANY task requiring readable text (code, terminal output, UI labels, button states, URLs), **use Gemini**.

**Vision provider setup (do once, or before text-extraction tasks):**
```bash
# Switch to Gemini for text extraction
hermes config set auxiliary.vision.provider google
hermes config set auxiliary.vision.model gemini-3.6-flash
hermes config unset auxiliary.vision.base_url

# Restore Moondream after (if needed for local-only)
hermes config set auxiliary.vision.provider custom
hermes config set auxiliary.vision.model moondream:latest
hermes config set auxiliary.vision.base_url http://localhost:11434/v1
```

Capture full screen **without Wayland portal popups**, then inspect with `vision_analyze`.

**Primary (grim):**
```bash
WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000 grim /tmp/hermes_screen.png
```

**Fallback (niri built-in):**
```bash
rm -f /tmp/hermes_screen.png && NIRI_SOCKET=$NIRI_SOCKET niri msg action screenshot-screen --show-pointer false --path /tmp/hermes_screen.png && sleep 0.4
```

**Always follow with:**
```bash
vision_analyze(image_url="/tmp/hermes_screen.png", question="Read all visible text and describe UI state")
```

**Use `computer_use` screenshot/inspect only if you need AT-SPI element metadata** (accessibility tree, button roles, text bounds).

### Vision unavailable — fallback chain

Vision providers can return 503 (content safety screening), rate limits, or timeouts. Do not retry the same call blindly. Fallback chain:

1. **Retry once** after a brief pause — transient 503s often clear.
2. **Codex CLI vision fallback** — save the screenshot, then `codex exec --skip-git-repo-check -- "Analyze the image at <path>..."` with a specific question. Codex uses OpenAI's vision model, independent of Hermes's vision provider.
3. **Local Ollama vision** — if Ollama has a vision model loaded, query `http://localhost:11434/api/generate` directly with the base64-encoded image.
4. **System-level action as last resort** — if per-app UI control isn't achievable without vision, fall back to system-level commands (e.g., `pactl set-sink-mute @DEFAULT_SINK@ 1` for audio) rather than per-tab/window manipulation.

If all vision paths are unavailable and no system-level alternative exists, stop and ask the user — do not guess coordinates or UI state.

---

## TIER 3 — GUI Input (Primary: computer_use, Fallback: ydotool)

### Primary — Hermes `computer_use` tool

Use the built-in `computer_use` tool for clicking, typing, scrolling, dragging. It handles coordinates, key names, and modifiers natively.

**Click auto-focuses:** `mcp__computer_use_linux__click` raises and focuses the target window before clicking. No separate focus step is needed — pass `window_id` directly and click at the target coordinates.

```python
# Click at coordinates
computer_use(action="click", x=500, y=300)

# Type text
computer_use(action="type", text="hello world")

# Press key
computer_use(action="key", key="Return")  # or "Escape", "Tab", "Control+c", etc.

# Scroll
computer_use(action="scroll", x=500, y=300, direction="down", amount=3)

# Drag
computer_use(action="drag", x1=100, y1=100, x2=300, y2=300)
```

### Fallback — ydotool via `terminal`
If `computer_use` fails, hangs, or is blocked by a Wayland window, immediately fall back:

```bash
YDOTOOL_SOCKET=/run/user/1000/.ydotool_socket ydotool <command>
```

| Action | Command |
|--------|---------|
| Move mouse (absolute, 0–65535) | `ydotool mousemove --absolute -x <X> -y <Y>` |
| Left click | `ydotool click 0xC0` |
| Right click | `ydotool click 0xC1` |
| Type text | `ydotool type --delay 15 "<TEXT>"` |
| Enter key | `ydotool key 28:1 28:0` |
| Escape key | `ydotool key 1:1 1:0` |
| Tab key | `ydotool key 15:1 15:0` |
| Space | `ydotool key 57:1 57:0` |
| Backspace | `ydotool key 14:1 14:0` |
| Ctrl+C | `ydotool key 29:1 46:1 46:0 29:0` |

**Keycodes (evdev):** 28=Enter, 1=Escape, 15=Tab, 57=Space, 14=Backspace, 29=LeftCtrl, 42=LeftShift, 56=LeftAlt, 125=LeftSuper.

---

## Combined Workflow Example

```bash
# 1. Find Niri socket
SOCK=$(ls /run/user/1000/niri.wayland-1.*.sock | head -1)
export NIRI_SOCKET="$SOCK"

# 2. List windows — ALWAYS verify target exists first
$NIRI_SOCKET niri msg --json windows

# 3. Focus target window (only if present in list)
$NIRI_SOCKET niri msg action focus-window --id <ID>

# 4. Screenshot + analyze WITH GEMINI for text
WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000 grim /tmp/hermes_screen.png
vision_analyze(image_url="/tmp/hermes_screen.png", question="Read all visible text and describe UI state")

# 5. Interact — PRIMARY: computer_use tool
# computer_use(action="click", x=..., y=...)
# computer_use(action="type", text="...")

# 6. FALLBACK if computer_use fails:
# YDOTOOL_SOCKET=/run/user/1000/.ydotool_socket ydotool mousemove --absolute -x 32767 -y 32767
# YDOTOOL_SOCKET=/run/user/1000/.ydotool_socket ydotool click 0xC0
```

---

## Quick Test Checklist

After setting up, run this sequence to verify all tiers work:

1. **Tier 1:** `$NIRI_SOCKET niri msg --json windows` → shows window list
2. **Tier 1:** `$NIRI_SOCKET niri msg action focus-window --id <ID>` → window focuses
3. **Tier 2:** `grim /tmp/hermes_screen.png` + `vision_analyze` (with Gemini) → reads text accurately
4. **Tier 3:** `computer_use` tool available in Hermes → primary input ready
5. **Tier 3 fallback:** `ydotool click 0xC0` works → fallback confirmed

---

## Notes

- `grim` requires `WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000` when called from non-graphical terminal
- `computer_use` uses cua-driver which may need XWayland for some apps; test per-app
- If ydotool fails: `sudo systemctl restart ydotool` or check `sudo ydotoold -d`
- Niri must be the active compositor (not Sway/Hyprland)
- Coordinates for `ydotool mousemove --absolute` are 0–65535 mapped to screen resolution
- NIRI_SOCKET is per-session (includes niri PID) — always discover at runtime
- **Moondream is for scene gist ONLY — never use for text extraction; use Gemini**
- **Always verify window exists in `niri msg --json windows` before acting — IDs change on close/open**
- **React/Web input fields ignore synthetic keystrokes** — AT-SPI `type_text` + `perform_action(activate)` don't update actual DOM; use `browser_exec` (Playwright) for web forms
- **Session-based checkout pages expire** — refresh via `browser_exec` before testing

---

## Wireless ADB on Wayland

**`adb connect <IP>:<PORT>` works over TCP on Wayland** — no X11 needed. The ADB daemon connects via TCP socket.

**File transfer via `adb push`:** Works but **device sleep interrupts transfer**. Tab S9 FE+ went to deep sleep mid-transfer (WiFi off). File completed but connection dropped at end.

**Mitigation:**
- Wake device and ensure WiFi on before transfer
- Keep screen on or plug in charger (prevents deep sleep)
- Verify after: `adb shell ls -lh /sdcard/Download/`

**Transfer speed:** WiFi 6 theoretical 50-150 MB/s; real-world ~1-5 MB/s with congestion. 7.8 GB took ~2 hours at ~1.1 MB/s.

**Real-world transfer data (Tab S9 FE+, WiFi 6, ~2m distance, moderate congestion):**
- File: 7.8 GB MKV
- Time: ~2 hours 6 minutes (7,535 seconds)
- Average: 1.1 MB/s
- Peak: ~5 MB/s initially, dropped to ~0.5 MB/s after device sleep
- Device entered deep sleep ~45s in (screen off, WiFi off)
- Connection dropped at end: `adb: error: failed to read copy response` but file complete
- Device IP unchanged on reconnect — same IP, just deep sleep

**Lesson:** File completed despite connection drop at end. Always verify with `adb shell ls -lh /sdcard/Download/` after reconnect. Keep device awake (charger + screen on) for large transfers.

---
## Voxtype Transcription Workflow

**Voxtype is installed locally** (`/usr/bin/voxtype`) and supports multiple engines: whisper, parakeet, moonshine, sensevoice, paraformer, dolphin, omnilingual.

**Workflow for audio files:**
```bash
# 1. Convert to WAV 16kHz mono (required by voxtype)
ffmpeg -i input.ogg -ar 16000 -ac 1 /tmp/voice_input.wav

# 2. Transcribe with voxtype (uses whisper by default)
voxtype transcribe /tmp/voice_input.wav

# Optional: specify engine
voxtype transcribe --engine whisper /tmp/voice_input.wav
```

```bash

**Supported engines:** whisper, parakeet, moonshine, sensevoice, paraformer, dolphin, omnilingual

**Voxtype subcommands:**
- `voxtype transcribe <FILE>` — transcribe audio file (WAV, 16kHz, mono)
- `voxtype record start/stop/toggle` — push-to-talk recording
- `voxtype setup` — check dependencies and download models
- `voxtype status` — show daemon status

---
### Whisper Model Management (voxtype uses whisper.cpp)

**Config:** `~/.config/voxtype/config.toml`
**Models dir:** `~/.local/share/voxtype/models/`
**Default model:** `small.en` (466 MB → ~244 MB quantized, ~3 GB VRAM)

**Model sizes (whisper.cpp, 4-bit quantized):**
| Model | Size | VRAM | Notes |
|-------|------|------|-------|
| tiny.en | ~39 MB | ~1 GB | Fastest, lowest accuracy |
| base.en | ~76 MB | ~2 GB | Good balance |
| **small.en** | **~244 MB** | **~3 GB** | **Current default** |
| medium.en | ~769 MB | ~5 GB | Better accuracy |
| large-v3-turbo | ~769 MB | ~5 GB | **Recommended for GPU** (fast + accurate) |
| large-v3 | ~1.5 GB | ~8 GB | Highest accuracy |

**On-demand loading:** `on_demand_loading = true`, `gpu_isolation = true` — models load only when transcribing, unload after.

**Switch model:**
```bash
# Interactive (downloads if needed)
voxtype setup model

# Or edit config directly
sed -i 's/model = "small.en"/model = "large-v3-turbo"/' ~/.config/voxtype/config.toml

# Temporary override
voxtype transcribe --engine whisper -- --model large-v3-turbo /tmp/voice.wav
```

**Model download:** `voxtype setup model` → select from list → downloads from HuggingFace (`ggerganov/whisper.cpp`)

**GPU isolation:** `gpu_isolation = true` — each transcription runs in isolated subprocess, unloads model after.

**Whisper limitation:** Misses question intonation — predicts statement ("I do understand my voice") over question ("Do you understand my voice?") due to statistical likelihood. Longer context or larger model helps marginally.

---

## Deadline Tracking System (User Workflow)

**Source of truth:** `~/.hermes/scripts/deadlines.tsv` (TSV: ISO date<TAB>label)
**Report script:** `~/.hermes/scripts/deadlines_report.sh` → formatted output
**Cron job:** `8790e7b7db10` fires 3×/day (09:00, 14:00, 19:00 IST)

**Format evolved for mobile readability:**
- Header: `📅 **Deadlines** — DD MMM`
- Next deadline: `🔴 **URGENT** — **N days**` + bold date + task
- Others: color bullets `🔴` ≤2d, `🟡` 3-7d, `🟢` >7d
- Format: `🟢 Day DD Mon — Task (N days)`

**Format evolution:** Started as simple list → added boxed header → added blank lines between items → removed box drawing chars (overflow on mobile) → current clean markdown with bold headers, `│` separators, color-coded urgency bullets.

**Cron job `8790e7b7db10`** delivers to multiple Discord channels (comma-separated in `deliver`: `discord:SNOWFLAKE_ID_PLACEHOLDER,discord:SNOWFLAKE_ID_PLACEHOLDER`).

**Update deadlines:** Edit `deadlines.tsv` (ISO date<TAB>label), script auto-sorts and filters future dates. Script at `~/.hermes/scripts/deadlines_report.sh` uses `date` for days-remaining, no external deps.