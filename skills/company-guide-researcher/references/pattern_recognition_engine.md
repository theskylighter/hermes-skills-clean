---
title: Pattern Recognition Engine for Section 10 (Deep Insights)
purpose: Turn scattered interview-experience posts into confidence-scored patterns, mechanically — not by "reading and summarizing."
---

# Pattern Recognition Engine

Section 10 (Deep Insights) is the highest-leverage section in the whole guide — see `deep_insights_guide.md`. But "read 50 posts and summarize the vibe" is unreliable at that volume: an LLM reasoning in prose across dozens of sources will drift, double-count agreeing sources, or eyeball-approximate confidence instead of computing it consistently. This reference splits the job into three stages so the math is never left to vibes.

## Why not a fine-tuned model

This was considered and rejected. Volume per company (50-150 posts, occasionally) doesn't justify training/maintaining a custom model, and the extraction step (reading a messy post, pulling out a discrete claim) is squarely inside what Claude already does reliably — there's no capability gap to fine-tune away. The actual failure mode is *aggregation drift* across long context, which a deterministic script fixes for free. Skip fine-tuning entirely.

One caution: this engine mines aggregate patterns ("70% of rejections cite weak SQL") — it must never be used to psychoanalyze a specific, named, identifiable interviewer or hiring manager from a handful of incidental posts. Small-sample profiling of a real person's psychology is a different, much shakier move than aggregate pattern-mining, and it's out of scope here regardless of how the source material reads.

## Stage 1 — Extraction: turn every source into "claim atoms"

For each source (after running it through `linkedin_research_guide.md` / `x_research_guide.md` / `reddit_research_guide.md` / GFG / Glassdoor / YouTube-transcript research as applicable), extract discrete, structured units — not paragraph summaries:

```json
{
  "claim": "Hackathon Part A is the Tree-of-Space locking problem",
  "source_tier": "A",
  "source_platform": "GFG",
  "date": "2026-02",
  "role": "SDE Intern",
  "valence": "neutral-fact",
  "url": "..."
}
```

One post typically yields several atoms. De-identify per the LinkedIn/X guides *before* the atom is written — strip names/handles from the `claim` and `valence` text; the `url` field may keep the link for internal verification only, never surfaced in guide prose.

`valence` options: `neutral-fact` (process/structure claim), `rejection-signal` (why someone failed), `selection-signal` (why someone passed), `compensation`, `hiring-manager-quote`.

## Stage 2 — Aggregation: score mechanically, not by feel

Run `scripts/claim_scorer.py` (bundled) over the collected atoms. It does three things no prose instruction can do reliably at scale:

1. **Clusters near-duplicate claims** phrased differently ("Tree of Space," "the tree locking problem," "M-ary tree lock/unlock question" → one cluster) using fuzzy text matching.
2. **Computes a confidence score per cluster**, deterministically:
   ```
   confidence = Σ(tier_weight) × recency_multiplier(most_recent_date) × diversity_bonus
   ```
   - Tier weights: O (official company-issued docs — JD, recruiting deck, T&P process notice) = 4.0, A (GFG/LeetCode Discuss/Naukri/Glassdoor) = 3.0, B (LinkedIn/X/Medium) = 2.0, C (Reddit/Blind/Fishbowl) = 1.5, D (YouTube transcript) = 1.5, E (SEO/aggregator/prep-blog listicles) = 0.25. Tier O overrides (not just outweighs) conflicting lower-tier claims about structural facts — round names/order/count — but crowd-sourced reports still carry the specific-question and panel-behavior detail Tier O never provides.
   - Recency multiplier: reuses the table already in `SKILL.md` (2026: 1.5x, 2025: 1.2x, 2024: 1.0x, 2023: 0.7x, ≤2022: 0.4x)
   - Diversity bonus: +20% if the cluster is corroborated across *different platform types*, not just multiple posts on the same platform
3. **Bands the result**: High (≥6), Medium (3–6), Low (<3, i.e. "single-sourced, treat as unconfirmed").

**Hard rule inherited from the source-verification fix:** Tier E atoms can never push a cluster's confidence above Low on their own, no matter how many Tier-E sources agree with each other — this is what catches SEO-farm claims that superficially look "cross-verified" (e.g. two content-mill articles both vaguely claiming the same generic thing).

**Tier E's own frequency tables are still Tier E.** A prep-aggregator's "most asked" ranking is a *Tier E atom about distribution*, no better than its individual questions. Verified failure mode: an aggregator listed a pattern with high nominal frequency and it was promoted into the guide's priority order, while five independent first-hand candidate reports named a different pattern as the common one. The aggregator's count was never evidence about *this* exam — generic practice banks aggregate across every company they serve. Rule: **only count first-hand reports (Tier A–D) when ranking what an assessment asks.** An aggregator may suggest a hypothesis to go verify; it may never set a priority on its own.

**Separate "recurring pattern" from "one problem seen once" — they need different labels and different weights.** A question bank records instances, not distribution, so a topic named once is not a trend. Verified shape: 4 individual problems had fully verbatim statements from single 2026 reports while one *pattern* had 5 independent reports. Correct handling — weight the pattern as a High-confidence guide to prep, label each named problem "seen at least once", and never imply the specific problem is expected. Watch for the reverse too: a study-dump doc may contain a large "frequently asked" pool that is explicitly *not* confirmed exam items — separate its confirmed items from its speculative pool rather than citing the whole document as one source.

**Subagent summaries are not sources.** A returned research batch can be rich, well-cited, and still contain a `confidence: "low"` empty result (e.g. `{"confidence":"low","sql_examples":[],"sources":[]}`). When a fan-out task reports low confidence with empty arrays, do **not** silently drop the topic and do not fill the gap from an aggregator — go read the sibling task's transcript, which often holds the useful detail that the summary dropped. Then write the claim with the source that actually carried it.

## Stage 3 — Synthesis: write Section 10 *from* the scored output

Claude writes Section 10 prose only from the scorer's output table, not from re-reading the raw sources — this stops the model from quietly overriding the mechanical scoring with its own impression. Every insight in the delivered guide should visibly carry its confidence band (High/Medium/Low), not read as uniformly authoritative. Low-confidence clusters get an explicit "reported once, unconfirmed" caveat inline rather than being dropped or silently upgraded.

**Do not filter negative/contrarian claims for tone.** A guide built around "unfair advantage" framing creates real pressure to keep every insight upbeat — resist it. A corroborated negative pattern (verified live example: employee sentiment that a company's distinctive tech stack functions as a retention lock rather than a pure differentiator) meets the bar for inclusion the same way a positive one does: by confidence score, not sentiment. Present it alongside conflicting positive claims rather than picking one side — both can be true, and a candidate who only hears the flattering half is worse prepared, not better.

## Optional upgrade: embedding-based clustering

`claim_scorer.py`'s default clustering uses fuzzy string matching (Python's `difflib`), which is dependency-free and good enough for most runs. If a much larger source volume causes it to miss semantically-identical-but-differently-worded claims, swap in a small pretrained sentence-embedding model (e.g. `sentence-transformers`, run locally, zero training) purely for the clustering step — never fine-tuned, never used for the scoring math itself, and only if it's actually available in the runtime environment.

## Role-scoping (feeds the Tier 0/1/2/3 filter)

Every atom carries a `role` field. When a company hires for multiple distinct tracks (e.g. SDE Intern vs. Product Solution Engineer at the same company, which can have meaningfully different question distributions), run the scorer separately per role rather than pooling all atoms — otherwise a topic that's Tier 1 for one track and Tier 3 for another gets blended into a misleading middle.
