# Deep Intuitive Insights — Section 10 Guide

This is the section that separates a generic prep guide from a *real* one. It captures the **unwritten rules** of interviewing at this specific company — what actually gets people selected or rejected, beyond what's in the official job description.

## What Goes Here

### Module-to-Pipeline Correspondence (how this section is built)

The structural rule itself lives in the skill's SKILL.md as ordering principle 0. What matters *here* is the failure modes that rule exists to prevent, because each one shipped a broken guide before being caught:

- **A topic bank that matches no round.** Standalone "DSA Question Bank" and "SQL & Core CS" files sat after the HR module in a real guide, so the candidate could not tell which round a topic served, and read HR prep before the coding content that feeds the coding round. Fold each bank into the round that uses it as numbered sections behind a "Part 1 / Part 2" divider, and delete the standalone file.
- **A trailing index.** The index/playbook module was authored last and shipped last, so a candidate opened a 40-page document with no map. Build and ship the index first; when a guide is restructured, the index moves to the front.
- **A round with no module.** The highest-leverage stage in one guide (an on-campus repo-debugging round: codebase + spec + failing tests, 8-10 hidden cases, all must pass, no AI) had no module of its own — it was a section inside the OA module. A stage that decides selection gets its own module, its own drill, and its own slot in the action plan.

### Verified Failure Modes (read before writing this section)

**Failure mode 1 — a pipeline stage exists that no prep source covers.** The IBM ISDL guide initially shipped a 2-stage pipeline ("Coding Assessment -> Interview") built from the official college notice plus established GFG pages. A late-2026 candidate report then revealed a stage no prep source mentioned: an on-campus **repo-debugging** round (given a codebase + technical spec + failing tests, 8-10 hidden test cases, ALL must pass, no AI allowed). The guide was silently wrong on a high-stakes item. **Mitigation:** before locking the pipeline, run an explicit "current cycle, firsthand" search (Reddit + LinkedIn, current year) and treat the pipeline table as provisional until a source dated inside the drive year confirms it. When you do find such a stage, give it its own practice section with a concrete drill — it is usually the highest-leverage content in the whole guide.

**Failure mode 2 — the company runs several bands and you prepared for the wrong one.** IBM alone had 4.5 LPA ASE, 7 LPA Application Developer, ~11 LPA ISDL Software Engineer, ~17-18 LPA ISL bands, plus CIC "Associate Developer - AI/ML" and a Doctorate-only Lucknow band. Public prep material mixes them without warning. Always build a **band-disambiguation table** as the guide's first section, and name the sub-profile the candidate is targeting.

**Failure mode 3 — a number stated as fact that is only a range.** Compensation per candidate, OA question counts, time limits and CGPA cutoffs all vary by cycle and by college notice. State the range, name the cycle each value came from, and give the candidate an explicit "what to ask" line. Saying "11 LPA" where the truth is "10.75 / 11 / 12.25 / 17 LPA depending on requisition" teaches the wrong thing and can cost a candidate leverage.

**Failure mode 4 — a "gaming the system" insight that is actually a scam.** IBM has a "Job Requisition for Executive Referrals only" listing. The correct guidance is: ask your placement cell which requisition your drive maps to, and **never pay for a referral**. Do not let a source's referral link into the guide's action steps.

**Failure mode 5 — a rewrite script silently truncates a module.** Reordering modules by string surgery (`t[:idx] + new + t[idx:]` on a `## Next Module` heading) is dangerous: if that heading appears mid-file, everything after it is deleted. In the IBM job this destroyed a 20K-char pipeline section from Module 02, and the old source file had already been deleted, so it could only be recovered from a live Python variable. **Mitigation:** before any bulk rewrite, (a) assert on the count of the anchor string and require exactly one occurrence, (b) never delete a source file until the rebuilt output is verified to contain every original section heading, and (c) keep the original module text in a long-lived variable so a rebuild is possible.

**Failure mode 6 — a merge drops a module's H1 title block.** When splitting a file into sections and re-joining, the title block is often `parts[0]`, and slicing from `parts[1]` silently drops it. The PDF then starts mid-document with no title. **Mitigation:** after every restructure, assert exactly one `^# ` H1 per module and that each PDF's page 1 contains the expected title string. Also assert every `§N` cross-reference resolves to a section that exists in the target module, and that no reference points at a deleted filename. `scripts/audit_modules.py` performs all of these checks.

### 1. Selection Patterns

Extract from interview experience posts (LinkedIn, GFG, X, LeakCode):

- "I got rejected after Round 1 because I couldn't optimize my solution in time"
- "They rejected me for not knowing OS basics, even though my DSA was strong"
- "I got selected because I asked the right clarifying questions, not because I coded the fastest"

**Pattern analysis:**
- Are candidates consistently rejected at the same round?
- Is there a dealbreaker topic (e.g., SQL joins, OOP design patterns)?
- Do selected candidates share a common trait?

### 2. Rejection Autopsies

More valuable than success stories. Mine rejection narratives:

| Round | Common Failure Mode | What the panel was *really* testing |
|-------|---------------------|------------------------------------|
| OA | Timeout on Q3 | Whether you can prioritize and pick the right battles |
| Tech 1 | Can't explain time complexity | Whether you understand *what* you wrote |
| Tech 2 | No questions for interviewer | Whether you're curious or just interviewing |
| HR | Vague "Why [Company]?" | Whether you did any research at all |

### 3. Hiring Manager Psychology

What are they optimizing for?

**Look for:**
- "We rejected candidates who gave perfect answers but couldn't handle ambiguity"
- "We select for learning speed over existing knowledge"
- "Communication skills matter more than coding speed"

**Sources:**
- LinkedIn posts from engineers at the company
- X/Twitter threads by hiring managers
- Glassdoor interview reviews (detailed ones)

### 4. The "X-Factor" Topics

Topics that aren't in the syllabus but keep coming up:

Example for HSBC:
- SQL window functions (always asked, rarely in GFG guides)
- Basic cloud concepts (AWS vs Azure — they use Azure)
- Agile/Scrum familiarity (they follow SAFe)

These are the topics that separate Tier 1 from Tier 2 candidates.

### 5. Verified Insider Quotes

Real quotes from panelists/candidates:

> "The HR round is where most candidates lose it. They ask salary expectations and candidates give vague answers. Be specific, know the CTC structure."

— LinkedIn post by HSBC panelist, 2025

## Section 10 Output Format

```markdown
## 10. Deep Intuitive Insights — What Actually Gets You Selected

### 10.1 Selection Patterns (This Company)

| Pattern | Frequency | Source |
|---------|-----------|--------|
| Strong DSA + weak SQL = rejection | 70% of rejections | 12 LinkedIn posts |
| Asked clarifying questions → passed even with incomplete solution | 40% of selections | 8 candidate reports |

### 10.2 Rejection Autopsies

**Round 1 (OA):**
- Most fail on Q3 (Hard) — they spend too much time on Q1
- Fix: Skip to Q2 first, come back to Q1

**Round 2 (Technical):**
- Most fail on "explain your approach" — they code fast but can't articulate
- Fix: Practice explaining out loud while solving

### 10.3 Hiring Manager Mindset

This company values:
1. [Trait 1] over [Trait 2] — evidence: "quote"
2. [Trait 3] — evidence: "quote"

### 10.4 Hidden X-Factor Topics

Topics not in the standard syllabus but asked frequently:
- [Topic 1] — 60% of candidates report being asked
- [Topic 2] — 40% of candidates report being asked

### 10.5 What NOT to Do

| Mistake | Why It Kills You | Source |
|---------|------------------|--------|
| "I don't know SQL" to an SQL-heavy company | Immediate rejection | 3 rejection posts |
| Memorized answers to HR questions | Panel spots it instantly | Panelist quote |
| No questions at end of interview | Shows lack of interest | 5 rejection posts |

### 10.6 The 1% Edge

The small things that push a "maybe" to a "yes":
- [Specific tip from selected candidate]
- [Specific tip from insider]
```

## Integration with Other Sections

| Source | Feeds Into |
|--------|------------|
| LinkedIn rejection narratives | Section 10.2, 10.5 |
| Hiring manager X threads | Section 10.3, 10.6 |
| GFG interview experiences | Section 10.1, 10.4 |
| Glassdoor detailed reviews | Section 10.2, 10.3 |
| LeakCode candidate reports | Section 10.1 |

## Why This Section Matters

A candidate who studies Section 5-9 will score 60-70%.
A candidate who ALSO studies Section 10 will score 85-90%.

This is where you learn what the panel is *actually* optimizing for — not what the job description says.