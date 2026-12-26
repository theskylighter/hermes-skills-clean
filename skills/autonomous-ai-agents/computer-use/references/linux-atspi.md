# Linux AT-SPI Automation Patterns

**Use when:** driving Linux apps on Wayland (niri, sway, Hyprland, GNOME/KDE Wayland) where X11/XWayland is unavailable or unreliable, and you need to click, type, or read UI state via the AT-SPI accessibility tree using the `mcp__computer_use_linux__*` MCP tools.

**Not for:** web page content (use `browser_exec`), file edits (use `read_file`/`write_file`), shell commands (use `terminal`), or macOS/Windows.

Reference for driving Linux apps via the `mcp__computer_use_linux__*` MCP tools (AT-SPI accessibility tree).

## Core principle: use element indices, not coordinates

**AT-SPI coordinates are window-relative** — the tree's `bounds` have (0,0) at the window frame, NOT absolute screen coordinates. On multi-monitor setups (eDP1 + HDMI, niri workspaces), the window's absolute position is UNKNOWN to the tool. Coordinate clicks will land on the wrong monitor.

**Use element indices via `perform_action` instead:**

```python
# 1. Get fresh accessibility tree for target window
get_app_state(window_id=WINDOW_ID)

# 2. Search for element indices
get_tree_page(query="discount", tree_path=PATH)
# → returns nodes with stable `index` (e.g., 247 for entry, 248 for button)

# 3. Activate entry field (focuses via AT-SPI, not pixel click)
perform_action(action="activate", element_index=247)

# 4. Clear field (React inputs need explicit clear)
type_text(text="<ctrl>a<backspace>")

# 5. Type new value
type_text(text="FRACTION15")

# 6. Press button via AT-SPI
perform_action(action="press", element_index=248)
```

## Why this works

- `perform_action` targets the accessibility object directly — monitor position irrelevant
- Element indices are stable within a single tree snapshot
- Re-query tree after each state change to get fresh indices
- `activate` on an entry field = focus + caret placement; `press` on button = click

## Window focus on niri/Wayland

Focus can bounce back to previously focused window after `activate_window`.

**Pattern:**
```python
activate_window(window_id=TARGET)
list_windows()  # verify "focused": true
# if false, re-activate
get_app_state(window_id=TARGET)  # also confirms focus via "focused": true in window_context
```

Always verify before any input action.

## React input fields

React-controlled inputs often don't expose value changes through AT-SPI (tree shows stale cached value).

- Trust the action was sent; don't rely on tree text content for verification
- Always clear with `Ctrl+a` then `BackSpace` before typing
- Use `press_key` for actual key events — `type_text` sends literal text like "<ctrl>a<backspace>" instead of interpreting it
- **Clear pattern**: `press_key(key="Ctrl+a")` → `press_key(key="BackSpace")` → `type_text(text="NEW_VALUE")`
- **press_key vs type_text**: `press_key` sends real key events via ydotool (works for modifiers like Ctrl+a); `type_text` sends literal Unicode text via wtype (use only for the actual value, not control sequences)

## When to use browser_exec instead of AT-SPI for web forms

For web page content (checkout pages, discount fields, form inputs), **browser_exec is more reliable than AT-SPI**:

- AT-SPI reads the accessibility tree which caches stale React state
- browser_exec drives a headless Chromium via CDP — direct DOM access
- Use `js()` to set input values directly: `document.getElementById('id').value = 'CODE'; dispatchEvent(new Event('input', {bubbles: true}))`
- Click buttons via `js("document.querySelectorAll('button').forEach(b => { if(b.textContent.toLowerCase().includes('apply')) b.click(); })")`
- Wait for state changes with `wait_for_load()` and verify via `js('document.body.innerText')`

**Pattern**: Use AT-SPI for native desktop apps; browser_exec for web page DOM interaction.

## Checkout session handling

E-commerce checkout sessions expire quickly (often 5-15 minutes).

- Always re-navigate to the checkout URL before testing codes
- Verify page loaded: check for expected product name / total price in `js('document.body.innerText')`
- If page shows error state ("problem with checkout"), refresh and wait for fresh session
- Test one code to confirm error validation works before batch testing

## Discount code validation patterns

Many e-commerce sites accept codes without validation error but don't apply discount if:

- Product is already on sale / discounted
- Minimum order value not met
- Code is user-specific (loyalty, welcome, email-bound)
- Cart contains excluded items

**Verify actual discount applied** by checking:
```python
page_text = js('document.body.innerText')
if 'Total\n1 item\nINR' in page_text:
    total_match = re.search(r'Total\n1 item\nINR\n(₹[\d,]+\.?\d*)', page_text)
    discount_match = re.search(r'Discount\n(₹[\d,]+\.?\d*)', page_text)
    total = total_match.group(1) if total_match else '?'
    discount = discount_match.group(1) if discount_match else '₹0.00'
    if total != original_total:
        print(f'DISCOUNT APPLIED: {total}, Discount: {discount}')
```

Don't trust "code accepted" (no error) = discount applied.

## Tool reference

| Tool | Purpose |
|------|---------|
| `list_windows` | List all windows with focus state, workspace, PID |
| `activate_window` | Focus a window by window_id |
| `get_app_state` | Get AT-SPI tree for a window (scoped to window_id) |
| `get_tree_page` | Search/filter tree nodes by query (name, role, text) |
| `perform_action` | Invoke AT-SPI action on element_index: `activate`, `press`, `clickAncestor` |
| `type_text` | Send keystrokes via wtype (Wayland virtual keyboard) — **sends literal text, does NOT interpret `<ctrl>a` etc.** |
| `press_key` | Send actual key events via ydotool (e.g., `Ctrl+a`, `BackSpace`, `Return`) |
| `click` | Absolute screen coordinate click (AVOID on multi-monitor) |
| `screenshot` | Capture window (requires window bounds — often fails) |

## Common pitfalls

| Pitfall | Fix |
|---------|-----|
| Click coordinates from tree bounds land on wrong monitor | Use `perform_action` with element indices |
| Window focus reverts after activate | Verify with `list_windows`, re-activate if needed |
| Typed text appends instead of replaces | Clear with `<ctrl>a<backspace>` first |
| AT-SPI tree shows old value after typing | Tree caches React state; trust action was sent |
| Element index stale after state change | Re-query tree with `get_app_state` after each action |
| Desktop session is locked (lock screen showing) | `activate_window` returns `ok: false`, `focused: false`; screenshots show lock screen. **Fix**: User must unlock session first. No tool can bypass OS lock screen. Verify session is unlocked before attempting automation. |
| Session auto-locks frequently (GDM on Niri) | GNOME gsettings don't control GDM lock. **Fix**: Install `swayidle` with long timeouts (24h+) and add to niri config `spawn-at-startup "swayidle" "-w" "timeout" "86400" "" "timeout" "172800" "" "timeout" "259200" "" "before-sleep" ""`. Niri config typically at `~/.config/niri/config.kdl` or `~/dotfiles/.config/niri/config.kdl`. |

## Example: discount code entry

```python
# Window verified focused
activate_window(window_id=218)
list_windows()  # confirms focused: true

# Get tree, find discount elements
get_app_state(window_id=218)
get_tree_page(query="discount", tree_path=PATH)
# → entry index=247, button index=248

# Clear + type + apply
perform_action(action="activate", element_index=247)
press_key(key="Ctrl+a")
press_key(key="BackSpace")
type_text(text="FRACTION15")
perform_action(action="press", element_index=248)
```

## Media control on lock screen (GDM/Niri)

**The GDM lock screen exposes a media player widget in the top bar** that shows current track and play/pause state. It responds to global media keys via `press_key` (ydotool):

```python
# Space = play/pause toggle (works even on lock screen)
press_key(key="Space")

# Other media keys (if ydotool supports them)
press_key(key="XF86AudioPlay")
press_key(key="XF86AudioPause")
press_key(key="XF86AudioNext")
press_key(key="XF86AudioPrev")
```

**Verification**: Screenshot the lock screen and check the media widget — pause bars (`||`) = playing, play triangle (`▶`) = paused.

**Remote unlock via SSH + Tailscale** (when physical access unavailable):
```bash
# From remote machine
tailscale ip -4  # get machine IP
ssh user@<tailscale-ip>
loginctl list-sessions
loginctl unlock-session <SESSION_ID>  # session with Type=wayland, Seat=seat0
```

Requires polkit rule for `org.freedesktop.login1.unlock-session`:
```bash
sudo tee /etc/polkit-1/rules.d/50-unlock-session.rules <<'EOF'
polkit.addRule(function(action, subject) {
    if (action.id == "org.freedesktop.login1.unlock-session" &&
        subject.isInGroup("wheel")) {
        return polkit.Result.YES;
    }
});
EOF
```

## DMS (Dux Modular Shell) lock screen & idle management

**When the user runs DMS as their shell** (Wayland compositor with DMS greeter), the lock screen is managed by DMS, not GDM/swayidle. Idle timeouts are configured in DMS settings:

**Config location:** `~/.config/dms/settings.json` (or `~/dotfiles/.config/dms/settings.json` if dotfile-managed)

**Key settings to disable auto-lock:**
```json
"acLockTimeout": 0,
"batteryLockTimeout": 0,
```
- `acLockTimeout`: seconds before lock on AC power (default 1800 = 30 min)
- `batteryLockTimeout`: seconds before lock on battery (default 600 = 10 min)
- Set to `0` to disable entirely

**Apply changes:** Restart DMS service
```bash
systemctl --user restart dms
```

**DMS lock screen media widget** also responds to `press_key(key="Space")` for play/pause (same as GDM). Screenshot verification works the same way.

**DMS config reload** (if service restart not needed):
```bash
dms ipc call lock lock  # test lock
dms ipc call lock unlock  # unlock
```

## MPRIS media control via playerctl (browser-agnostic)

**When automating media playback on Linux** (Spotify, Firefox, Chrome, mpv, etc.), use `playerctl` via MPRIS/DBus instead of AT-SPI or global keys. Works regardless of which app has focus, works on lock screen, and doesn't require window focus.

```bash
# List available players
playerctl -l

# Control specific player (e.g., firefox.instance_1_7928)
playerctl -p firefox.instance_1_7928 pause
playerctl -p firefox.instance_1_7928 play
playerctl -p firefox.instance_1_7928 next
playerctl -p firefox.instance_1_7928 previous
playerctl -p firefox.instance_1_7928 status
```

**Common players on this system:**
- `firefox.instance_*` — Firefox (including Spotify Web Player)
- `spotify` — Spotify desktop app
- `mpv` — mpv player
- `chromium.instance_*` — Chrome/Chromium-based browsers

**Verification:** `playerctl status` returns `Playing` or `Paused` — reliable confirmation without screenshot.

**Why prefer playerctl over global keys:**
- Targets specific player instance (multiple players can run simultaneously)
- No focus/window management needed
- Works via DBus/MPRIS — reliable even when app is minimized or on another workspace
- Scriptable for batch operations

**When to use global keys (Space/XF86AudioPlay) instead:**
- Only one media player running and you want simplest approach
- Lock screen media widget (GDM/DMS) — responds to global keys
- Player doesn't expose MPRIS interface

## Niri config locations for dotfile-managed setups

Users managing configs with tools like DMS (Dotfile Management System), stow, or chezmoi often place niri config outside `~/.config/niri/`. Common locations:

| Setup | Typical config path |
|-------|---------------------|
| Standard | `~/.config/niri/config.kdl` |
| DMS / stow / dotfiles repo | `~/dotfiles/.config/niri/config.kdl` |
| chezmoi | `~/.local/share/chezmoi/dot_config/niri/config.kdl` |
| NixOS / home-manager | `/etc/niri/config.kdl` or flake-managed |

**Always check `ls -la ~/.config/niri` first** — if it's a symlink, follow it to find the real config. The `spawn-at-startup` entries for idle daemons (swayidle) must go in the actual config file niri reads.