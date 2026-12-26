# Personalized (resume-fitted) module build

Use when the user asks for a NEW custom version of an existing guide module that is
fitted to their ACTUAL resume and personal stories — not the generic module the pipeline
already produced. The trigger is words like "fitted on my actual resume", "my own stories",
or pointing at a persona/journal/resume file.

## Weave the persona in as a governing 'soul' — do NOT append a section
The user rejects a standalone `## Personal Customizations` / `## Notion-Sourced` block tacked onto
the end of a module ("no, don't make an additional section — encompass it comprehensively as a soul
across the whole PDF"). Instead:
- Add one short governing block near the intro, e.g. `## The soul of this module`, holding two lists:
  **steer-toward** (the candidate's landing zones) and **steer-away** (never-open topics: ML theory,
  volunteering a weakness, CGPA defence, personal/family material).
- In EACH existing part (A/B/C/D/E) add a one-paragraph "(soul)" note saying what *this* part should
  land on given those steers and how to redirect if the interviewer pulls toward a steer-away.
- In Part D slot the candidate's filtered STAR stories to specific D-slots (D1=conflict, D3=missed
  deadline, D4=underperforming teammate, D7=one technical weakness) and fold their sharpened
  "questions for us" into the D8 slot.
- Then DELETE any appended custom/persona section — bolted-on sections become dead text nobody
  re-reads, which is exactly what the user objects to.
A standalone appended section is the failure shape; the steering lists living at the top plus
per-part notes is the shape that survives.

## When the user wants a *comprehensive* rebuild, write new files (don't refactor the old)
There are two distinct asks that look similar but must not be conflated:
- **Refine in place** — "weave it in", "fix the numbers", "make Part A use my actual project" →
  edit the existing module/part, keep the same filename.
- **Rebuild from scratch** — "rebuild it from scratch, more comprehensive & expanded answers",
  "DO NOT UPDATE OR REFACTOR THE OLD ONE" → write a NEW versioned file
  (`NN_<Company>_<Stage>_v2.md`) and leave `_v1` byte-for-byte untouched. Ship both: keep the old
  PDF too, so the user can diff. Regenerate only the NEW PDF.

Shape of a comprehensive rebuild (what actually earns the "expanded answers" request):
- Open with the governing `## The soul of this module` block (steer-toward / steer-away lists) so the
  whole document is steered, not sectioned.
- For EACH flagship project write a real **3-level deep-dive** — (1) a 30-second narrative arc,
  (2) implementation depth you can go three levels down (name the actual classes/graph-nodes/
  endpoints/schema — verify against the live repo first), (3) a **possibility tree**: a table of
  "if they ask X → lead with Y → if they pivot to Z → redirect to W", with the steer-away redirect
  on the ML/theory row.
- Then keep the smaller parts (fundamentals, coding patterns, behavioural STAR, mindset/closing) but
  give each a steering note + a "how to shape every answer" protocol, and close with a short list of
  soul **commandments** the user memorises instead of memorising individual answers.
- Ground every specific in the verified repo facts; mark approximations as approximate. Never state a
  number that would contradict the code.

## Report progress on long builds — do not narrate "building now" and go silent
Comprehensive modules take several tool-call turns to assemble (draft each part to a scratch file,
then assemble + compile the PDF). While doing that: end each turn with a one-line status of what's
on disk vs what's left, and if the user asks "what's the update / why aren't you responding" first
verify the actual artifact exists (check the vault + scratch for the target file) before claiming
progress. A claim of "building now" with no file on disk is the exact pattern that triggers the
user's frustration. Also: when the user asks "did you cover all N projects", answer by listing the
concrete N sections by name, not a vague "yes".

## Input sources, in this order
1. **Resume** — PDF in the vault. `pdftotext -layout <file> /tmp/resume.txt` first; read the
   full text, not just the first screen. This is the authoritative capability list; the whole
   module hangs off it.
2. **Persona file** (`INTERVIEW_PERSONA.md` in the vault) — the user's curated depth-stories,
   self-intros, and reality-checks. Highest-signal source for "why did you do that" answers.
3. **Notion sources** the user names (a revision page + a journal/database). Both come through
   the `notion` skill's API. A journal is a DATABASE — its pages live under
 `/databases/{id}/query` (the retrieve-database call returns the SCHEMA, zero pages).
 `page_size` goes in the POST body, not the query string, or the API 400s.
 A revision PAGE is big: walk the block tree top-down, one `/blocks/{id}/children` call per
 block group. Budget BEFORE starting — count the top-level children (and whether it fans out
 into sub-pages) to judge if a full walk fits the time budget; a deep tree can exceed even an
 8-worker + ~9-minute ceiling, so a longer background timeout is not a reliable fix. Make the
 fetcher FLUSH partial Markdown to disk incrementally (per block group) instead of writing only
 on full completion — a timed-out run that defers its write returns nothing, losing every block
 it already fetched; streaming means a killed run still leaves what it reached on disk.

   **Root-page-only extraction (use when the user says "only the root page" / "don't follow
   subpages").** A recursive walker that descends into every block with `has_children` will, on a
   large dashboard-style revision page, burn its whole budget inside nested subpages and time out —
   both a sequential one-call-per-block walk AND an 8-worker concurrent walk failed this way at a
   ~550 s ceiling, writing zero output. The fix: fetch `/blocks/{root_id}/children?page_size=100`
   (usually 10–20 top-level blocks; `has_more` false = the whole root), then recurse ONLY through
   containers that hold the root page's own nested content — `column_list` → its `column` blocks →
   each column's children, plus `toggle`/`callout`/`heading_*`. **STOP at `child_page` blocks:**
   record the subpage's title (from the `child_page` block's `title` field) as
   `[SUBPAGE SKIPPED: <title>]` and do NOT fetch that block's children — that subpage is what the
   user excluded. Note a `column_list` block's embedded `column_list` object is usually empty; the
   real `column` blocks are the column_list's own children, so fetch `/blocks/{column_list_id}/children`.
   This makes the fetch fast AND complete at the same time, and is why the recursive walkers above
   timed out: they kept descending past `child_page`.
4. **Web** for recent question PATTERNS only — the user asks for it, but the personalization
   comes from 1–3, not from scraping. Refresh pattern banks (e.g. the company's GenAI/
   RAG follow-ups) rather than assuming the module's existing research is current.

## The safety filter — run it BEFORE synthesizing, not at delivery
The user's standing constraint: *nothing that would put my selection at risk.* A journal is
mostly noise for an interview (food, protests, sleep, personal drama). Do not paste raw
journal entries into the module. Filter to the few entries that map onto a standard
behavioural question (conflict, missed deadline, teamwork, time-management) and re-frame
each as a STAR answer. Concrete filter rules:
- **Relationships and personal drama stay out.** If an entry is about a person's feelings or a
  relationship, use only the boundary-setting/leadership frame, never the name or the panic.
- **Never draw attention to a weak number the interviewer will see on the resume anyway**
  (a low CGPA). Don't open a story with "despite my low CGPA". If asked, it's a 10-second
  redirect, not a defense.
- **Never quote the user's self-deprecating words verbatim** into prep material (e.g. "am I just
  doing timepass"). Convert the doubt into the confident reframing the interviewer should hear.
- **Grind/schedule details** (hours studied, deep-work blocks) survive only as work-ethic
  evidence, framed calmly — not as suffering or all-nighter culture.

## Where it lands
- The filtered material is written BACK into the persona file first (the user wants the persona
  to stay the source of truth), then the new module cites it.
- The custom module is a NEW versioned file alongside the generic one (e.g. `..._TechHR_v2_resume.md`)
  or an explicit variant — do not silently overwrite the generic pipeline module, which future
  companies reuse.
- Every personalized claim must trace to a source above. Unverifiable "strengths" are dropped,
  not invented. This includes invented SPECIFIC NUMBERS ("30+ classmates", "2 h/day", "5-day
collision") — an interviewer can probe a figure the candidate cannot defend, so a fabricated
number in an interview deliverable is worse than a qualitative frame ("tools classmates used",
"consistent deep-work blocks"). Use a number only when it is a verified fact on the resume or
the candidate's own journal; when in doubt, drop the number and keep the story qualitative.
- **Ground claims in the actual code, not in a secondary summary.** When the project repos are
  available locally, verify every specific that lands in a deliverable — middleware name,
  libraries, Prisma model list, N+1-vs-precomputed, endpoint count, XSS/CSRF hardening —
  against the source before writing it. A Discord thread or an in-repo "audit" doc is a LEAD,
  not ground truth, and it can itself be wrong (an audit that claimed a repo "does not use
  LangGraph" and named a "hasura-jwt" middleware was flatly contradicted by the actual code).
  Grep the repo before you write the claim: a deliverable only holds up if it matches what a
  griller opens. Re-check whichever side of a contradiction you trust by reading the code,
  never by deferring to the more confident-sounding source.
- **Edit the resume's source, not the PDF.** The resume is a compiled artifact with an editable
  source beside it (a `.tex` or `.docx` in the same folder). Fix the source bullet text, then
  recompile the PDF; hand-editing the PDF is wrong and goes stale on the next edit.
- **Keep a corrected claim consistent across every artifact that carries it.** A single fact
  (e.g. "immutable override records") may live in the resume source, the in-repo interview docs,
  AND the guide module. When one is corrected, update the others in the same pass, or the guide
  will keep citing the resume's stale wording and the three will contradict each other.
