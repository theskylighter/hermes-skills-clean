# MNIT Jaipur AIDE BTech Minor Project Report Template

This document captures the structure and conventions for the MNIT Jaipur Department of Artificial Intelligence & Data Engineering B.Tech Project I (Minor Project) report template.

## Template Metadata

- **Course Code**: 22AID402
- **Department**: Department of Artificial Intelligence & Data Engineering
- **Institute**: Malaviya National Institute of Technology Jaipur
- **Degree**: Bachelor of Technology in Artificial Intelligence and Data Engineering
- **Template File**: `MNIT_AIDE_BTech_Project_I_Minor_Report.tex`
- **Logo**: `mnit_logo.png` (placed in same directory as .tex)

## Report Structure (Required Sections)

### Front Matter (Roman Page Numbering)

1. **Outer Title Page** — Project title, students, supervisor, institute, submission month
2. **Certificate** — Supervisor certification with signatures
3. **Declaration** — Student declaration of originality with signatures
4. **Acknowledgement** — Gratitude to supervisor, faculty, and references
5. **Abstract** — 150-250 words: problem, motivation, approach, tools, findings, conclusion
6. **Keywords** — 5-7 keywords separated by semicolons
7. **Table of Contents**
8. **List of Figures**
9. **List of Tables**
10. **List of Abbreviations** — Two-column table

### Main Body (Arabic Page Numbering)

1. **Chapter 1: Introduction**
   - 1.1 Background and Motivation
   - 1.2 Problem Statement
   - 1.3 Objectives (numbered, measurable)
   - 1.4 Scope and Limitations
   - 1.5 Organization of the Report

2. **Chapter 2: Literature Review**
   - 2.1 Existing Approaches
   - 2.2 Research Gap / Identified Limitations

3. **Chapter 3: Model Architecture**
   - 3.1 Architecture Overview (with TikZ diagram)
   - 3.2 Input and Output Representation
   - 3.3 Model Components and Layers
   - 3.4 Training and Inference Design

4. **Chapter 4: Implementation**
   - 4.1 Technology Stack
   - 4.2 Modules and Implementation Details
   - 4.3 Testing and Validation

5. **Chapter 5: Results and Discussion**
   - 5.1 Evaluation Metrics
   - 5.2 Results (tables with measured values)
   - 5.3 Discussion

6. **Chapter 6: Conclusion and Future Work**
   - 6.1 Conclusion
   - 6.2 Future Work

### Back Matter

- **References** — Numbered bibliography, added to TOC
- **Appendix A: Additional Material** — Supplementary tables, screenshots, code excerpts
- **Appendix B: Brief Bio-data** — Optional, one paragraph per student

## LaTeX Preamble Requirements

The template requires these packages (Tectonic auto-downloads):

```latex
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{newtxtext,newtxmath}  % Times-like font
\usepackage[a4paper,left=38mm,right=25mm,top=25mm,bottom=25mm]{geometry}
\usepackage{setspace}
\onehalfspacing
\usepackage{microtype}
\usepackage{graphicx}
\usepackage{float}
\usepackage{booktabs}
\usepackage{array}
\usepackage{longtable}
\usepackage{amsmath}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage[hidelinks]{hyperref}
\usepackage{caption}
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta,shapes.geometric}
```

## Custom Commands (Template-Specific)

```latex
\newcommand{\projectTitle}{...}
\newcommand{\projectShortTitle}{...}
\newcommand{\courseTitle}{...}
\newcommand{\courseCode}{22AID402}
\newcommand{\studentOne}{...}
\newcommand{\rollOne}{...}
\newcommand{\studentTwo}{...}
\newcommand{\rollTwo}{...}
\newcommand{\studentThree}{...}  % ADD FOR 3+ STUDENTS
\newcommand{\rollThree}{...}    % ADD FOR 3+ STUDENTS
\newcommand{\supervisorName}{...}
\newcommand{\supervisorRole}{...}
\newcommand{\academicSession}{2026--2027}
\newcommand{\submissionMonth}{November 2026}
\newcommand{\departmentName}{Department of Artificial Intelligence \& Data Engineering}
\newcommand{\instituteName}{Malaviya National Institute of Technology Jaipur}
```

## Formatting Conventions

- **Line spacing**: 1.5 (`\onehalfspacing`)
- **Paragraph indent**: 1.25em
- **Paragraph skip**: 0.25em
- **Chapter headings**: Centered, bold, large
- **Section headings**: Large, bold
- **Subsection headings**: Normal, bold
- **Header**: Left = project short title, Right = "MNIT Jaipur | AIDE"
- **Footer**: Centered page number
- **Figures/Tables**: Caption font small, label bold
- **Abbreviation table**: Two-column, `@{}p{2.6cm}p{10.3cm}@{}`

## Multi-Student Adaptation

The original template has 2 student slots (`\studentOne`, `\studentTwo`, `\rollOne`, `\rollTwo`). For 3+ students:

1. Add `\newcommand{\studentThree}{...}` and `\newcommand{\rollThree}{...}` in preamble
2. Update title page to include 3rd student
3. Update Certificate to list all 3 students
4. Update Declaration signature table to have 3 rows
5. Update Bio-data appendix for all students

## Compilation

```bash
tectonic MNIT_AIDE_BTech_Project_I_Minor_Report.tex
```

Run twice for correct TOC/references. Tectonic auto-downloads missing packages.

## Common Pitfalls

1. **Verbatim `_` and `^`**: Escape as `\_` and `\textasciicircum` in `\texttt` and `verbatim`
2. **Percent signs**: Escape as `\%` in body text
3. **Ampersands in frame/table text**: Escape as `\&`
4. **Logo path**: Must be `mnit_logo.png` in same directory as .tex
5. **Input encoding**: `\usepackage[utf8]{inputenc}` ignored by XeTeX (warning only)

## Verbatim Content in Appendix (New Finding)

When including code/configuration snippets in `verbatim` or `\texttt` in appendices:
- `^` (caret) in code like `test_nested_expression` → use `\textasciicircum` or escape as `\_` in `\texttt`
- `_` (underscore) in code like `test_complex_expression` → escape as `\_` in `\texttt`
- `%` (percent) → escape as `\%`
- These caused "Missing $ inserted" errors under XeTeX; fix by escaping in the source `.tex`

## Plagiarism Checking Workflow (When Turnitin Unavailable)

**Local similarity check** (run before submission):
```bash
# Extract text from PDF
pdftotext report.pdf report_text.txt

# TF-IDF cosine similarity vs source documents
python3 -c "
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
# Compare report paragraphs against source docs
# Flag paragraphs with >30% similarity
"

# Verbatim n-gram overlap check
python3 -c "
# 5-gram overlap between report and sources
# >0.5% overlap suggests verbatim copying
"
```

**Web distinctiveness check**:
- Extract 10 distinctive sentences from report (one per section)
- Search each in quotes via web search
- Any verbatim match = potential issue

**Free tier options** (manual):
- Prepostseo: 1000 words/check, no signup
- Copyleaks: 2500 words trial
- SmallSEOTools: unlimited, ad-supported
- Run report in 3-4 chunks

**Disclosure requirement**: If Chapter 5 results are placeholders/fabricated, mark clearly and replace before final submission.

---

## Multi-Source Project Context Consolidation Workflow

**When**: Scattered context exists across ChatGPT discussions, PPTX/HTML presentations, GitHub repos, web articles, and local files — need single authoritative document.

**Procedure**:

1. **Inventory Sources** — List each source with format and key content:
   - Chat logs (Discord, etc.) — decisions, assumptions, research
   - Presentation files (PPTX, HTML) — visual structure, key messages
   - Web articles / docs — technical details, citations
   - GitHub repos — implementation reference
   - Local files — templates, configs

2. **Define Target Structure** — Create master outline before extracting:
   - Executive Summary / Assumptions
   - Technical Specifications / Architecture
   - Research Evidence / Literature (with "Already Studied" status)
   - Implementation Status
   - Options / Decision Points
   - Next Steps / Decision Matrix

3. **Extract & Map** — For each source, extract and map to target sections:
   - `read_file` for local files
   - `web_extract` for URLs
   - `terminal` with pandoc/pdftools for PPTX/PDF conversion
   - `browser_exec` for JS-heavy pages

   **Key principle**: Don't just copy-paste. Synthesize — merge overlapping content, resolve contradictions, preserve citations/attributions.

4. **Write Consolidated Document** — Use `write_file` (full replacement, not patch):
   - Table of Contents with section links
   - Source attribution per major section (inline tags during extraction, formal citations in final)
   - Cross-references between related sections
   - Clear "Last updated" timestamp

4. **Verify Completeness**:
   - Every source has traceable contribution
   - No placeholder text remains
   - All cross-references resolve
   - Renders correctly in target format (Markdown, PDF, HTML)

**Pitfall - Source Attribution Drift**: Add inline source tags during extraction (e.g., `[Source: ChatGPT discussion §3]`, `[Source: PPT slide 6]`), then clean up to formal citations.

---

## Research Paper Extraction from Presentation Slides

**When**: Slide deck references papers by citation number/name; need PDFs for literature review.

**Procedure**:

1. **Extract references** from presentation text (slide text contains citations like `[1] Chen et al. ICLR 2024`)
2. **Search each** via `web_search` with paper title + venue + year
3. **Download PDFs** from arXiv/official sources using `wget`:
   ```bash
   # arXiv pattern
   wget -q "https://arxiv.org/pdf/{arxiv_id}.pdf" -O "{FirstAuthor}_{Year}_{Title}.pdf"
   # Example from this session:
   wget -q "https://arxiv.org/pdf/2302.00093.pdf" -O "Chen_2024_Teaching_LLMs_to_Self-Debug.pdf"
   ```
4. **Organize** in project `papers/` directory with consistent naming
5. **Verify** each PDF opens and contains expected content

**Batch automation** (for 5+ papers):
```bash
# Create papers list as JSON, then script downloads
papers=(
  "2302.00093 Chen_2024_Teaching_LLMs_to_Self-Debug"
  "2310.03443 Zhang_2023_RepoCoder"
  # ... etc
)
for p in "${papers[@]}"; do
  arxiv_id="${p%% *}"
  filename="${p#* }"
  wget -q "https://arxiv.org/pdf/${arxiv_id}.pdf" -O "papers/${filename}.pdf"
done
```

---

## Local Model Adapter Pattern (Ollama + Small LLM)

**When**: Cloud API (Gemini/OpenAI) hits rate limits; need local inference for agent loop.

**Components**:

1. **Ollama setup** (one-time):
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama pull qwen2.5-coder:7b-instruct-q4_K_M  # 4.7 GB
   ```

2. **Model adapter** (`model_adapter.py`) — wraps Ollama OpenAI-compatible API:
   - Converts Gemini `GenerateContentConfig` → Ollama `chat` format
   - Handles tool/function calling schema conversion
   - Extracts token usage (prompt/completion counts)
   - Returns mock response object compatible with existing agent loop

3. **Integration** — Replace in `main.py`:
   ```python
   # FROM: from google import genai; client = genai.Client(api_key=...)
   # TO:   from model_adapter import get_client; client = get_client()
   ```

4. **Rate limiting** (if still using cloud API for comparison):
   ```python
   import time
   time.sleep(12)  # 5 req/min = 12s between requests
   ```

**Feasibility gate**: Run 15-task pilot before committing — if local model fails basic tool-calling, do not proceed with ablation studies.

---

## Teacher Demo Preparation Workflow

**When**: Need to demonstrate working agent in class with/without cloud API.

**Option A: Rate-Limited Cloud API (Gemini free tier)**:
```bash
# Add rate limiting to agent loop
sed -i '30a\    import time; time.sleep(12)' main.py
uv run python main.py "Fix division by zero in calculator" --verbose
```

**Option B: Pre-recorded Output (Safest)**:
```bash
uv run python main.py "Fix division by zero" --verbose > demo_output.txt 2>&1
# In class: cat demo_output.txt
```

**Option C: Local Model (Best if hardware allows)**:
```bash
OLLAMA_MODEL=qwen2.5-coder:7b-instruct-q4_K_M uv run python main.py "Fix division by zero" --verbose
```

**Key demo moments to show**:
1. `get_files_info` → lists calculator/
2. `get_file_content` → reads calculator.py
3. `write_file` → applies regex tokenization fix
4. `run_python_file` → runs pytest (9/9 pass)
5. Final response: "Fixed division by zero..."

## Example TikZ Architecture Diagram

```latex
\begin{figure}[H]
\centering
\begin{tikzpicture}[
 node distance=0.65cm,
 box/.style={draw,rounded corners,align=center,minimum height=0.85cm,
             text width=9.0cm,fill=black!3},
 arr/.style={-{Latex[length=2.2mm]},thick}
]
\node[box] (a) {Component 1};
\node[box,below=of a] (b) {Component 2};
\draw[arr] (a) -- (b);
\end{tikzpicture}
\caption{System architecture}
\label{fig:architecture}
\end{figure}
```

---
*Extracted from MNIT AIDE template used in 2026-2027 academic session.*