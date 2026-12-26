# PDF Generation Workflow

The guide delivery requires both Markdown and PDF. This is how to reliably produce the PDF.

## Method: WeasyPrint (preferred)

WeasyPrint converts Markdown→HTML→PDF with CSS styling. It renders tables, code blocks, and ASCII diagrams correctly — unlike pandoc/mdpdf which struggle with complex markdown.

### Unicode Safety on Linux (always required)

WeasyPrint on Linux renders em dashes (—), en dashes (–), arrows (→), rupee signs (₹), and other non-ASCII characters as garbled triplets (e.g., `â€"`, `â‚¹`) unless the CSS explicitly specifies DejaVu fonts. **This is not optional on Linux — always include the DejaVu font stack.**

The body font stack MUST include `'DejaVu Sans', sans-serif`. The code/pre font stack MUST include `'DejaVu Sans Mono', monospace`. The HTML head MUST have `<meta charset="utf-8">`.

```css
body { font-family: 'DejaVu Sans', 'Liberation Sans', Arial, sans-serif; ... }
code { font-family: 'DejaVu Sans Mono', 'Liberation Mono', Consolas, monospace; ... }
pre { font-family: 'DejaVu Sans Mono', 'Liberation Mono', Consolas, monospace; ... }
```

When in doubt, verify after generation with:
```bash
pdftotext -layout output.pdf - | grep -n "â"
```
Any garbled line (triplet `âXX`) means the font fix didn't take. A clean `pdftotext` output is the minimum bar; visual verification via `pdftoppm` is still required after.

### Install (one-time)
```bash
pip3 install weasyprint
```

If `pip install` triggers a security scan timeout, retry once; it's a verified package (WeasyPrint 70.x).

### Theme: Light vs Dark Code Blocks

The user has explicitly stated they prefer **white/light background** code blocks over dark ones.

**Default to this CSS (light theme, Unicode-safe):**

```css
body { font-family: 'DejaVu Sans', 'Liberation Sans', Arial, sans-serif; font-size: 10pt; line-height: 1.45; color: #1a1a1a; margin: 1.6cm; }
h1 { color: #111; font-size: 16pt; border-bottom: 2px solid #2563eb; padding-bottom: 4px; }
h2 { color: #1e40af; font-size: 13pt; border-bottom: 1px solid #93c5fd; }
code { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; font-size: 8.5pt; background: #f1f5f9; padding: 1px 3px; border-radius: 2px; color: #b91c1c; }
pre { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; font-size: 8pt; background: #f8fafc; color: #1e293b; padding: 8px 10px; border-radius: 4px; border: 1px solid #e2e8f0; overflow-x: auto; white-space: pre-wrap; word-break: break-word; line-height: 1.35; }
pre code { background: transparent; color: inherit; padding: 0; border-radius: 0; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; }
th { background: #2563eb; color: white; padding: 5px 6px; text-align: left; }
td { padding: 4px 6px; border: 1px solid #cbd5e1; }
tr:nth-child(even) td { background: #f8fafc; }
strong { color: #0f172a; }
```

**NOT the dark theme (do not use unless explicitly requested):**

```css
pre { background: #1e1e1e; color: #d4d4d4; ... }
```

The light theme is print-friendly. Always default to light.

### Working Script

A complete, Unicode-safe, light-themed conversion script is maintained at `scripts/md_to_pdf.py` in this skill package. Use it as the default converter:

```bash
python3 scripts/md_to_pdf.py <input.md> <output.pdf>
```

The script applies the DejaVu font stack, light theme, and proper page margins. Do not hand-write a converter each time — use the script.

### Output
- Save to `/tmp/` (don't pollute the workspace).
- Verify with `pdftotext` (Unicode check) AND `pdftoppm` (visual check) before sending.
- Send both files via `MEDIA:/path` (or `present_files` on Claude.ai — see SKILL.md Delivery section).

### LaTeX / Math Formulas (required for any formula-bearing guide)

WeasyPrint has **no math renderer**. Markdown containing LaTeX (`$inline$` and `$$display$$`) is passed through as literal source, so the reader sees `$K = p_1^{e_1}$` and `\left\lfloor` instead of a typeset formula. DejaVu fonts do not fix this — it is a layout-engine gap, not a font gap.

**Keep `$...$` in the Markdown.** The vault copy is read in Obsidian, which renders MathJax itself, so stripping the delimiters breaks the primary reading surface. Render at the PDF layer only.

**The fix — render TeX to inline SVG before markdown conversion.** `scripts/md_to_pdf.py` already does this; the renderer lives at `~/.hermes/tools/tex2svg/tex2svg.js` (MathJax v3, JSON in / SVG out). Required preprocessing order, each step of which exists because skipping it produced a specific bug:

1. **Mask fenced code blocks and inline code first.** A `$` inside a code sample (`print("$5")`, `cost = "$" + price`) is otherwise eaten as a math delimiter and silently deleted. Mask → extract math → substitute SVGs → unmask.
2. **Extract display math before inline math,** and build the SVG list in exactly that order.
3. **Substitute placeholders in creation order,** and do **not** filter failed renders out of the SVG list. Filtering drops one entry and shifts every later formula by one — the symptom is a few formulas surviving as literal `$$` while the same formulas render fine in isolation, which is what happened. A shared iterator consumed across two substitution passes causes the identical symptom; keep one list per stage.
4. Size with `.math-inline` (baseline-aligned, ~1em) and `.math-display` (block, centred) rather than letting WeasyPrint scale raw SVG.

**Trade-off to state in the guide's own delivery note:** SVG math is vector but **not text-selectable**, so formulas cannot be copy-pasted out of the PDF. That is the deliberate price of correct glyph positioning for `\boxed`, `\left\lfloor`, `\min`, and stacked `\frac`. Prefer this over any manual per-formula rewrite.

### Proving math rendered when the visual check is inconclusive

`pdftotext` shows **nothing** where an SVG formula sits, so absence of LaTeX in the extracted text is necessary but not sufficient — and a vision model asked to confirm may return a vague non-answer. Use a **differential structural proof** instead, which is deterministic:

```python
# 1) build the PDF as normal
# 2) rebuild with all math delimiters stripped, to a throwaway path
# 3) in each PDF's uncompressed content streams, count vector path ops
```
```python
import zlib, re
def paths(pdf):
    data = open(pdf, 'rb').read()
    n = 0
    for m in re.finditer(rb'stream\r?\n(.*?)endstream', data, re.S):
        try: s = zlib.decompress(m.group(1))
        except Exception: s = m.group(1)
        n += len(re.findall(rb'\s(?:m|l|c)\s', s))
    return n
```
A large positive delta (`paths(with_math) - paths(without_math)`) is the math glyphs. Verified: 35 baseline paths vs 259 with math = a 224-path delta, page counts unchanged — the formulas occupy the space they were always meant to. A near-zero delta means the math did **not** render, no matter what the text extract says.

Note the paired signal: **page count should not change** when math starts rendering. If regenerating a formula-bearing module changes its page count, something else moved and needs investigating.

### Mandatory Rendering Verification (do not skip)

A PDF that generates without a Python exception is not the same as a PDF that looks correct. Before delivering any guide:

1. **Unicode text check:** `pdftotext -layout output.pdf - | grep -n "â"` — any output means garbled Unicode. Fix the font stack and regenerate.
2. **Visual check:** Convert page 1 (and one dense page from the question bank section) to PNG: `pdftoppm -png -r 100 -f <page> -l <page> output.pdf preview`. View the PNG. Check for: code blocks rendering as one clean block (not per-line chiclet boxes — caused by the generic `code` selector leaking into `pre code`), tables not overflowing page width, blockquotes readable.
3. **Formula check, on any math-bearing module:** `pdftotext -layout output.pdf - | grep -nE '\$\$|\\\\(boxed|frac|min|left)'` must return nothing. Then run the differential path-count proof above — `pdftotext` cannot distinguish "rendered as SVG" from "silently dropped", and a vision read is not a reliable tiebreak for this.
4. **Staleness check:** confirm the PDF mtime is newer than its `.md` source, and that a distinctive string from the latest edit is present in the extracted text. A clean render of last week's content is still a wrong delivery.
5. Only after ALL checks pass, proceed to send. "The script didn't error" and "pdftotext is clean" are necessary but not sufficient.

### Reading verification output honestly

A `grep -c` returning 0 is evidence of absence only if you know the probe string survives extraction. Two
recurring false alarms, both from `pdftotext -layout` line wrapping rather than missing content:

- **URLs split across lines.** Long URLs and citation IDs get wrapped, so `grep -c "utDb-T3jKMI"` returns 0 on a
  page that clearly contains it. Confirm with a shorter distinctive substring from the same sentence before
  concluding the content is missing.
- **Prose line-wrapped mid-phrase.** A quoted passage can break across two output lines, so a multi-word probe
  misses while its individual words hit.

The fix is always the same: probe with a short distinctive fragment from the same region, not a long exact
string. Never report content as missing on a single long-string miss.

Also distinguish *absent* from *unverifiable*. If the probe cannot settle it, say which check you ran and what it
showed rather than asserting the content is present or gone.

### Probe file before touching shared tooling

After any converter change, generate a small throwaway probe document and confirm each risky input survives **before** regenerating deliverables. Minimum contents: a fenced code block containing a literal `$`, a currency amount (`₹11-12 LPA`), an inline formula, a display formula, and a formula using an undefined command. Reusing the same probe across converter changes is cheap and turns a silent corruption into a visible failure.

## Why Not Alternatives?

| Tool | Problem |
|------|---------|
| pandoc | Struggles with nested tables and complex markdown; needs LaTeX for PDF |
| mdpdf | npm package, less reliable with code blocks |
| google-chrome headless | Not installed on this machine |
| wkhtmltopdf | Not installed; needs separate binary |

WeasyPrint is pure-Python and handles the light-themed code blocks and tables in these guides correctly.

## Always Send Both Formats

Per standing user preference: deliver the vault Markdown AND a regenerated PDF, both as `MEDIA:/absolute/path` attachments. Never paste the full guide into chat text.
