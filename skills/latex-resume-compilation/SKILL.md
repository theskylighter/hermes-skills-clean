---
name: latex-resume-compilation
description: Compile LaTeX resumes under tectonic/XeTeX.
version: 1.0.0
author: Hermes Agent (from USER_NAME's debugging session)
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [latex, tectonic, resume, pdf, XeTeX]
    related_skills: []
---

# LaTeX Resume Compilation under Tectonic (XeTeX)

## When to Use

Use when compiling a LaTeX resume (.tex → .pdf) under tectonic on Linux without a full TeX Live install. Covers XeTeX-breaking commands to remove, the exact resume template structure, clean project swaps, vspace backslash corruption, and verification.

Use when compiling a LaTeX resume (.tex → .pdf) under tectonic on Linux without a full TeX Live install. Covers XeTeX-breaking commands to remove, the exact resume template structure, clean project swaps, vspace backslash corruption, and verification.

## The Core Problem

Tectonic (the portable TeX distro installed via `cargo install tectonic`) uses **XeTeX as its default engine**. This breaks LaTeX code written for pdfTeX/PDFLaTeX.

Two commands that are common in resume templates and **BREAK under XeTeX**:

- `\input{glyphtounicode}` — only works with pdfTeX's `\pdfgentounicode` mechanism
- `\pdfgentounicode=1` — XeTeX doesn't have this command

When these are present, tectonic fails with:

```
! Undefined control sequence.
l.7 \pdfglyphtounicode {A}{0041}
```

or

```
! Undefined control sequence.
l.52 \pdfgentounicode =1
```

## Fix: Remove Those Two Lines

Delete both of these from the .tex file before compiling:

```tex
\input{glyphtounicode}   % <-- REMOVE THIS
\pdfgentounicode=1        % <-- REMOVE THIS
```

After removal, tectonic will compile under XeTeX. The result is a valid PDF.

## Exact Original Resume Template (from paste_2_184927.txt)

This is the user's baseline LaTeX resume — **keep this structure verbatim when swapping projects**. The exact preamble and commands:

```tex
\documentclass[letterpaper,11pt]{article}

\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{xcolor}
\usepackage{verbatim}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\usepackage[english]{babel}
\usepackage{tabularx}
\usepackage{fontawesome5}

% REMOVE THESE TWO LINES FOR TECTONIC/XeTeX:
% \input{glyphtounicode}
% \pdfgentounicode=1

\pagestyle{fancy}
\fancyhf{}
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}

% Adjust margins
\addtolength{\oddsidemargin}{-0.5in}
\addtolength{\evensidemargin}{-0.5in}
\addtolength{\textwidth}{1in}
\addtolength{\topmargin}{-.5in}
\addtolength{\textheight}{1.0in}

\urlstyle{same}
\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}

% Sections formatting
\titleformat{\section}
  {\vspace{-4pt}\scshape\raggedright\large}
  {}{0em}{}
  [\color{black}\titlerule \vspace{-5pt}]

%-------------------------
% Custom commands

\newcommand{\resumeItem}[1]{
  \item\small{
    {#1 \vspace{-2pt}}
  }
}

\newcommand{\resumeSubheading}[4]{
  \vspace{-2pt}\item
    \begin{tabular*}{0.97\textwidth}[t]{l@{\extracolsep{\fill}}r}
      \textbf{#1} & #2 \\
      \textit{\small#3} & \textit{\small #4} \\
    \end{tabular*}\vspace{-7pt}
}

\newcommand{\resumeSubSubheading}[2]{
    \item
    \begin{tabular*}{0.97\textwidth}{l@{\extracolsep{\fill}}r}
      \textit{\small#1} & \textit{\small #2} \\
    \end{tabular*}\vspace{-7pt}
}

\newcommand{\resumeProjectHeading}[2]{
    \item
    \begin{tabular*}{0.97\textwidth}{l@{\extracolsep{\fill}}r}
      \small#1 & #2 \\
    \end{tabular*}\vspace{-7pt}
}

\newcommand{\resumeSubItem}[1]{\resumeItem{#1}\vspace{-4pt}}

\renewcommand\labelitemii{$\vcenter{\hbox{\tiny$\bullet$}}$}

\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=0.15in, label={}]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}
\newcommand{\resumeItemListStart}{\begin{itemize}}
\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{-5pt}}
```

## Clean Project Swap — How to Do It Without Breaking Layout

The goal: swap ONLY the second project's `\resumeProjectHeading` block + its `\resumeItemListStart`/`\resumeItemListEnd` block. Keep **everything else verbatim**, including all `\vspace` values.

### Step-by-step

1. **Start from the original .tex source** (the one that compiles to the original PDF).

2. **Remove the two XeTeX-breaking lines** (`\input{glyphtounicode}` and `\pdfgentounicode=1`).

3. **Preserve every `\vspace` value exactly** — the original uses:
   - `\resumeSubheading`: `\vspace{-7pt}` after `\end{tabular*}`
   - `\resumeProjectHeading`: `\vspace{-7pt}`
   - `\resumeSubSubheading`: `\vspace{-7pt}`
   - `\resumeItem`: `\vspace{-2pt}`
   - `\resumeLeadershipHeading`: `\vspace{-7pt}`
   - Section title: `\vspace{-4pt}` and `\vspace{-5pt}`
   - Education CGPA line: `\vspace{3pt}` / `\vspace{-6pt}`
   - `\resumeItemListEnd`: `\vspace{-5pt}`

4. **Replace ONLY the second project block.** The structure to replace:

```tex
\resumeProjectHeading
{{\textbf{Old Project Name}} $|$ \emph{Tech Stack}}
{\href{GITHUB_URL}{\underline{GitHub}}}

\resumeItemListStart
  \resumeItem{...}
  \resumeItem{...}
  \resumeItem{...}
\resumeItemListEnd
```

With:

```tex
\resumeProjectHeading
{{\textbf{New Project Name}} $|$ \emph{New Tech Stack}}
{\faGithub~\href{NEW_GITHUB_URL}{\underline{GitHub}}}

\resumeItemListStart
  \resumeItem{New bullet 1}
  \resumeItem{New bullet 2}
  \resumeItem{New bullet 3}
\resumeItemListEnd
```

### Pitfall: `\vspace` Backslash Corruption During Patching

When using the `patch` tool to edit .tex files, multiple sequential patches can corrupt LaTeX backslashes. The symptom: `\vspace` becomes `\\vspace` (double backslash) which renders as literal text "vspace-7pt" in the PDF instead of applying vertical space.

**How to detect:** After compiling, extract text from the PDF and grep for "vspace".

```bash
python3 -c "
import fitz
doc = fitz.open('resume.pdf')
text = doc[0].get_text()
if 'vspace' in text:
    print('LEAKED vspace text found!')
    for line in text.split(chr(10)):
        if 'vspace' in line:
            print('  ', repr(line))
doc.close()
"
```

**How to fix:** Re-write the entire .tex file cleanly (write_file with the full content) rather than patching incrementally.

### Pitfall: Extra `\resumeSubHeadingListStart` / `\resumeSubHeadingListEnd` Wrappers

XeTeX requires `\item` between consecutive `\begin{itemize}` blocks. The Achievements section pattern in the original LaTeX uses a `\resumeSubHeadingListStart`/`\resumeSubHeadingListEnd` wrapper around a `\resumeItemListStart`/`\resumeItemListEnd` — but the outer wrapper creates a nested itemize without an `\item`, which XeTeX rejects with:

```
! LaTeX Error: Something's wrong--perhaps a missing \item.
l.216 \resumeItemListStart
```

**Fix:** Remove the outer `\resumeSubHeadingListStart`/`\resumeSubHeadingListEnd` from the Achievements section. Use just `\resumeItemListStart`/`\resumeItemListEnd` directly.

## Compiling with Tectonic

```bash
# Install tectonic (once)
cargo install tectonic --root /tmp/cargo_root

# Add to PATH for this session
export PATH="/tmp/cargo_root/bin:$PATH"

# Compile
cd /path/to/resume
tectonic resume.tex

# Output: resume.pdf (also writes .aux, .log, etc.)
```

Tectonic auto-downloads missing TeX packages on first run. The first compile may take a minute while it fetches fonts (lmroman, fontawesome, etc.). Subsequent compiles are fast.

## Verifying the Output Matches the Original

### Text-based diff (most reliable)

```bash
cd /path/to/resume
python3 -c "
import fitz
orig = fitz.open('original.pdf')[0].get_text()
edit = fitz.open('edited.pdf')[0].get_text()

import difflib
diff = list(difflib.unified_diff(
    orig.splitlines(), edit.splitlines(),
    fromfile='ORIGINAL', tofile='EDITED', lineterm=''))
for line in diff:
    print(line)
"
```

Check that:
- Only the second project block differs
- All vspace values identical (no leaked "vspace" text)
- Same number of pages (1 page ideally)

### Visual comparison

```bash
python3 -c "
import fitz
from PIL import Image, ImageDraw

for name, fname in [('original','original.pdf'), ('edited','edited.pdf')]:
    doc = fitz.open(fname)
    pix = doc[0].get_pixmap(dpi=200)
    pix.save(f'/tmp/compare_{name}.png')
    doc.close()

orig_img = Image.open('/tmp/compare_original.png')
edit_img = Image.open('/tmp/compare_edited.png')

total_w = orig_img.width + edit_img.width + 40
canvas = Image.new('RGB', (total_w, orig_img.height), (255,255,255))
canvas.paste(orig_img, (0,0))
canvas.paste(edit_img, (orig_img.width+40, 0))

draw = ImageDraw.Draw(canvas)
draw.text((10,10), 'ORIGINAL', fill=(0,0,0))
draw.text((orig_img.width+50, 10), 'EDITED', fill=(0,0,0))
canvas.save('/tmp/compare_side_by_side.png')
print(f'Saved: {total_w}x{orig_img.height}')
"
```

## Using Ollama + Moondream for Resume Comparison

When the vision_analyze tool fails (HTTP 404/503), use the locally-running Ollama + moondream model.

**Check what's available:**

```bash
ollama list          # shows installed models
```

**Send a single image with a prompt:**

```python
import base64, json, requests

def img_b64(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

payload = {
    "model": "moondream",
    "prompt": "Your prompt here",
    "images": [img_b64("/path/to/image.png")],
    "stream": False
}
r = requests.post("http://localhost:11434/api/generate", json=payload, timeout=60)
print(r.json().get("response", ""))
```

**Send two images side-by-side:**

First create a side-by-side composite, then send that single image with a comparison prompt.

**Troubleshooting the API:**

- The `/api/chat` endpoint with streaming requires collecting all chunks via `iter_lines()`.
- The `/api/generate` endpoint (non-streaming) returns the full response in one JSON object. Prefer this for image comparison.
- If responses are truncated, increase timeout or try the chat endpoint with `stream=False`.

## Browser Automation for PDF Preview

**Chrome installed by agent-browser:**

```
~/.agent-browser/browsers/chrome-154.0.8037.57/chrome
```

The `browser_exec` tool may not find this Chrome (it uses its own managed browser path). For opening local PDFs, launch directly:

```bash
~/.agent-browser/browsers/chrome-154.0.8037.57/chrome \
  --no-sandbox --disable-gpu \
  "file:///path/to/file.pdf" "file:///path/to/other.pdf"
```

## Cleanup

After compiling and verifying:

- Remove temp build directories: `rm -rf /tmp/resume_build /tmp/compare_*.png`
- Keep only the final PDF + .tex source in the vault
- Uninstall unused browsers to reclaim space (agent-browser Chrome ~400 MB x N versions)
