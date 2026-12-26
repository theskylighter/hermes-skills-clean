# Which Kite Automations Are Safe To Build

Rank by **risk** (capital at risk x compliance exposure x credential surface) against **reward** (daily utility, learnable artefact). Build bottom-up; do not start in the write tier.

## Low risk / high reward - build these first

1. **Scheduled portfolio brief** - holdings + MF + SIPs + margins, read-only, delivered to a persistent channel. Highest value per hour of work.
2. **Quant research lab** - `market resolve` then `historical candles` into a local cache (SQLite/Parquet), then returns, annualised volatility, max drawdown, correlation, and one **costed** backtest. Offline, no capital, doubles as portfolio material. Throttle to 3 req/s.
3. **Alerts-as-code** - declare price alerts in a YAML spec, diff desired against live (reads only), show the create/modify/delete plan, and apply only after explicit confirmation.
4. **Pre-trade cost calculator** - `margins orders|basket|charges` to price a trade before placing it.
5. **Tax/gain tracker** - join `orders trades` with `portfolio holdings` to surface STCG/LTCG crossovers and harvest candidates.
6. **Live terminal dashboard** - `kite tui` plus `stream ticks` in a pane.

## Medium risk - only with a human in the loop

7. **Dry-run strategy twin** - run the real order pipeline but never pass `--confirm`; log every intended order with timestamp, symbol, side, qty, price, rationale. Zero capital risk and the only way to validate the chain before anything live. Requires a clean run history before promotion.
8. **Human-confirmed rebalance executor** - compute deltas, print the dry-run preview, place only on per-order approval.
9. **GTT-based exits** - stops/targets held by the exchange rather than an always-on local loop.

## High risk - not without a fresh, deliberate review

10. **Unattended intraday/daily automated trading** - cron or VPS placing orders while nobody watches. Slippage, overfitting, strategy decay and API downtime compound.
11. **Options strategy automation** - large notional, gap risk, hard to cap.
12. **LLM-decides-and-trades** - use LLMs to *build* the system, not to be the decision maker. Highest risk tier available.

## Avoid entirely

- **Storing a password or TOTP to automate the daily login** - maximum credential exposure, and it defeats a deliberate safety design.
- **Exposing the access token** or routing `kite request` at non-Kite hosts.
- **Exceeding 10 orders/second without exchange registration.**
- **Distributing or reselling a strategy** to others without SEBI Research Analyst registration.

## Compliance facts that gate the write tier

- SEBI's retail algorithmic-trading framework has been in force since **1 April 2026**: API order placement must originate from a static IP whitelisted in the broker's developer console (up to two IPs, changeable once per calendar week, shareable across immediate family), 2FA is mandatory, and orders carry an exchange-issued algo identifier for audit.
- The static-IP check applies to **order endpoints only**. Reads, orderbook, positions and WebSocket streams are not IP-checked - so every read-only idea above is friction-free.
- Self-built algos need exchange registration only above **10 orders per second per exchange**; below that, brokers monitor the rate instead.
- The broker is the responsible principal; third-party algo providers are agents and must be empanelled.

## Practical consequence for an agent-driven setup

The daily token expiry plus the interactive-only login means `kite` **cannot be driven unattended** by design. Any plan that assumes otherwise has to switch to a personal Kite Connect developer app - a different, higher-friction path with its own IP and OAuth requirements. Say this plainly rather than implying an agent can trade autonomously.
