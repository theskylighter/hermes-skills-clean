---
name: company-guide-researcher
description: "Build a targeted campus interview-prep guide for any company (e.g. prep guide for Juspay, interview guide for TCS, help me prepare for the HSBC campus drive). Synthesizes interview-experience reports, company research, DSA patterns, and HR strategy into a single indexed guide with a confidence-scored deep insights section (what actually gets candidates selected/rejected, not just what's in the syllabus), a rapid revision cheat sheet, and an interview-day playbook. Use whenever a user references a fragmented set of prep PDFs/pages they want consolidated, or names a specific company + a campus/interview context. Always checks the local assessment OA database (~/assessment_oa_db/db/questions.db) FIRST for any company that has real captured OA questions there — those become the primary DSA/CS/SQL question bank, cited as Source: OA database (shared campus Drive screenshots, OCR-extracted). Contains 470+ questions across 22+ companies extracted from shared campus Drive screenshots."
compatibility: "Requires web_search and web_fetch. Subagents/background tasks are optional — without them (e.g. plain Claude.ai chat), run Phase 2's sa-0..sa-5 research sequentially instead of in parallel (60-90 min instead of 15-30 min, same output). See 'Claude.ai-specific adaptation' section below."
metadata:
  tags: [research, interview-prep, campus, document-generation, multi-agent]
---

> **Use when:** Building a campus-recruitment preparation guide for any company (HSBC, TCS, Infosys, etc.) from fragmented source PDFs/pages.
>
> **Behavior:** Researches the company's hiring pipeline via background multi-agent fan-out (Pipeline Discovery + CS Fundamentals + DSA/HR + Company Context). Then synthesizes a single cohesive Markdown document in the user's Obsidian vault using the 5 verified Infosys answer formats (Core CS 9-part, DSA 12-part, HR 6-part, SQL 5-part, System Design 7-part). Builds a master index, rapid revision cheat sheet, and interview day playbook. Applies Tier 1/2/3 question filtering.

## Overview

This skill encodes the methodology for building a one-stop interview preparation guide. It was developed by deep-reading 9 Infosys SP L1/DSE 2026 handbook PDFs (see `references/infosys_handbook_patterns.md` for full analysis).

### Document Architecture (The "Single Cohesion Format")

Every guide follows this single, unified architecture — regardless of company or role. This ensures no overlap, no gaps, and a seamless reading experience:

```
+-----------------------------------------------------------------+
|  TITLE + HOW TO USE (no author details, no cover page fluff)    |
+-----------------------------------------------------------------+
|  TABLE OF CONTENTS (book-style with page numbers)                |
+-----------------------------------------------------------------+
|  2. At a Glance  (table: CTC, locations, rounds, sub-profiles)  |
|  3. Eligibility Checklist                                        |
|  4. Pipeline Overview                                            |
|  5. Study by Round (PRIMARY NAVIGATION — maps rounds to topics) |
+-----------------------------------------------------------------+
|  6. Core CS Question Bank (by chapter/topic)                    |
|  7. DSA Question Bank (by pattern/chapter)                      |
|  8. SQL & Database Questions (scenario-based, 5-part)            |
|  9. System Design & LLD Questions (7-part + case study format)  |
|  10. HR / Behavioral Questions (6-part)                          |
+-----------------------------------------------------------------+
|  11. Deep Intuitive Insights (selection/rejection patterns,     |
|      hiring manager psychology, what actually moves the needle)  |
+-----------------------------------------------------------------+
|  12. Company Research (1-2 pages max: values, tech stack, CTC)   |
|  13. N-Week Action Plan    14. Resource Arsenal                |
+-----------------------------------------------------------------+
|  15. Interview Day Playbook (Day Before + Day Of + Recovery)     |
|  16. FAQ / Edge Cases       17. Tier Filtering Guide            |
|  18. Rapid Revision Cheat Sheet (tables, one-liners)            |
+-----------------------------------------------------------------+
```

### v2 Pedagogical Layer (Simple Explanation + Real-World Usage + Analogy)

**Rule: Every technical concept in v2 guides MUST use three distinct columns/layers — never merge them.**

| Column | Purpose | Example (Sliding Window) |
|--------|---------|--------------------------|
| **Simple Explanation** | What it is in plain English | "Efficiently scan arrays by maintaining a window" |
| **Real-World Usage (Industry)** | How it's actually used in production systems | "Network packet processing (rate limiting, DDoS detection), Streaming analytics (real-time dashboards), Video encoding (motion estimation)" |
| **Analogy (Everyday)** | Comparison to familiar concept | "Security guard checking IDs in a moving line" |

**Pitfall:** The user explicitly corrected the v1 draft where "Real-Life Example" and "Analogy" were merged into one column. These are fundamentally different:
- **Real-World Usage** = industry application (what engineers actually do with this at Netflix, Uber, etc.)
- **Analogy** = everyday comparison (what a non-engineer understands)

**Apply this three-column structure in:**
- Topic overview tables (Module 02 Pros/Cons, Module 03/04/05 What Gets Tested tables)
- Per-problem breakdowns (🏠 Real-Life Example vs 🎯 Analogy labels)
- DevOps deep-dive tables (Module 05)
- HR competency tables (Module 06)

**Never use "Real-Life Example" as a single column covering both** — always separate into two distinct columns/sections.

**Ordering principles:**
0. **The module set is 1:1 with the candidate's pipeline, and the index is Module 01.** Two rules that are not negotiable:
   - **Every module corresponds to one pipeline stage**, named for that stage. A module that corresponds to no stage is a structural defect, not a stylistic one: the candidate cannot tell which round a topic serves, and ends up reading HR prep before the coding content that feeds the coding round. **Topic banks (DSA, SQL, Core CS) are not modules** — they are material for a round, so they live *inside* the round module that uses them, as numbered sections after that round's own content (e.g. a DSA bank becomes §11–§21 of the OA module, with a "Part 1 / Part 2" divider so the reader knows why a second body of content follows). Delete the standalone topic-bank file; do not renumber it to hide it.
   - **The index/playbook module is Module 01 and is built and shipped FIRST.** It is the entry point: a candidate who opens it knows the pipeline, which file to open for which round, and the plan. A guide whose index is the last file is a guide the candidate has to read 40 pages of before they can navigate it. When a guide is restructured, the index moves to the front — it does not stay where it was authored.
1. **Module numbering follows pipeline sequence** — number round modules in the order rounds appear in the pipeline (Round 1 module = 03, Round 2 module = 04, etc.). This makes the guide pipeline-wise: a candidate prepping for Round 2 goes directly to Module 04 without wading through Round 1 content they've already cleared. The 'priority order' in the build order (below) refers to which modules to _build_ first, NOT module numbering.
2. **Study by Round FIRST (Section 5 or early)** — reader knows exactly what to study for each round. No cross-referencing needed. Include a Quick Priority Guide table showing which topics matter most across ALL rounds. When one round dominates a role's evaluation (e.g., an AI/LLM round for a data science role, a case round for consulting), flag it clearly in the Quick Priority Guide so the candidate knows where to focus — but keep module numbering aligned to pipeline sequence so navigation stays predictable.
3. **Round-to-module mapping must be explicit and low-friction, not implied by numbering alone.** Pipeline-sequence numbering tells a reader who knows the pipeline which module to open, but a reader prepping for an approaching round wants a direct lookup with zero reasoning. The Pipeline Overview module MUST include a dedicated, stand-alone mapping (table or bulleted list) that answers 'I'm prepping for Round X — which file do I open?' without making the reader infer it from module numbers or cross-reference section headings. The mapping should be prominent (its own subsection, not buried in a stage description) and should include the short file path. This matters most when module priority ≠ pipeline order — e.g., a data science role where the DSA module is de-emphasized but sits at a higher module number, or an AI/LLM-heavy round that's the second round but the highest-priority content. In those cases the explicit mapping prevents the reader from wasting time on a low-priority module they assumed was next because of its number.
3. **No cover page fluff** — no author bylines, version tables, creation dates, "how this built" disclaimers. Title + 1-line purpose + "How to Use" (3 bullets max).
4. **Company Research LAST-ish (Section 12)** — keep to 1-2 pages. Enough for "Why [Company]?" answer. Not a Wikipedia entry.
4. **Question banks dominate** — Sections 6-9 should be 60%+ of total page count.
5. **Fresher-framed HR answers** — all HR behavioral answers must be framed as a B.Tech/M.Tech final-year student or recent graduate, NOT as a working professional. Use phrases like "During my internship" and "my course project" not "at my company." **The current target persona is a B.Tech AI & Data Engineering student at VIT Bhopal (CGPA 8.8, batch 2027) with ML project experience (Flask/BERT/Scikit-learn) pivoting to DevOps — frame all narratives accordingly.**
6. **Cover the language and topic spread the assessment ACTUALLY asks — never assume the five formats cover it.** Tabulate what the DB rows (and candidate reports) really contain before choosing module content. Verified example: Accenture's OA asks JavaScript semantics, CSS/DOM, C++ bit-shift expressions, and Java integer-overflow trace questions alongside the usual CS core — none of which fit the Core CS 9-part shape. A web-development question is answered as a worked trace, not stretched into a template section. Also expect read-the-code output questions, OS/CN/security MCQs (file permissions, environment variables, symmetric vs asymmetric crypto, SQL injection vs XSS vs CSRF, SLO vs SLA), and — for GenAI-weighted roles — AI alignment, prompt injection, and generative-AI misconception MCQs. `has_diagram`/`code_snippets` set means the guide must supply a diagram or code block, not prose. The formats are a template, not a checklist.
- **General/high-level technical content** — technical round answers should be general and conceptual, NOT enterprise-specific (e.g., avoid SAP, ERP, HANA framing unless the company asks). Use universal examples (PaymentGateway, NotificationService, BankAccount) instead. When covering a language or stack the user says they have forgotten, write it at full recall depth — box model, coercion tables, which function throws — rather than assuming prior fluency. A note that the topic "should be familiar" produces a module they cannot use.
7. **Full topic descriptions in Core CS** — each topic row in the Master Index must have a full sentence description of what to study, NOT just 2-word summaries. Example: "Trees (BST, BT, traversals, LCA, serialization)" not just "Trees."
8. **Box-drawing characters MUST be ASCII-only** — never use Unicode box-drawing characters (┌┐│─└┘├┤┼┬┴►◄▼✅❌☐▪•→←—✓✗━┃┏┓┗┛┣┫╋┳┻▸▾). They render as broken glyphs in PDF. Always use + | - for borders, > for arrows, [ ] for checkboxes.

### Answer Formats (5 formats, verified from PDFs)

#### Core CS Technical Topics (9-part)
```markdown
#### <Topic Name>

**Why Infosys asks this —** <Interviewer intent: what trait/skill is being tested>

**INTUITION** <Conceptual explanation — why this matters>

**REAL-WORLD ANALOGY** <Concrete analogy that anchors the abstract concept>

**COMMON INTERVIEW TRAP** <Realistic weak answer and precisely why it costs marks>

**2 Detailed Explanation** <Professional, code-backed explanation with examples>

**3 Professional Diagram** <ASCII/UML diagram — Fig X.Y label>

**4 Dry Run** <Numbered step-by-step trace with CONSOLE OUTPUT>
Step 1 — ...
Step 2 — ...

**5 Advantages & Limitations**
ADVANTAGES
• ...
LIMITATIONS
• ...

**INTERVIEW-READY ANSWER (60–90 SEC)** <Spoken-style answer>

**8 Follow-up Questions & Answers**
Q. <Follow-up>?
A. <Answer>
...
```

#### DSA Problems (12-part)
```markdown
## <Problem Name>

**ONE exam question.** This problem is a single question in the assessment.
The 12 sections below are the walkthrough of that ONE question, not 12 questions.
**Difficulty: <Easy/Medium/Hard> Pattern: <Algorithm pattern> Asked because:** <Why>

### Step 1 — Interview Intuition
<Approach without implementation details>

### Step 2 — Brute Force Thinking
<Naive approach and why it's rejected>

### Step 3 — Optimal Logic
• <Bullet-point algorithmic logic>

### Step 4 — Pseudocode
<Numbered pseudocode steps>

### Step 5 — Step-by-Step Algorithm
<Numbered procedure>

### Step 6 — Visual Explanation
<Step-by-step diagrams, pointer states>

### Step 7 — Code
```java
<Full implementation with line numbers>
```

### Step 8 — Dry Run
<Dry run table with column headers>

### Step 9 — Complexity
Time: O(...) — <justification>
Space: O(...) — <justification>

### Step 10 — Interview Explanation Script (60-90 sec)
<60-90 sec spoken answer>

### Step 11 — Follow-up Optimization
Q: <Follow-up question>?
A: <Answer>
...

### Step 12 — Similar Problems
• <Related problem> — <Pattern note>
```

**NEVER label these subsections "Question 1" through "Question 12".** A verified failure: the
template shipped that way, the built module inherited it, and a 12-step walkthrough of a
single OA problem read to the user as a twelve-question paper. The candidate would have
revised twelve problems when there is really one. Number the subsections **Step 1-12**, put
the problem name on the `##` heading, and state in a callout directly under it that this is
ONE question with a 12-step walkthrough.

Use `## Question N` heading numbering ONLY in question banks where each entry really is a
distinct exam item (MCQ banks, banks of separate problems). Where a part contains both, name
them differently — e.g. a bank of separate problems can use `## Problem 1`, `## Problem 2`
while explicitly noting each is an independent question that appeared in the slot in a
different drive.

#### SQL Questions (5-part, scenario-based)
```markdown
## Question N — <Scenario title>

**WHY INFOSYS ASKS THIS** <Business/financial context, NULL-safety, aggregation correctness>

**Sample Schema + Data**
<Table grids with realistic data>

**Interview Questions & Solutions**

**Q1. <Question text>**
```sql
<query>
```
Result: <expected output>
<Explanation + follow-up note>

**Q2. ...**

**Follow-up:** <Extension question with approach hint>
```

#### System Design Topics (7-part, sub-numbered)
```markdown
### <Topic Name>
**<Sub-number> Problem Statement** <What problem this concept solves>
**<Sub-number> Professional Diagram** <UML/architecture diagram>
**<Sub-number> Java Implementation** <Code>
**<Sub-number> Step-by-Step Dry Run** <Numbered trace>
**<Sub-number> Advantages** <Bullets>
**<Sub-number> Limitations** <Bullets>
**Interview-Ready Spoken Answer (60-90 sec)** <Spoken answer>
**Follow-Up Questions & Answers**
• Q: <Question>? — A: <Answer>
```

#### LLD Case Studies (5-part)
```markdown
#### N. <Case Study Name>
**Requirements** <Problem scope, constraints, use cases>
**UML Class Diagram** <Visual class structure>
**Java Skeleton** <Code outline>
**Relationships** <Association/aggregation/composition explanation>
**Interview Discussion** <Typical questions + expected responses>
```

#### HR/Behavioral Questions (6-part + checklist)
```markdown
## <Question>

**Why the interviewer asks this** — <Trait being scored>

**What not to say** — <Weak answer + why it fails>

**Ideal answer structure** — <Skeleton: e.g., PRESENT → FOUNDATION → DIRECTION → HANDOFF>

**Interview-ready answer** — <60-90 sec, multiple tiers if applicable>

**Likely follow-ups** — <3-5 pushback questions>

**Hiring manager notes** — <What separates pass from strong pass>

☐ Confidence Checklist items...
```

## Applying to ANY Company

### Phase 1: Pipeline Discovery (15 min, background subagent sa-0)
- Confirm exact hiring pipeline (OA platform, rounds, mode)
- Sources: Company careers page, GFG interview experiences, LeakCode, TheJobOverflow
- **Output:** JSON with pipeline stages, sub-profiles, CTC, locations, sources

### Phase 1b: Verify the EXACT requisition, not just the company (15 min)

Do this before Phase 2 fan-out. Company-level research produces generic material; the *requisition* is what decides the pipeline.

- **Search the official placement notice.** Indian colleges publish the full JD + comp + eligibility + stage list in a PDF on the college domain (search: `"<company>" "Annual Remuneration" "Premium Component" filetype:pdf`, or the college's `/placements/` or `/Pubinfo/` path). The GGSIPU/IPU CCGPC notices for IBM are the single highest-value source found in the IBM ISDL project — they contain the verbatim comp line, the eligibility (CGPA, backlog, branches), the internship stipend, and the stage list. This is often *more* authoritative than the company's own careers page.
- **Match the candidate's attached JD verbatim against job IDs.** For IBM, JD 48175 (closed) matched the attached JD word-for-word; the live requisition 132895 carried a *different, larger* sub-profile list. Always identify which requisition is live and which one the candidate's offer maps to.
- **Look for the CURRENT cycle's firsthand candidate reports**, not just established GFG pages. A 2026 Reddit report ("they dropped me into an existing repo with a technical spec and failing tests") revealed an entire pipeline stage that four GFG pages and every prep site had missed. Search the current year + the company + "campus" + "OA"/"assessment" on Reddit (r/PlacementsPrep, r/developersIndia, r/csMajors, company subs) and LinkedIn.
- **Check platform ambiguity.** The same drive may issue different assessment links to different applicants depending on the account/requisition used. Cover every platform reported.

### Phase 1b-bis: A drive-specific official notice beats all candidate reports

When the user supplies the college's own emailed selection procedure, that notice is the highest-trust source available — it outranks every Tier-A candidate report about pipeline *shape*, because candidate reports describe *other campuses' cycles*, not this drive.

Procedure:
1. Quote the notice verbatim in a fenced block, labelled Tier A / official / drive-specific.
2. Derive the stage list *only* from the notice. Never import a stage the notice does not list.
3. Keep the researched multi-stage model, but re-label it explicitly as "depth, not your schedule" and add a mapping table: `5-stage pattern (other campuses)` → `where it lands in YOUR drive`. This preserves the research value while removing the false claim that those stages are scheduled.
4. Do not delete stages the notice omits — *demote* them with a reason, because the content may still be tested inside a stage that does exist. Example: repo-debugging reported as a separate on-campus stage is often a *question inside* the coding assessment.
5. Update the provenance confidence ledger: facts about the drive's stage count / mode / timing become Tier A (official notice); facts about stage *content* keep their candidate-report tiers.
6. Put a driver-specific notice block at the top of the index module and repeat the timing in each stage module header, so a reader landing in any single PDF still sees the real schedule.
7. Invert the priority order when the notice compresses stages. A 2-stage drive makes the first stage near-binary (pass/fail), so effort shifts from the later stages to the first one.

Post-correction checklist: one H1 per module; all filename refs resolve; all `§N` refs resolve; no stale stage labels survive ("Round 4", "on-campus stage", "5-stage pipeline above"); regenerate PDFs; then run `scripts/audit_modules.py <dir> --pdf` and confirm 0 failures.

### Phase 1c: Lock the module list before you build (10 min)

Turn the *verified* pipeline from Phase 1b into a concrete module list **before** writing any content, so every research stream and every file maps to a round. Enumerate the round modules in pipeline order, and assign the topic banks to the round that uses them (see ordering principle 0 for the shape). A stage no prep source covers still gets its own module plus a concrete practice drill — that is usually the highest-leverage material in the whole guide.

Derive the Phase 2 fan-out from the same list: one research stream per round, so the subagent outputs map onto modules one-to-one and nothing goes unassigned.

After any build or restructure, run `scripts/audit_modules.py <guide-dir> --pdf` before generating PDFs. It catches dropped title blocks, duplicate section numbers, dead `§` cross-references, references to deleted filenames, and a mid-file `Next Module` footer (the signature of a string-rewrite truncation). The failure modes behind these checks are in `references/deep_insights_guide.md`.

**The guide is not done until the user actually holds the files.** A guide that exists only on disk has not been delivered. After generating PDFs, send them and confirm the attachments landed — for Discord, use the uploader in the separate `discord-api-posting` skill, because a `MEDIA:` reply tag can post its text while silently dropping the attachment.

### Phase 2: Content Analysis (60 min, 7 parallel background subagents)

**This phase MUST run as parallel subagents — never inline.** Research is I/O-bound and parallelizes perfectly. Inline research is 5x slower and blocks the user.

- **sa-0: Pipeline Discovery** — Hiring pipeline, OA platform, rounds, CTC, locations
- **sa-1: CS Fundamentals** — OOP/DBMS/OS/CN questions from candidate reports
- **sa-2: DSA + HR** — DSA problem types, difficulty, frequency + HR/behavioral questions
- **sa-3: Company Context** — Values, culture, tech stack, recent news, compensation
- **sa-4: LinkedIn Deep Extraction** — Interview experiences, hiring manager insights (see `references/linkedin_research_guide.md`)
- **sa-5: X/Twitter Research** — Hiring manager threads, candidate debriefs (see `references/x_research_guide.md`)
- **sa-6: Reddit/Community Forum Research** — Culture sentiment, "worth joining" threads, negative/contrarian signal not present in structured sources; falls back to Blind/Fishbowl when direct Reddit search underperforms (tested limitation — see `references/reddit_research_guide.md`)
- **sa-7: YouTube Research** — Spoken interview-experience accounts + linked artifacts (PDFs in descriptions). Direct video-page fetch is rate-limited

**Progress reporting:** For long multi-agent fan-outs, send a concise status ping to the user every ~4 minutes (e.g., "Phase 2: 3/7 subagents complete, 4 still running"). This keeps the user informed without blocking the parallel work.

  **MANDATORY: a video ID in a search result is NOT a checked video.** Search returns titles and URLs; that proves the video exists, not that its content was read. Every video listed as a source must have its transcript actually extracted and quoted. Verify with `scripts/yt_fetch.py <video_id>...` (uses `yt-dlp`, writes `{"transcript": ...}` to JSON) — a title-only hit yields `transcript_chars=0`.

  **Verify coverage before claiming it — title counts are not transcript counts.** A verified failure: research reported YouTube coverage while only 3 of 29 discovered videos had transcripts extracted, and one of the two videos the user later named was absent from every delegation log. Grep the live transcripts to establish the real ratio before reporting a source tier:

  ```bash
  # titles seen vs transcripts actually pulled
  grep -oh 'youtube.com/watch?v=[A-Za-z0-9_-]*' ~/.hermes/cache/delegation/live/*/*.log | sort -u | wc -l
  grep -ohE '\\#\\#\\#\\#\\# https://www.youtube.com/watch\\?v=[A-Za-z0-9_-]+' ~/.hermes/cache/delegation/live/*/*.log | wc -l
  ```

  **`scripts/yt_fetch.py` usage and pitfalls:**
  - `--sub-langs "en.*"` MISSES the original-language track. Indian OA channels record in Hindi with an auto-translated English track named **`en-orig`**. Always try `en-orig` explicitly, then `hi-orig`, then `hi`, then `en`.
  - Auto-captions are *rolling* captions: each phrase is repeated 2-3 times and grows. Naive extraction yields text where every sentence appears three times. De-duplicate before reading, or you will misread the walkthrough.
  - A subagent that returns an empty result may have **extracted transcripts and then discarded them**. If an sa-7 leaf returns `{}` or `confidence: low`, read its live transcript (`~/.hermes/cache/delegation/live/<batch>/<task>.log`) and salvage the transcripts yourself before re-dispatching.

  **Which videos matter most:** dated per-drive walkthroughs ("Nth Sept 2026 Accenture Technical Assessment Questions") are far higher value than general channels. They contain full question statements, worked examples, and explicit constraints — the exact material the guide needs. General "Accenture coding questions" listicles are low value.

  **Check the channel's own monetisation framing before weighting a walkthrough.** These videos interleave the question walkthrough with a paid-notes pitch, so recurring-question claims ("10-15 MCQs repeat") are marketing, not evidence. Treat the walkthrough as the source and the repetition claims as unverified. The questions and stated constraints are still high-value; just do not carry the repeat-rate claim into the guide. Use the search-snippet-driven "follow the lead" method for discovery (see `references/youtube_api_research_guide.md`).

**When Phase 2 returns empty on all candidate-report sources:** some companies (YC W25/W26, pre-seed/seed startups with <10 employees, companies founded 2025-2026) have zero public candidate debriefs on GFG, LinkedIn, Blind, Reddit, Glassdoor, and YouTube. Do not retry the same empty queries. Fall back to the methodology in `references/early_stage_no_debriefs.md`: use the JD as primary source, founder research, employee profiles, adjacent-pattern research for technical questions, and explicit confidence labeling throughout the guide.

**Fan-out pattern:**
```
# CORRECT — parallel fan-out
delegate_task(tasks=[sa-0, sa-1, sa-2, sa-3, sa-4, sa-5])

# WRONG — inline/sequential
result = web_search(...)  # blocks 30s
result = web_search(...)  # blocks another 30s
```

If a subagent fails schema validation, steer it to flatten the output or stop it and use partial results. Never retry the same large dispatch.

### Phase 3: Modular Synthesis (building the module set)

**The deliverable is a SET of modular files — one self-contained module per round/topic + a Module Index. While the default is a set of modular files (to keep prep targeted), a single cohesive master document is acceptable and preferred for high-level "General JD" files where modularity is overkill or fragmented prep is undesirable.** If modular: each module ships as its own `.md` + `.pdf` pair when ready; the user starts prepping from whatever module is available.

#### Module types

Every company guide is built from the following module types. Build each module as a complete, standalone file.

**Pitfall — treating a coding round as DSA-only.** Many campus coding rounds are **three separate tasks, not one**: a DSA/backend problem, a SQL join query, AND a frontend or web-development task. Task three is eliminatory on the same terms as the others and is the task candidates prepare least for, because it does not fit the DSA format and does not look like "coding." Give it real estate in a round module: the skills are selector matching, the CSS box model and specificity, DOM lookup, event handling, and `textContent` vs `innerHTML`. The dominant failure mode is a selector that matches nothing, so `querySelector` returns `null` and the method call throws — make "verify every selector matches before writing logic" an explicit rule. Note that these tasks are usually **edit-a-supplied-mini-project, never build-from-scratch**, so the preparation target is reading unfamiliar code and making a targeted change, not frontend proficiency. When a role's evidence shows a web task, give it its own module rather than a subsection.

**Pitfall — forcing DSA into roles where it's not asked.** A generic SDE-oriented template (OOP/DBMS/OS/CN/DSA/SQL as default sections) can mislead when applied to a non-SDE role. If research surfaces that the company's role is data science, ML/AI, analytics, or any track where DSA is absent from candidate reports and the JD, do NOT include a DSA question bank just because the template has one. Follow the actual evidence: weight ML fundamentals, stats, SQL (if data-facing), and domain-specific topics instead. The Celebal Technologies Data Science & AI campus guide (2027) is the reference case — zero DSA in the JD, zero DSA in candidate reports, heavy weighting on LLMs/RAG/Agentic AI/ML fundamentals instead. When in doubt about whether DSA applies to a role, check: (a) the JD's KRA/desired-skills list for 'data structures', 'algorithms', 'LeetCode', or coding-round language; (b) 2+ candidate reports for whether DSA/coding rounds were mentioned; (c) whether the OA platform is known to be coding-based or MCQ-based. If all three are silent or point away from DSA, drop it.

**Pitfall — generic DevOps Intern template when role is AI Infrastructure focused.** Some companies (e.g., Arrise Solutions) hire DevOps Interns specifically for an **AI Infrastructure track** — the JD emphasizes ML model deployment, MLOps, GPU serving, drift detection, and platform engineering for data science workflows. Do NOT treat this as a generic "manage servers" DevOps role. The prep must bridge the candidate's ML background (training, notebooks, experimentation) to DevOps (CI/CD, containerization, monitoring, scaling) with concrete project translations:
- ML model → containerized API (Docker multi-stage)
- Manual retrain → Airflow/Argo pipeline with MLflow registry
- Flask dev server → Triton/KServe with HPA on GPU metrics
- Local GPU → spot instances + batch inference cost optimization
- Accuracy metrics → prediction confidence drift alerts (Evidently/WhyLabs)
Weight the question bank toward: ML serving patterns, GPU scheduling, feature stores, model registries, A/B testing infrastructure — NOT generic Linux/Networking trivia. The candidate's ML projects become the primary evidence of DevOps aptitude. **Duplicate content freely across modules** — a topic like SQL or the "why this company" narrative may appear in multiple modules with the full answer written out each time. Do NOT cross-reference between modules to complete an answer; the user does not want to jump between files.

**Module 1 — Company & Fit Decision Pack** (builds on sa-0 pipeline + sa-3/sa-4/sa-5/sa-6 company/context research)

Self-contained. Answers "should I even pursue this?" Build first — often within an hour of getting the JD, before round modules.

Structure:
- **Band/role-name disambiguation table FIRST, when the company's names are confusing.** Many large firms run several near-identically-named campus bands plus a separate geographically-scoped track, and the online material is largely mislabelled. Publish a `Name | Full name | Indicative CTC | What it is` table up front, plus an explicit warning that much public "prep for X" material is actually for adjacent band Y. Also state clearly which tracks are *not* the user's target (e.g. an experienced-hire posting on the corporate site that shares the title, or a separate geography-specific track) so nobody infers the campus process from the wrong JD. Note where a distinction is an aggregator's read rather than the company's published taxonomy — that honesty is itself a usable signal.
- **DB-track vs target-track check.** When the OA database's only entries for the company come from a *different* track than the user's target (a different country program, a different role family), say so in one line, then state which modules the shared technical profile still transfers to. Verify your reasoning from the sources rather than assuming, and flag where the transfer is inference. Do not silently present another track's questions as the target's.
- Company snapshot (founding, size, offices, revenue, headcount, repeat-client rate, client spectrum)
- Culture in plain language (what candidates report, WLB, what's good, what's not — with confidence bands where relevant)
- Recent developments (practice launches, reinvestment, thought leadership — citable for "why us")
- What they look for / not a fit (educational lean, domain fluency, what gets rejected)
- Compensation (ranges by level, bonus structure, total-package vs base tradeoff — with source quality noted)
- **Decision framing:** explicit "who this is good for / who should skip" + comparison pointer to peer firms if relevant

**Module 2 — Pipeline Overview** (builds on sa-0 pipeline research)

Short. The map. Not a question bank.

Structure:
- Stage-by-stage table: `Stage | What it tests | Mode | Duration | Prep module | Priority`
- One-line description of each stage
- A note mapping which round modules exist and which are still pending
- Priority context: which rounds matter most, which are formality

**Per-Round Modules (Module 3, 4, 5, ...)** (build on sa-1, sa-2, sa-4, sa-5, sa-7 research; one module per distinct round that has prep content)

Each is fully self-contained and standalone-readable. Structure per round module:

- **What this round is** — 2–3 sentences: purpose, who conducts it, what a "good" looks like, how it fits in the pipeline
- **What gets tested** — topics/skills with priority (Critical/High/Medium); full topic descriptions, not 2-word summaries
- **Question bank** — the actual questions with answers, using the relevant verified format (CS 9-part, DSA 12-part, SQL 5-part, HR 6-part, case prompts, stats explanations, etc.)
- **Rapid revision cheat sheet** — one-pager specific to THIS round only
- **Practice links** — independent solving/read practice URLs (LeetCode/GFG problem pages, not interview-experience report URLs)
- **Duplicate any content needed for standalone readability** — if this round's prep overlaps with another round (e.g., both Preliminary Case and Extended Case need case-framing structure, or both need the "why this company" narrative), write it out fully here. Don't point to another module.
- **Where a round is a sub-type of a broader category** (e.g., both Preliminary Case and Extended Case are "case rounds"), each still gets its own module because the prep is genuinely different (Mock Client Call is mostly a practice protocol, not a question bank; Passion Presentation is prep + delivery, not a Q&A bank).

Round module naming convention: `<CompanyAcronym>_<RoundShortName>_v<N>.md` / `.pdf`. Examples: `BM_PreliminaryCase_v1.md`, `BM_MockClientCall_v1.md`, `BM_HR_Behavioral_v1.md`, `BM_PassionPresentation_v1.md`, `BM_OA_v1.md`.

**Module 01 — Module Index & Interview Day Pack** (build FIRST, ship FIRST)

Not a question bank. Not a combined document — it does not re-print any question bank content. Its job is navigation + day-of conduct. It is Module 01 because it is the entry point, and it must exist before the round modules are useful to a reader.

Structure:
- **Module Index** — table listing every module that exists for this company: `Module | File | What it covers | Status (ready/pending) | Priority`. This is the navigation hub. Since modules duplicate content rather than cross-reference, the Index's only job is telling the reader which file to open for which round — not pointing them to sub-sections inside other files.
- **N-week action plan** — references round modules by priority and sequence (by module name, not re-printing their content)
- **Interview day playbook** — day before / day of / per-stage conduct / recovery; references module names where relevant but doesn't re-print Q&A
- **FAQ / edge cases** — cross-cutting stuff that doesn't belong to any one round
- **Tier filtering guide** — what to skip, per-role where applicable
- **Rapid revision cheat sheet (cross-module)** — optional: ONLY if the user wants a single summary sheet spanning all rounds. This is different from the per-round cheat sheets inside each module. Keep it to one page.

#### Build order

1. **Module 01 (Index & Interview Day Pack)** — build first. Its module table starts as a scaffold listing the planned rounds; fill in each row as that module lands. Ship it as soon as the first round module exists so the user always has a map.
2. **Module 02 (Company Fit & Pipeline)** — build alongside or right after Module 01. Company Fit and Pipeline Overview are *context*, not rounds; ship them as one file (Module 02) or two files both numbered in the 02 slot, but they must sit before the rounds. This is where the user decides go/no-go and learns the round map.
3. **Per-round modules (03, 04, ...)** — one module per pipeline stage, numbered in pipeline sequence regardless of build order. Build in priority order (the round coming up soonest, or the round that dominates prep), and ship each as soon as it is ready. Fold each round's topic banks into that round's module.
4. **Restructure pass** — if the set was built with topic-bank modules or a trailing index, collapse it to 1:1-with-pipeline + index-first BEFORE the final send, then re-run the reference/structure audit (see the restructure pitfall below).

#### Per-round module template (shell)

Use this as the starting skeleton for each per-round module. Fill in content from research; do not leave template placeholders in the delivered file.

```markdown
# <Company> — <Round Name> Prep Module

**What this module covers:** <one-line: which stage of the pipeline this is, what it tests>
**Related modules:** <list of other module filenames for this company, for the reader's navigation only — NOT "go read X to complete this">
**How to use:** <2–3 bullets max>

---

## What this round is

<2–3 sentences: purpose, who conducts it, what a "good" looks like, where it sits in the pipeline>

## What gets tested

| Topic/Skill | Priority | What to study |
|---|---|---|
| <full topic description> | <Critical/High/Medium> | <what to actually prepare> |

## Question Bank / Prep Content

<The actual questions with answers, using the relevant verified format:
CS 9-part, DSA 12-part, SQL 5-part, HR 6-part, case prompts, stats explanations, etc.
Write full answers here — this module is standalone.>

## Rapid Revision Cheat Sheet (this round only)

<One-pager: key concepts, one-liners, quick tables specific to THIS round.>

## Practice Links

<Independent solving/read practice URLs — LeetCode/GFG problem pages, not interview-experience reports.>

## Tips & Pitfalls Specific to This Round

<What candidates commonly get wrong in this specific round; what separates pass from strong pass.>
```

#### Delivering each module

- Each module is a separate `.md` file + a separate `.pdf` file, versioned (`_v1`, `_v2`...).
- **Ship each module as soon as it is ready** — do not wait for all modules to finish before sending any of them. The user can begin prepping from an available module immediately.
- Send both the `.md` and `.pdf` for that module in the same response, via `MEDIA:/absolute/path`.
For Discord, check the sent message's `attachments` array via the `discord` tool, because a `MEDIA:` tag can post its text and silently drop every file. If the attachments are empty, upload via the separate `discord-api-posting` skill's `scripts/discord_upload.py` instead. Do not report a send as successful until the attachment is confirmed.
- When shipping a round module, also mention which other modules already exist (by filename) so the user knows what's available. Do NOT gate delivery on all modules being complete.
- The Module Index (Module 01) is the one response that lists every module and its file at a glance — ship it **first**, and re-send it if the module set changes. It is the reader's map; shipping it last means they have been reading blind.

#### Unicode / PDF rendering

Same requirement as before: every module PDF must render Unicode (em dash —, en dash –, arrows →, rupee ₹, etc.) correctly. Use the DejaVu Sans / DejaVu Sans Mono font stack in the WeasyPrint CSS with `<meta charset="utf-8">` in the HTML head (see `references/pdf_generation.md`). Verify each module PDF with `pdftotext -layout file.pdf - | grep -n "â"` before sending — any garbled line means the font fix didn't take. Visual spot-check via `pdftoppm` is still required after the text check passes.

### Fan-out discipline (stream timeouts)
- Keep every delegate_task dispatch small: one phase per call, short goal/context. Oversized dispatches time out the stream mid-delivery and execute nothing — never retry the same large call, split it.
- Prefer steer/stop on a running subagent over re-dispatching a bigger corrected task.
- Steer a stalled subagent to compile-and-write what it already has; stop it past ~10 min of no progress and fall back to existing JSON.

### Reconciling contradictory pipeline research (do this before writing Module 02)

Candidate reports for the same company and role routinely disagree. **Do not silently pick a winner and do not average them — diagnose the disagreement first, because the cause determines what you publish.** Three recurring shapes:

**Shape 1 — different unit of counting (the most common, and harmless).** Sources count "rounds" differently: whether a multi-part OA counts as one round or four, whether an interview's technical and HR halves are split, whether an assessment is front- or back-loaded. All of these describe the *same physical pipeline*. Fix: publish the **stage breakdown**, and say explicitly that round counts across sources are the same process counted differently. This resolves cleanly and is worth calling out to the reader so they stop worrying about the discrepancy.

**Shape 2 — genuinely drive-specific variance (cannot be resolved; must be labelled).** Cutoffs, elimination thresholds, and "N of M tasks required" differ between drives of the same role in the same season. Fix: present all observed values, state that no universal rule exists, and give the conservative planning advice (do all of them). Never publish a single number as *the* rule when reports conflict.

**Shape 3 — unresolved status questions (flag, don't pick).** Elimination status and similar binary facts will be asserted flatly and contradictorily. Fix: report the split honestly, name which source is more specific where one is, and convert the uncertainty into an action ("treat as high-stakes because silent rejection leaves no appeal").

**The verification question to ask each contradiction:** is the difference in *counting unit*, in *time*, in *drive*, or in *source quality*? Time and source quality are the two that can invalidate a claim; counting-unit differences only change presentation. Ordering the investigation this way prevents burning effort re-researching a pipeline you already understand.

**Corollary — band is often decided by the assessment, not the interview.** Where a company's campus tracks differ mainly by band, check whether round duration or coding score maps to the band, and publish that mapping. It converts "how do I get the higher band" from an unfalsifiable question into a concrete instruction, and it tells the reader where effort actually pays.

### Source question numbering — never renumber silently

**Preserve the assessment's own question numbers; do not invent a parallel sequence.** A verified
failure: DB rows carried real quiz positions (`Quiz_B` questions 2-11, 13, 14, 16, 17, plus one
unnumbered), but the module renumbered them 1-15 in study order with no note. Fourteen of fifteen
numbers then disagreed with the source, and three different schemes for the same question coexisted
in the file — the section heading, an inline reference, and the self-test list.

**Rule:** when a source has its own numbering, every question carries a **"Source quiz position"**
line giving the true number, plus a banner explaining that guide order != quiz order and a mapping
table for the whole set. Self-test items get an inline `[quiz Q10]` tag so the schemes cannot drift.

**Also state the gaps.** Captured sources rarely cover a contiguous range (that set had no Q1, Q12,
Q15, Q18-Q20). Say so explicitly, or the reader infers they are looking at a complete 1-20 list.

Audit before delivery — the check is cheap and mechanical:

```python
# duplicate-source detection: two guide questions pointing at one DB row
from collections import Counter
dupes = [k for k, v in Counter(db_numbers).items() if v > 1]
mismatches = sum(1 for guide_q, db_q in mapping.items() if str(db_q) != str(guide_q))
```

Also cross-reference any source question you *did* capture but placed in a different module, so the
reader can find it. A single question must never appear as two questions.

### Resource Verification Hierarchy
1. **Local OA Database (PRIMARY for companies that have it):** For any company present in the locally-built assessment OA database (`~/assessment_oa_db/db/questions.db`), query it FIRST — before any web research. The DB contains real captured OA questions (problem_statement, constraints, function_signature, sample_input, sample_output, options, code_snippets) extracted from shared-campus-Drive screenshots across 22+ companies (470+ questions). These are actual company OA questions, not scraped web content. When a company has DB entries, those questions are the primary DSA/CS/SQL question bank for the guide; web research supplements only for patterns, context, and gaps. **Always cite DB-sourced questions in the final document** with a line like: "Source: OA database — real company OA questions captured from shared campus Drive screenshots (OCR-extracted)." Query it from Python, not the `sqlite3` CLI — that binary is not on PATH here; use `sqlite3.connect()` inside `execute_code`. Start with a `GROUP BY company` rollup to confirm presence and volume in one cheap query. Prefer `ocr_engine='gemini'` entries over `'tesseract'` when both exist (Gemini = higher quality OCR), but sort by `ocr_engine DESC` first: a company's rows are often mostly tesseract filler with only a few clean gemini rows, so check coverage before assuming the gemini set covers the assessment. **Read the DB fully before spending any vision calls on the screenshots — the `options` and `problem_statement` columns frequently already contain what the screenshot shows, and `source_image` is only a basename you must resolve by filename search.** Full mechanics, including OCR filtering, image-path resolution, the Gemini vision switch, and mandatory solution verification: `references/oa_database_extraction.md`. Note: the DB includes questions from Accenture Japan, Amazon, Cisco, De Shaw, Axxela, Cohesity, Apple, EXL, MAQ, MathWorks, Flipkart, Schindler, Paytm, Nvidia, Oracle, Porter, Optum, Protium Finance, PhonePe, Nexthopp, Example Company — check before assuming a company has no DB entries.
2. **Official:** Company careers pages, hiring process guides, Glassdoor
3. **Candidate Reports:** GeeksforGeeks Interview Experiences (primary), LeakCode, TheJobOverflow
4. **LinkedIn Deep Extraction:** Interview experience posts, hiring manager insights, compensation reports (see `references/linkedin_research_guide.md`)
5. **X/Twitter Research:** Tech hiring manager threads, interview tips, candidate debriefs (see `references/x_research_guide.md`)
6. **Reddit/Community Forum Research:** Culture sentiment and negative/contrarian signal (see `references/reddit_research_guide.md`) — don't skip this even if a direct Reddit query returns nothing; pivot to Blind/Fishbowl per that guide's documented workaround before concluding there's no signal
7. **Prep Guides:** Strider's SDE sheet, InterviewQuery, LeetCode company tags
8. **Cross-check:** Each claim cross-verified against ≥2 independent sources

### Minimum Source Requirements per Claim

| Claim Type | Minimum Sources | Preferred |
|------------|-----------------|-----------|
| Pipeline structure | 2 | GFG + LinkedIn |
| Exact question asked | 1 (candidate report) | GFG + LinkedIn + LeakCode |
| CTC/compensation | 2 | LinkedIn + Glassdoor |
| Hiring manager quote | 1 (verified profile) | LinkedIn + cross-post |
| Difficulty level | 2 | Multiple candidate reports |

**Source-quality weighting (do not just count hits):** Two sources agreeing is only real cross-verification if they're independent and credible. Verified failure mode: two SEO/content-farm articles with vague, templated phrasing ("the process typically evaluates...") independently claimed the same generic fact, technically satisfying "≥2 sources" while being close to worthless as evidence — and separately, one uncorroborated content-farm claim about compensation was ~3x every other source's number and should have been excluded outright. Apply the tier weights in `references/pattern_recognition_engine.md` (GFG/Glassdoor/candidate reports = Tier A/B, generic prep-blog listicles = Tier E) — Tier E sources agreeing with each other never counts as cross-verification on their own.

### Question Bank Filtering Framework

**Tier 0 (Local OA Database — check this FIRST, before any other tier):** If the target company has questions in the locally-built assessment OA database (`~/assessment_oa_db/db/questions.db`), those real captured OA questions are the PRIMARY DSA/CS/SQL question bank. Query the DB, use the actual problem statements/constraints/code as the foundation, and then supplement with web research for patterns, follow-up variations, and topics not covered by the DB entries.

**STANDING RULE — the DB never replaces online collection. Run both, always.** The user's explicit instruction: *"never skip online collection even if we have db."* This overrides any reading of Tier 0 as a substitute for research. The DB and the web answer different questions, and DB coverage of one company's questions says nothing about the rest of that company's process:

**VERIFICATION PROCEDURE:** After drafting any coding/round module, always verify technical claims against live repositories:
- For backend claims: check actual Prisma schema, middleware, and route files
- For frontend claims: verify package.json dependencies and actual component implementation
- For agent/AI claims: confirm library usage (LangGraph, etc.) and agent structure in source code
- Never rely on thread summaries or second-hand claims without repo verification

| Source | Answers |
|---|---|
| **DB** | What a specific question looked like — exact statement, constraints, signature, samples, options |
| **Online reports** | Which *patterns* recur, what the round structure is, difficulty, cutoffs, language restrictions, SQL schema shape, frontend sub-tasks, traps candidates fell into |

**Verified case where skipping the web would have shipped wrong prep content.** The DB held a real coding problem and 15 real MCQs but zero evidence of which DSA *patterns* the assessment favours. Online candidate reports showed the highest-weight pattern was **strings + HashMap** (5 independent reports) while the earlier draft had **arrays** first (3 reports) — the priority ordering was backwards, and a topic promoted on aggregator frequency alone (monotonic stack) had no primary attestation at all. The DB cannot surface this, because a question bank records instances, not distribution.

**Mechanical gate:** after drafting a coding/round module, count citations per section (`grep -c` for source names and URLs). A section with one citation across 1,000+ words is a research summary laundered into a document — re-research it. Research output in context is **not** a citation; the claim needs a named, dated source in the file. **Never substitute generic GFG/LeetCode questions for DB-sourced questions when the DB has entries for that company** — the DB questions are the real thing. Cite each DB-sourced question in the guide with "Source: OA database (shared campus Drive screenshots, OCR-extracted)." When a DB entry has both `gemini` and `tesseract` OCR versions, prefer the `gemini` version for the guide text. DB entries may have OCR artifacts (spurious line breaks, misread characters) — but distinguish recoverable text from unreadable tesseract noise. Cleaning garbage into plausible-sounding prose produces confidently wrong guide text, which is worse than an acknowledged gap; drop those rows instead. **Verify every coding solution before it ships** — differential-test against brute force over thousands of random small cases, reproduce the assessment's own examples exactly, and time it at the constraint ceiling against the published execution timeout. Random inputs alone understate worst-case cost: the adversarial shape is every element maximally divisible by the target, since that maximises total division work. Report the measured margin in the guide, and give the faster variant when it is thin. See `references/oa_database_extraction.md`. **Signature Challenge note:** The DB itself may contain a company's recurring signature problem (e.g., a fixed problem type that appears across multiple assessment instances). Flag any DB pattern like this prominently, just as the existing Tier 0 signature-challenge rule does for web-sourced discoveries.

**Tier 0 (Signature Challenge — check this FIRST, before generic tiering):** Some companies have a fixed, recurring, company-specific problem that dominates one round (verified example: Juspay's Hackathon Part A is consistently a tree-locking design problem across independent reports spanning 2021-2026 — six-plus sources, not a random rotating bank). If research surfaces a claim like this at High confidence (see `references/pattern_recognition_engine.md`), it overrides generic Tier 1 DSA prep for that round: targeted mastery of the specific problem beats broad practice. Flag it prominently in Section 10, not buried in Section 6.

**Tier 1 (High Priority, >70% companies):** OOP, DBMS, OS, CN basics, Arrays/Strings/Trees, System Design, Behavioral STAR.

**Tier 2 (Medium, 30-70%):** Advanced OS, SQL, Cloud basics, Security/TLS.

**Tier 3 (Low Priority, <30%, filtered):** Data Warehousing, Disk Scheduling, Belady's Anomaly, Banker's Algorithm, Theory of Computation, Compiler Design, MTU/IP Fragmentation, Network Topology, Execution Plan Cost.

**Filtering methodology:**
1. Search GFG for "most frequently asked" + the topic.
2. Cross-check with "rarely/never asked" reports.
3. If topic is in GATE syllabus but NOT in company reports → filter.
4. If it's an implementation detail (not conceptual understanding) → deprioritize.
5. If not in Strider's SDE sheet → low priority.

**Role-axis tiering (do not skip when a company hires multiple tracks):** Tiering is per (company, role), not per company alone. Verified example: at the same company, SQL scored Tier 3 for "SDE Intern" candidate reports but Tier 1 for "Product Solution Engineer" reports — pooling them would have wrongly under- or over-weighted SQL for one of the two tracks. Before filtering, check whether the company's postings/reports split into distinct roles; if so, run Phase 2 research and tiering separately per role using the `role` field on claim atoms (see `references/pattern_recognition_engine.md`), and build separate Section 5-9 emphasis per role if the guide covers more than one.

### Recency Weighting

Interview processes change fast. A 2022 experience is a 2026 trap. Weight sources by recency:

| Source Date | Weight | Trust Level |
|-------------|--------|-------------|
| 2026 | **1.5x** | Fresh, likely still accurate |
| 2025 | **1.2x** | Recent, minor drift possible |
| 2024 | **1.0x** | Baseline |
| 2023 | **0.7x** | Stale — verify against newer source before including |
| 2022 or earlier | **0.4x** | Archive only — do NOT include as primary evidence |

**Rules:**
- Every claim in Sections 4-9 must have at least one source from 2024-2026.
- If only pre-2024 sources exist for a topic, label it as "historical — verify" and deprioritize.
- Pipeline structure (Section 4) MUST be from 2025-2026 sources only.
- CTC/compensation data: 2025-2026 only. Old numbers are misleading.
- Process changes (new rounds, platform switches): 2026 sources override older ones.

## Cohesion Rules

1. **Each module is fully self-contained and standalone-readable.** A reader opening any single module should get a complete answer for that round/topic without opening another file. No module depends on another.
2. **Duplicate information freely across modules.** If a topic (e.g., SQL, the `why Blue Matter` narrative, a behavioral story) is relevant to multiple modules, write the full answer in each module independently. Do NOT cross-reference or point the reader to another file to complete an answer. The user explicitly does not want to jump between files.
3. **Round-by-round planning** — build the Pipeline Overview module (Module 2) BEFORE the round modules, so the reader knows exactly what each round tests and which module covers its prep.
4. **Progressive disclosure within a module** — basic concepts first, advanced applications later in the same module.
5. **Gap handling** — for missing research, infer structure from the module template below and nearby content; never leave a module with an empty section.
6. **Full topic descriptions** — topic rows in tables must describe WHAT to study (e.g., Trees: BST, BT, traversals, LCA, serialization, locking), not just the topic name.
7. **Depth standard — every round module reaches "spoken walk-through" depth.** Each round module must include worked-through mock examples with the candidate's actual spoken lines, step-by-step commentary, and strong-vs-weak contrast — not just prompt lists or bullet-point frameworks.

The specific format differs by round type and company:
- **Case rounds (consulting):** Spoken-script mock walkthroughs — a realistic case prompt, then the candidate's actual spoken response at each step (clarify, hypotheses, data, prioritize, communicate), with commentary on why each step works and what a weak version sounds like.
- **Deliverable rounds (extended case):** Worked examples of actual deliverables — a real slide (headline + content + limitations), a real email (subject + BLUF + body + closing), a real presentation script.
- **Mock client call:** Worked mock — a simulated conversation transcript, the candidate's structured notes, the synthesis, and the presentation.
- **Passion presentation:** Worked example of a structured short talk (hook/context/substance/wrap) with sample Q&A handling, including the "I don't know" version.
- **Behavioral (HR/partner):** Worked STAR stories in candidate voice — situation, task, action (spoken, specific), result, lesson tied to theme — not just the STAR method + question bank.
- **Technical/analytics:** Actual code (SQL, Python), spoken 60-90 sec answers, worked stats explanations in plain language (p-value, confidence interval), worked dashboard-design answers.
- **Company/pipeline/roadmap modules:** Reference modules — do NOT need mock examples; need to be accurate, well-sourced, and clear.

This standard applies to any company's guide in this system. The format differs (consulting uses spoken scripts; SDE companies may use coding problems, system design whiteboards, or behavioral STAR; etc.) but the principle is the same: the candidate must be able to see exactly what a good answer looks like, not just know what topics to study. A module that only says "practice X" or "study Y topics" without showing what a good X or Y actually looks like is incomplete.

When building for another company, use the depth standard as the template. For each module type, match the worked-example depth shown in a completed guide. If a module you're building only has prompts/bullets and no worked example, that's a signal to add one — at the same depth as the corresponding module in a completed guide.

### Module quality checks (before declaring a module complete)

Run this audit on every round module before delivery. If any check fails, add the missing depth before sending.

1. **Does it have worked-through examples at the depth standard above, or only prompts/bullet lists?** Prompts and frameworks tell the candidate what to do; worked examples show them how it sounds/looks when done well. The latter is what rehearses into performance.
2. **For case rounds:** Are there spoken-script mock walkthroughs (candidate's actual lines at each step), not just a framework to apply?
3. **For deliverable rounds:** Are there worked examples of actual deliverables (slide, email, presentation), not just instructions to produce them?
4. **For mock client call:** Is there a worked mock (transcript → notes → synthesis → presentation), not just the abstract loop described?
5. **For passion presentation:** Is there a worked example of a structured short talk with sample Q&A, not just structure and tips?
6. **For behavioral:** Are there worked STAR stories in candidate voice, not just the STAR method + question bank?
7. **For technical:** Are there actual code examples, spoken answers, worked stats explanations, not just question topics?
8. **Company/pipeline/roadmap modules:** These are reference modules — no mock examples needed; verify accuracy, sourcing, and clarity instead.

## HSBC Case Study (Pipeline Research Example)

**Company:** HSBC (Trainee Software Engineer)
**Pipeline (2025-26):** CoCubes OA → Values/SJT → PPT → Tech Interview (Zoom) → HR Interview
**CTC:** ₹9-13 LPA | **Locations:** Pune, Hyderabad, Bangalore

### Delivery (standing user preference — environment-aware)

- Never paste guide markdown into chat as a text message. Always deliver as file attachments: the markdown plus a regenerated PDF.
- **On the user's own system (vault-based setup):** keep a vault copy at `~/Documents/Obsidian Vault/CAREER/Interview-Prep/Campus Guides/<Company>/<Company>_sde_campus_guide_vN.md` (versioned, old versions preserved for comparison), stage /tmp copies, and send both files via `MEDIA:/absolute/path`.
- **On Claude.ai:** there is no vault path or `MEDIA:/` mechanism. Write the guide to `~/`, generate the PDF there too, and call `present_files` with both paths. Versioning becomes filename-based (`_v2`, `_v3`) since there's no vault to diff against.
- Regenerate the PDF from the final markdown before every send; verify page count before claiming success — and run the **mandatory rendering verification** in `references/pdf_generation.md` (visually inspect a rendered page, not just check for a Python exception). This caught a real bug: the documented stylesheet had a rule that silently broke every DSA code block's formatting.
- PDF generation: see `references/pdf_generation.md` for the reliable WeasyPrint workflow (pandoc/mdpdf struggle with these guides' tables and code blocks).
- Before any Section 10 content ships, confirm the de-identification pass (see `references/linkedin_research_guide.md` / `x_research_guide.md` / `references/reddit_research_guide.md`) actually ran — no real names or handles in guide prose, ever, even from public posts.
- **File naming for delivery:** prepend numeric reading-order prefix to each filename (e.g., `01_BM_CompanyFit_v1.pdf`, `02_BM_Pipeline_v1.pdf`). This lets the reader understand reading order at a glance.
- **Send PDFs as documents, not images.** Sending a PDF via an image mechanism causes the recipient's viewer to render it as an image — which the user has explicitly rejected. Always verify the send mechanism treats PDFs as documents. When using `MEDIA:`, the platform auto-detects file type; verify after sending that the recipient sees a downloadable document, not an image thumbnail.
- **Discord delivery when `MEDIA:` silently drops attachments:** the `MEDIA:/absolute/path` tag can post its text while dropping every file. After sending, call the `discord` tool's `fetch_messages` to confirm the message has a non-empty `attachments` array. If empty, STOP retrying `MEDIA:` and upload through the `discord-api-posting` skill's `scripts/discord_upload.py` (uses the gateway venv's discord.py). Do NOT curl to a guessed `chat_id` — that sends to the wrong channel and the user receives nothing in-session.
- **Version management:** Keep both v1 (dense reference) and v2 (pedagogical with 3-column structure) as separate files. The user wants both versions preserved. Create separate zips for v1+v2 combined and v2-only when requested.

### Pitfalls

0. **Run every environment check in ONE command before writing content, not at the end.** A dependency/path check issued after the modules are written can be blocked on a consent prompt and stall a finished build at the final step. Batch the read-only preflight (imports, output directory writable, vault path present) up front, then do all generation and verification in as few subsequent commands as possible. Also: a terminal call that stalls or is blocked is not a reason to retry the same call — surface it and move on to work that does not depend on it.

1. **Assume nothing about OA** — Some campus drives skip Online Assessment entirely, using resume shortlisting as the only filter. Always verify both paths.

2. **LinkedIn/X rate limits** — Both platforms return 403 on automated extraction. Work around via web_search snippets + `web_extract` on cached/indexed versions. Never block the build on a single source.

3. **Stale questions persist in search results** — Old blog posts (2022-2023) still rank high. Apply recency weighting and always prefer 2025-2026 candidate reports.

4. **Subagent schema mismatches** — Parallel subagents may fail validation on complex nested JSON. Design output schemas flat (arrays of strings, not nested objects) and steer/stop after 10 min rather than retrying large dispatches.

5. **Technical-question research can return empty when the firm is case-based** — When a technical-questions dispatch returns empty, do NOT retry the same narrow query — broaden the frame to comparable firms, domain-specific data roles, and general analytics interview question banks. Cite the actual source for each question; never attribute a generic question to the target company without a source.

6. **DELIVERY: ALWAYS use `MEDIA:/absolute/path` to attach files directly in the response — NEVER curl to the Telegram Bot API.** Curl sends to a hardcoded `chat_id` (often the Home channel), not the current chat. The user will receive nothing in-session, then complain. The `MEDIA:` mechanism sends to the chat the user is actually in. If `MEDIA:` is unavailable in the runtime, use the platform's native file-attachment tool — but never raw API calls with a guessed chat_id.

7. **Editing a `.md` invalidates its `.pdf`. Regenerate in the same turn or ship a stale document.** `.md` and `.pdf` are separate artifacts; a markdown edit does not propagate. A verified failure: content was substantially rewritten and delivered as *"I'll regenerate the PDFs"* — which was not done, and the user had to ask *"did you update the doc & pdf"* and then *"are you sure you updated the doc & pdf"* after a regeneration that had itself already gone stale. **Never describe a PDF as updated, or promise to regenerate one, without having run the regeneration in that same turn.**

   **Run the drift check after every content edit, and read the answer rather than assuming:**
   ```bash
   for f in *.md; do b="${f%.md}"; \
     printf "%-40s md=%s pdf=%s\n" "$b" "$(date -r "$f" +%H:%M)" "$(date -r "$b.pdf" +%H:%M 2>/dev/null || echo MISSING)"; done
   ```
   `md` newer than `pdf` means stale. Timestamps agree only if the PDF was generated *after* the final edit — so also confirm the new content is actually in the PDF text (`pdftotext -layout f.pdf - | grep -c "<distinctive string from the edit>"`), because a same-minute regeneration can still predate the last write. When in doubt, regenerate the affected files rather than reasoning about it.

8. **Prose is revision material only when the user can act on it; some topics need runnable exercises.** A frontend round taught as a wall of prose is a wall the user cannot revise from. When a module's topic is better learned by doing — DOM, CSS specificity, selector bugs, language-semantics tracing — offer to build self-contained exercise folders where each page renders, looks deliberate, and is visibly broken, with the fix commented in place. See `references/practice_exercise_builder.md`. Confirm scope (which problems, how faithful, comment style) in one round before building, since all three change the output.

9. **When a CLI coding agent builds deliverables, verify its output behaviourally — its closing summary is a claim, not evidence.** Verified failure: a build reported all pages verified while shipping three defects — a solution left live with a commented duplicate (so the page already worked and the exercise had nothing to fix), an intended bug that did not reproduce because incidental markup supplied the selector the code was wrongly using, and a literal `<script>` written inside a `<code>` block in explanatory prose that threw at parse time. Syntax checks catch only the third. Assert the intended defect is present and that applying the fix changes state, in a real browser with a fresh context per page. Also treat a foreground timeout as "partially built" and dispatch a named follow-up for the missing files rather than rebuilding.

10. **When patching shared tooling, verify against a synthetic edge-case document before running it on deliverables.** A converter change that silently eats characters is worse than no converter change. Build a small probe file exercising the risky inputs — here: a `$` inside a fenced code block, literal currency, a display formula, a formula whose command is undefined — then confirm each survives. See `references/pdf_generation.md` for the LaTeX-rendering rule and the structural proof technique.

11. **Discord delivery when the `discord` tool has no send action:** the `discord` tool in this environment exposes only `search_members`, `fetch_messages`, and `create_thread` — no reply/send action. The `discord_admin` tool also lacks send. A `MEDIA:/absolute/path` line in the response body is the first thing to try, but **verify it actually attached**: the media dispatcher can report `Not connected` and post the message's text while dropping every file, and a content-hash dedup can collapse a resend the same way. Confirm with the `discord` tool's `fetch_messages` that the message you sent has a non-empty `attachments` array. If it is empty, stop retrying the `MEDIA:` tag and upload through `discord.py` using the separate `discord-api-posting` skill's `scripts/discord_upload.py` (that skill's file-upload reference lists the three `discord.py` call-shape traps). Do NOT curl to a guessed `chat_id` — that sends to the wrong channel and the user receives nothing in-session.

12. **PDF Unicode rendering on Linux breaks without explicit DejaVu fonts in the WeasyPrint CSS.** The default markdown→PDF pipeline can render em dashes (—), en dashes (–), arrows (→), and rupee signs (₹) as garbled triplets like `â€"` or `â‚¹`. The fix: specify `font-family: 'DejaVu Sans', sans-serif` for body and `font-family: 'DejaVu Sans Mono', monospace` for code/pre in the CSS, with `<meta charset="utf-8">` in the HTML head. Verify with `pdftotext -layout output.pdf - | grep -n "â"` — any garbled line means the font fix didn't take. Visual verification via `pdftoppm` is still required after the text check passes.

13. **Treat a thread/summary/audit that CLAIMS repo facts as untrusted input, and re-verify against the live source before it feeds a deliverable.** Second-hand account — a Discord thread, a subagent summary, an audit note, even a "code-read" report — asserting what a repo "actually contains" is a claim, not a fact, and such claims routinely carry errors. Verified failure shape: a thread's code-audit flatly contradicted the repo on two points (asserted a flagship agent framework was NOT used when the source imports it throughout; named a middleware by a string that appears nowhere in the codebase), and had propagated one more error into a corrected doc. A deliverable built on the uncorrected thread silently misstates the user's own work, and a wrong "fact" stated with confidence is the worst kind. Mechanism: grep the actual source for the load-bearing claims (the framework/library, the middleware/model names, the entity a story hinges on) and confirm; when the source and the second-hand claim disagree, the source wins and you note the discrepancy — do NOT "correct" the guide in the thread's direction. This is the same rule as the live-repo verification procedure above, extended: the repo is the only authoritative source, not the account of it.

14. **A resume-fitted / personalized module is a different task class from the generic pipeline module — build it from the user's own sources, and run the interview-safety filter BEFORE synthesizing.** Trigger: the user asks for a NEW custom version of an existing module "fitted on my actual resume", or points at a persona file / journal / resume. Sources in order: the resume PDF (authoritative capability list, extract full text with `pdftotext -layout`), the user's persona file (depth-stories, self-intros), any Notion revision page + journal they name (page = slow, one HTTP call per block, run in background; journal = a DATABASE whose pages live under `/databases/{id}/query`, not the retrieve call, and `page_size` belongs in the POST body), and a web refresh of the company's recent question patterns. The filter is non-negotiable and applied pre-write, not at delivery: drop relationships and personal drama (keep only the boundary-setting frame), never self-flag a weak number the resume already shows (e.g. a low CGPA — a redirect, not a defense), and convert self-deprecating journal words into the confident reframe the interviewer should hear. Keep grind/schedule detail only as calm work-ethic evidence. Write the filtered material back into the persona file first, then the custom module (a new versioned variant, never a silent overwrite of the reusable generic module) cites it. See `references/personalized-resume-module.md`.

## Files

Package contents (what actually exists in this skill):
- `references/oa_database_extraction.md` — mechanics for mining `~/assessment_oa_db/db/questions.db`: Python queries, per-row OCR quality filtering, image-path resolution, the Gemini vision switch for code screenshots, and mandatory solution verification (differential test + constraint-ceiling timing)
- `references/infosys_handbook_patterns.md` — deep-read format analysis from 9 PDFs
- `references/pattern_recognition_engine.md` — claim-atom extraction + confidence scoring methodology for Section 10
- `references/reddit_research_guide.md` — Reddit/Blind/Fishbowl culture-sentiment mining, including a documented, live-tested Reddit search limitation and workaround
- `references/linkedin_research_guide.md` — LinkedIn deep extraction workflow
- `references/x_research_guide.md` — X/Twitter research workflow
- `references/deep_insights_guide.md` — deep insights section guidance
- `references/tech_product_briefing.md` — tech product briefing format
- `references/fast_track_blitz.md` — fast-track blitz overlay for short timelines
- `references/pdf_generation.md` — reliable WeasyPrint PDF workflow + Unicode font fix + LaTeX→SVG math rendering (required for formula-bearing guides, with the masking/ordering pitfalls) + differential path-count proof when a visual check is inconclusive + mandatory rendering verification
- `references/youtube_api_research_guide.md` — YouTube Data API v3 research workflow (API-key runtime): replaces search-snippet workaround with direct/cheap calls, quota math, pinned-comment/transcript caveats (new)
- `references/practice_exercise_builder.md` — turning a module's problems into runnable exercises with commented-out solutions: the two hard rules, faithfulness limits, spec/source-notes split for CLI-agent builds, the three bug classes an unverified agent build ships, and the behavioural-verification traps (CSS transitions masking computed style, `file://` SecurityError on `cssRules`)
- `references/personalized-resume-module.md` — building a NEW resume-fitted variant of a module from the user's own sources (resume PDF, persona file, Notion revision page + journal): source order, Notion DB-vs-page and `page_size`-in-body mechanics, and the mandatory interview-safety filter (drop/don't-self-flag/reframe rules) run BEFORE synthesis
- `references/mock-interview.md` — a TIMED mock-interview deliverable (clock-driven table in the real round order, one verified resume-grounded answer per slot, + post-mock self-check) — distinct from the full guide; match question count to the stated duration
- `references/ai_question_format.md` — AI/ML/agentic Q&A: dual standard+personalized answers, the two dimensions of "how do you use AI", the full ~8-area trending-question breadth, and the grep-verify-before-claim gate
- `scripts/practice_page_verifier.py` — Playwright audit proving each exercise page renders, is presentable, and is broken as shipped, then applies the solution and asserts it fixes the defect
- `scripts/claim_scorer.py` — deterministic confidence scorer implementing the tier-weighted formula
- `scripts/audit_modules.py` — structural audit of a multi-module guide before PDF generation: one-H1 check, duplicate section numbers, dead `§` cross-references, references to deleted filenames, mid-file `Next Module` footer, and (with `--pdf`) page count, garbled-Unicode count, and title-on-page-1
- `scripts/md_to_pdf.py` — Unicode-safe, light-themed markdown→PDF converter using WeasyPrint with DejaVu fonts; renders LaTeX to inline SVG via MathJax; default converter for all guides
- `<company>_sde_campus_guide.md` — the output guide (produced by the agent, not part of the package)

### Stale references — do not use

The following names appear in older versions of this skill's documentation but were never provided and do not exist in this package. Do not attempt to load, run, or wait on them:
- `company_guide_builder.py` — research + synthesis automation stub; never bundled.
- `daily_quiz_sender.py` — quiz delivery script; never bundled.
- `interview_prep_qa_annotated.md` — Q&A dataset; never bundled.

If a future agent needs any of these capabilities, implement it fresh rather than searching for a file that does not exist.

## Claude.ai-specific adaptation (no subagents)

Run Phase 2's sa-0 through sa-6 sequentially instead of parallel `delegate_task` fan-out — same research, same output schemas, just one at a time (~60-90 min instead of ~15-30). Everything else in this skill (formats, tiering, pattern recognition, delivery) is unchanged. See `compatibility.fallback` in the frontmatter.
