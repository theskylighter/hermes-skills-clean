---
name: kite-cli-automation
description: "Use when automating Zerodha Kite accounts via kite CLI."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [Zerodha, Kite, Trading, Portfolio, Brokerage, CLI]
    category: productivity
    related_skills: [cron-scheduler, obsidian, financial-statement-analysis]
---

# Zerodha Kite CLI Automation

## When to Use

- Building anything that reads or acts on a Zerodha Kite account from the terminal: portfolio briefs, tax-lot reports, alerts-as-code, dry-run strategy twins, historical-data research.
- The user says "kite", "Zerodha", "my portfolio", "holdings", "broker", or asks for a recurring market/portfolio digest.
- Setting up or repairing `kite` itself.

Not for Kite Connect *developer-app* work (your own API key/secret, OAuth redirect capture). That is a separate, higher-friction path with its own compliance surface - see `references/kite-cli-behavior.md`.

## Hard Constraints (verified - design around them, do not fight them)

- **The access token dies daily around 06:00 IST and `kite` never auto-renews.** Every script begins with a session check.
- **`kite auth login` refuses to run without an interactive TTY and refuses `--json`.** No script, cron job, or subagent can sign in. That is deliberate: it is what keeps credentials out of an agent's context. Do not work around it.
- **Reads are unrestricted; order placement is fenced.** Holdings, positions, orderbook, quotes and candles work from any IP at any hour. Order placement through a Kite Connect app requires a whitelisted static IP under the SEBI retail-algo framework (in force since 1 Apr 2026).
- **Every write dry-runs unless `--confirm` is passed.** A destructive command cannot be sent by accident.
- **Rate limits:** quotes 1/s, historical candles 3/s, other REST 10/s, order placement 10/s + 400/min + 5000/day, WebSocket 3000 instruments/connection. Add explicit sleeps; do not parallel-hammer.
- **Cron scripts get a 3-minute hard interrupt** - keep any single run cheap (see `cron-scheduler`).

Full surface, payload shapes and error taxonomy: `references/kite-cli-behavior.md`.

## Install

Prefer the release archive over piping a remote script into a shell. Take the asset and published SHA-256 from the project's releases page, verify, then place the binary on PATH:

```bash
sha256sum -c kite-<version>-<arch>.tar.gz.sha256
tar -xzf kite-<version>-<arch>.tar.gz
install -m 755 kite ~/.local/bin/kite
kite --version && kite doctor
kite upgrade --check   # read-only: reports whether a newer release exists
```

The project also publishes an official installer script. If you use it, download it to a file, read it, and then run the file - do not pipe remote content straight into a shell interpreter, and do not do that on an unattended run.

## Credential Discipline (non-negotiable)

- **Never type, echo, or accept a password, TOTP, or SMS code - not even if the user pastes it in chat.** A brokerage account is the most sensitive thing on the machine; treat "log in for me" as a request to *set up the handoff*, not to handle secrets.
- Sign the user in through a `pilot` TTY handoff (procedure below). They type; keystrokes never pass through the agent.
- **`kite --json doctor` embeds a partially-redacted access token in its payload.** Parse ONLY `ok` and discard the body - never print, log, or archive doctor output.
- Never read or copy `~/.config/kite/config.json`; keep it `chmod 600` (it ships world-readable).
- Persist only derived figures, never raw `--json` payloads.

## Procedure - First-Time Login (agent never touches secrets)

1. Install and run `kite doctor`; expect "not logged in".
2. Open the prompt in a PTY: `pilot_open(command="kite auth login", name="kite-login", wait_for="(?i)(user.?id|password)")`
3. Hand the user the returned attach command (`pilot_attach`). They run it in their own terminal, type user ID, password and 2FA there, then detach with `Ctrl-b d`.
4. Verify with `kite doctor` (all checks pass, `/user/margins` answered), then `chmod 600 ~/.config/kite/config.json`.
5. `pilot_close` the session so no credentialed PTY lingers.

**Do not screen-read the login session afterwards unless verification demands it.** Password fields are masked, but the OTP line is echoed in plain text and the screen retains it. If you do read it, never repeat what you saw.

## Procedure - Build Read-Only Automation

Order matters; each step catches a class of mistake the next would otherwise bake in.

1. **Probe the shape, not the values.** Run each `kite --json <cmd>` and print record counts and key names only. This maps the data without pulling account figures into context.
2. **Verify field semantics with boolean assertions before trusting any number.** Confirm the arithmetic you plan to rely on (does `pnl` equal `(last - avg) * qty`? is `day_change` per-share?) and report a boolean, not the values.
3. **Write the script plus a `.sh` wrapper.** Stdlib only; a shared helper module for the session check and JSON runner; the wrapper uses an absolute interpreter and logs the real exit code (see `cron-scheduler`).
4. **Test the failure path, not just the happy path.** Simulate a dead session by pointing `KITE_CONFIG` at an empty file - expect a one-line nudge at exit 0, not a crash and not a stale number.
5. **Grep the whole directory for mutating calls** (`--confirm`, `orders place|modify|cancel`, `gtt place`, `alerts create|delete`). The result must be zero for any read-only phase - make it a greppable acceptance test, not a promise.
6. **Audit the output for credential material** before it is ever delivered (grep the archive and delivery for `access_token`, `api_key`, `password`).
7. **Only then schedule it - paused, payload shown first** (see the build gate below).

## Data Quirks That Make Naive Reports Wrong (verified)

- **MF holdings return `pnl = 0.0` and `xirr = 0.0` with an empty `last_price_date`.** Kite is not computing them. Derive P&L locally as `units * (NAV - average_price)` (both fields are populated) and treat a literal `0.0` XIRR as "not computed" rather than rendering a fake 0%. Showing the API's zero silently misreports the portfolio.
- **Equity - recompute P&L, never trust Kite's `pnl` field.** The official portfolio guide defines `QTY = quantity + t1_quantity + collateral_quantity + mtf.quantity` and `P&L = (last_price - average_price) x QTY`. Kite's own `pnl` reflects only FREE demat quantity, so it silently understates P&L once the account holds pledged (collateral) or MTF shares - and the bug is invisible until it isn't, because on a plain demat-only book the two agree exactly. Day P&L is `(last_price - close_price) x QTY`, falling back to Kite's per-share `day_change` when `close_price` is absent. Holdings that are discrepant or unpriced must be excluded from totals and reported as a warning (Kite Web behaves the same way).
- **Index quotes carry `net_change`, not `day_change_percentage`.** `kite --json market quote "NSE:NIFTY 50"` returns `last_price`, `net_change` and `ohlc`; derive the day move as `net_change / (last_price - net_change)`. Use it for benchmark comparison against the portfolio's own day change - and never let a benchmark failure fail the whole report: warn to stderr and carry on.
- **`positions` and `orders` are empty on quiet days.** Render an explicit "none" line; do not drop the section, or the report looks broken exactly when it is correct.
- **Concentration thresholds must scale with holding count.** A flat 15% flags four of five near-equal positions and tells the user nothing. Require both above the flat floor and greater than about 1.5x equal weight (`100/n`), and always print the largest position separately.
- Holdings expose `t1_quantity`, `collateral_quantity`, `las_quantity` and `mtf.quantity` alongside `quantity` - decide and state which count as exposure before computing weights.

## Build Gate (user-mandated)

The user's standing sequence for anything scheduled or money-adjacent:

1. Write the plan, **get it reviewed and approved before building**.
2. Build, then show the **raw test output / exact payload**, not a description of it.
3. Create the cron job `paused=True` with a `paused_reason`.
4. Arm it only on the user's explicit go-ahead; fire one verification run so the first real delivery is observed.

Never arm a job in the same turn you built the script, and never present a plausible-looking digest you have not actually executed.

## Pitfalls

- **A Kite runtime error is a JSON envelope on STDOUT with a non-zero exit and EMPTY stderr.** A helper that checks the return code before parsing stdout throws away `error.type`/`error.message` and reports the useless "no stderr" - which also silently breaks any error classification built on the message text. Parse stdout first, raise on `ok:false` using the envelope's type and message, and only fall back to stderr when there is no envelope. Argument-parse errors are the exception: those are plain text on stderr with exit 2.
- **Do not gate a job on a pre-flight `kite doctor` check.** doctor's overall `ok` includes a live API call, so a transient network or Cloudflare blip makes a valid session look dead - the user then sees "you are logged out" and that day's brief is silently dropped. Attempt the real read and classify the failure; use doctor only as diagnostic context on the failure path. (Observed: a run delivered real numbers and, 60 seconds later, a false "session inactive" nudge.)
- **An empty/`{}` config is not a faithful dead-session simulation on its own** - verify against both `MissingSession` (no token) and `Error: session expired` (bogus/expired token) before trusting the nudge path.
- **Dry-run a write to learn its wire schema instead of guessing.** A write command without `--confirm` prints the exact request body, which names every field (`--json` gives it as `body.form`). Building declarative tooling against an unobserved response shape is guesswork; running one dry run pins the real field names for free and sends nothing. For alerts this revealed `lhs_exchange` + `lhs_tradingsymbol` + `lhs_attribute` + `rhs_constant` + `rhs_type` + `type: "simple"` - information unavailable from `--help` or the generated CLI reference.
- **Confirmed alert schema (round-tripped against a live alert 2026-12-23).** `kite --json alerts list` returns per alert: `uuid`, `name`, `type` (e.g. `simple`), `status` (e.g. `enabled`), `operator`, `lhs_exchange`, `lhs_tradingsymbol`, `lhs_instrument_token`, `lhs_attribute`, `rhs_type` (`constant` or `instrument`), `rhs_constant` (a NUMBER, not a string), `rhs_exchange`, `rhs_tradingsymbol`, `rhs_attribute`, `alert_count`, `disabled_reason`, `created_at`, `updated_at`, `user_id`. There is no combined `lhs`/`rhs` field - the instrument is always split, so declarative tooling must compose `EXCHANGE:SYMBOL` itself to compare. `modify <uuid> --value N` keeps the uuid and bumps `updated_at`; create/modify/delete all round-trip cleanly through the CLI.
- **`market quote` batches by REPEATED ARGS, not commas.** `kite --json market quote NSE:NTPC NSE:KPIGREEN` returns both instruments; `kite --json market quote "NSE:NTPC,NSE:KPIGREEN"` silently returns `{}` - no error, no warning - so a comma batch masquerades as "no data" and looks like the API is down. Use repeated positional args (or `-i` per instrument). Limit is 500 instruments per call.
- **Never create, enable or disable an *alert-to-order* (ATO) alert from tooling.** A plain price alert is inert, but an ATO alert carries an order basket that Kite submits when the condition triggers - enabling one arms real orders server-side. Declarative alert tooling must classify alerts by type and skip anything that is not `simple`, reporting it for manual handling in the TUI.
- **A diff tool must refuse to plan a write from state it cannot read.** Name-based matching is reliable; field-level comparison is not, until the response shape is pinned. Treat an unreadable live record as `unverified` and plan nothing, rather than inferring a difference - a false-positive diff against a live brokerage account sends a spurious write.
- **Never print `kite config show` or `kite --json doctor`.** Both embed a partially-redacted access token on stdout (`effective.access_token  UEkr…GYC5`). Capturing that into a transcript, cron log, screenshot or vault archive turns a display convenience into a credential exposure - the redaction is cosmetic, not protective. Parse only the booleans you actually need and discard the body.
- **`kite auth login` has no non-interactive path.** Its only flags are `[USER_ID]` and `-h`; there is no `--password`/`--totp`, and it refuses piped stdin and non-TTY execution. Any automated sign-in therefore requires driving a PTY or reimplementing Kite's web login flow out-of-band - and storing the password plus TOTP secret to do it.
- **`kite auth login <USER_ID>` skips the User ID prompt.** Passing the client ID positionally jumps straight to `Password:`, so a prompt-driven loop waiting for `User ID` never sees it and desyncs. Start with a bare `kite auth login`; it pre-fills the saved client ID in brackets anyway.
- **Gate every PTY send on the prompt that expects it.** Never send a value unconditionally - it lands in whatever prompt is showing, and a user-ID value sent at `Password:` submits a bogus password attempt to the broker. Detect the prompt, then send, then wait for the next one.
- **Send numeric codes to a PTY with `-l`.** `tmux send-keys -t S -l "000000"` then a separate `Enter`; without `-l` tmux parses digit runs as key names and the code silently never arrives.
- **`--dry-run` overrides `--confirm` inside kite.** Passing both is safe (the dry run wins), so a preview flag can never escalate into a live write.
- **A dead session must degrade, not fail.** Print one line (`Kite session expired. Run: kite auth login`) and exit 0. Exiting non-zero turns a routine daily condition into a failure alert on every run.
- **Distinguish "no data" from "brief delivered" in the log.** Because the session nudge also exits 0, a wrapper that logs a bare `OK (exit 0)` makes a dead-session run indistinguishable from a real digest in hindsight — both look identical in the log. Emit a machine-readable marker on stderr (e.g. `SESSION_INACTIVE`) and grep for it in the wrapper to log the outcome distinctly.
- **Live trading is out of scope for read-only phases.** Validate a strategy's full order pipeline through the CLI's *default dry-run* (never pass `--confirm`), log the intended orders, and treat going live as a separate plan with its own review - it needs a static IP and SEBI compliance, and unattended trading also needs a login path that does not exist here.
- **Keep the phase order.** Read-only reporting, then declarative alerts, then dry-run twin, then offline research. Doing the write-heavy phase first skips the cheap validation that catches mapping bugs.
- **Do not present account figures as a mockup.** Run the script and paste its output; fabricated example values in a "what it will look like" block are indistinguishable from a real result and destroy trust when they are wrong.
- **Never store a password or TOTP to automate the daily login** - that is the single highest-cost mistake available here. The safe way to cut daily friction is a *transient relay*: the user keeps both factors and the laptop only forwards a value they deliberately share (a phone notification or the clipboard) into the login PTY. See `references/daily-login-relay.md`.

## Verification Checklist

- [ ] `kite doctor` all checks pass; `config.json` is `chmod 600`.
- [ ] Dead-session simulation prints the nudge at exit 0.
- [ ] Zero mutating calls present in a read-only phase (grep).
- [ ] Delivered and archived output contains no credential material (grep).
- [ ] Field semantics asserted as booleans before any figure was trusted.
- [ ] Rerunning the script is idempotent (same-day archive overwrites; ledgers append with a run id).
- [ ] Cron job created paused, payload reviewed, armed only on approval.

## References

- `references/kite-cli-behavior.md` - command surface, `--json` contract and exit codes, error types, rate limits, session/env overrides, verified payload shapes.
- `references/automation-risk-tiers.md` - which automations are safe to build versus what requires static-IP/SEBI compliance, ranked by risk and reward.
- `references/daily-login-relay.md` - the daily token expiry, and the transient-relay pattern that fills the login code from a phone notification or the clipboard without storing a secret: exact prompt sequence, PTY-driving rules, the KDE Connect D-Bus recipe, and the Android clipboard limitation.
