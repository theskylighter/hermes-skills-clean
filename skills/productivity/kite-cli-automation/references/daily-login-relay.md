# Filling the Daily Kite Login Without Storing a Secret

## The problem shape

- The access token dies around **06:00 IST** and there is **no refresh-token path** for third-party apps - the cut-off is a session boundary, not a refreshable token. Any "just refresh it" plan is a dead end.
- The usable mint window is roughly **06:00-09:15 IST**. A token minted the previous evening is dead before the next market open, so "log in at night instead" does not work.
- `kite auth login` needs an interactive TTY, and exposes no `--password`/`--totp` flags.
- Net effect: a long-lived job needs **one human action per trading day**. Design for that instead of fighting it.

## The safe automation shape: a transient relay

Both factors stay with the user; the laptop only forwards a value the user deliberately shares, straight into the login PTY. Nothing is written to disk - no password, no TOTP secret, no code.

- The token that comes out of `kite` is a **trading** session token (the embedded `api_key` is `kitecli`), not a read-only one. So caching a password + TOTP secret on disk is not "a portfolio reader on disk", it is order-placing authority on disk. That is why the relay shape exists.
- Two delivery routes for the second factor: **phone notification** (read over D-Bus, below) or **clipboard** (the user copies and sends it deliberately).

## Driving the login PTY

The prompt sequence is:

```
Log in to Kite
User ID [NDE959]:
Password:
<TOTP / verification-code prompt>
```

Rules, all verified:

- **Do NOT pass the user ID positionally.** `kite auth login NDE959` *skips the `User ID` prompt entirely* and jumps to `Password:`, which desyncs any prompt-driven loop. Start with a bare `kite auth login` - it pre-fills the saved client ID in brackets anyway.
- **Give the relay its own tmux socket**, independent of Hermes' pilot server, so it survives and can be attached to directly:
  `tmux -L kite-relay new-session -d -s kite-login -x 110 -y 32 "kite auth login"`
- **Detect the prompt from the pane's LAST non-empty line** (`tmux -L <sock> capture-pane -p -t <session>`). A hidden password field never echoes, so the last line is the reliable state indicator.
- **Send numeric codes with `-l`, then a separate Enter.** `tmux send-keys -t S -l "000000"` followed by `tmux send-keys -t S Enter`. Without `-l`, tmux parses digit runs as key names and the code silently never arrives - a failure that looks like "the code was never sent".
- **Gate every send on the prompt that expects it.** Never send a value unconditionally: the value lands in whatever prompt is showing. Sending a user ID at the `Password:` prompt submits a bogus password attempt to the broker.
- **Never print or log the pane.** Capture it only to learn which prompt is showing, then discard. A code prompt may echo its input, and the screen retains whatever it displayed.

## Reading the code from a phone notification (KDE Connect)

KDE Connect forwards phone notifications to the desktop and exposes each one over D-Bus - readable **with no notification daemon installed**.

```python
from gi.repository import Gio, GLib          # PyGObject is the clean binding
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
base = f"/modules/kdeconnect/devices/{device}/notifications"

# 1. list live notifications -> ['1', '2', ...]
bus.call_sync("org.kde.kdeconnect", base, "org.kde.kdeconnect.device.notifications",
              "activeNotifications", None, GLib.VariantType("(as)"),
              Gio.DBusCallFlags.NONE, 4000, None).unpack()[0]

# 2. read one notification's fields -> appName, title, text, ticker, ...
bus.call_sync("org.kde.kdeconnect", f"{base}/{pid}", "org.freedesktop.DBus.Properties",
              "GetAll",
              GLib.Variant("(s)", ("org.kde.kdeconnect.device.notifications.notification",)),
              GLib.VariantType("(a{sv})"), Gio.DBusCallFlags.NONE, 4000, None).unpack()[0]
```

Gotchas:

- **`isPluginEnabled` wants the PREFIXED plugin name** (`kdeconnect_clipboard`, `kdeconnect_notifications`). Querying the bare name returns `false` for every plugin and looks like the whole feature set is disabled when it is not.
- Discover the device with `kdeconnect-cli --list-available --id-only` (reachable + paired only; `--list-devices` also lists offline ones).
- **Match strictly**: a standalone 6-digit token *and* an auth hint in the app name or text. Bare 6-digit matching hits bank balances, delivery numbers and order ids.
- This route inherently sees **every** notification forwarded while it runs. Run it on demand rather than always-on, act only on a matched token, and print nothing else. Say this plainly to the user before they pick this route.
- If the app shows its code as an **in-app dialog rather than a notification**, this route cannot see it. Verify which one it is before promising hands-free login.

## Clipboard route (alternative, when the code is not a notification)

- Desktop-to-phone clipboard is automatic, but **Android 10+ blocks background clipboard reads**: phone-to-desktop needs an explicit "Send clipboard" tap in the KDE Connect notification (or root plus a bidirectional-clipboard Magisk module).
- Watch the desktop clipboard with `wl-paste --watch` on Wayland, `xclip` on X11.
- Prefer this route when the user would rather share only what they explicitly send - it sees nothing else. It also covers codes generated in an authenticator app, which post no notification at all.

## Verification before trusting the relay

Test the pieces, not the whole flow, and test the negatives:

- code extraction against fixtures - include a bank-style false positive and a 7-digit negative;
- a real D-Bus read of the live notification list;
- a tmux literal-send of `000000` to prove digits are not parsed as key names;
- prompt detection up to the password prompt.

Finish by confirming the session with an actual read (`session_status()` then a live holdings call) - not by reading the pane.
