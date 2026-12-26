# Extracting real OA questions from the local database

Applies whenever a target company has entries in `~/assessment_oa_db/db/questions.db`.
That DB is the single highest-value source in this skill — real captured company OA questions,
not scraped web content. This file covers the mechanics that are not obvious from the schema.

## 1. Query it from Python, not the `sqlite3` CLI

The `sqlite3` binary is not on PATH in this environment. Use the stdlib module via
`execute_code` — it needs no install and returns rows as tuples, which is easier to slice
and print than raw CLI output.

```python
import sqlite3
c = sqlite3.connect('~/assessment_oa_db/db/questions.db')
cur = c.cursor()
cur.execute("SELECT company, COUNT(*) FROM questions GROUP BY company ORDER BY 2 DESC")
for r in cur.fetchall(): print(r)
```

Run the company-count rollup FIRST. It is one cheap query that tells you whether the company
is present at all, and in what volume, before you plan any module structure.

Columns worth selecting: `question_title, problem_statement, constraints, function_signature,
sample_input, sample_output, input_format, output_format, options, code_snippets, has_diagram,
ocr_engine, confidence, source_image, assessment_type, year, question_number, raw_text`.

`options` is a JSON-encoded string in some rows — `json.loads` it. `raw_text` often holds
OCR fragments that never made it into the structured columns.

## 2. OCR quality is per-ROW, not per-DB — filter it yourself

`ocr_engine` is `gemini` or `tesseract`. The skill's rule is "prefer gemini", but in practice
a company's rows are often split: a handful of gemini rows carrying clean MCQ options and
dozens of tesseract rows that are near-unreadable filler.

**Never assume the gemini rows cover the assessment.** Query with
`ORDER BY ocr_engine DESC, CAST(NULLIF(question_number,'') AS INT)` so gemini rows surface
first and you can see the split immediately.

Tesseract rows are frequently worthless as guide content — they read as
`Cn TS %\nf==] We nave decniog te hom # erase domend itmger tnttie at Hut High sehool`.
Judge each row on whether `problem_statement` is recoverable prose; discard the rest rather
than trying to clean them into meaning. Cleaning garbage produces confidently wrong guide text,
which is worse than an acknowledged gap.

## 3. Read the DB fully BEFORE spending vision calls on the screenshots

The DB's `source_image` field is a basename only — no directory. Before any image work, dump
the DB and check whether the text you need is ALREADY there. Verified failure mode: re-reading
screenshots with vision to transcribe MCQ options that the `options` column already held verbatim.

Ordering that avoids this:
1. Dump all rows for the company.
2. Extract everything usable from structured columns.
3. Only then consider vision, and only for rows where structured text is genuinely insufficient.

## 4. When you DO need vision, resolve the image path yourself

`source_image` is a bare filename. The file lives under a company/set directory that the DB
does not record. Find it by filename search rather than guessing paths — directory naming in
this tree is inconsistent (`companies2025` vs `company2026`, trailing spaces, dated subfolders):

```
search_files(pattern='<filename>', target='files', path='~/assessment_oa_db/images')
```

Screenshots are photos of a monitor: expect glare, bezel, taskbar, and scroll-position problems.
The statement is often cut off below the fold. Sibling screenshots of the same page usually
carry the pieces that are missing — the title/description shot, the constraints shot, and the
examples shot are separate images of one scrolled page. Read all siblings before concluding
anything is unavailable.

**Vision model:** detailed code screenshots and small UI text are a known failure case for the
local Moondream model. Switch to Gemini for those images, then restore Moondream:

```
hermes config set auxiliary.vision.provider google
hermes config set auxiliary.vision.model gemini-3.6-flash
hermes config unset auxiliary.vision.base_url
# ... do the vision work ...
hermes config set auxiliary.vision.provider custom
hermes config set auxiliary.vision.model moondream:latest
hermes config set auxiliary.vision.base_url http://localhost:11434/v1
```

Gemini can 503 under load. That is transient — retry once before falling back.

## 5. Recovering a coding problem's exact spec

The screenshots often contain the details that decide whether the problem is solvable at all,
and the DB columns for those rows are usually the garbled ones. Transcribe from vision, and
capture precisely: problem title, full description, every constraint with its numeric bound,
input format, output format, and all input/output examples, plus time and memory limits.

Time and memory limits are not decoration — they determine which solution is correct.
Never infer them.

## 6. Verify every DB coding solution before it enters a guide

A guide that publishes a wrong or slow algorithm is worse than one that omits it. Two checks,
both cheap:

**Correctness — differential test against brute force.** Generate thousands of random small
cases, run both, assert equality. This catches the off-by-one and wrong-operator bugs that
reading does not.

```python
bad = 0
for _ in range(3000):
    ...random small case...
    if optimal(...) != brute_force(...): bad += 1
assert bad == 0
```

Also reproduce the assessment's own published examples exactly, and state the expected value in
the guide so a future reader can re-verify.

**Performance — measure against the stated limit, at the constraint ceiling.** Generate inputs
at the maximum N and maximum A_i from the constraints, time it, and compare to the published
execution timeout. Report the margin in the guide.

This check earned its keep: a factorisation-based solution ran ~2.2s against a 2000ms limit on
adversarial input (all values sharing a deep common prime power) while taking 0.03s on random
input. Random testing alone would have declared it fast. Testing the adversarial shape — every
element maximally divisible by the target — is what surfaces the real worst case, because that
is the shape that maximises total division operations.

Where the measured margin is thin, say so in the guide and give the faster variant.

## 7. Scan the actual language/topic spread — do not assume the template's five formats

Before choosing module content, tabulate what the DB rows for this company actually ask.
Companies do test outside the standard OOP/DBMS/OS/CN/DSA/SQL spread, and the guide must cover
what is really asked:

- **Web-development questions** — JavaScript semantics, CSS, DOM, HTTP client code. Present at
  Accenture's OA despite the role being a backend/GenAI engineer.
- **Read-the-code trace questions** — output of a small loop, off-by-one in an index, integer
  overflow in an accumulator, recursive definition evaluated by hand.
- **Bit manipulation** — shift expressions, masks.
- **OS / CN / security MCQs** — file ownership and permissions, environment variables, symmetric
  vs asymmetric encryption, SQL injection vs XSS vs CSRF, SLO vs SLA.
- **Domain-adjacent MCQs** — for a GenAI-weighted role, AI alignment, prompt injection,
  generative-AI misconceptions.

`has_diagram` and `code_snippets` being set tells you a question needs a diagram or code block
the guide must supply rather than a text answer.

The general rule: the five verified answer formats are a template, not a checklist. Match
format to the question actually in the bank — a JavaScript trace question is answered as a
worked trace, not stretched into the Core CS 9-part shape.