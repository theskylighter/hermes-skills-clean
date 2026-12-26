#!/usr/bin/env python3
"""Convert markdown to PDF with proper Unicode support and clean styling."""

import json
import os
import re
import subprocess
import markdown
from weasyprint import HTML
import sys

INPUT_MD = sys.argv[1]
OUTPUT_PDF = sys.argv[2] if len(sys.argv) > 2 else "/tmp/output.pdf"

with open(INPUT_MD, "r", encoding="utf-8") as f:
    md_text = f.read()


# --- LaTeX math rendering -------------------------------------------------
# Guides written for Obsidian use $...$ / $$...$$ for maths (delimiters must
# stay in the .md for Obsidian), but WeasyPrint has no math support, so the
# raw TeX would print literally as "$K = p_1^{e_1}$". Render each formula to
# inline SVG with MathJax first, then substitute the SVG into the markdown so
# markdown() passes it through as raw HTML.
#
# Order matters: fenced code blocks are masked out first so that a '$' inside
# a code sample is never mistaken for a math delimiter.
TEX2SVG = os.path.expanduser("~/.hermes/tools/tex2svg/tex2svg.js")


def _mask_code(md: str):
    """Replace fenced code blocks with placeholders; return (masked, blocks)."""
    blocks = []

    def keep(m):
        blocks.append(m.group(0))
        return f"\x00CODE{len(blocks) - 1}\x00"

    return re.sub(r"```.*?```", keep, md, flags=re.S), blocks


def _unmask(md: str, blocks) -> str:
    for i, b in enumerate(blocks):
        md = md.replace(f"\x00CODE{i}\x00", b)
    return md


def render_math(md: str) -> str:
    masked, blocks = _mask_code(md)

    disp_pat = r"\$\$(.+?)\$\$"
    disp = [m.strip() for m in re.findall(disp_pat, masked, flags=re.S)]
    masked = re.sub(disp_pat, "\x00MATH\x00", masked, flags=re.S)

    # Inline: no '$' adjacent to another '$' (avoids eating currency/mismatches)
    inl_pat = r"(?<!\$)\$([^\$\n]+?)(?<!\$)\$(?!\$)"
    inl = [m.strip() for m in re.findall(inl_pat, masked)]
    masked = re.sub(inl_pat, "\x00MATH\x00", masked)

    if not disp and not inl:
        return _unmask(masked, blocks)

    svg = None
    if os.path.exists(TEX2SVG):
        try:
            payload = json.dumps({"inline": inl, "display": disp})
            proc = subprocess.run(
                ["node", TEX2SVG],
                input=payload, capture_output=True, text=True, timeout=180,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                svg = json.loads(proc.stdout)
        except Exception as exc:  # never fail the whole build on math
            print(f"WARNING: math rendering unavailable ({exc}); TeX left literal")

    if svg is None:
        return _unmask(masked, blocks)

    # Substitutions run in the same order the placeholders were created:
    # display formulas first ($$...$$ was replaced first), then inline.
    # NOTE: placeholders are a single repeated token, so each pass consumes
    # from its own iterator and must NOT filter out failed renders -- doing so
    # silently misaligns every later formula.
    di = iter(svg.get("display", []))

    def repl_disp(_m):
        s = next(di, None)
        return f'<div class="math-display">{s}</div>' if s else ""

    masked = re.sub(r"\x00MATH\x00", repl_disp, masked)

    ii = iter(svg.get("inline", []))

    def repl_inl(_m):
        s = next(ii, None)
        return f'<span class="math-inline">{s}</span>' if s else ""

    masked = re.sub(r"\x00MATH\x00", repl_inl, masked)

    return _unmask(masked, blocks)


md_text = render_math(md_text)

# Convert markdown to HTML
md = markdown.Markdown(
    extensions=["tables", "fenced_code", "codehilite", "attr_list", "toc"],
    extension_configs={
        "codehilite": {"css_class": "code-block", "guess_lang": False},
    },
)
html_body = md.convert(md_text)

# Full HTML with CSS — Unicode-safe fonts, clean tables, styled code blocks
html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page {{
    size: A4;
    margin: 1.8cm 1.6cm 1.8cm 1.6cm;
    @bottom-center {{
      content: counter(page);
      font-family: 'DejaVu Sans', sans-serif;
      font-size: 9pt;
      color: #666;
    }}
  }}
  body {{
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 10pt;
    line-height: 1.45;
    color: #1a1a1a;
  }}
  h1 {{
    font-size: 16pt;
    font-weight: 700;
    color: #111;
    border-bottom: 2px solid #2563eb;
    padding-bottom: 4px;
    margin-top: 24px;
    page-break-before: avoid;
    page-break-after: avoid;
  }}
  h2 {{
    font-size: 13pt;
    font-weight: 700;
    color: #1e40af;
    border-bottom: 1px solid #93c5fd;
    padding-bottom: 2px;
    margin-top: 18px;
    page-break-before: avoid;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 11pt;
    font-weight: 700;
    color: #334155;
    margin-top: 14px;
    page-break-before: avoid;
    page-break-after: avoid;
  }}
  h4 {{
    font-size: 10.5pt;
    font-weight: 700;
    color: #475569;
    margin-top: 10px;
    page-break-after: avoid;
  }}
  p {{
    margin: 4px 0;
    text-align: justify;
  }}
  code {{
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 8.5pt;
    background: #f1f5f9;
    padding: 1px 3px;
    border-radius: 2px;
    color: #b91c1c;
  }}
  pre {{
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 8pt;
    background: #1e293b;
    color: #e2e8f0;
    padding: 8px 10px;
    border-radius: 4px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
    line-height: 1.35;
    page-break-inside: avoid;
    margin: 6px 0;
  }}
  pre code {{
    background: transparent;
    color: inherit;
    padding: 0;
    font-size: inherit;
  }}
  table {{
    border-collapse: collapse;
    width: 100%;
    margin: 8px 0;
    font-size: 9pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #2563eb;
    color: white;
    padding: 5px 6px;
    text-align: left;
    font-weight: 600;
    border: 1px solid #1d4ed8;
  }}
  td {{
    padding: 4px 6px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  blockquote {{
    border-left: 3px solid #2563eb;
    margin: 6px 0;
    padding: 4px 10px;
    background: #eff6ff;
    color: #334155;
    font-style: italic;
  }}
  hr {{
    border: none;
    border-top: 1px solid #cbd5e1;
    margin: 12px 0;
  }}
  ul, ol {{
    margin: 3px 0;
    padding-left: 20px;
  }}
  li {{
    margin: 1px 0;
  }}
  strong {{
    color: #0f172a;
  }}
  a {{
    color: #2563eb;
    text-decoration: none;
  }}
  /* Checklist rendering */
  input[type="checkbox"] {{
    margin-right: 4px;
  }}
  /* MathJax SVG maths (LaTeX rendered by md_to_pdf.py) */
  .math-inline {{
    display: inline-block;
    vertical-align: middle;
    line-height: 0;
  }}
  .math-inline svg {{ height: 1.15em; width: auto; }}
  .math-display {{
    display: block;
    text-align: center;
    margin: 10px 0;
    line-height: 0;
  }}
  .math-display svg {{
    height: 1.5em;
    width: auto;
    max-width: 100%;
  }}
  /* Avoid page breaks inside important blocks */
  h2, h3, h4 {{
    page-break-after: avoid;
  }}
  /* Keep tables together */
  table {{
    page-break-inside: avoid;
  }}
</style>
</head>
<body>
{html_body}
</body>
</html>"""

HTML(string=html_doc).write_pdf(OUTPUT_PDF)
print(f"PDF written: {OUTPUT_PDF}")
