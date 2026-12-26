---
topic: three-level question taxonomy for interview prep
---

# Question Levels Taxonomy

## Level 1 — Implementation & Tech Stack

**Tests:** Can the candidate explain what they built and why they made the technology choices?

**Typical questions:**
- "Walk me through this project. What does it do?"
- "Why did you use X instead of Y?"
- "How does [specific tech from resume] work in this project?"
- "What is the architecture?"
- "How did you implement [specific feature]?"

**Session examples (Attendance System):** Walk through project, why React+Node+MySQL+Prisma, tell me about schema/10+ entities, explain JWT auth, how hardened against XSS/CSRF, how Prisma works.

**Session examples (Multi-Agent Engine):** Walk through project, why LangGraph over linear chain, how Text-to-SQL works, what is ReAct, how Pydantic validation works between agents, what SQL validation checks, why NeonDB.

**Session examples (IOCL Internship):** Tell me about IOCL internship, what is RAG, what is hybrid BM25, what is reranking, what is query rewriting, what is chronological context ordering, why Ollama, how deploy with Nginx+PM2, SSH remote dev on Windows Server.

## Level 2 — Edge Cases, Failures, "Did You Copy?"

**Tests:** Does the candidate genuinely understand their project, or copy/code-with-AI without understanding? Can they reason about failures and edge cases?

**Typical questions:**
- "What happens if [specific edge case]?"
- "What's the hardest bug you hit?"
- "How do I know you didn't copy this? Walk me through a piece you wrote."
- "What would you improve if you built this again?"
- "How do you evaluate whether this system works?"
- "Is there an actual eval framework, or is it vibes-based?" (2026 AI interview question per Adil Shamim)

**Session examples (Attendance System):** Wrong section attendance, correction workflow (immutable records + overrides), defaulter reports + precomputed summaries, didn't copy (walk through correction workflow), hardest bug (Prisma transactions/JWT expiration/race conditions), what would improve (API docs, refresh tokens, WebSockets, PostgreSQL, CI/CD).

**Session examples (Multi-Agent Engine):** SQL syntax error (acknowledged gap), how evaluate (acknowledged gap — no eval framework), hardest part of multi-agent, different from ORM/writing SQL, didn't copy (walk through LangGraph routing), what would improve (eval framework, error handling, more DBs, caching, more agents).

**Session examples (IOCL Internship):** Hardest part of RAG, different from uploading to ChatGPT, limitations of RAG, how measured improvement (subjective — acknowledged gap).

## Level 3 — CS Fundamentals, Scaling, Response Story

**Tests:** Broader engineering knowledge. Can the candidate connect project to CS fundamentals? Can they think about scaling? Do they have real personal stories?

**Typical questions:**
- "Explain [CS concept] in context of this project" (ACID, indexing, event loop, REST vs WebSocket)
- "How would you scale this to [X] users?"
- "What database indexes would you add and why?"
- "Tell me about a time something went wrong and how you fixed it" (Response Story — STAR format)
- "How would you productionize this?"

**Session examples (Attendance System):** ACID in context, database indexes (composite on studentId+sectionId+date), REST vs WebSocket, Node.js event loop in Express, Response Story (time something went wrong).

**Session examples (Multi-Agent Engine):** Scale to concurrent users (caching, rate limiting, connection pooling), what would improve, Response Story (wrong SQL), explain ReAct in detail.

**Session examples (IOCL Internship):** What is vector DB/ChromaDB, limitations of RAG, scale to enterprise, Response Story (biggest challenge).

## Probability tiers (for coverage auditing)

- **P0 (85-99%):** Universal openers, project deep-dive (whichever they pick), "did you copy," "what would you improve"
- **P1 (50-70%):** "Hardest part/bug," "biggest accomplishment," behavioral (conflict, failure, strengths, weaknesses), CS fundamentals in project context
- **P2 (20-40%):** Specific technical deep-dives, scaling, "why this company," "most challenging decision," extracurricular details
