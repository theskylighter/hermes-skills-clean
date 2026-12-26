# Paper-to-Implementation Mapping Methodology

## Purpose

Guide for creating academic/research-oriented project defenses by mapping studied papers to concrete implementation mechanisms.

## Core Principle

Every paper in the user's curriculum must map to a **specific, traceable mechanism** in the codebase with **exact file:line references**. No vague claims.

## Mapping Template

| Paper | Core Concept | Project Mechanism | File:Lines |
|-------|--------------|-------------------|------------|
| ELMo | Contextual embeddings (biLSTM) | Resolver's alias mapping contextualizes user phrases to dataset columns | `resolver.py:21-117` |
| BERT | Bidirectional encoder, MLM | System prompt gives bidirectional context (tools + schema + examples) | `planner.py:190-306` |
| GPT-1 | Generative pre-training + fine-tune | qwen3:4b is generatively pre-trained; "fine-tune" via prompt engineering | `config.yaml:12`, `planner.py:71-132` |
| GPT-3 | In-Context Learning (ICL) emergence | Few-shot prompting in `build_system_prompt()` (3 examples) | `planner.py:239-306` |
| T5 | Text-to-Text transfer | Planner I/O: Question+Profile+Tools → JSON Plan (text-to-text) | `planner.py:43-48`, `375-381` |
| BART | Denoising autoencoder | Bounded repair loop: invalid plan → error feedback → corrected plan | `planner.py:383-478` |
| RoPE | Rotary position embeddings | qwen3:4b uses RoPE → handles long system prompt (2k+ tokens) | `config.yaml:12`, `planner.py:190` |
| MoE (Shazeer 2017) | Sparse gating, expert routing | Tool Registry = Expert Pool, Planner = Gating Network | `tools/registry.py`, `planner.py:356-373` |
| InstructGPT / RLHF | SFT + RM + PPO | JSON Schema enforcement = hard constraint (like RM), Repair loop = PPO-style policy improvement | `planner.py:390`, `383-478` |
| PICL | Pre-train FOR ICL | System prompt = PICL training data: intrinsic tasks (tools) + few-shot support | `planner.py:190-306` |
| Instruction Tuning Survey | IT taxonomy, LoRA, LIMA | Human-crafted prompt (3 high-quality examples = LIMA), no distillation | `planner.py:239-306` |
| FlashAttention | IO-aware attention | qwen3:4b on Ollama uses FA → handles 2k+ token system prompt | `config.yaml:12` |
| Adaptive MoE (Jacobs 1991) | Experts + gating | Tool Registry = Experts, Planner = Gating | Same as MoE above |
| Position Info Survey | Absolute/Relative PE | RoPE in qwen3 handles relative position in long prompts | Same as RoPE |

## Required Visual Diagrams (Mermaid)

1. **LLM Pipeline Flow** — 4 call sites in sequence with edge labels
2. **MoE-style Tool Routing** — Planner as gating network, tools as experts
3. **Repair/Replan Loops** — BART-style denoising + PPO-style improvement
4. **LangGraph Control Flow** — Fixed graph with LLM nodes highlighted

## Defense Guide Structure

1. Executive Summary (30-second pitch)
2. LLM Pipeline Diagram
3. Paper → Mechanism Table
4. Deep Dives (4 sections, one per LLM call site)
5. Academic Framing (how to answer "Why this architecture?")
6. Anticipated Q&A (8 likely questions)
7. Code Pointers (file:line for live demo)
8. 1-page Cheat Sheet

## Anticipated Questions & Answer Framework

| Question | Answer Strategy |
|----------|-----------------|
| "Why this architecture?" | "LLM proposes, deterministic code validates/audits. LLM only touches 4 call sites; everything else is typed, validated, traced." |
| "Where's the novelty?" | "Bounded repair loops with schema+DAG validation, MoE-style tool routing, evidence-traced claim validation — not just LLM chat." |
| "Why not fine-tune?" | "PICL shows ICL can be engineered; fine-tuning is brittle for evolving schemas. Prompt = training data." |
| "Why not RAG?" | "Dataset profile + tool specs ARE the retrieved context — more precise than vector search." |
| "Why not multi-agent?" | "Single agent with fixed LangGraph control graph. Only analytical DAG changes. Less complexity, same scope." |
| "How different from LangChain?" | "Validation is pre-execution mandatory, not optional. Evidence provenance mandatory. Repair is bounded + typed. Control flow is fixed graph, not LLM-driven." |
| "How to ensure correctness?" | "Schema enforcement + DAG validation + numerical invariant checks + claim-to-evidence tracing + independent oracle evaluation." |
| "What did YOU contribute?" | "Architected the LLM-as-proposer-with-deterministic-audit pattern. Engineered the 4 call sites, repair loops, and evidence tracing." |

## Quick Reference Cheat Sheet

- **4 LLM call sites:** `generate_plan()` (planning + repair), `replan_on_failure()`, `replan_on_result()`
- **1 deterministic resolver:** `resolve_question()` (regex + aliases, no LLM)
- **Tool registry = expert pool** (8 tools), planner = gating network
- **LangGraph control graph** fixed; only analytical DAG changes
- **Claim validation** deterministic: every number → evidence record
- **Independent oracle evaluation** on frozen questions

## Quick Audit Checklist

Before delivering the defense guide:
- [ ] Every paper maps to specific file:line
- [ ] All 4 Mermaid diagrams render in mermaid.live
- [ ] Dark mode colors work (explicit `color:` in `classDef` and `style`)
- [ ] Timeline used instead of invalid `journey` syntax
- [ ] 8 anticipated Q&A have concrete answers with file refs
- [ ] 1-page cheat sheet fits on one screen
- [ ] Code pointers table includes all 4 LLM call sites + resolver + validation

## Related References

- [[references/lld-interview-prep]] — for LLD-specific deep-dives
- [[references/code-verification]] — for verifying resume/Notion claims against actual code
- [[references/question-levels]] — for L1/L2/L3 question structure in defense
- [[references/coverage-audit]] — for auditing question coverage against project scope

---

*This reference is used by the interview-prep skill when the user needs to defend a project by mapping academic papers to implementation mechanisms.*