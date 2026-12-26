# Multi-Style Report Generation

Reports can be generated in multiple visual styles:

| Style | Source | Best For |
|-------|--------|----------|
| Default (Modern Clean) | `CC_Analysis_YYYYMM.html` | General sharing, clean aesthetic |
| Dark (Dribbble-style) | `CC_Analysis_Dark_Dashboard.html` | Dark mode, vibrant accents, glassmorphism |
| Datarails (Spreadsheet/BI) | `CC_Analysis_Datarails_Style.html` | Professional spreadsheet look, zebra tables |
| Zebra BI (Business Intelligence) | `CC_Analysis_Zebra_BI.html` | Corporate BI, header bands, clean data viz |

Each style is a separate HTML → PDF pair rendered via Playwright. Deliver all variants as separate media links when requested.

## Chart Canvas Sizing for PDF

HTML charts rendered via Playwright need a `chart-wrapper` div with fixed `height: 340px` and `width: 100%`; canvas without fixed height renders too small/cut off in PDF. Always set `maintainAspectRatio: false` and `responsive: true` in Chart.js config, then `page.wait_for_timeout(2000)` before `page.pdf()`.

## Merchant Data Integrity

Reports must query `merchant_rollups` table (card_id, year, month, merchant, total_spend, txn_count) for merchant data, NOT `monthly_rollups` card totals. Card names (Slice Card, SBI ELITE, ICICI Amazon Pay) must never appear as merchants in merchant tables/charts.

## User Preferences

- **Independent Claude Code audit**: Reports must be independently audited by Claude Code before final delivery. Never ship without review.
- **Separate PDF per style**: When asked 'send each as pdf', deliver all style variants individually.
- **Dark Dashboard at full size**: Chart containers need adequate canvas height (340px).
- **Dribbble style with more insights**: Not minimal KPI-only; include monthly trend, reconciliation, merchant table, and status.