# Master Document Consolidation Pattern

Standardized pattern for consolidating multiple research files into a single decision-useful master document with independent audit.

## When to Use

- Research spans 3+ source files (Phase 1–2 findings, meta-analysis, JSON data, INDEX)
- Deliverable must be decision-useful — every section answers "what do I do next?"
- User needs independent audit of claims, contradictions, and evidence quality

## Required Master Document Structure

```
# MASTER_<TOPIC>.md

0. Decision Summary          → Verdict, corrections, kill/pivot triggers, immediate todos
1. Market Reality            → Reconciled tiers, salaries with evidence grades, live listings
2. Skill Gap                 → Self-assessment matrix, interview topic frequencies, tier syllabi
3. Roadmap                   → Gantt, phase gates, hour budget, what was cut and why
4. Execution                 → Daily rhythm, 26-week day-by-day, labs, portfolio, OSS, resume, apps, interview prep
5. Validation                → Weekly scorecard, pipeline checkpoints, offer formula, post-join plan
6. Independent Audit         → Contradiction register, salary cross-check, single vs multi-source, staleness log
7. Appendix                  → Source provenance, supersession note
```

## Section Requirements

### 0. Decision Summary
- **Verdict** in 3-5 bullets
- **Corrections table** — Earlier claim vs Reality vs Effect on you
- **Strategy flow** — Mermaid flowchart with decision points
- **Kill/pivot triggers** — Specific, measurable conditions
- **Do next** — 3-5 immediate actions for this weekend

### 1. Market Reality
- Evidence grades inline on every claim: `OwnYourCareer says ₹12-22 (C)`
- Reconciled tier table (single authoritative classification)
- Salary with evidence grades and confidence notes
- Live listings as "company watchlist" (not verified URLs)
- HCL/IJP section corrected for user's actual timeline

### 2. Skill Gap
- Interview topic frequency table from raw JSON (not summaries)
- Self-assessment matrix with priority formula: `P_i = w_i × max(0, T_i - C_i)`
- Tier-wise syllabus (T3 baseline, T2 add, T1 post-join goal)
- AI-SRE competencies with student-sized proofs

### 3. Roadmap
- Mermaid Gantt with phase gates as milestones
- Phase gates with specific pass criteria (not date-based)
- Hour budget in LaTeX: `H = 26 weeks × 17 h = 442 h`
- "What was cut and why" table with replacements

### 4. Execution
- Daily rhythm template with slot codes (D=DSA, L=Lab, T=Theory, W=Writing, A=Apps, O=OSS, M=Mock)
- 26-week day-by-day table with DSA cumulative targets
- Exam floor mode formula: `H_remaining = 442 - 11n`
- Lab tools table with cost/status/evidence grade
- Portfolio projects as one growing system (not unrelated demos)
- Open source: pick ONE project, 2-3 merged PRs target
- Resume template with ATS rules and metrics format
- Application funnel math: `P(≥1 interview) = 1 - (1-p)^n`
- Interview prep table by round type with practice prompts

### 5. Validation
- Weekly scorecard (Green/Amber/Red thresholds)
- Pipeline checkpoints at weeks 12, 18, 22, 26
- Offer decision formula: `Δ_year1 = (F_ext - F_HCL) - C_exit - C_relocation > 0`
- Post-join plan with signal-to-move-on criteria

### 6. Independent Audit
- Method and limits statement
- Evidence grade definitions table
- Salary cross-check table with Grade
- Contradiction register
- Single vs multi-source verdict table
- Interview data quality assessment
- Resume roast synthesis (complaint frequency)
- Staleness log (Item, File says, Current finding)
- Verification log (Checked, How, Result)
- Feasibility assessment for user's specific situation
- Gaps the research did not cover

### 7. Appendix
- Source provenance table (File, Contributes, Treat with care)
- Supersession note: "Earlier files unchanged but superseded by this file"

## Consolidation Workflow

1. **Read all source files fully** — don't rely on summaries
2. **Compute from raw data** — e.g., interview topic frequencies from JSON, not from summary text
3. **Cross-check every decision-critical claim** — web search each salary, free tier, event date
4. **Flag platform changes** — Oracle free tier cut, CNCF graduations, KubeCon dates
5. **Write master document** with evidence grades inline
6. **Save to Obsidian Vault** with INDEX.md navigation
7. **Supersede earlier files** — do not delete, mark superseded in Appendix

## Obsidian Vault Conventions

- Save to: `~/Documents/Obsidian Vault/Hermes/<topic>/`
- Master document: `MASTER_<TOPIC>.md`
- Navigation: `INDEX.md` with relative wikilinks `[[#Section|Label]]`
- LaTeX math: `$...$` inline, `$$...$$` display — never backtick math
- Mermaid diagrams for flowcharts, Gantt, architecture
- Evidence grades inline: `Source says X (Grade)`
- `> [!todo] Do next` callout for immediate actions
- `> [!warning] Kill and pivot triggers` callout
- `> [!danger] Never...` callout for anti-patterns

## File Naming

- Research folder: `<topic>-research/` (e.g., `sre-research/`)
- Master: `MASTER_<TOPIC>_TRANSITION.md`
- JSON data files: `<domain>-data.json` (e.g., `company-tiers-preparation-comparison.json`)
- INDEX.md always present with relative links

## Supersession Rule

Original files remain unchanged but are marked in Appendix:
```
| File | Contributes | Treat with Care |
|------|-------------|-----------------|
| phase1-2-findings.md | Market, IJP, listings | Pay table, IJP timing, GPU labs |
| meta-analysis.md | Stage framework, AI skills | Practitioner validation |
```

Then: "The original files are unchanged. This file supersedes them for decision-making."