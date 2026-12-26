---
name: interview-prep
description: Interview prep from resume.
version: 1.0.0
category: career
---

# Interview Prep Skill

## When to use

Use when the user asks to:
- Analyze their resume for interview preparation
- Create interview question trees or deep-dives from a resume
- Build interview prep documents (markdown, Canvas, etc.)
- Verify interview question coverage against their resume
- Create gap closure for missing interview questions
- Build technical interview deep-dives for specific projects/artifacts (codebases, APIs, systems, products)
- Generate both technical and HR interview questions based on project content
- Create project-based interview guides with techstack justifications and grilling questions

## Always-on rules

### 1. Resume-only scope (CRITICAL)

When the user says "strictly from resume" or "resume only": use **ONLY** what is explicitly on the resume PDF/TeX. Do NOT pull in GitHub projects not on the resume, research data, web findings, or any project the user built but didn't list. The resume is the source of truth.

### 2. Three-level question structure

Every project/experience/skill section gets:
- **L1 — Implementation & Tech Stack:** "Walk me through this," "Why X instead of Y?", "How does X work?" — what and why of what's on the resume.
- **L2 — Edge Cases, Failures, "Did You Copy?":** "What happens if...", "Hardest bug?", "How do I know you didn't copy?", "What would you improve?" — depth probes.
- **L3 — CS Fundamentals, Scaling, Response Story:** "Explain ACID in context," "How would this scale?", "Tell me about a time something went wrong."

### 3. Gap closure workflow

When the user asks to close gaps in an existing deep-dive doc:

1. **Read the gap analysis** — find the verification-gap-analysis.md (or equivalent) to identify exactly which questions are MISSING or PARTIAL.
2. **Read the interview guide** — read the interview-deep-dive.md file to understand the existing structure and content
3. **Identify gaps using checklist** — use the verification checklist from `references/code-verification.md` to spot missing claims about the project
4. **Gather real facts from user** — for questions like impact/users, team size, testing approach, ask the user directly — do NOT invent these facts
5. **Write missing content** — follow the three-level structure for each missing question or gap
6. **Review and tighten existing answers** — evaluate current answers against the three-level framework (L1: implementation/questions, L2: edge cases/depth, L3: fundamentals/response story). Tighten verbose responses by focusing on core concerns and removing unnecessary detail. Replace bulleted lists with tight paragraphs when appropriate for conciseness.
7. **Get real facts from user** — for questions like "impact/users", "solo or team", "testing approach", "biggest accomplishment" — ask the user directly. Do not invent metrics, deployment status, or team size. If user says "not deployed / solo / no tests / nothing proud of", work with that.
8. **Write honest-frame answers** — each gap answer gets:
   - A primary answer (honest, no overclaiming)
   - A "if they push" follow-up (redirect to engineering intent or what-I'd-do-differently)
   - For multi-option questions (biggest accomplishment), give 2–3 options labeled by defensibility so admin can pick one and stick with it
9. **Insert into deep-dive doc** — add new Q&As in the correct position (after existing Qs, before the next Part separator). Preserve all existing content.
10. **Verify the insertion** — confirm file size grew by expected delta, all new Q numbers exist, and the next Part section is intact.

**Pitfall — editing vault files on NTFS mount:** The Obsidian vault lives on an NTFS partition (`/mnt/OS/...`). Files may have `\r\n` line endings. The `patch` tool's fuzzy matching can fail repeatedly on these due to invisible whitespace differences. When `patch` fails twice on the same target, switch to a Python script (`open` → `str.find` exact marker → `str[:idx] + new_block + str[idx:]` → `open('w')`). Always preserve the tail: `content[idx:]` must include everything from insertion point to EOF. Verify with file size comparison + spot-check of surrounding sections. **Never slice content without concatenating the tail** — this truncates the file.

### 4. Running a Project Deep-Dive Thread

Use `templates/project-interview-thread-prompt.md` to give the user a ready-to-paste prompt for starting a structured interview prep thread (Phase 1: Coverage -> Phase 2: Mock L1-L3 -> Phase 3: Gap closure -> Phase 4: Rapid fire). Adjust the template variables before handing it to the user.

### 5. Obsidian Canvas format

When creating `.canvas` files:
- **Nodes** use `text` field for content, NOT `label`. Using `label` makes nodes appear empty in Obsidian.
- **Edges** must include: `id` (unique), `fromNode`, `fromSide`, `fromEnd: "none"`, `toNode`, `toSide`, `toEnd: "arrow"`, `label` (optional). Missing fields = invisible edges.
- **Compute `fromSide`/`toSide`** from actual node x/y positions. Don't hardcode.
- Lay out in non-overlapping grid. Wider/taller boxes for dense nodes.

### 4. Coverage auditing

When asked to verify coverage:
- Map every probable question to a resume section (Openers, Education, Experience, Each Project, Each Skill, Achievements, Extracurriculars, Behavioral/HR, DSA/Coding).
- Assign probability: P0 (85-99%, universal), P1 (50-70%, common), P2 (20-40%, occasional).
- Cross-reference offline research (existing interview pattern files) AND online verification (web searches for role-specific Qs).
- Produce coverage matrix + critical gaps list.

### 5. Gap closure

- Prioritize by probability (P0 first).
- P0 gaps: full answer scripts ready to use verbatim.
- P1/P2 gaps: answer frameworks with key points.
- Group by resume section.

### 6. LLD guides are curriculum + practice, not link lists

An LLD/design-patterns prep guide has its own construction rules — audited reading order (OOP → SOLID → patterns by frequency → UML → scaffolded problems → verbal defense), pattern costs not just definitions, and "write before you look" practice. See [[references/lld-interview-prep]]. When the user asks to make an existing guide a "one place," they are asking for inline links plus a rebuilt order, not more prose appended.

### 7. Paper-to-Implementation Mapping for Project Defense

When the user needs to defend a project by connecting academic papers to implementation mechanisms (academic/research-oriented project defense):

**Procedure:**
1. **Audit LLM touchpoints** — grep the codebase for every LLM call site (model name, provider, prompt construction, schema enforcement, repair loops). Classify each as: planning, repair, replan-on-failure, replan-on-result, or deterministic (no LLM).
2. **Build the paper inventory** — list every paper the user studied this semester (ELMo, BERT, GPT-1/2/3, T5, BART, RoPE, MoE, InstructGPT, PICL, IT Survey, FlashAttention, Position Survey, Adaptive MoE).
3. **Map each paper to a concrete mechanism** — for each paper, identify the ONE core concept and trace it to a specific file:line in the project. Create a table: Paper | Core Concept | Project Mechanism | File:Lines.
4. **Build visual diagrams** — create Mermaid diagrams for: (a) LLM pipeline flow (call sites in sequence), (b) MoE-style tool routing (planner as gating network), (c) Repair/replan loops (BART-style denoising + PPO-style improvement), (d) LangGraph control flow.
5. **Create the defense guide** — structure as: executive summary, pipeline diagram, paper→mechanism table, deep dives per call site, academic framing, anticipated Q&A, code pointers.
6. **Anticipate questions** — prepare answers for: "Why this architecture?", "Where's the novelty?", "Why not fine-tune/RAG/multi-agent?", "How is this different from LangChain?"

**Key mappings to always include:**
- ELMo → contextual column mapping in resolver
- BERT → bidirectional context via system prompt
- GPT-1 → generative pre-training base model
- GPT-3 → In-Context Learning (few-shot prompting)
- T5 → Text-to-Text unification (Question → JSON Plan)
- BART → Bounded repair loop (denoising)
- MoE (1991/2017) → Tool registry = expert pool, planner = Gating Network
- RoPE → Long system prompt (2k+ tokens)
- InstructGPT / RLHF → JSON Schema enforcement = hard constraint (like RM), Repair loop = PPO-style policy improvement
- PICL → Engineered ICL (prompt = training data)
- IT Survey → Human-crafted prompt, quality > quantity (LIMA)
- FlashAttention → Long prompt fits in 4B model
- Adaptive MoE (1991) → Experts + gating (same as MoE above)
- Position Info Survey → RoPE handles relative position in long prompts

**Output format:** Single Markdown document with Mermaid diagrams, file:line references, and a 1-page cheat sheet.

**Pitfall — Don't just list papers:** Every paper must map to a SPECIFIC mechanism with file:line. "Uses BERT" is useless; "System prompt gives bidirectional context like BERT's encoder — planner.py:190-306" is defensible.

**Pitfall — Scope creep:** Only map papers the user actually studied. Don't invent connections to papers not in their curriculum.

**Pitfall — Dark mode diagrams:** Use explicit `color:` in Mermaid `classDef` and `style` so text renders in both Obsidian light/dark themes.

**Pitfall — Invalid Mermaid syntax:** `journey` diagram type doesn't exist in standard Mermaid; use `timeline` instead. Test all diagrams at mermaid.live before delivering.

See [[references/paper-to-impl-mapping]] for the full methodology and a reusable mapping template.

## Pitfalls

- **Scope creep:** Pulling GitHub projects onto a resume-only doc. User will reject. Stick to resume.
- **Canvas empty nodes:** Using `label` instead of `text`. Always use `text` (see [[references/canvas-format]] for the correct schema).
- **Canvas invisible edges:** Missing `id`, `fromEnd`, or `toEnd`. Every edge needs the full set (see [[references/canvas-format]]).
- **Edge connector fields wrong:** Hardcoding `fromSide`/`toSide` — Obsidian uses `fromEnd`/`toEnd`. Use the correct field names (see [[references/canvas-format]]).
- **Text clipped:** Boxes too small. Make wider/taller for dense nodes.
- **Tech stack assumption without code check:** When a project's actual code is available on the user's machine or GitHub, CHECK IT before writing the interview prep. Resume claims about tech stack, architecture, and implementation detail should be verified against the real code. The IOCL chatbot (at `~/Projects/Enterprise-RAG-chatbot`) is the canonical example: the resume and Notion page said "Nginx + PM2 deployment" but the actual code showed a FastAPI/Uvicorn Python backend — the deep-dive had to be corrected from "Node.js backend" to "FastAPI backend".
- **Dev guide staleness:** A project's `development_interview_guide.md` or similar doc is often a tutorial written at a point in time and can be stale — it may claim "vanilla JS frontend" when `package.json` has React, or describe patterns the code no longer follows. When the dev guide contradicts actual code, the actual code wins. The Classroom Attendance Management System is the canonical example: its dev guide said "vanilla JS frontend" but `package.json` had React 19 + Tailwind CSS; its deep-dive claimed "immutable attendance records + override entries" but the actual code did in-place `attendanceRecord.update()`; it claimed "precomputed attendance summaries" but the actual code did N+1 COUNT loops. Follow the references/code-verification procedure for the systematic reading order and verification checklist.
- **Schema entity names:** When listing entities for an interview answer, use the ACTUAL model names from the schema, not conceptual names you invent. The Classroom Attendance System deep-dive listed "Courses, AcademicStructures, DefaulterReports" — none of these exist as models. The actual 12 models are: User, Department, Section, StudentProfile, FacultyProfile, Subject, SectionSubject, Room, TimetableSlot, LectureSession, AttendanceRecord, CorrectionRequest. Inventing entity names that don't exist in the schema is an easy catch for an interviewer who asks "walk me through your schema."
- **Architecture pattern claims:** Claims like "immutable records with override entries" or "precomputed summaries" must match the actual code. The Classroom Attendance System deep-dive had both wrong — the code does in-place updates with `CorrectionRequest` as the audit trail, and computes defaulter percentages on-the-fly with N+1 queries. If the code contradicts the resume/Notion, follow the code and flag the discrepancy. If the code is NOT available, state that the detail is unverified rather than guessing.
- **Notion content unchecked against existing files:** When a user provides an enhanced Notion page for a project/experience already in the prep docs, do NOT add it blindly. Fetch the full page content via the Notion API (paginate through all blocks — `page_size=100`, follow `next_cursor` while `has_more` is true), cross-check against the existing deep-dive/canvas for that section, identify contradictions/missing items, and present findings to the user BEFORE making any changes. The user explicitly wants to confirm additions.
- **Adding without confirmation:** Never add new content to existing prep files without user confirmation. Present the cross-check findings first, let the user approve what to add.
- **Two-doc drift between deep-dive and project dev guide:** A project can have BOTH an `interview-deep-dive.md` section AND a `development_interview_guide.md` (or similar) inside its repo. Both must stay in sync — when you fix one, check whether the other repeats the same claim and fix it too. The Classroom Attendance Management System had the same stale claims in both files: "vanilla JS frontend" (actually React 19 + Tailwind), "10+ entities / Courses / AcademicStructures / DefaulterReports" (actual: 12 models, no such tables), "immutable records + override entries" (actual: in-place `attendanceRecord.update()`), "precomputed attendance summaries" (actual: on-the-fly N+1 COUNT loops). The deep-dive got patched first; the dev guide still had every stale claim until it was separately updated. **Rule:** after fixing any claim in the deep-dive, grep the project's own docs (`development_interview_guide.md`, README, any `docs/` folder) for the same claim and fix it there too. Treat the project's docs as a second copy of the same interview narrative — drift between them is a correctness bug, not a stylistic choice.
- **Patch tool fails on files read with pagination:** When you `read_file` a file using `offset`/`limit` and then `patch` it, the patch tool can fail with "Could not find a match" because the file's content was cached in a partial state from the paginated read. The fix: re-read the file fresh (offset=1, no limit) before patching, or edit the file directly via `terminal` with a Python heredoc that opens the file, does the string replacement, and writes it back. This is most likely to bite when inserting content near the end of a long document (e.g. appending Q&As after Q17 in a 600+ line deep-dive) — the insertion point is in the portion that was read last and may not be fully cached. When `patch` fails twice with the same old_string, switch to direct file editing instead of retrying variations.

## References

- [[references/question-levels]] — 3-level question taxonomy with examples
- [[references/coverage-audit]] — Coverage audit methodology and probability tiers
- [[references/notion-crosscheck]] — Workflow for cross-checking Notion-enhanced content against existing interview prep files
- [[references/code-verification]] — How to cross-check resume/Notion claims against actual project code
- [[references/project-type-audit]] — Classify an existing codebase as DBMS vs OOAD vs LLD-ready, and scope the conversion
- [[references/lld-interview-prep]] — Build or audit an LLD study guide: pattern curriculum order, problem tiers, verbal defense
