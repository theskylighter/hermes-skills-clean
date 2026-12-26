---
name: subject-primer-builder
description: "Build a targeted exam-prep primer for any university course."
---

# Subject Primer Builder

This skill encodes the methodology for building a one-stop exam-prep primer for any university course. It was developed by building the **TSA (Time Series Analysis)** and **LLM (Large Language Models)** primers for MNIT AIDE students, following a consistent structure that balances:

- Conceptual foundations (the "noob" part)
- Large numericals (the "compute by hand" part)
- Mermaid diagrams (Obsidian-native visuals)
- Real-life examples (product + impact numbers)
- PYQ-style practice problems with worked solutions
- Quick-reference cheat sheets
- A study game plan

## Trigger

Use this skill when the user asks to:
- "Build a primer for [Subject]"
- "Create a noob guide for [Subject] for [Exam]"
- "Make me a crash course for [Subject] at [University]"
- "Develop a study guide for [Subject] midterm/endterm"
- Any variation of the above with subject + university + exam context

## Inputs You Need From The User

Before building, ask (or infer from context):

1. **Subject name & code** (e.g., "Large Language Models, 22AIT4xx")
2. **University & program** (e.g., "MNIT Jaipur, BTech AIDE 7th sem")
3. **Exam type** (midterm / endterm / comprehensive)
4. **Prerequisite knowledge** (what has the class already covered?)
5. **Exam style expectations** (numericals heavy? conceptual? mixed? programming?)
6. **Existing resources** (does the user have lecture notes, slides, a textbook, PYQs to reference?)

## Step 0: Find Actual Course Materials (MANDATORY)

**Never build a primer from generic knowledge when the user has real course materials.** Try these in order:

1. **Course website/PDFs** — Download slides, lecture notes, syllabus directly. If password-protected:
   - Try passwords the user provides
   - Check if the user exported the page as a zip/HTML (common WordPress pattern: `sitename.wordpress.com/slug/` exports as `Slug-«-Author.zip` in Downloads)
   - Search the user's Downloads folder for files matching the course name (e.g., `*LLM*`, `*Language*Model*`, `*cprakash*`)

2. **Extract content from downloads**:
   - Unzip any exported course archives
   - Read PDF slides with `pdftotext`
   - Read any markdown/text exports

3. **Read the course outline FIRST** to determine:
   - Exact module ordering and names
   - **MIDTERM vs ENDTERM scope boundary** (often explicitly marked in outline)
   - Prerequisite requirements (mandatory vs desirable)
   - Exam weight distribution (e.g., Mid [30], End [50], Project [20])
   - Reference textbooks (signals what's considered "standard")
   - "Slides adapted from" acknowledgments (signals depth and style)

4. **Password-protected WordPress pages**: If the course site is WordPress and password-protected, the user may have exported it as a zip file. Check Downloads for files matching the course name. WordPress exports follow the pattern: `Post-Title-«-Author-Name.zip` containing a markdown file and images folder.

5. **If no materials found** — tell the user explicitly that you're building from generic knowledge + their verbal description, and recommend they share slide contents for better alignment.

## Document Architecture (The "Single Cohesion Format")

Every primer follows this unified architecture:

```
┌─────────────────────────────────────────────────────────────────┐
│  TITLE + VERSION + HOW TO USE                                   │
├─────────────────────────────────────────────────────────────────┤
│  MINDSET RESET — What even is this subject? (1 page)            │
├─────────────────────────────────────────────────────────────────┤
│  PART 0: Prerequisite Bridge                                   │
│     (Connect what they already know → what this subject needs)  │
├─────────────────────────────────────────────────────────────────┤
│  PARTS 1-N: CORE CONTENT (ordered by dependency)                │
│     Each subtopic:                                              │
│       • Real-life example (product + impact numbers)            │
│       • Mermaid diagram (Obsidian-compatible visual)            │
│       • Conceptual explanation (intuition, building on prev)    │
│       • Key formulas (LaTeX, NOT backtick-wrapped Unicode)       │
│       • Large numerical (fully worked, step-by-step)            │
│       • Extra practice (1-3 problems with hidden answers)       │
├─────────────────────────────────────────────────────────────────┤
│  MID-GUIDE CHEAT SHEET (formula summary table)                  │
├─────────────────────────────────────────────────────────────────┤
│  COMMON MISTAKES ON EXAMS (⚠️ section)                          │
├─────────────────────────────────────────────────────────────────┤
│  PYQ SECTION — Previous Year Question Patterns                  │
│     • 5-8 problems across difficulty levels                     │
│     • Each with full solution in <details> tags                 │
│     • Cover: numericals, architecture, conceptual, true/false  │
├─────────────────────────────────────────────────────────────────┤
│  QUICK-REFERENCE CARD (boxed table of critical facts)           │
├─────────────────────────────────────────────────────────────────┤
│  STUDY GAME PLAN (day-by-day checklist)                         │
├─────────────────────────────────────────────────────────────────┤
│  BONUS TABLES (model sizes, comparison charts, etc.)            │
└─────────────────────────────────────────────────────────────────┘
```

## Lessons Learned From EMMT (Electronic & Magnetic Materials)

**CRITICAL FOR TECHNICAL/PHYSICS SUBJECTS:**

1. **Every module needs REAL IMAGES, NOT just Mermaid.** Technical subjects (materials science, semiconductor physics, crystallography) are inherently spatial. Mermaid diagrams are too schematic — students need actual visual memory anchors.
   - **Source images from Wikipedia/LibreTexts** — prefer SVG or high-res PNG from Wikimedia Commons, LibreTexts engineering pages, Tulane, OpenStax.
   - **2+ images per module** — one for overview, one for detailed mechanism/comparison.
   - **Verify with local VLM** (`vision_analyze` or Ollama moondream via data: URLs if vision tool is flaky). Check: are axes labeled? Are all concepts shown? Is text legible?
   - **Save to vault `assets/` folder**, reference via Obsidian wikilinks `![[image.png|width]]`.
   - Examples of good image types: band structure formation, n-type vs p-type comparison, crystal lattice photos, CZ puller historical photo, Hall effect 4-panel animation.

2. **Solved PYQ-style examples are NON-NEGOTIABLE.** Fact-heavy subjects need immediate application. Each module needs 2+ fully solved examples:
   - One straightforward (build confidence)
   - One exam-style with a twist (build readiness)
   - Solutions must show ALL steps, no "clearly" or "trivially"

3. **Visual memory > text memory for these subjects.** A student can forget the exact wording of Matthiessen's Rule, but if they visualize the stacked resistivity contributions, they reconstruct it. Prioritize diagrams that encode the concept spatially.

4. **Subagent workflow for images.** When many modules need images, spawn parallel subagents (one per module) to find, download, and verify images. Use `delegate_task` with `action='list'` to track progress. Subagents should report: verified good images with paths, and rejected images with reasons.

## Content Rules

### 1. Intuition Before Formula (Building Continuously)
Every new concept starts with a plain-English intuition that **builds on what came before**. The reader should understand **why** before **how**. Each subtopic's intuition must explicitly connect back to at least one previous subtopic (e.g., "Remember from §1.2 that..."). Create a continuous narrative thread across the entire document.

### 2. Real-Life Examples With Impact Numbers
Every subtopic gets a real-world example that includes:
- **Specific product/company** (not generic — name the system)
- **How it uses the concept** (1-2 sentences)
- **Impact at scale** (numbers: users, revenue, accuracy, etc.)

Format:
```markdown
> **🌍 Real-Life Example: [Product Name]**  
> [How it uses the concept]. [Impact at scale — specific numbers].
```

Sources: Gmail Smart Compose, Siri, ChatGPT, Google Translate, Netflix, Tesla, etc. Use web search to verify current numbers.

### 3. LaTeX Math (NEVER Backtick-Wrapped Unicode)
- **Inline math**: `$...$` — e.g., `$P(w_i | w_{i-1})$`
- **Display math**: `$$...$$` — e.g., `$$C_t = f_t \odot C_{t-1} + i_t \odot \tilde{C}_t$$`
- **NEVER** put equations inside backticks with Unicode math symbols (→, ×, σ, ∞, etc.)
- Backtick-wrapped math renders as monospace code and is unreadable in Obsidian
- All formulas must use proper LaTeX commands (`\rightarrow`, `\times`, `\sigma`, `\infty`)

### 4. Mermaid Diagrams (Obsidian-Native)
Every major subtopic gets a mermaid diagram that renders in Obsidian:
- Use `flowchart TD/LR/TB` for architectures and pipelines
- Use `stateDiagram-v2` for state transitions (Markov chains, gates)
- Use `sequenceDiagram` for temporal interactions
- Use subgraphs to group related components
- Style nodes with colors for semantic meaning (e.g., green=good, red=error)
- Keep diagrams small enough to read on screen (≤20 nodes)

### 5. Numericals: Small Dimensions, Fully Worked
- Use **d=4, n=3** for matrix/vector numericals (hand-computable)
- Show ALL intermediate steps (no "clearly" or "trivially")
- Include **interpretation** ("This means...") after every numerical
- Double-check every calculation independently (see Audit Pass below)
- For architectures: show forward pass with specific input values

### 6. Audit Pass (MANDATORY BEFORE DELIVERY)
After writing the primer, audit ALL numerical calculations:
1. Extract every numerical section
2. Recompute each calculation independently
3. Flag any errors with exact location (line numbers)
4. Fix all errors before delivering
5. Verify formulas use correct LaTeX syntax

**Common numerical errors to catch:**
- Wrong counts (e.g., off-by-one in bigram tables)
- Wrong matrix dimensions (e.g., d=2 vs d=4 confusion)
- Wrong arithmetic (e.g., 2+(-2)=2 instead of 0)
- Wrong gate logic (e.g., using wrong values for forget/input/output)
- Wrong input vectors (e.g., using [0,1,1,0] instead of [h;x])
- Wrong probability calculations (e.g., dividing by wrong unigram count)

### 7. ASCII Diagrams (Fallback Only)
ASCII art is for terminal environments where mermaid doesn't render. If the target is Obsidian, prefer mermaid diagrams. ASCII art is still useful for:
- Quick inline visualizations in code blocks
- Box art (e.g., quick-reference cards)
- Tables and comparison charts

### 8. Answers Hidden in `<details>` Tags
Every practice problem's solution is in a collapsible `<details>` block so the reader can try first, then check:

```markdown
**Q1.1:** Compute ...
<details>
<summary>Solution</summary>

(full worked solution)

</details>
```

### 9. Exam-Trap Section
Always include a "Common Mistakes on Exams" section with the specific traps students fall into.

### 10. PYQs Match Exam Style
PYQ-style problems should match:
- The expected difficulty (based on user input)
- The mix of question types (numerical, conceptual, T/F, architecture)
- The professor's style

### 11. Study Plan Is Concrete
The game plan section gives a day-by-day checklist with:
- Specific parts to read/review
- Specific problems to solve
- Time estimates
- Self-test checkpoints

## Part Length Guidelines

| Subject Type | Parts | Approx Total Lines | Numericals | PYQs |
|-------------|-------|-------------------|------------|------|
| Theory-heavy (e.g., RL, Information Theory) | 8-12 | 600-900 | 6-10 | 6-8 |
| Architecture-heavy (e.g., LLM, DL) | 10-18 | 800-1200 | 8-15 | 6-10 |
| Numerical-heavy (e.g., TSA, Numerical Methods) | 8-12 | 700-1000 | 10-18 | 8-12 |
| Mixed (e.g., OS, CN) | 10-15 | 700-1000 | 6-12 | 6-10 |

## Output Location

- **Default**: `~/Documents/Obsidian Vault/College/[SUBJECT]_PRIMER_NOOB_GUIDE_v[N].md`
- **User-specified**: If the user mentions a specific folder, use that.
- Always version the file (v1, v2) so old versions are preserved.
- If a primer for this subject already exists, create a new version (don't overwrite).

## Post-Build Checklist

After writing the primer:
- [ ] **Audit ALL numerical calculations** (recompute independently)
- [ ] Verify all formulas are syntactically correct LaTeX (no backtick-wrapped Unicode)
- [ ] Verify all `<details>` tags are properly closed
- [ ] Count total parts and verify the guide has at least 5 PYQ-style problems
- [ ] Verify the study plan has concrete day-by-day items
- [ ] Verify the quick-reference card covers all major formulas
- [ ] Verify all mermaid diagrams render correctly
- [ ] Verify all real-life examples have specific products and impact numbers
- [ ] State the file path and line count in your response to the user

## Example Prompt Flows

### Example 1: LLM for MNIT (the current use case)
```
User: "just like you built me tsa_subject_primer_noob_guide_v2.md for mid sem,
         develop one for another subject LLM for 7th sem btech AIDE at MNIT Jaipur.
         my teacher has just covered all the NLP+DL part & has just read us the
         'Attention is all you need' research paper. expecting good mix of large
         numericals & deep conceptual questions."

→ Subject: Large Language Models
→ University: MNIT Jaipur, BTech AIDE 7th sem
→ Exam: midterm
→ Prerequisites: NLP (word2vec, RNNs, attention) + DL (LSTM, CNN, optimizers)
→ Style: numericals + deep conceptual
→ Build: 18 parts, 15+ numericals, 8 PYQs, 24+ mermaid diagrams, 28+ real-life examples
```

### Example 2: OS for BITS
```
User: "Build me an OS primer for BITS Pilani 3rd sem endterm.
        We've covered processes, threads, scheduling, memory.
        Numericals on scheduling algorithms + conceptual on synchronization."

→ Subject: Operating Systems
→ University: BITS Pilani, 3rd sem
→ Exam: endterm
→ Prerequisites: C programming, basic computer organization
→ Style: scheduling numericals (Gantt charts, avg wait time) + synchronization concepts
→ Build: 12 parts, 12+ numericals (FCFS, SJF, Priority, Round Robin, Banker's, Peterson's), 8 PYQs
```

## Pitfalls

1. **Assume nothing about the course**: Always check Downloads for exported zips/PDFs first.
2. **Don't assume a textbook**: If the user doesn't specify a reference book, build from the context of what they've said in class and standard university curricula.
3. **Don't skip the prerequisite bridge**: The "Part 0" bridge between what they know and what they need is critical.
4. **Don't make numericals too easy or too hard**: Small dimensions (d=4, n=3) are right for hand-computation.
5. **Don't skip interpretation**: Every numerical answer needs a "This means..." sentence.
6. **Don't forget the study plan**: A primer without a game plan is just a textbook chapter.
7. **Don't skip the audit pass**: Numerical errors destroy credibility. Always recompute every calculation independently before delivering.
8. **Don't use backtick-wrapped math**: Unicode math symbols in backticks render as unreadable monospace. Always use `$...$` LaTeX.
9. **Don't forget real-life examples**: Every subtopic should have a concrete product example with impact numbers.
10. **Don't forget mermaid diagrams**: A visual anchor at each subtopic dramatically improves comprehension. Obsidian renders mermaid natively.
11. **Explicit covariance prerequisites for variance derivations (TSA-specific)**: When a primer's variance derivations use $\text{Cov}(\varepsilon_t, \varepsilon_{t-k}) = 0$ or $\text{Cov}(Y_t, \varepsilon_t) = \sigma^2$ implicitly, establish these properties explicitly in a "Covariance in Time Series" subsection BEFORE the variance section — or the derivations feel like magic. The reader needs: white noise covariance structure ($\text{Cov}(\varepsilon_t, \varepsilon_{t-k}) = \sigma^2$ if $k=0$, else $0$), autocovariance definition $\gamma(k) = \text{Cov}(Y_t, Y_{t-k})$, and cross-covariance with innovations $\text{Cov}(Y_t, \varepsilon_{t-k})$. Without this, MA variance = $\sigma^2(1+\theta^2)$ comes from nowhere and AR variance = $\sigma^2/(1-\phi^2)$ feels like a black box. Place this subsection where the reader needs it — often after the generic covariance concept, before the first variance derivation that uses it.
12. **Enhance existing primers, don't just rebuild**: When a user asks to "add more examples", "add PYQs", "upgrade visuals", or "make it better" for an existing primer — read the full file first, then add a new version (v2, v3) appending enhancements rather than overwriting. Typical enhancement workflows: (a) research actual PYQs from the web (GFG interview experiences, LeakCode, university sites, TheJobOverflow) and add a PYQ section with hidden-answer solutions; (b) replace ASCII plots with Mermaid diagrams for Obsidian rendering; (c) add extra numericals per part with `<details>` hidden answers; (d) add a model-identification flowchart or cheat-sheet card. Always version the file — don't clobber v1.
13. **PYQs must come from real sources**: Don't fabricate interview/previous-year questions. Use web_search + web_extract to pull actual candidate-reported questions from GFG interview experience pages, LeakCode, company career forums, TheJobOverflow, AmbitionBox, Glassdoor. Cross-verify each claim against 2+ sources. If a source is blocked (403, paywall), note it and use the search-snippet text rather than inventing content.
14. **User's existing primer path convention**: Primers saved under `~/Documents/Obsidian Vault/College/[SUBJECT]/` with versioned filenames like `2. TSA_PRIMER_NOOB_GUIDE_v2.md`. When enhancing, keep the `Subjects/7th sem/TSA/` folder structure and the `2.` numeric prefix convention the user already uses. Write enhancements into the same file (patch), producing v2, v3...; never delete earlier versions.
15. **Targeted content additions to existing primers**: When a user asks to add specific content (e.g., "add covariance formulas for WN/AR/MA", "add a PYQ section", "upgrade visuals"), the workflow is: (1) read the full primer file first; (2) identify the logical insertion point that preserves the narrative flow; (3) write a self-contained new subsection that stands on its own but connects to adjacent parts; (4) patch it in, not overwrite the whole file. The new content must be internally coherent — if adding covariance formulas, also explain WHY those formulas matter (link to variance derivations, ACF computations, model ID). A crypto-ish "here's a formula dump" subsection that doesn't connect to the rest of the primer is worse than useless.
16. **Covariance formulas every TSA primer needs (checklist)**: If the primer covers MA/AR/ARMA processes, verify it has explicit formulas for: (a) white noise covariance structure $\text{Cov}(\varepsilon_t, \varepsilon_{t-k}) = \sigma^2$ if $k=0$ else $0$; (b) autocovariance definition $\gamma(k) = \text{Cov}(Y_t, Y_{t-k})$; (c) MA(q) autocovariance $\gamma(k) = \sigma^2 \sum_{j=0}^{q-k} \theta_j \theta_{j+k}$ for $k \leq q$, $0$ for $k > q$; (d) AR(1) autocovariance $\gamma(k) = \phi^k \gamma(0) = \phi^k \sigma^2/(1-\phi^2)$; (e) cross-covariance $\text{Cov}(Y_t, \varepsilon_{t-k})$ for MA processes; (f) ARMA(1,1) hybrid behavior. If any are missing, the primer has a gap — add a dedicated subsection. This was discovered when a user reported that variance derivations "felt like magic" because the covariance building blocks were never established.
17. **Patch tool corrupts LaTeX in markdown primers**: The `patch` tool strips backslash characters from LaTeX commands during replacement — `\boxed` becomes `oxed`, `\rho` becomes `ho`, `\varepsilon` becomes `arepsilon`, and `\begin{aligned}` becomes `egin{aligned}`. It also introduces `\n<line>|` artifacts. **Use `write_file` (full file replacement) instead of `patch` for any primer edit that touches LaTeX math.** If you must use `patch`, immediately verify the result by reading back the exact lines and checking every `\boxed`, `\rho`, `\varepsilon`, `\begin`, `\end`, `\frac`, `\text`, `\approx`, `\neq` still has its leading backslash. This pitfall costs hours of silent corruption that only shows up when the user tries to render the primer in Obsidian.
