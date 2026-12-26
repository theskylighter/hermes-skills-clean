# Kite CLI - Behaviour, Contract and Payload Shapes

Verified against `kite` 0.2.8 on Linux x86_64. Treat as a starting map, not a substitute for `kite <cmd> --help`.

## Command surface

```
doctor . upgrade . config . auth
user       profile | margins [--segment S]
orders     list | get | trades | place | modify | cancel
portfolio  holdings | positions | auctions | convert
market     instruments | cache | search | resolve | quote | ohlc | ltp
historical candles --instrument-token N --interval day --from ... --to ...
margins    orders | basket | charges
gtt        list | get | place | modify | delete
alerts     list | get | history | create | modify | delete | enable | disable
mf         orders | order | sips | holdings | instruments | search
stream     ticks | tui
tui . request
```

Short aliases exist for interactive use (`pf`, `m`, `ws`, `api`, `orders ls`) - **scripts should use canonical names**.

`kite request <verb> <path>` is the raw-API escape hatch. `get` executes immediately; `post`/`put`/`delete` dry-run until `--confirm`. Full URLs are rejected outright so the access token is never sent to a third-party host - that path restriction is a real safety property, not a limitation to route around.

## `--json` contract

- Global flag, position-independent. Success prints Kite's raw `data` payload on **stdout**; diagnostics, hints and empty-state notices go to **stderr**.
- Runtime errors print a structured envelope (`{"ok": false, "error": {"type", "message"}}`) on stdout and exit **1**.
- Argument-parsing errors print plain text to stderr and exit **2**; `--help` is always plain text.
- Dry runs print the exact request body that `--confirm` would send, with sensitive values blanked.
- New API fields appear automatically in `--json` output without a CLI upgrade - prefer `--json` over parsing human tables.

Error types worth branching on: `MissingSession` (no token anywhere), a Kite error type (`InputException`, `NetworkException`, `TokenException`, ...), `CloudflareBlocked` (rejected before reaching Kite; back off, do not retry tightly), and generic `Error` (includes an expired session).

## Session and environment

- Access token expires daily around 06:00 IST; `kite` does not renew it. Symptom: `TokenException, HTTP 403` with a hint to run `kite auth login`.
- Env overrides: `KITE_ACCESS_TOKEN`, `KITE_API_KEY`, `KITE_CONFIG`, `KITE_API_ROOT`, `KITE_USER_ID`, `KITE_TICKER_URL`. An env token silently overrides the saved one - check it first when a fresh login still fails.
- Pointing `KITE_CONFIG` at a nonexistent or empty file is a clean way to test the "not signed in" path without disturbing a live session.
- `kite doctor` performs one read-only API call (`GET /user/margins`) and exits non-zero when any check fails.
- **`doctor`'s JSON payload includes a partially-redacted access token** plus `app_uuid` and the api key. Parse `ok` only; never persist the body. An embedded api key means the stock binary uses the vendor's own app - no personal developer app is involved.

## Rate limits

| Endpoint | Limit |
|---|---|
| Quotes | 1 req/s |
| Historical candles | 3 req/s |
| Order placement | 10/s, 400/min, 5,000/day |
| Order modification | 25 per order |
| Other REST | 10 req/s |
| WebSocket ticker | 3,000 instruments/connection, 3 connections per key |

Overflow returns HTTP 429; the CLI does not retry - put the delay in your script.

## Verified payload shapes

`portfolio holdings` (list): `tradingsymbol, exchange, isin, instrument_token, quantity, t1_quantity, collateral_quantity, las_quantity, authorised_quantity, short_quantity, used_quantity, mtf{quantity,...}, average_price, last_price, close_price, day_change, day_change_percentage, pnl, product, discrepancy`.

`portfolio positions` (object): `{day: [...], net: [...]}` - **both empty outside market hours**.

`mf holdings` (list): `fund, tradingsymbol, folio, quantity, average_price, last_price, last_price_date, pnl, xirr, pledged_quantity, las_quantity, discrepancy`. **`pnl` and `xirr` come back `0.0` with an empty `last_price_date` - derive P&L from `units * (last_price - average_price)`.**

`mf sips` (list): `fund, sip_id, instalment_amount, instalment_day, frequency, instalments, completed_instalments, pending_instalments, next_instalment, status, step_up, fund_source, mandate_id`. Filter on `status`; a user can have several SIPs all in `PAUSED`.

`user margins --segment equity` (object): `{enabled, net, available{cash, live_balance, opening_balance, collateral, adhoc_margin, intraday_payin}, utilised{debits, delivery, exposure, span, option_premium, holding_sales, stock_collateral, turnover, ...}}`. An all-zero equity segment is a real account state, not a parsing bug - verify before "fixing" it.

`orders list` - empty list when nothing has been placed today; filter client-side with `--status OPEN`.

## Instrument resolution

`market search` and `market resolve` read the **local instrument cache** and need no API call - use them to turn `NSE:INFY` into the numeric `instrument_token` that `historical candles --instrument-token` requires. Refresh via the cache commands, not repeated API hits.

## Reading order for a new task

1. `kite --help` and `kite <group> --help` for the authoritative flag list.
2. Probe the live shape with `--json` and print counts/keys only.
3. Assert field semantics with booleans before computing on them.
