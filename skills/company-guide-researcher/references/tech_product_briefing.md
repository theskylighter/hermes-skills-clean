# Tech Product / Company Briefing

Use when the user asks you to "brief me on X" — a company, product, technology, or concept — so they can discuss it intelligently (interview, conversation, evaluation).

This is a LIGHTWEIGHT format — distinct from the full campus guide. Aim for comprehension and articulation, not exhaustive research.

## When to Use

- "Brief me on [company/product/technology]"
- "What is [X]? I need to understand it for an interview/conversation"
- "Give me the rundown on [X] so I sound informed"
- User names something new and wants a mental model + talking points

## When NOT to Use

- Full interview-prep guide for a specific company → use the main company-guide-researcher workflow
- Fact-check a single claim → use `grounded-citations`
- Research a company's hiring pipeline → use the main workflow

## Structure (the briefing template)

### 1. What Is It (2-3 sentences)

Lead with the category and the one-line differentiator. Answer: what problem does this solve, and how is it positioned?

### 2. The Core Innovation (what's genuinely different)

Separate the real technical departure from the marketing story. If the differentiator is "constrained output schema" or "non-autoregressive sampling," say that — don't inflate it to "a new class of AI." This is where honest assessment matters most.

### 3. Technical Specs / How It Works

If known, give concrete details: architecture (if disclosed), training method, latency, cost, output types, constraints. If something is undisclosed, say so explicitly — don't speculate and present it as fact.

Use a comparison table when there's a clear alternative (e.g., Jev vs LLMs on latency, cost, output type). Tables are scannable and interview-friendly.

### 4. Performance Data (with sourcing caveat)

If benchmarks exist, report them with their source quality:
- Vendor-reported, independently reproduced, or anecdotal?
- On what eval? Small custom eval or standard benchmark?
- The user should know if numbers are marketing or verified.

### 5. What It's Good For

Concrete use cases where this thing actually makes sense. Be specific — "classification at scale" not "many applications."

### 6. What It's NOT Good For

Equally important. Every tool has a boundary. State it clearly. This builds trust and helps the user avoid embarrassing misstatements.

### 7. Company / Creator Background (if relevant)

Founder, backing, timing, website. Keep it brief — 3-5 bullets max. Only include if it changes the picture (institutional credibility, timing risk, etc.).

### 8. Interview-Ready Soundbites

2-4 short, quotable formulations the user can actually say. These should be accurate, not impressive-sounding fabrications. Format as Q&A: "How is X different from Y?" → concise correct answer.

### 9. Limitations / What You Couldn't Verify

Explicitly list:
- Claims that are vendor-reported only
- Architecture details that are undisclosed
- Missing independent evaluation
- Pricing sustainability questions

This section is what separates an honest briefing from a marketing summary. The user should walk away knowing what they DON'T know.

### 10. Bottom Line

One paragraph: who is this for, what problem does it solve, what's the trade-off. The user should be able to restate this in one sentence.

## Research Approach

1. **Start with official source** — company blog, press release, docs. Extract the claims.
2. **Cross-check with independent coverage** — TechCrunch, The Verge, community discussion. Note where they agree/disagree with the official story.
3. **Search for skepticism** — explicitly search for criticism, limitations, "X is just Y" arguments. The user will ask. Better to surface it yourself.
4. **Be honest about gaps** — if architecture is undisclosed, say "undisclosed, here's what the public material implies and doesn't." Don't fill gaps with guesses presented as analysis.

## Pitfalls

- **Marketing summary disguised as briefing.** Leading with the company's own framing without independent perspective produces a puff piece, not a briefing. Always include the skeptical read.
- **Speculating on undisclosed details.** If the architecture isn't public, say so. Don't write "it's probably a transformer variant" as if it's analysis.
- **Benchmark laundering.** Vendor-reported numbers on a custom eval are not the same as independent benchmarks on a standard task. Label the source quality.
- **Overstating novelty.** "System One Model" is a category name the company invented. The underlying technique may be incremental. Say what it does, not what the category name implies.
- **Skipping the "what it's NOT good for" section.** A briefing without boundaries is misleading. Every tool has a fractal. State it.

## Delivery

- Write to a markdown file in the scratch/cache directory, then send as a file attachment.
- For interview prep contexts, the soundbites section is the highest-value part — make sure it's accurate and quotable.
- Keep total length reasonable: 150-300 lines for most briefings. The user wants to absorb this, not read a thesis.
