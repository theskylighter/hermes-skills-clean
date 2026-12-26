#!/usr/bin/env python3
"""Audit a multi-module markdown guide before generating PDFs.

Checks per module:
  * exactly one H1 (a merge that slices from parts[1] silently drops the title)
  * no duplicate top-level section numbers (two merged halves each start at 1)
  * every `` `NN` §M `` cross-reference resolves to a section in the target module
  * every backticked `` NN_Name.md `` file reference exists in the guide directory
  * a ``Next Module`` footer is the LAST heading (a mid-file one means a
    string-rewrite script truncated the file)

With --pdf, also checks each PDF: exists, page count, garbled-Unicode count,
and that page 1 contains the module title.

Usage:
    python3 audit_modules.py <guide-dir> [--pdf]

Exit code 1 if any check fails. Prints one line per failure.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys

H1_RE = re.compile(r"^#\s+\S", re.M)
H2_NUM_RE = re.compile(r"^##\s+(\d+)\.\s", re.M)
SEC_RE = re.compile(r"^#{2,3}\s+(\d+(?:\.\d+)?)[\.\s]", re.M)
XREF_RE = re.compile(r"`(\d{2})`\s*§§?\s*(\d+(?:\.\d+)?)")
FILEREF_RE = re.compile(r"`([^`\s]*\d{2}_[^`\s]*\.md)`")
H2_RE = re.compile(r"^##\s+.*$", re.M)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def _pdf_pages(pdf: str) -> str:
    out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("Pages:"):
            return line.split()[1]
    return "?"


def _pdf_text(pdf: str, first_page_only: bool = False) -> str:
    cmd = ["pdftotext", "-layout", pdf, "-"]
    if first_page_only:
        cmd = ["pdftotext", "-f", "1", "-l", "1", "-layout", pdf, "-"]
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("guide_dir")
    ap.add_argument("--pdf", action="store_true", help="also audit the generated PDFs")
    args = ap.parse_args()

    d = os.path.abspath(os.path.expanduser(args.guide_dir))
    mds = sorted(glob.glob(os.path.join(d, "*.md")))
    if not mds:
        print(f"FAIL no .md files found in {d}")
        return 1

    contents = {}
    for p in mds:
        with open(p, encoding="utf-8", errors="ignore") as fh:
            contents[p] = fh.read()

    fail = 0

    # 1. one H1 per module
    for p, txt in contents.items():
        n = len(H1_RE.findall(txt))
        if n != 1:
            print(f"FAIL {os.path.basename(p)}: {n} H1 headings (expected exactly 1)")
            fail += 1

    # 2. duplicate top-level section numbers
    for p, txt in contents.items():
        nums = H2_NUM_RE.findall(txt)
        dups = sorted({x for x in nums if nums.count(x) > 1})
        if dups:
            print(f"FAIL {os.path.basename(p)}: duplicate section numbers {dups}")
            fail += 1

    # 3. cross-module section references
    secmap = {os.path.basename(p): set(SEC_RE.findall(txt)) for p, txt in contents.items()}
    for p, txt in contents.items():
        for m in XREF_RE.finditer(txt):
            mod, sec = m.group(1), m.group(2)
            target = next((n for n in secmap if n.startswith(mod + "_")), None)
            if target is None:
                print(f"FAIL {os.path.basename(p)}: reference to unknown module `{mod}`")
                fail += 1
            elif sec not in secmap[target] and sec.split(".")[0] not in secmap[target]:
                print(f"FAIL {os.path.basename(p)}: `{mod}` §{sec} does not exist in {target}")
                fail += 1

    # 4. file references
    names = {os.path.basename(p) for p in mds}
    for p, txt in contents.items():
        for m in FILEREF_RE.finditer(txt):
            ref = os.path.basename(m.group(1))
            if ref not in names:
                print(f"FAIL {os.path.basename(p)}: references missing file {ref}")
                fail += 1

    # 5. Next Module footer must be last
    for p, txt in contents.items():
        heads = list(H2_RE.finditer(txt))
        nexts = [h for h in heads if h.group(0).lower().startswith("## next module")]
        if len(nexts) > 1:
            print(f"FAIL {os.path.basename(p)}: {len(nexts)} 'Next Module' footers "
                  "(a string rewrite truncated the file)")
            fail += 1
        elif nexts and heads and nexts[0].start() != heads[-1].start():
            print(f"FAIL {os.path.basename(p)}: 'Next Module' is not the last heading "
                  "(file likely truncated)")
            fail += 1

    # 6. PDFs
    if args.pdf:
        if not (shutil.which("pdfinfo") and shutil.which("pdftotext")):
            print("SKIP pdf audit: pdfinfo/pdftotext not available")
        else:
            for p, txt in contents.items():
                pdf = os.path.splitext(p)[0] + ".pdf"
                if not os.path.isfile(pdf):
                    print(f"FAIL {os.path.basename(p)}: no PDF generated")
                    fail += 1
                    continue
                body = _pdf_text(pdf)
                garbled = body.count("â")
                if garbled:
                    print(f"FAIL {os.path.basename(pdf)}: {garbled} garbled characters")
                    fail += 1
                first = _pdf_text(pdf, first_page_only=True)
                h1 = H1_RE.search(txt)
                if h1:
                    title = txt[h1.start():].split("\n")[0].lstrip("# ").strip()
                    if _norm(title)[:30] not in _norm(first):
                        print(f"FAIL {os.path.basename(pdf)}: page 1 missing the module title")
                        fail += 1
                print(f"  {os.path.basename(pdf)}: {_pdf_pages(pdf)} pages, {garbled} garbled")

    print(f"\n{len(mds)} modules checked, {fail} failure(s)")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
