# HCLTech AMPlified — Index, Cheat Sheet & Hackathon-Day Playbook

**What this module covers:** The navigation hub. Every module mapped to its pipeline stage, the N-week action plan, the hackathon-day playbook, the rapid revision cheat sheet, and the FAQ. **Start here.**

**Why this module exists:** For HCLTech's AI Engineer role, the hiring pipeline is *hackathon-native* — the AMPlified AI Challenge **is** the assessment for the AI Engineer Elite Talent Program, not just a brand event. The JD lists hackathons under Desired Qualities and Assessment Indicators. Getting into the AI Engineer role means surviving and winning AMPlified. Module 01 sets the stage.

**Related modules:** `02_HCLTech_AMPlified_CompanyFit_Pipeline_v1.md` (context) · `03_HCLTech_AMPlified_Round1_Solo_Gate_v1.md` (Solo AI/ML Challenge) · `04_HCLTech_AMPlified_Round2_Team_Prototype_v1.md` (Pathfinder) · `05_HCLTech_AMPlified_DemoDay_Pitch_Hiring_v1.md` (Pitch + hiring) · `06_HCLTech_AMPlified_DeepInsights_WinVsLose_v1.md` (winning vs losing + agentic patterns)

---

## 0. ⚠️ YOUR OFFICIAL HACKATHON STATUS (Read This First)

### The AMPlified Season 1 (2026) timeline — AI/ML Challenge, Personalized Learning Recommender

| Fact | Detail | Source Tier |
|---|---|---|
| **Season** | Season 1 · AI/ML Challenge | Tier O |
| **Theme** | Personalized Learning Recommender | Tier O |
| **Round 1 (Solo, HackerEarth)** | Jul 24 – Aug 8 2026 (tie-breaker Aug 9–10) | Tier O |
| **Round 2 (Team, HackerEarth)** | Aug 14, 8:00 PM IST – Aug 31 2026 | Tier O |
| **Top 25 shortlist** | Sep 4 2026 | Tier O |
| **Demo Day** | Sep 10 2026 | Tier O |
| **Winners announced** | Sep 11 2026 | Tier O |
| **Participants** | 4,839 | Tier O |
| **Partner colleges** | 97 | Tier O |
| **Prize pool (S1)** | MacBook 13" / iPad Air M4 / iPad A16 | Tier O |
| **Tokens (S1)** | Up to 1,000 / quarter; max ~775 T before streak/legend | Tier O |
| **Legend tier** | 3,000+ Tokens → Player Card reviewed by HCLTech hiring | Tier O |

### ⚠️ Two things changed (and both matter):

1. **The scoring is cumulative, not per-round.** The final winner = members' Round 1 tokens + team's Round 2 tokens + Pitch Day performance. The Top 25 shortlist uses **Round 2 scores only**.
2. **A Round-2 win is NOT enough.** Verified: team "Epoch" (Abhishek Rajdhar) won Round 2 (1st place) but missed the overall Top 3 because weak Round 1 tokens dragged the cumulative total down. **Treat every round as a scored component of the final total.**

### What the AMPlified scoring model actually is

```
Round 1: Solo → HackerEarth AI/ML Challenge (score /100) → up to 350 T + 50 T Top-50
Weekly (3): /100 each → up to 75 T each (225 T)
Leaderboard (Top 50): +50 T
Streak (return for next season): +150 T
→ Season 1 max = 1,000 T

Round 2: Team (3–5, same college) → /100 → 3 tokens/point to each member
Top 25: Round 2 scores only → Demo Day (Sep 10) → Pitch to HCL panel
Final winner: Σ(member Round 1 tokens) + Σ(team Round 2 tokens) + Pitch Day

Tiers: Rookie(0–499) → Challenger(500–999) → Elite(1,000–1,799) → Pro(1,800–2,999) → **Legend(3,000+)** → HCLTech hiring team review
```

---

## 1. N-WEEK ACTION PLAN

### 10-Day Plan (recommended — from today, 2026-10-22 → Season 2 AI focus)

| Day | Focus | Module | Deliverable |
|---|---|---|---|
| **1** | Read 01 + 02. Lock the AMPlified Season 2 (Cybersecurity → now AI) theme. Confirm eligibility + partner-college status. | 01, 02 | Eligibility confirmed; tier status known |
| **2** | **Round 1: Solo AI/ML gate.** Python challenge (async, modules, DS, APIs, testing, error handling) prep. | 03 | Python gate solid |
| **3** | **Round 1: ML fundamentals.** Metrics, overfitting, bias/variance, hallucination/grounding. Prompt engineering basics. | 03 | ML fundamentals solid |
| **4** | **Round 2: Team formation** — 3–5 members, same college, AI Engineer + RAG + backend + frontend + storyteller. | 04 | Team locked |
| **5** | **Round 2: Build scaffold** — LangGraph agent + RAG + FastAPI + Docker + UI. Minimal e2e demo. | 04 | Minimal scaffold running |
| **6** | **Round 2: Responsible AI / guardrails.** Moderation, hallucination detection, audit log, HiTL. | 04, 06 | Guardrails wired |
| **7** | **Demo Day rehearsal** — 3-min demo + judge Q&A script. | 05 | Demo scripted |
| **8** | **Mock Round 1** — Python + ML gate on HackerEarth-like format. | 03 | Mock passed |
| **9** | **Mock team build** — 3-member agentic AI build under timer (72h → 6h). | 04 | Build green |
| **10** | **Mock Demo Day** — full 3-min demo + Q&A. | 05 | Demo rehearsed |

### 3-Day Blitz (if Season 2 (Cybersecurity) is imminent)

| Day | Focus | The only things that matter |
|---|---|---|
| **1** | Python + **Round 1 solo gate** prep | Python gate. ML fundamentals. Prompt basics. |
| **2** | **Round 2 team build** — agentic scaffold | LangGraph + RAG + FastAPI + UI. Minimal e2e. |
| **3** | **Demo Day** + **Deep Insights** (winning/losing) | Demo script. Judge Q&A. Winning moves. |

---

## 2. CHEAT SHEET (the rapid revision)

### AMPlified scoring — must-memorise numbers

- **Legend tier threshold:** 3,000+ Tokens → HCLTech hiring team reviews your Player Card.
- **Final winner formula:** Σ(member R1 tokens) + Σ(team R2 tokens) + Pitch Day.
- **Top-25 shortlist:** Round 2 scores ONLY.
- **R1 tokens:** ≤350 (base) + ≤50 (Top-50).
- **R2 tokens:** score × 3 to each member.
- **Season 1 tokens:** max ~1,000 (before streak +150 T).

### Agentic AI stack quick reference (for Round 2 builds)

- **Agentic framework:** LangGraph (deterministic graphs, visual debugging) / CrewAI (team-of-agents, fast scaffold).
- **Model:** GPT-4o / Claude / Gemini. HCLTech uses **Amazon Bedrock (Claude)** internally.
- **RAG:** LangChain / LlamaIndex retrievers; Qdrant/ChromaDB/FAISS/Pinecone.
- **Eval:** RAGAS (context precision/recall, faithfulness, relevance); Langfuse (traces, latency); TruLens (LLM safety/bias).
- **Guardrails:** OpenAI Moderation / Anthropic Guardrails / NeMo-Guardrails; hallucination detection via 2nd LLM self-critique.
- **API/UI:** FastAPI + Docker + React/Vite; single screen: upload → result.

### Agentic patterns judges find impressive

1. Explicit Graph/Workflow Trace — LangGraph StateGraph with visualised nodes.
2. Tool-use with Live Web Search — SerperDevTool / custom requests node.
3. RAG with Chunk-level Citations — RAGAS faithfulness + source IDs in UI.
4. Self-Critique / Evaluation Loop — 2nd LLM call: "Rate confidence, flag hallucinations".
5. Responsible AI Guardrails — moderation + audit log + HiTL toggle.

---

## 3. HACKATHON-DAY PLAYBOOK (the action sequence)

### The Day Before the Build (Day −1)
- [ ] Team locked (3–5, same college).
- [ ] Stack locked: **LangGraph + GPT-4o + Qdrant (local) + FastAPI**.
- [ ] Prompts written into `prompts/` (Jinja or LangChain templates).
- [ ] Minimal scaffold committed to GitHub (Dockerfile, FastAPI, UI, tests).
- [ ] Guardrails stubbed (moderation, audit log, HiTL/demo mode).

### The Build Window
- [ ] **Hour 0–3:** scaffold → deploy hello-world e2e live. **Do NOT learn new tools mid-event.**
- [ ] **Hour 3–8:** core agent graph (retrieve → recommend → explain).
- [ ] **Hour 8–12:** integration + realistic data.
- [ ] **Hour 12–15:** depth / self-critique loop.
- [ ] **Hour 15–18:** bug fixing + guardrails.
- [ ] **Hour 18–21:** demo rehearsal + slides.
- [ ] **Hour 21–23:** buffer.

### The Demo (3 minutes, Top-25/Demo Day)
- [ ] Mock external services / cache responses / screenshot fallback.
- [ ] Lock code 4h before submit.
- [ ] Live demo: upload syllabus → retrieve chunks → recommend → explain (with citations + confidence).
- [ ] Judge Q&A: 5 canned questions → candidate-voice answers.

### The Pitch (Sep 10, Top 25 → HCL panel)

| Judge asks | Really testing | Answer frame |
|---|---|---|
| "Why this approach over X?" | Decision-making | Named alternatives + trade-offs |
| "What happens at scale?" | Honest understanding | Real bottleneck → 10× fix |
| "What did YOU personally build?" | Not hand-off | Specific module + integration line |
| "What broke?" | Engineering maturity | Specific bug + fix |
| "Two more weeks — what next?" | Product judgment | ONE prioritized thing |

---

## 4. INTERVIEW-DAY / POST-DAY PROTOCOL

### If you hit Demo Day / Top 25:
- [ ] Prepare for the 5 judge Qs with candidate-voice answers.
- [ ] The post-hackathon funnel: Demo Day → (if top) hiring review → coding interview → HR.

### If you get through to the AI Engineer interview (post-legend):
- [ ] **Technical Round 1 (TP1):** Python (async, `asyncio.gather`), logical DS, RAG architecture, chunking, basic prompting.
- [ ] **Technical Round 2 (TP2):** Guardrails, hallucination mitigation, output validation, RAG deep dive, behavioral alignment.
- [ ] **Technical Round 3 (Director):** Vector DBs, embeddings, distributed data, scaling AI workflows.
- [ ] **Assessment indicators:** Python coding (DS, APIs, modularity, testing, error handling) · ML fundamentals (metrics, overfitting, bias/variance, monitoring) · Prompt eval/grounding/guardrails · Responsible AI (explain what AI generated, how validated, human judgement).

---

## 5. FAQ

**Q1: Is AMPlified the ONLY path to the AI Engineer Elite Talent Program offer?**
A: No. There is a standard path (OA → Versant → tech → HR) AND a hackathon conversion path. AMPlified is the flagship hackathon that feeds the AI Engineer pipeline.

**Q2: Does winning AMPlified guarantee an offer?**
A: No. Winning → Player Card → hiring review → interview → offer. Reach Legend tier for guaranteed interview consideration.

**Q3: What is the exact post-Demo Day hiring funnel?**
A: Top performers → hiring team review (Legend tier) → likely coding round + HR. Not publicly fully confirmed for AMPlified finalists.

**Q4: What is the fastest way to build a convincing agentic AI demo?**
A: LangGraph + GPT-4o + Qdrant + FastAPI + single-screen UI; 3-min live demo.

**Q5: What are the biggest losing mistakes for agentic AI hackathons?**
A: Learning new tools mid-event; no demo rehearsal; skip scoping; integrate-at-end; no guardrails/audit; story-less team.

---

## 6. Related modules

- `02_HCLTech_AMPlified_CompanyFit_Pipeline_v1.md` (context)
- `03_HCLTech_AMPlified_Round1_Solo_Gate_v1.md` (Solo AI/ML Challenge)
- `04_HCLTech_AMPlified_Round2_Team_Prototype_v1.md` (Pathfinder)
- `05_HCLTech_AMPlified_DemoDay_Pitch_Hiring_v1.md` (Pitch + hiring)
- `06_HCLTech_AMPlified_DeepInsights_WinVsLose_v1.md` (winning vs losing + agentic patterns)
