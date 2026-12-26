---
name: paper-concept-extraction
description: How to extract the core concept from a research paper for defense mapping
---

# Paper Concept Extraction

## Goal
Extract the ONE core concept from a paper that can be mapped to a project mechanism.

## Procedure
1. **Read Abstract + Introduction** — identify the problem statement
2. **Find the "Trick"** — what is the novel method/architecture/training paradigm?
3. **Distill to One Sentence** — "Paper X introduced Y which solves Z by doing W"
4. **Identify the Project Analog** — where in the codebase does this pattern appear?

## Template
| Paper | Core Concept (1 sentence) | Project Mechanism | File:Lines |
|-------|---------------------------|-------------------|------------|

## Common Patterns
- **Pre-training objective** → how the model is initially trained
- **Architecture** → model structure (encoder/decoder/MoE/attention)
- **Alignment/Fine-tuning** → how the model adapts to instructions
- **Efficiency/Scaling** → how to reduce compute/memory
- **Position/Context** → how the model handles sequence order
- **Inference/Generation** → how the model produces output

## Anti-Patterns
- Don't summarize the whole paper
- Don't list all results/benchmarks
- Don't map every section — only the core contribution
