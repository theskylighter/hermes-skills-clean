---
name: latex-tectonic
description: Compile LaTeX with tectonic/XeTeX. Beamer template matching.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [latex, tectonic, xetex, pdf, compilation]
    related_skills: [pdf]
---

# LaTeX Compilation with Tectonic

Use this skill for compiling `.tex` source files into PDFs using tectonic, which uses the XeTeX engine by default.

## When to Use

- Compiling a `.tex` resume or document with tectonic
- Porting a pdflatex-designed `.tex` to tectonic/XeTeX
- Comparing two compiled PDFs when icon rendering or layout matters
- Debugging XeTeX compilation errors in LaTeX documents

## Prerequisites

- `tectonic` installed (via `cargo install tectonic` or system package)
- Resolve the tectonic binary path: `which tectonic` — cargo-installed tectonic lives in a non-standard location; add it to PATH for the session with `export PATH="<cargo_root>/bin:$PATH"`
- The `.tex` source file

## Missing Required Packages for Common Report Templates

Many LaTeX templates (especially resume/report templates) require packages that aren't in the minimal TeX distribution. Common missing packages when compiling with Tectonic:

- `setspace` — required for `\setstretch{}` command
- `caption` — required for `\captionsetup{}` and `\captionof{}`
- `fancyhdr` — required for `\fancyhf{}`, `\fancyhead{}`, `\fancyfoot{}`
- `listings` — required for `\lstlisting` environments
- `amsmath` — required for math environments and symbols
- `booktabs` — required for `\toprule`, `\midrule`, `\bottomrule`
- `tabularx` — required for `tabularx` environment
- `tocloft` — required for customizing table of contents
- `multicol` — required for two-column bibliography (`\begin{multicols}{2}`)
- `enumitem` — required for `\setlist` and `\setlist[itemize]`
- `etoolbox` — required for `\patchcmd`
- `tikz` — required for diagrams, with libraries `arrows.meta`, `positioning`, `calc`

**Fix:** Add these packages to the preamble before compiling. Tectonic will auto-download them on first use.

## Procedure

1. **Compile.** Run `tectonic <file.tex>` from the directory containing the `.tex` file. The output PDF is written alongside the source. First compilation of a document using FontAwesome or Latin Modern fonts may be slow as tectonic downloads packages.

2. **Verify page count.** `python3 -c "import fitz; print(len(fitz.open('file.pdf')))"` — confirm it matches expectations (e.g., 1 page for a one-page resume).

3. **Check for command leakage.** Extract text from the compiled PDF and grep for literal LaTeX command names (`vspace`, `textbf`, `itemize`, `section`). If any appear as body text, the source has corrupted backslashes — see Pitfalls.

4. **Visual comparison of two PDFs.** Text extraction is unreliable for documents with FontAwesome icons. Render both PDFs to PNG at the same DPI with pymupdf, create a side-by-side composite, and use `vision_analyze` on the composite. This is the only reliable way to confirm two PDFs are visually identical except for intended changes.

## Pitfalls

### XeTeX vs pdfLaTeX command incompatibility

`\input{glyphtounicode}` and `\pdfgentounicode=1` are pdfLaTeX-only commands. They break under tectonic's default XeTeX engine with errors like:

```
! Undefined control sequence.
l.7 \pdfglyphtounicode
```

**Fix:** Remove both lines from the `.tex` source when compiling with tectonic. The PDF will still be readable; these commands only affect text-extraction metadata.

This most commonly appears when the `.tex` was written for pdflatex (e.g., Sourabh Bajaj's resume template, or any template that ships with `\input{glyphtounicode}`) and is compiled with tectonic for the first time. Check the top of the `.tex` for these lines before the first compile.

### Formal Internship Report Format (MNIT Jaipur / Indian Universities)

Indian university training seminar reports follow a strict formal structure. When creating such reports:

**Front Matter (roman page numbering i, ii, iii...):
1. Cover Page** — Institute name, logo (`\includegraphics{assets/mnit_logo.png}`), report title, student name, ID, course, company, duration, location
**2. Declaration** — Signed statement of originality with student details
**3. Acknowledgement** — Thanks to institute, company, mentors, faculty
**4. Confidentiality & Privacy Notice** — NDA compliance, data sanitization statements
**5. Abstract** — 200-300 words in three paragraphs: context, work done, outcome
**6. Table of Contents** — With `\pagenumbering{roman}` then `\pagenumbering{arabic}` after TOC

**Main Body (arabic page numbering 1, 2, 3...):
- Chapter 1: Introduction** (Organization, Project Background, Problem Statement, Objectives, Scope)
- Chapter 2: System Analysis and Proposed Solution (Existing Approach, Limitations, Proposed Solution, Workflow, Technology Selection, Advantages)
- Chapter 3: System Architecture Description
- Chapter 4: Document Ingestion Pipeline / Technical Implementation Details
- Chapter 5: Retrieval and Response Generation / Core Technical Work
- Chapter 6: Frontend Implementation and Deployment
- Chapter 7: Results and Performance Observations (quantitative benchmarks)
- Chapter 8: Challenges Encountered and Safety/Compliance Considerations
- Chapter 9: Work Diary (week-by-week, 6 weeks for summer intern)
- Chapter 10: Limitations and Conclusion

**Back Matter:
- References** — Two-column format using `\begin{multicols}{2}`, only relevant project-specific references (documentation, technical reports, papers actually used)
- Appendix (optional) — Configuration files, code snippets

**Formatting requirements:**
- 1.14 line spacing (`\setstretch{1.14}`)
- 1-inch margins (`geometry: margin=1in`)
- Times New Roman or TeX Gyre Pagella font
- Section numbering: Chapter → Section → Subsection
- Figures/tables numbered within chapters (`\counterwithin{figure}{section}`)
- Header: Project title left, page number right
- Footer: None (or page number only)

**Logo handling:** Place institute logo at `assets/mnit_logo.png` and include on cover page with `\includegraphics[height=3.3cm]{assets/mnit_logo.png}`.

### Deployment documentation: PM2 + Nginx on Windows Server (not Docker)

When documenting deployment for enterprise RAG systems on Windows Server:
- **PM2** manages ChromaDB and FastAPI processes with auto-restart on failure (`ecosystem.config.js`)
- **Nginx** serves React production build (static files) and reverse-proxies `/api/*` to FastAPI backend
- **No Docker** — direct process management chosen for simplicity and direct hardware access on Windows Server
- PM2 config: `interpreter: "none"` for native executables (`chroma.exe`, `uvicorn.exe`)
- Nginx handles SSL termination and static file serving

**Document this accurately** — do not describe Docker Compose deployment if the actual deployment uses PM2 + Nginx.

### Tectonic installation: prefer GitHub releases over cargo install

### `language=javascript` not supported in `listings` package

The `listings` package doesn't recognize `language=javascript`. Using it causes:

```
! Package Listings Error: Couldn't load requested language.
```

**Fix:** Use `language=Java` instead (JavaScript syntax is close enough for highlighting), or define a custom language with `\lstdefinelanguage{javascript}{...}`.

### Figure environment with \fbox{\parbox} and line breaks causes "no line here to end"

Using `\begin{figure}[H]\centering\fbox{\parbox{...}{...\\...}}` with `\\` line breaks inside the parbox triggers:

```
! LaTeX Error: There's no line here to end.
```

**Fix:** Avoid `\\` inside `\parbox` within a figure. Use plain text descriptions, `\minipage`, or separate paragraphs instead. For architecture diagrams, prefer a textual layer description over a boxed figure with line breaks.

### Tectonic installation: prefer GitHub releases over cargo install

`cargo install tectonic` can be slow (10+ minutes) and may fail due to network/Rust toolchain issues. Downloading the prebuilt binary from GitHub releases is faster and more reliable:

```bash
curl -sL -o t.tar.gz "https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.17.0/tectonic-0.17.0-x86_64-unknown-linux-musl.tar.gz"
tar xzf t.tar.gz
./tectonic --version
```

Then copy to `~/.local/bin/` or add to PATH.

### Overfull/underfull hbox warnings are normal

Tectonic/XeTeX emits many `Underfull \hbox (badness 10000)` and `Overfull \hbox (Xpt too wide)` warnings. These are **warnings only** — they don't prevent compilation. The PDF is still generated. Only halt-on-error is a true failure.

### XeTeX vs pdfLaTeX command incompatibility

`\input{glyphtounicode}` and `\pdfgentounicode=1` are pdfLaTeX-only commands. They break under tectonic's default XeTeX engine with errors like:

```
! Undefined control sequence.
l.7 \pdfglyphtounicode
```

**Fix:** Remove both lines from the `.tex` source when compiling with tectonic. The PDF will still be readable; these commands only affect text-extraction metadata.

This most commonly appears when the `.tex` was written for pdflatex (e.g., Sourabh Bajaj's resume template, or any template that ships with `\input{glyphtounicode}`) and is compiled with tectonic for the first time. Check the top of the `.tex` for these lines before the first compile.

### Backslash corruption when patching `.tex` files

When using `patch` to edit `.tex` files, the tool's string escaping can introduce double backslashes. For example, `\vspace{-7pt}` in the intended source becomes `\\vspace{-7pt}` in the file. In LaTeX, `\\` is a line-break command, so `\vspace` becomes literal text rendered in the PDF as "vspace-7pt".

**Symptoms:** The compiled PDF contains literal text like "vspace-7pt", "textbf", "itemize" — LaTeX command names appearing as body text.

**Fix:** After any patch to a `.tex` file, extract text from the compiled PDF and grep for LaTeX command names. If found, the source has corrupted backslashes. Prefer `write_file` for complete `.tex` rewrites over iterative patching when the file is small (under ~300 lines).

### Beamer Presentation Template Matching Workflow

When the user provides a reference `.tex` template (e.g., a friend's training seminar Beamer template) and wants a new presentation that matches it exactly:

1. **Extract the template preamble and style definitions.** Load the reference `.tex` with `read_file` and identify:
   - Color definitions (`\definecolor{...}`)
   - Font setup (`\usepackage[scaled=...]{helvet}`, `\renewcommand{\familydefault}{\sfdefault}`)
   - Beamer theme customizations (`\setbeamercolor`, `\setbeamertemplate`, `\setbeamertemplate{frametitle}`)
   - Custom TikZ styles, tcolorbox definitions, custom commands (`\numcircle`, `\cardtitle`, `\prow`)
   - Title page template with TikZ overlay for logo and bottom bar

2. **Extract template assets.** The reference template likely references image assets:
   - Institute logo (e.g., `mnit.png`)
   - Bottom bar image (e.g., `bottom_bar.png`)
   - End page image (e.g., `end_page.png`)
   - If the asset files are missing from the reference folder, check for a `template.zip` or ask the user. For simple assets like solid-color bottom bars, generate programmatically with ImageMagick: `convert -size 1920x45 xc:'#111C8C' bottom_bar.png`.

3. **Copy the preamble and style definitions wholesale** into the new presentation `.tex`. Do not reimplement — exact template fidelity requires identical preamble.

4. **Build slides using the template's card/diagram primitives.** Use the template's `card`, `greencard`, `redcard`, `darkcard`, `flowbox`, `flowarrow`, `stepcard`, `smallbox`, `numcircle`, `prow`, `principle` commands. This ensures visual consistency.

5. **Compile with tectonic iteratively.** Expect multiple compilation cycles. Use `tectonic --keep-logs file.tex` to retain `.log` for debugging.

6. **Common Beamer/TikZ/tcolorbox compilation issues and fixes:**

   - **`&` in frame titles** — Must be escaped as `\&` in `\begin{frame}[t]{Title \& Subtitle}`.
   - **`\rightarrow` in text** — Requires math mode: `$\rightarrow$` (not bare).
   - **`\approx`** — Requires math mode: `$\approx$`.
   - **`\par\nomic`** — `\par` eats the following character if no space; use `\par nomic-embed-text` (space after `\par`).
   - **`%` in body text** — Must be escaped as `\%` (e.g., `92\%`, `100\%`).
   - **Underscores in `\texttt`** — Must be escaped: `\texttt{[file\_name, Page N]}`.
   - **Double backslashes in TikZ node text** — `\\\\` becomes `\\` in source; TikZ node text uses `\\` for line breaks but `\\\\` in source renders as literal `\`. Fix: replace all `\\\\` with `\\` in TikZ node content.
   - **`__SOURCES__` delimiter** — Double underscore can cause issues; wrap in `\texttt{SOURCES}` or use different delimiter.
   - **`CITATION_QA_TMPL`** — Underscores need escaping: `CITATION\_QA\_TMPL` or wrap in `\texttt{}`.
   - **Extra `}` in card titles** — Check `\numcircle{1}\,\,\bfseries... Pipeline}` has no stray `}` before `\par`.
   - **TikZ `remember picture,overlay`** — Title page TikZ overlay **must** have `[remember picture,overlay]` on the `tikzpicture` environment for `current page.south` anchors to work.
   - **Overfull vbox/hbox warnings** — Normal in Beamer with tcolorbox; only halt-on-error is a true failure.

### Font Awesome icon text extraction is unreliable under both engines

Documents using `\faPhone`, `\faEnvelope`, `\faGithub`, `\faLinkedin`, `\faCode`, etc. (via the `fontawesome5` package) extract as garbage Unicode characters in text extraction under **both** pdflatex and XeTeX:

- **pdflatex:** icons extract as garbage (e.g., `ï`, `§`, `Ð`)
- **XeTeX:** icons also extract as garbage (e.g., `Л`, `ć`, `]`, `a`, `Ĳ`)

This is a font-mapping artifact in text extraction, not a visual rendering problem. Under XeTeX the icons render as proper FontAwesome glyphs; under pdflatex they may render as missing glyphs or boxes.

**Implication:** A text diff between a pdflatex-compiled PDF and an XeTeX-compiled PDF will always show the header/icon sections as different. Do not use text diff to verify icon sections are identical. Use visual rendering instead.

### Tectonic first-compilation slowness

Tectonic downloads required TeX packages on first use. Compiling a document that uses fonts like Latin Modern Roman or FontAwesome for the first time can take significant time. If a compilation appears to hang, check whether tectonic is downloading packages (look for `note: downloading ...` in the output). Subsequent compilations are fast.

## Workflow: PDF → editable .tex → compile → verify

When a user has a PDF resume but no `.tex` source (common pattern):

1. Extract text from the PDF with pymupdf to recover the content.
2. Write a `.tex` source from the extracted content. Use a known-good template structure (e.g., the Sourabh Bajaj resume template) as the base, adapting section commands to match.
3. Compile with tectonic.
4. Fix any XeTeX incompatibilities: remove `\input{glyphtounicode}` and `\pdfgentounicode=1` if present.
5. Check the compiled PDF for command leakage (step 3 above).
6. Compare visually: render original and compiled PDFs to PNG at the same DPI, make a side-by-side composite, and use vision_analyze to confirm the layout matches except for intended changes.

## User preference

For formatting-intensive documents (resumes, documents where spacing/author style matters), LaTeX is the preferred tool over programmatic PDF generation. The user explicitly prefers LaTeX for these.
