# Raw MCP AT-SPI Tools for XWayland Apps on Niri

When the Hermes `computer_use` tool is unavailable or problematic, the raw cua-driver MCP tools (`mcp__computer_use_linux__*`) can drive XWayland applications (browsers, Electron apps) on Niri Wayland via AT-SPI.

## Available Tools

| Tool | Purpose |
|------|---------|
| `mcp__computer_use_linux__list_windows` | List all windows with IDs, titles, workspaces, focus state |
| `mcp__computer_use_linux__activate_window` | Focus a window by `window_id` |
| `mcp__computer_use_linux__get_app_state` | Get accessibility tree + screenshot for a window (pass `window_id` to scope) |
| `mcp__computer_use_linux__get_tree_page` | Search the cached accessibility tree JSON by query (role, name, text) |
| `mcp__computer_use_linux__click` | Click at absolute coordinates (x, y) |
| `mcp__computer_use_linux__type_text` | Type text via wtype (Wayland virtual keyboard) |
| `mcp__computer_use_linux__perform_action` | Invoke AT-SPI actions on an element (press, click, etc.) |

## Working Workflow (Validated)

```python
# 1. Find target window
windows = mcp__computer_use_linux__list_windows()
# → pick window_id from result

# 2. Activate it
mcp__computer_use_linux__activate_window(window_id=218)

# 3. Get scoped accessibility tree (pass window_id for XWayland apps)
state = mcp__computer_use_linux__get_app_state(window_id=218)
# → tree saved to /run/user/1000/computer-use-linux/trees/tree-<id>.json

# 4. Search tree for target element
page = mcp__computer_use_linux__get_tree_page(query="apply", tree_path=state.tree_path)
# → returns element with bounds {x, y, width, height}

# 5. Click at center of bounds
x = bounds.x + bounds.width // 2
y = bounds.y + bounds.height // 2
mcp__computer_use_linux__click(x=x, y=y)

# 6. For text input: click field first, then type
mcp__computer_use_linux__click(x=field_x, y=field_y)
mcp__computer_use_linux__type_text(text="FRACTION15")
```

## Key Findings

- **XWayland apps expose AT-SPI trees** — Zen Browser, Chrome, Electron apps work
- **Scoped `get_app_state(window_id=...)` returns only that window's tree** — cleaner than full desktop
- **Tree is saved to JSON file** — use `get_tree_page` to search without re-capturing
- **`type_text` uses wtype** — Wayland-native, works in XWayland apps
- **Coordinates are absolute screen coordinates** — from the tree's `bounds`
- **No screenshot returned for scoped window** — `screenshot_error: "targeted screenshot requires window bounds"` — rely on tree bounds
- **`activate_window` claims success but focus reverts** — especially with multi-window Zen Browser on Niri; **always verify with `list_windows` immediately after activation** before proceeding with clicks/typing
- **React/Web input fields ignore synthetic keystrokes** — AT-SPI tree shows stale cached value; `type_text` + `perform_action(activate)` don't update the actual DOM; use browser automation (Playwright via `browser_exec`) for reliable web form interaction
- **Checkout/session tokens expire** — refresh the page before testing codes; stale sessions redirect to homepage

## When to Use This vs `computer_use` vs `browser_exec`

| Situation | Approach |
|---------|----------|
| `computer_use` tool works | Prefer `computer_use` (higher-level, handles snapshots/indices) |
| `computer_use` fails on XWayland app | Try raw MCP AT-SPI tools (this workflow) |
| Need text extraction from UI | Use `grim` + `vision_analyze` (Gemini) per Tier 2 |
| Pure Wayland apps (no XWayland) | Raw MCP tools return empty — use ydotool fallback |
| **Web form interaction (inputs, buttons, dropdowns)** | **Use `browser_exec` (Playwright) — directly manipulates DOM via JavaScript; far more reliable than synthetic keystrokes** |
| **Checkout/session-based pages** | **Use `browser_exec` with fresh navigation — sessions expire; AT-SPI cannot refresh** |

## Pitfalls

- **Window IDs change** — always re-run `list_windows` before acting
- **`activate_window` claims success but focus can revert** — especially with multi-window Zen Browser on Niri; **always verify with `list_windows` immediately after activation** before proceeding with clicks/typing
- **Tree bounds may not match visual position exactly** — verify with screenshot if critical
- **`type_text` doesn't verify field contents** — re-capture tree to confirm
- **No element indices** — must use coordinates from tree bounds
- **Only works for XWayland apps** — pure Wayland apps (native GTK4/Qt6 on Wayland) expose no AT-SPI tree

## Example: Fraction 9 Coffee Checkout (This Session)

```python
# Window: "Checkout - Fraction 9 Coffee Roasters — Zen Browser" (window_id=218)
# Discount code field: bounds {x: 646, y: 296, width: 333, height: 48} → click center (812, 320)
# Apply button: bounds {x: 980, y: 303, width: 58, height: 35} → click center (1009, 321)
```
