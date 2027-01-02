---
name: industry-teardown
category: research
description: Whole-industry research via the 5-step 48-hour teardown.
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [industry-research, market-analysis, value-chain, investment-memo, research]
related_skills: [multi-source-research, grounded-citations]
metadata:
  hermes:
    tags: [industry-research, market-analysis, value-chain, investment-memo, research]
    category: research
    related_skills: [multi-source-research, grounded-citations]
---

# Industry Teardown (48-Hour Framework)

Use when the user asks to understand, research, or "get smart on" an entire industry or market — not a single product comparison. E.g., "break down the beauty industry", "how does the semiconductor supply chain make money", "prep me on private aviation before Friday's dinner".

## When to Use
Use this skill when the request spans an entire industry or market: value-chain mapping, market sizing, sector debates, competitive dynamics. Skip it for single-company deep dives, single-product comparisons, or quick fact checks.

Source: framework distilled from an ex-IB/VC analyst's method (Mansi Khandelwal CFA reel, extracted Jan 2027), merged with the house multi-source-research standards.

Goal is NOT expert status — it's the ability to ask genuinely intelligent questions of a 10-year veteran within ~48 hours of work.

## The 5 Steps (run 1–5 in order; steps 1–3 can partially fan out)

### Step 1 — Size & outlook (macro questions first)
Search: `<industry> + McKinsey|BCG|Bain|Deloitte + "Outlook"`, plus statista/IBISWorld summaries and reputable news roundups.
Answer exactly four questions:
1. How big is the industry (market size, currency, year)?
2. How fast is it growing (CAGR, forecast horizon)?
3. Who are the dominant players (top 3–5 by share)?
4. What is fundamentally changing (tech, regulation, consumer behavior)?

### Step 2 — Map the value chain (where the money actually is)
Draw the full chain from raw inputs to end customer. Example (beauty): ingredient makers → formulation houses → packaging manufacturers → brands → distributors → retailers.
Then find which link captures the most profit — it is usually NOT the customer-facing brand. Report gross/operating margins per link where public data allows.
Output as a mermaid flowchart (Obsidian-safe) with margin annotations per node.

### Step 3 — Read the public filings (free MBA course)
Pick THREE publicly listed companies across different links of the value chain. From each IR website pull:
- Annual report (10-K) — business model, risks
- Latest investor presentation — strategy, moats
- Earnings call transcripts (Motley Fool / Seeking Alpha / company site) — management's actual tone, what keeps them up at night
Extract: business model, competitive advantages, growth drivers, stated risks.

### Step 4 — Find what practitioners are arguing about
Industry newsletters, Reddit/HN discussions (use pullpush.io API when reddit.com is blocked — see multi-source-research pitfalls), founder interviews, niche podcasts.
Extract: what insiders debate, what frustrates them, where they see opportunities. This is where frontier information lives — filings are backward-looking, arguments are forward-looking.

### Step 5 — Write the 2-page investment memo (forcing function)
By the end, answer five questions in ≤2 pages:
1. How does this industry make money?
2. Who has the most bargaining power?
3. What is driving growth?
4. Who could disrupt the industry?
5. If I had ₹10M/$10M to deploy here, where would I put it and why? (forces independent judgment — never skip this one)

## House standards that apply on top
- **3+ sources per load-bearing claim** — a single consultant report is marketing, not fact; triangulate size/growth numbers across at least two independent estimates and show the range.
- **Evidence grading** (A/B/C/D/X/U) inline, per multi-source-research skill.
- **Consultant reports**: McKinsey/BCG/Deloitte pages are the primary source for what THEY forecast, not for truth — date-tag every number (forecasts age fast).
- **Vendor marketing ≠ measurement**: company 10-Ks describe their own moat; cross-check with competitors' filings and practitioner complaints.
- **Output format**: Obsidian markdown with Page-1 Index/TOC if >5 sections, mermaid value-chain diagram, verified-links table, quick-start section. Save to Hermes/Research/<Industry>-Teardown/ unless user says otherwise.
- LaTeX delimiters ($...$) for any math (CAGR etc.), never backtick-math.

## Time budget (the '48 hours' translated to agent work)
- Steps 1–2: ~40% of effort. Steps 3–4: ~40%. Step 5 memo: ~20%.
- If the user wants a quick pass ("give me the gist"), do Steps 1+2 plus a 1-paragraph memo answer to the five questions with [unverified] tags on thin spots.
- For full teardowns, fan out steps via delegate_task children (one per value-chain link or per company) with output_schema, then consolidate per the master-consolidation pattern.

## Pitfalls
- **Stopping at the brand layer.** The single most common amateur error: analyzing the companies the user can name. The money is usually upstream or downstream — always map the chain before picking companies.
- **Single-estimate market size.** Market-size estimates from different firms routinely differ by 2–3x (different definitions of the industry boundary). Present the range, not one number.
- **Forecast staleness.** A 2024 outlook cited in 2027 is dead. Prefer reports <18 months old; date-tag every figure.
- **Reddit blocked?** Use api.pullpush.io (see multi-source-research skill) or substitute niche newsletters / Discord communities / podcast transcripts.
- **Filling the memo with sourced facts only.** Question 5 must contain the agent's/user's own reasoned position; a memo of citations with no judgment fails the exercise.
