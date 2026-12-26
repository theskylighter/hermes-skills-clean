# Markdown to PDF with Mermaid Diagrams and LaTeX Math

Two pipelines available:

## Pipeline A: Playwright + Chromium (Recommended — Full MathJax + Mermaid)

**Use when:** You need true LaTeX math rendering ($...$, $$...$$) in the PDF alongside Mermaid diagrams.

### Prerequisites

- Python 3.10+ with `playwright`, `markdown`, `beautifulsoup4`, `lxml`
- mermaid-cli: `npm install -g @mermaid-js/mermaid-cli` (user prefix: `npm config set prefix ~/.npm-global && export PATH=~/.npm-global/bin:$PATH`)
- Playwright Chromium: `playwright install chromium`
- System fonts: DejaVu Sans, Liberation Sans, Noto Sans

### Pipeline

1. **Extract mermaid** — regex `r'```mermaid\n(.*?)\n```'` with `re.DOTALL`, replace with `@@MERMAID_N@@` placeholders
2. **Preprocess markdown** — convert Obsidian wikilinks `[[#section|label]]` to anchor links, callouts `> [!type]` to styled divs, disable TOC pilcrow (`permalink: False`)
4. **Convert markdown to HTML** — `markdown.Markdown` with extensions: `fenced_code`, `tables`, `toc`, `codehilite`, `attr_list`, `def_list`, `footnotes`
5. **Render mermaid to SVG** — `mmdc -i file.mmd -o file.svg -b transparent` (no `--width` flag)
6. **Post-process HTML** — inject rendered SVGs, add MathJax 3 config (tex-chtml), add comprehensive print CSS
6. **Playwright to PDF** — Launch Chromium, `page.goto(file://...)`, wait for MathJax (`mjx-container` elements), `page.pdf(...)` with `print_background=True`

### Key Code Pattern (Playwright)

```python
import re, subprocess, tempfile, asyncio
from pathlib import Path
import markdown
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

# 1. Extract mermaid
def preprocess(md_text):
    mermaid_diagrams = []
    def repl(m):
        mermaid_diagrams.append(m.group(1).strip())
        return f'@@MERMAID_{len(mermaid_diagrams)-1}@@'
    # Also handle wikilinks, callouts, disable TOC pilcrow
    processed = re.sub(r'```mermaid\n(.*?)\n```', repl, md_text, flags=re.DOTALL)
    # ... wikilink/callout processing ...
    return processed, mermaid_diagrams

# 2. Render mermaid
def render_mermaid(code):
    with tempfile.NamedTemporaryFile(mode='w', suffix='.mmd', delete=False) as f:
        f.write(code); mmd = f.name
    svg = mmd.replace('.mmd', '.svg')
    subprocess.run(['mmdc', '-i', mmd, '-o', svg, '-b', 'transparent'], timeout=60)
    os.unlink(mmd)
    with open(svg) as f: content = f.read()
    os.unlink(svg)
    return f'<div class="mermaid-diagram">{content}</div>'

# 3. Inject into HTML soup
soup = BeautifulSoup(html, 'html.parser')
for i, code in enumerate(mermaid_diagrams):
    for node in soup.find_all(string=True):
        if f'@@MERMAID_{i}@@' in node:
            node.replace_with(BeautifulSoup(node.replace(f'@@MERMAID_{i}@@', render_mermaid(code)), 'html.parser'))
            break

# 4. Add MathJax 3 config + CSS
mathjax_config = """
<script type="text/javascript" async
  src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js">
</script>
<script type="text/x-mathjax-config">
  MathJax.Hub.Config({
    tex: { inlineMath: [['$','$'], ['\\(','\\)']], displayMath: [['$$','$$'], ['\\[','\\]']] }
  });
</script>"""
soup.head.append(BeautifulSoup(mathjax_config, 'html.parser'))
# Add comprehensive print CSS...

# 5. Playwright render
def html_to_pdf_playwright(html_path, output_pdf):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(f"file://{html_path}", wait_until="networkidle")
        await page.wait_for_function("""() => document.querySelectorAll('mjx-container, .mjx-chtml, .MathJax').length > 0""", timeout=15000)
        await page.wait_for_timeout(3000)
        await page.pdf(path=str(output_pdf), format='A4', margin={'top':'2cm','bottom':'2.5cm','left':'2.5cm','right':'2.5cm'}, print_background=True, display_header_footer=True)
        await browser.close()

asyncio.run(html_to_pdf_playwright(html_path, output_pdf))
```

### Math Rendering Note

Playwright executes JavaScript, so MathJax 3 renders LaTeX math ($...$, $$...$$) perfectly in the PDF. Use `tex-chtml` output for crisp output.

### Mermaid Tips

- Use `-b transparent` for transparent background (no `--width` flag)
- Increase timeout for complex diagrams (60s)
- Wrap SVGs in `<div class="mermaid-diagram">` with `max-width: 100%` CSS
- If `mmdc` fails, fall back to placeholder div with error message

### CSS for Print (add to HTML head)

```css
@page { margin: 2cm 2.5cm; @bottom-center { content: counter(page); font-family: "DejaVu Sans"; font-size: 10pt; color: #666; } }
* { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'DejaVu Sans', 'Liberation Sans', 'Noto Sans', Arial, sans-serif; font-size: 11pt; line-height: 1.65; }
h1, h2, h3 { color: #1a1a2e; page-break-after: avoid; }
table, pre, .mermaid-diagram, .callout, blockquote { page-break-inside: avoid; }
.mermaid-diagram { text-align: center; margin: 2em 0; }
.mermaid-diagram svg { max-width: 100%; height: auto; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
```

---

## Pipeline B: WeasyPrint (Legacy — No MathJax Execution)

**Use when:** Quick generation without math rendering, or when Playwright/Chromium unavailable.

### Prerequisites

- Python 3.10+ with `weasyprint`, `markdown`, `beautifulsoup4`, `lxml`
- mermaid-cli: `npm install -g @mermaid-js/mermaid-cli`
- System fonts: DejaVu Sans for body, DejaVu Sans Mono for code

### Pipeline

1. **Extract mermaid** — regex `r'```mermaid\n(.*?)\n```'` with `re.DOTALL`, replace with `@@MERMAID_N@@` placeholders
2. **Convert markdown to HTML** — `markdown.Markdown` with extensions: `fenced_code`, `tables`, `toc`, `codehilite`, `attr_list`, `def_list`, `footnotes`
3. **Render mermaid to SVG** — `mmdc -i file.mmd -o file.svg -b transparent` via subprocess
4. **Post-process HTML** — inject rendered SVGs, add MathJax config for LaTeX math, add custom CSS for print (WeasyPrint doesn't execute JS, so MathJax is for browser viewing only; LaTeX math renders as text in PDF)
5. **WeasyPrint to PDF** — `HTML(filename=html_path).write_pdf(output.pdf, stylesheets=[CSS(string='@page { margin: 2cm 2.5cm; @bottom-center { content: counter(page); }}')])`

### Math Handling Note

WeasyPrint doesn't execute JavaScript, so MathJax won't render in PDF. LaTeX math ($...$, $$...$$) appears as plain text. For true math rendering in PDF, use **Pipeline A (Playwright)** or `latex-tectonic` skill instead.

### Mermaid Tips

- Use `-b transparent` for transparent background (no `--width` flag)
- Increase timeout for complex diagrams (60s)
- Wrap SVGs in `<div class="mermaid-diagram">` with `max-width: 100%` CSS
- If `mmdc` fails, fall back to placeholder div with error message

### CSS for Print

```css
@page { margin: 2cm 2.5cm; @bottom-center { content: counter(page); font-family: "DejaVu Sans"; font-size: 10pt; color: #666; } }
body { font-family: 'DejaVu Sans', sans-serif; font-size: 11pt; line-height: 1.6; }
h1, h2, h3 { color: #1a1a2e; page-break-after: avoid; }
table { page-break-inside: avoid; }
.mermaid-diagram { text-align: center; margin: 1.5em 0; page-break-inside: avoid; }
.mermaid-diagram svg { max-width: 100%; height: auto; }
```