# AI & Agentic AI Question Answering — Dual-Format Reference

Use when a candidate's interview prep includes AI/ML/agentic questions (common for AI-weighted roles, applied-AI bands, and any role where the JD mentions LLMs/RAG/agents).

## The dual-answer rule

For every AI question, produce **two responses**:

1. **Standard answer** — the general, correct, universally-applicable answer. Proves you understand the concept.
2. **Personalized answer** — grounded in the candidate's *actual* projects/repos. Names specific components, guardrails, and failure modes they personally built.

**Why both:** a standard-only answer reads as memorized; a personalized-only answer reads as self-absorbed and can't defend against a conceptual follow-up. The standard answer is the floor; the personalized answer is the ceiling.

## The two dimensions of "how do you use AI?"

The single most commonly botched AI question. Split cleanly:

**Dimension 1 — AI as a development tool.** Using LLM-based assistants for scaffolding, debugging, code review. Framing that works: *"the assistant is for explaining and checking, not for deciding — I use it to surface the gap in my understanding, then I make the call."* Keep this dimension general and honest; do NOT fabricate a specific anecdote unless you actually have one. A vague-but-true general statement beats a confident-but-invented story.

**Dimension 2 — AI as a shipped feature.** The AI actually runs in production for users. Only name projects where this is genuinely true. For each, name the specific component you own: the retrieval pipeline, the judge gate, the state machine, the reranker.

**Never** list a project as "AI shipped to users" unless the repo actually contains AI code. A candidate who invents an AI feature in a project that has none is caught immediately by a griller who opens the repo — and a wrong fact stated with confidence is the worst kind of error.

## Guardrail rule (the steer-away)

Every AI answer must end on **the pipeline, the guardrails, or the shipping decision** — never on the model. The closing line that protects you:

> "I use AI daily to build faster, and I've also shipped it — where the important work is the guardrails and the pipeline, not the model."

If the interviewer pivots to ML theory ("but how does the model actually work?"), the steer-away fires immediately:

> "I work the application layer, not model internals. Here's how I'd approach it at the pipeline level."

## Trending AI questions to research before an interview

Recent 2025–2026 trends that recur in fresher AI interviews (verify against current reports; don't assume): —

**Don't stop at a handful — a usable bank spans ~8 areas**, each in the dual standard+personalized format:
1. **Foundational** — AI vs ML, supervised vs unsupervised, overfitting, what a neural net is/learns.
2. **RAG & retrieval** — RAG vs fine-tuning, RAG failure modes, vector DB / ANN / embeddings, reranking, chunking.
3. **Agentic** — agent vs chatbot, ReAct, what a *tool* is, multi-agent routing/state, judge/verification gates.
4. **Prompt engineering** — why it matters, techniques (zero/few-shot, CoT, structured output, role).
5. **Safety & guardrails** — hallucination mitigation, prompt injection + defences, AI safety vs AI security.
6. **Multimodal & generative** — what multimodal is + where it lands, fine-tune vs RAG vs prompting decision.
7. **Trending/meta** — "what are the important trends right now" (agentic + retrieval quality + small/local + cost-aware inference), LLM vs agent.
8. **Evaluation** — how to tell if an AI system is good (retrieval precision@k, task-success rate, guardrail block rate, latency/cost).

The user has corrected "gave me 6 AI questions" as too narrow — research what's being asked *recently* for the target band, then fill gaps from the list above. Personalized side stays repo-verified; the standard side carries the breadth so the candidate is never caught on a general question.


- Agentic AI vs. chatbots — state machines, tool use, reasoning loops, verification gates
- RAG — hybrid retrieval (BM25 + embeddings), query rewriting, reranking, chunking strategies
- Prompt engineering — few-shot, chain-of-thought, system prompts, structured output
- LLM safety / alignment — hallucination, jailbreaks, prompt injection, output validation
- Fine-tuning vs. RAG vs. prompting — when to use each, cost trade-offs
- AI evaluation — what you actually measure (retrieval quality, success rate, latency, judge-gate rejection rate), not "I look at loss"
- AI in the SDLC — code generation, testing, documentation; the "vibe-coding" failure modes
- AI security — supply-chain attacks on model packages, dependency tracking
- Explainability — why a candidate would want a model's reasoning, and the pipeline-level workaround

**Research method:** search for "most common AI interview questions 2025" + the specific trend, cross-check against candidate-report threads (Reddit, GFG, LinkedIn), and weight 2025–2026 sources above older ones. Generic prep-blog listicles are low-value; candidate reports and dated walkthroughs are high-value.

## Verification before writing

Before claiming any AI/ML feature in a candidate's project for a deliverable:

```bash
# grep the live repo for the claimed feature
grep -rniE 'anomal|ai_|\bml\b|machine.?learning|openai|llm|prophet|forecast|outlier|z-score' <repo>/src
```

Zero hits = the feature does not exist. Do not write it into an answer. A fabricated feature is worse than an honest "I haven't shipped AI in that project" — the latter is a legitimate answer; the former is a disqualifier when checked.
