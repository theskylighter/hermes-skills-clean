---
name: desktop-agent-setup
description: "Install and configure desktop AI control agents on Linux"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
tags: [desktop-agent, installation, linux, setup]
category: devops
metadata:
  hermes:
    tags: [desktop-agent, installation, linux, setup]
    related_skills: []
---

# Desktop AI Agent Setup

Install and configure desktop AI control agents (OpenSky, Freefall, Airglide) on Linux so the user can control their computer by voice or text.

## When to Use

Use this skill when installing a desktop AI agent that sees the screen and drives mouse/keyboard on this Linux machine.

## Procedure

### Step 1 — Check platform support before downloading

Verify the agent has a Linux build:
- OpenSky: Linux x64 AppImage ✅
- Freefall: Linux AppImage ✅ (Windows/Linux in preview)
- Airglide: macOS (Apple Silicon) + Windows only — no Linux build ❌

If no Linux build exists, stop and tell the user. Do not attempt workarounds.

### Step 2 — Download from GitHub releases

Download the Linux AppImage and its SHA256SUMS:

```
cd ~/.cache/<agent-name>
curl -sL -m 30 -o SHA256SUMS "https://github.com/<owner>/<repo>/releases/download/<tag>/SHA256SUMS"
curl -sL -m 300 -o <appimage-file> "<asset-download-url>"
```

### Step 3 — Verify SHA-256

```
sha256sum <appimage-file>
```

Compare against SHA256SUMS. Abort if the hash does not match.

### Step 4 — Install to ~/.local/bin

```
cp <appimage-file> ~/.local/bin/<agent-name>
chmod +x ~/.local/bin/<agent-name>
```

### Step 5 — Configure

Create ~/.config/<agent-name>/config.toml if the agent reads one. Config directory names are case-sensitive and differ per agent: Freefall uses ~/.config/freefall/ (lowercase), OpenSky uses ~/.config/Opensky/ (capital O).

For Freefall:

```
provider = "openai-compatible:<model-string>"
[base_urls]
openai-compatible = "http://127.0.0.1:20128/v1"
```

Store secrets in `~/.config/<agent-name>/credentials.env` with `chmod 600`. Freefall does not auto-source this file — export `OPENAI_COMPATIBLE_API_KEY` from it before launching.

For OpenSky's custom OpenAI-compatible provider (e.g. OmniRoute):

- Set `provider` to `"custom"` and `customBaseUrl` to the gateway base URL in `~/.config/Opensky/preferences.json`
- Set the custom model ID under `models.custom`
- Supply the key via env vars `OPENSKY_CUSTOM_API_KEY` and `OPENSKY_CUSTOM_BASE_URL` before launching — OpenSky reads both from the environment and ignores saved keys unless they match
- Example preferences.json: `{"provider":"custom","customBaseUrl":"http://127.0.0.1:20128/v1","models":{"custom":"antigravity/gemini-3.1-flash-lite"}}`
- Verify the model through the gateway first (`GET /v1/models` with the same bearer key) before pointing OpenSky at it

### Step 6 — Launch

```
export DISPLAY=:0 XDG_CURRENT_DESKTOP=niri XDG_SESSION_TYPE=wayland
<agent-name> --disable-gpu
```

Always pass `--disable-gpu` on this machine unless GPU acceleration is confirmed. On niri/Wayland with Xwayland `:0`, set `DISPLAY=:0` before launching.

niri/Sway experimental mode (OpenSky only): OPENSKY_WAYLAND_LOCAL=1 opensky --ozone-platform=wayland --disable-gpu. Skips GUI onboarding, model setup, screen sharing, and model requests entirely — accepts only scroll, screenshot, open, and label commands in the bar, no clicks or typing. Requires XDG_CURRENT_DESKTOP to include niri or sway, NIRI_SOCKET set to the compositor socket (e.g. /run/user/1000/niri.wayland-1.<pid>.sock), niri msg or swaymsg to work, and wlrctl plus grim plus wl-clipboard installed. Without NIRI_SOCKET OpenSky exits with "OPENSKY_WAYLAND_LOCAL requires a niri or Sway Wayland session."

Full control (screen capture + click + type via model) is NOT supported on niri/Sway. It works on GNOME (Wayland desktop portal), Hyprland, or X11. If the user needs model-driven desktop control on niri, launch OpenSky in a GNOME or X11 session instead, or accept the limited local command set.

### Step 7 — Verify

- Process running: `pgrep -af <agent-name>` — Electron agents spawn a main process plus GPU and renderer processes; expect 10+ processes for OpenSky.
- Control socket: `ls -la ~/.<agent-name>/control-*.sock`
- First-run state: check `~/.config/Opensky/preferences.json` for `setupStep` (e.g. `chatgpt` means model/API key not yet chosen — onboarding still pending).
- If the agent exposes a model endpoint, test `GET /v1/models`

## Pitfalls

- **Electron GPU crash without --disable-gpu**: Electron-based agents (OpenSky) crash on GPU process launch when no GPU acceleration is available. Always pass `--disable-gpu` on this machine.
- **No display server**: If `$DISPLAY` is unset and no Xwayland/Wayland session exists, the agent fails with "Missing X server or $DISPLAY." Check `pgrep -af "Xwayland|niri|wayland"` first.
- **Desktop portal screen sharing**: On GNOME/niri Wayland, `xdg-desktop-portal` must be running (`pgrep -af xdg-desktop-portal`). OpenSky requests screen-share permission on first run via the portal dialog — press "Choose a screen" and enable "Allow Remote Interaction" before it can see or control the desktop.
- **Freefall credentials not auto-sourced**: Freefall does not source `credentials.env` automatically. Export `OPENAI_COMPATIBLE_API_KEY` from it before launching, or the model connection will fail.
- **OpenSky config directory is case-sensitive**: `~/.config/Opensky/` (capital O); Freefall uses `~/.config/freefall/` (lowercase).
- **Airglide has no Linux build**: castor639/airglide builds only for macOS (Apple Silicon) and Windows (a community Linux port PR is open upstream but unmerged as of Dec 2026). Do not attempt to install it on this machine.
- **Voice not included on Linux**: OpenSky does not include speech recognition on Linux; type-only unless you add your own Whisper server.
- **niri mode does not use model requests**: OpenSky's niri/Sway local mode skips model setup entirely — a configured custom endpoint (OmniRoute or otherwise) is ignored. Only `scroll`, `screenshot`, `open`, and `label` commands work. For model-driven desktop control on niri, launch OpenSky in a GNOME or X11 session instead.
- **appimagelauncher relocates AppImages**: On this machine, appimagelauncher intercepts AppImages copied to `~/.local/bin/` and moves them to `~/Applications/opensky_<hash>`, creating a desktop entry. The `~/.local/bin/` path then breaks. Recreate it as a symlink to the Applications path so `agent-name` keeps working.

## References

- `references/opensky-linux.md` — OpenSky Linux-specific installation details, launch flags, and platform notes
- `references/freefall-config.md` — Freefall config and credential locations, launch requirements