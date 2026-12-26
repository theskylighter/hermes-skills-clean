---
name: academic-defense-guide-generation
category: research
description: Map papers to project mechanisms for defense guides.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, defense, academic, papers, llm]
    related_skills: []
---

# Academic Defense Guide Generation

## When to Use
Use when a user needs to defend a project that uses LLMs/ML and needs to connect course papers to concrete code mechanisms for academic/project defense.

## Procedure

### 1. Audit Codebase for LLM Touchpoints
- Search for LLM client instantiations (Ollama, OpenAI, Anthropic, local)
- Identify all LLM call sites: planning, repair, replanning, evaluation
- Identify deterministic components (resolvers, validators, executors)
- Map each call site to its purpose and input/output schema

### 2. Map Papers to Mechanisms
For each paper in the user's course/vault:
- Extract the core concept (one sentence)
- Find the corresponding code mechanism
- Record file:line references for live demo
- Note the why (what problem the paper solves that the mechanism addresses)

### 3. Consolidate Scattered Context (BEFORE professor meeting)
- Gather: chat discussions, PPT/HTML decks, repo code, paper notes
- Create single consolidated document with Table of Contents
- Sections: Assumptions, Ablation Matrix, Research Evidence, Implementation Status, Presentation Content, Professor Options, Next Steps, Feasibility Analysis
- Save to Obsidian vault for persistent access

### 4. Structure the Defense Guide / Report
Create a markdown document with:
- Executive Summary (30-second pitch)
- Pipeline Diagram (Mermaid) showing LLM vs deterministic components
- Paper->Mechanism Table (core reference) with Story Reference column
- Deep Dives per LLM call site with code snippets AND Story Reference lines
- Architecture Diagrams (MoE routing, repair loops, etc.)
- Academic Framing (novelty vs not-novelty)
- Anticipated Q&A (8-10 questions with academic answers)
- Code Pointers Table (file:line for live demo)
- 1-Page Cheat Sheet (printable)
- Appendix with vault paper list

### 4b. Create Companion Story Document
- Create a continuous narrative document with Problem->Insight->Tradeoff arcs
- Each chapter has a `🔗 Your Project:` box linking paper to code
- Cross-link from defense guide using Obsidian wiki-links: `[[Story.md#chapter-X]]`
- Add Story Reference column to paper mapping table
- Add Story Reference lines in each Deep Dive section

### 5. Add Visual Aids (Mermaid)
- Pipeline flow with LLM/deterministic color coding
- MoE-style tool routing diagram
- Repair/replan loops as state machines
- Minimal cheat sheet graph

### 6. Build LaTeX Report (if required)
- Read template fully first (MNIT format, certificate, declaration pages)
- Write complete content in one pass — avoid iterative patches
- Escape verbatim special chars: ^, _, %, {, }, &, #, ~
- Compile with Tectonic: `tectonic file.tex` (runs 2x for TOC)
- Fix overfull hboxes: reduce verbatim font or break lines
- Include logo: copy to project dir, reference as `mnit_logo.png`

### 7. Download & Organize Papers
- Use `curl -L -o <name>.pdf https://arxiv.org/pdf/<id>.pdf` for arXiv
- Store in project-local `papers/` directory for offline access
- Track in references: ArXiv ID, year, relevance to ablations
- Recent 2025+ papers: Qwen3-Coder, Devstral, SWE-smith, Live-SWE-agent, Confucius, GUARD, Empirical Harness Study

### 8. Plagiarism Check
- Local: TF-IDF cosine similarity + n-gram overlap vs source docs
- Web: Search 10 distinctive sentences for verbatim matches
- Official: Request Turnitin/iThenticate access from department
- Placeholder results in report must be replaced with real data before submission

### 9. Live Demo Prep
- Restore intentional bugs before demo (agent may have fixed them)
- Add rate limiting for free-tier APIs: `time.sleep(12)` between calls
- Prefer local model adapter (Ollama + Qwen2.5-Coder-7B) to avoid quotas
- Record backup video with asciinema if live demo risky
- 30-second pitch: explore → read → write → test → pass

### 10. Save to Vault
- Save to user's specified Obsidian vault path
- Use consistent naming: `<Project>_Defense_Guide.md`
- Update vault paper list in appendix

## Pitfalls
- Don't just list papers - must map to concrete code mechanisms with file:line refs
- Don't use invalid Mermaid syntax - journey is not valid; use timeline or flowchart
- Dark mode text - always add explicit color: property to classDef and style
- Edge labels - avoid quotes/special chars that cause parse errors; use simple text
- Cheat sheet - keep it truly one page; use fixed-width formatting
- Missing cross-links - always create a companion story document and cross-link with wiki-links
- Missing story references - add Story Reference column in paper table and Story lines in deep dives
- LaTeX special chars in verbatim: escape ^ as \textasciicircum, _ as \_, % as \%
- Overfull hboxes in verbatim: use smaller font or break long lines
- Tectonic compilation: run twice for TOC/references; downloads fonts automatically
- NTFS mount paths differ across OSes: verify with `ls -la /mnt/<label>/path` before assuming access
- Plagiarism: local TF-IDF similarity + web search for distinctive sentences; official Turnitin needs department access
- Free-tier API quotas: add rate limiting (sleep) for live demos; prefer local models (Ollama + Qwen2.5-Coder-7B)
- Restore bugs before demo: agent may have already fixed the test case
- Consolidate scattered context (chat, PPT, HTML, repo) into single document BEFORE professor meeting

## User Preferences
- User wants academic/research framing, not just applied AI description
- User wants file:line references for live code walkthrough
- User wants Mermaid diagrams that render in Obsidian (both themes)
- User tracks papers by date added (mark with <- NEW date)
- User wants 1-page printable cheat sheet
- User wants anticipated Q&A with academic answers
- Save to ~/Documents/Obsidian Vault/College/7th sem/LLM_Project/
- User prefers concise responses with analogies + 2-3 concrete examples
- User likes Obsidian formatting with LaTeX delimiters ($...$, $$...$$) — never backtick-math
- User expects continuous-building intuitions, real-life examples with specific products+impact numbers, thorough numerical audit passes, and immediate fixes without debate
- User proactively corrects when stuck ("take help from the internet")
- User expects both Telegram + Gmail delivery for quiz system
- User likes beautiful design
- User wants zero-manual-maintenance publishing: automated daily sync with Discord notifications
- User wants ALL skills published (no cherry-picking), MIT license
- User expects sanitization of Discord IDs, personal paths, git config, author fields, email/username before publish

## References
- references/paper-concept-extraction.md - how to extract core concept from a paper
- references/mermaid-best-practices.md - valid syntax, dark mode colors, diagram types
- references/defense-qa-patterns.md - common academic defense questions and answer templates