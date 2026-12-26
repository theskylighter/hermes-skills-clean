# HCLTech AMPlified — Module 06: Deep Insights (Winning vs Losing Patterns + Agentic Patterns)

**What this module covers:** The highest-leverage module — what actually gets candidates selected/rejected for the AI Engineer Elite Talent Program through the AMPlified funnel, beyond what's in the JD or the problem statement.

**Source tiers:** O (official docs/HackerEarth), A (firsthand candidates), B (secondary), D (inferred). Confidence bands per pattern (High / Medium-High / Medium).

---

## 1. The cumulative-scoring trap (HCLTech-specific, HIGH confidence)

| Claim | Confidence | Evidence |
|---|---|---|
| Final winner = Σ(member R1 tokens) + Σ(team R2 tokens) + Pitch Day | High | HackerEarth AMPlified official scoring formula, Tier O |
| Top-25 shortlist = Round 2 scores only (R1 tokens not used) | High | HackerEarth official, Tier O |
| A Round-2 win does not save you if R1 tokens are weak | **Verified** | Team "Epoch" (Abhishek Rajdhar) won Round 2 (1st) but missed Top 3 on weak R1 tokens |

**Preface for the candidate:** A team that wins Round 2 but loses on cumulative gets "second place" — the lesson for you: **do not treat Round 1 as practice. It is a scored component.**

---

## 2. Winning patterns — what separated the Top 25 / Top 3 at HCLTech AMPlified (Season 1)

| Pattern | Confidence | How to apply (Agentic AI) |
|---|---|---|
| **Deterministic ordering engine** (Pathwise) beat generic LLM path generation | High | Use knowledge-graph + embeddings for prerequisite ordering; LLM for conversational explanation |
| **Scaffold-before-deep** — end-to-end demo live by hour ~3 | High | LangGraph graph + RAG + FastAPI + UI live by hour 3; thicken after |
| **Demo rehearsal** — demo runs 3× without failure | High | Mock external services, cache, screenshots; lock code 4h before submit |
| **Scoping ruthlessly** — smaller idea, better execution | High | Personalized Learning Recommender → minimal learning path; do not over-scope |
| **Agentic graph with visible trace** — LangGraph StateGraph visualised | High | Judges love deterministic graph trace + node execution |
| **RAG with chunk-level citations + faithfulness metrics** | High | RAGAS faithfulness; source IDs in UI; self-critique loop |
| **Responsible AI guardrails wired in** — moderation, hallucination, audit | High | JD assessment indicator mapping |
| **Tool use with live web search** | Medium-High | SerperDevTool / custom requests |
| **Sleep plan / no hour-30 code** | High | No sleep → brittle → demo breaks |

---

## 3. Losing patterns — what eliminated teams at HCLTech AMPlified (Season 1)

| Losing mistake | Confidence | Why it loses at HCLTech AI level |
|---|---|---|
| Learning new frameworks mid-event (e.g., LangGraph + CrewAI + RAGAS all at once) | High | Stack becomes unmaintainable; deliverable dies |
| Scoping → no scoping conversation → 4 half-features | High | Cannot demo |
| Building in isolation, integrating at end → no submission | High | #1 cause of no-submission |
| Adding features after halfway → polish beats scope | High | MVP forgotten, deadline real |
| Zero demo rehearsal | High | Built 24h, improvised 4 min |
| Ignoring judging criteria | High | Don't know where points are |
| No sleep / hour-30 code | High | Brittle demo |
| No team coverage (4 backend engineers, no storyteller) | High | Team can't present value |
| Skipping guardrails / responsible AI | **Medium-High** | Explicitly maps to JD AI Engineer assessment indicators |

---

## 4. Agentic AI — judge patterns that won (the "wow" patterns)

The judges at HCLTech (AI Force 2.0 ecosystem) evaluate:

1. **Deterministic agent graph** — LangGraph StateGraph with visible node trace. Judged as engineering maturity (deterministic > ad-hoc LLM loop).
2. **RAG grounding** — citations + RAGAS faithfulness score. Shows "we solve hallucination".
3. **Self-critique loop** — 2nd LLM call to flag hallucinations/confidence; show score in UI.
4. **Tool use** — live web search / external data retrieval, visible.
5. **Guardrails / Responsible AI** — moderation, audit log, HiTL. Explicit JD alignment.

---

## 5. Winning vs. losing — the decision framework for you (as AI Engineer candidate)

| Stage | What you need | Confidence |
|---|---|---|
| **Round 1 — Solo gate** | Python gate + ML fundamentals + prompt basics + responsible AI awareness | High |
| **Round 2 — Team build** | Agentic scaffold (LangGraph) + RAG + Guardrails + Demo | High |
| **Demo Day** | 3-min demo + judge Qs + pitch | High |
| **Post-hack hiring** | Technical rounds (TP1/TP2/Director) on Python/RAG/guardrails/LLM internals | High |

**The AI Engineer-specific winning thesis:** Build an **agentic AI system** (not just an ML model). The JD wants: Python (DS, APIs, modularity, testing, error handling) + ML fundamentals + prompt evaluation/grounding/guardrails + responsible AI. The hackathon validates all of these in one agentic build.

---

## 6. Source ledger

| Claim | Source | Tier |
|---|---|---|
| Scoring formula, rounds, tiers, dates | amplified.hackerearth.com | O |
| Winner write-ups (Pathwise) | github.com/iAnmolAgarwal/pathwise | O |
| AI Force 2.0 capabilities | hcltech.com / AI Force brochure | O |
| Tech stack + guardrails + evaluator patterns | research synthesis (LangGraph/CrewAI/RAGAS) | B |
| Cumulative scoring trap | HackerEarth + candidate (Rajdhar) | O / A |
| Losing patterns | thita.ai, scrumb, AngelHack, zaidsayyed | B |
| Hiring funnel (Legend → interview) | Reddit/LinkedIn candidate reports | A / B |

---

*Next: Module 02 Company Fit + Pipeline, then Modules 03–05.*
