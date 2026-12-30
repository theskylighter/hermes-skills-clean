# OpenSky Linux Installation Details

## Download

Latest release: v0.9.21
- AppImage: https://github.com/saadkamal/opensky/releases/download/v0.9.21/Opensky-0.9.21-linux-x64.AppImage
- tar.gz: https://github.com/saadkamal/opensky/releases/download/v0.9.21/Opensky-0.9.21-linux-x64.tar.gz
- SHA256SUMS: https://github.com/saadkamal/opensky/releases/download/v0.9.21/SHA256SUMS

## Launch flags

- `--disable-gpu` — required when no GPU acceleration is available (this machine)
- `--ozone-platform=x11` — use X11 platform on Wayland sessions
- `--ozone-platform=wayland` — use native Wayland

## Custom OpenAI-compatible provider (e.g. OmniRoute)

OpenSky supports any OpenAI-compatible gateway via `Settings → Connection → OpenAI-compatible API`, or via environment variables:

- `OPENSKY_CUSTOM_BASE_URL` — gateway base URL, e.g. `http://127.0.0.1:20128/v1`
- `OPENSKY_CUSTOM_API_KEY` — bearer key for the gateway
- `OPENSKY_MODEL` — optional model ID override

Set `provider` to `"custom"` and `customBaseUrl` in `~/.config/Opensky/preferences.json`, with the model ID under `models.custom`. Verify the model through the gateway first (`GET /v1/models` with the same bearer key).

## Platform notes

- Full control (screen capture + click + type via model) works on X11, GNOME (Wayland desktop portal), and Hyprland — NOT on niri/Sway
- niri/Sway runs in limited local mode only: `scroll`, `screenshot`, `open`, `label`. No model requests, no clicks, no typing.
- Uses `wtype`/`wlrctl`/`grim` for input/capture on Hyprland
- Desktop portal screen-share permission required on first run
- Voice not included on Linux — add your own Whisper server if needed
- Built-in commands work without an account or API key

## niri/Sway experimental mode

`OPENSKY_WAYLAND_LOCAL=1 opensky --ozone-platform=wayland --disable-gpu`. Skips GUI onboarding, model setup, screen sharing, and model requests entirely — accepts only `scroll`, `screenshot`, `open`, and `label` commands in the bar. Requires `XDG_CURRENT_DESKTOP` to include `niri` or `sway`, `NIRI_SOCKET` set to the compositor socket (e.g. `/run/user/1000/niri.wayland-1.<pid>.sock`), `niri msg` or `swaymsg` to work, and `wlrctl` + `grim` + `wl-clipboard` installed. Without `NIRI_SOCKET` OpenSky exits with "OPENSKY_WAYLAND_LOCAL requires a niri or Sway Wayland session."

## First-run state

Check `~/.config/Opensky/preferences.json` for `setupStep` (e.g. `chatgpt` means model/API key not yet chosen — onboarding still pending). When using a custom provider, `setupStep` may remain `chatgpt` until onboarding is completed through the GUI.

## App behavior

- appimagelauncher on this machine intercepts AppImages copied to `~/.local/bin/` and moves them to `~/Applications/opensky_<hash>`, breaking the `~/.local/bin/` path. Recreate it as a symlink to the Applications path.
- AppImage auto-updates once a day if in a writable directory
- Auto-update can be turned off under Settings → More → Updates
- Keep the AppImage in a writable directory for in-app updates
