# HCLTech AMPlified — Module 04: Round 2 — Team Prototype Build (Pathfinder)

**What this module covers:** The team build round (Aug 14 – Aug 31, 2026) — the agentic AI prototype for the Personalized Learning Recommender.

---

## 1. Round 2 structure

| Field | Detail | Source |
|---|---|---|
| Round | 2 (Team) | Tier O |
| Dates | Aug 14, 8:00 PM IST – Aug 31, 2026 | Tier O |
| Team size | 3–5, same college | Tier O |
| Scoring | /100 → 3 tokens/point to each member | Tier O |
| Shortlist | Top 25 on R2 scores only | Tier O |

---

## 2. What teams actually built (Top-25 / winner)

- Personalized learning path recommender.
- Skill-gap analysis.
- Structured learning paths & milestones.
- Conversational AI assistance.
- Progress tracking.

Winner: Pathwise (Anmol, JIIT) — deterministic KG + embeddings + Claude API mentor.

---

## 3. Team role coverage (for AI Engineer)

| Role | Responsibility |
|---|---|
| **Agentic backend engineer** | LangGraph/CrewAI graph, RAG, FastAPI, eval |
| **Data/RAG engineer** | Content indexing, embeddings, Qdrant, chunking |
| **Product/demo engineer** | Single-screen UI, offline cache, demo flow |
| **Storyteller/PM** | Pitch, story, Q&A |
| **Optional guardrails/infra** | Moderation, audit, HiTL, CI |

**Critical:** Never build 4 backend engineers — need storyteller.

---

## 4. Minimal agentic scaffold (fastest-to-demo stack)

```
repo/
 ├─ app/
 │   ├─ main.py          # FastAPI entry
 │   ├─ graph.py         # LangGraph StateGraph (retrieve → recommend → explain)
 │   ├─ retrieval.py     # Qdrant + embedder
 │   └─ guardrails.py    # OpenAI/Anthropic moderation wrapper
 ├─ ui/ (React + Vite)
 ├─ prompts/             # Jinja/LangChain templates
 ├─ tests/
 └─ Dockerfile
```

**Fastest stack:** **LangGraph + GPT-4o + Qdrant (local) + FastAPI** (single pip install + GitHub templates).

---

## 5. The winning agentic pattern (from Pathwise)

- Deterministic knowledge-graph + embedding ordering engine (precedent-aware).
- Conversational mentor on Claude API.
- LLM used for explanation/personalization, KG for deterministic ordering.

---

*Next: final assembly + PDF generation.*
