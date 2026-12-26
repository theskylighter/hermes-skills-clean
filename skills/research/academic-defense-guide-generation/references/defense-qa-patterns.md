---
name: defense-qa-patterns
description: Common academic defense questions and answer templates
---

# Defense Q&A Patterns

## Template
| # | Question | Answer |
|---|----------|--------|

## Common Questions & Answers

### 1. "This is just [Framework] with extra steps."
**Pattern:** Acknowledge similarity → highlight structural differences → emphasize mandatory validation/audit trail.
**Answer:** "[Framework]: LLM-driven control flow, optional validation. Ours: Fixed control graph, LLM only in proposal nodes; mandatory validation at every step (schema, DAG, invariants, claim provenance)."

### 2. "Why not fine-tune a model?"
**Pattern:** Cite relevant paper (PICL/IT Survey) → explain brittleness → highlight prompt-as-adaptation benefits.
**Answer:** "PICL shows ICL can be engineered. Fine-tuning is brittle for evolving schemas/tools. Our prompt *is* the adaptation — versioned, auditable, no GPU needed."

### 3. "Why not RAG for schema/tools?"
**Pattern:** Contrast retrieval vs injection → precision → context window fit.
**Answer:** "RAG retrieves; we *inject* full context (tools + schema + profile + examples) — more precise, no retrieval error. Context fits (RoPE + FlashAttention)."

### 4. "Why single agent, not multi-agent?"
**Pattern:** Coordination overhead vs fixed control graph + dynamic DAG.
**Answer:** "Multi-agent adds coordination overhead. Our fixed control graph + dynamic analytical DAG gives same expressivity with deterministic control."

### 5. "How do you handle hallucination?"
**Pattern:** Three-layer defense: schema enforcement + validation layer + claim validation.
**Answer:** "Schema enforcement (hard constraint), validation layer (schema + DAG + invariants), claim validation (every number → evidence or recomputation). Unsupported claims dropped."

### 6. "What's the evaluation methodology?"
**Pattern:** Frozen questions + independent oracle + deterministic scorer + budgets.
**Answer:** "Frozen question sets (dev/eval), independent oracle (DuckDB + Python), deterministic scorer, per-question budget."

### 7. "Where's the MoE if you have N tools?"
**Pattern:** Same principle at different scale — conditional computation.
**Answer:** "Same principle at different scale: conditional computation — only relevant tools activated per question. Planner = gating network."

### 8. "How does [Technique X] help your [Component Y]?"
**Pattern:** Specific mechanism → concrete benefit.
**Answer:** "[Specific explanation: e.g., 2000+ token system prompt — RoPE handles relative position so attention doesn't degrade.]"

## Answer Structure
1. **Direct answer** (one sentence)
2. **Paper citation** (the relevant paper from course)
3. **Code mechanism** (file:line reference)
3. **Why it matters** (academic framing)
