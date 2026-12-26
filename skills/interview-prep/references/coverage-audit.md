---
topic: coverage auditing methodology for interview prep
---

# Coverage Auditing Methodology

## When to use

When the user asks: "Verify that the interview prep covers all probable questions" or "Check if we missed anything."

## Procedure

### 1. Map resume sections to question categories

Every resume section gets a question category:
- **Openers:** "Tell me about yourself," "Walk me through your resume," "Why should we hire you?", "Why this job/company?"
- **Education:** "Why this college?", "Why this major?", "CGPA explanation," "Relevant coursework," "Strongest subjects"
- **Experience:** Every bullet point becomes 2-5 probable questions
- **Each Project:** 3-level tree (L1: 7-10 Qs, L2: 5-8 Qs, L3: 4-6 Qs)
- **Each Technical Skill:** 1-3 fundamental questions per skill listed
- **Achievements:** "Tell me about your [CTF/award/achievement] in detail"
- **Extracurriculars:** "What did you do as [role]?", "How many events/participants?"
- **Behavioral/HR:** Standard questions (strengths, weaknesses, conflict, failure, 5 years, salary)
- **DSA/Coding:** Strategy questions, contest explanation, approach to new problems

### 2. Assign probability tiers

- **P0 (85-99%):** Universal openers, project deep-dive (whichever project they pick), "did you copy" test, "what would you improve"
- **P1 (50-70%):** "Hardest part/bug," "biggest accomplishment," behavioral questions (conflict, failure, strengths, weaknesses), CS fundamentals in project context
- **P2 (20-40%):** Specific technical deep-dives, scaling questions, "why this company," "most challenging decision," extracurricular details

### 3. Cross-reference sources

- **Offline:** Existing interview pattern files in the vault (INTERVIEW_PATTERNS.md, PROJECT_FAQ.md, REDDIT interview stories, CASE_STUDIES.md)
- **Online:** Web searches for role-specific questions (e.g., "LangGraph interview questions," "RAG interview questions," "MERN stack interview questions"). Use 3-5 searches per major technology.

### 4. Produce coverage matrix

Format: table with columns [Section, Question, Probability, Status (Covered/Partial/Missing), Location in prep doc]

### 5. Identify critical gaps

Critical gaps = P0 or P1 questions that are NOT covered. These are the ones to prioritize in gap closure.

## Output format

```
| Section | Questions | Covered | Missing | Coverage % |
|---------|-----------|---------|---------|------------|
| Openers | 4 | 0 | 4 | 0% |
| Education | 5 | 0 | 5 | 0% |
| Project 1 | 21 | 18 | 3 | 86% |
| ... | ... | ... | ... | ... |
| TOTAL | 133 | 64 | 69 | 48% |

Critical gaps (P0/P1, not covered):
1. "Tell me about yourself" — 99% — NOT COVERED
2. ...
```

## Probability sources

- **INTERVIEW_PATTERNS.md** (if in vault): Universal interview structure, project deep-dive patterns, behavioral patterns
- **mForMoriarty's 100+ interviews:** Confirms "did you copy" test, project-from-resume deep-dive, Two Sum as opener
- **Parvin Singh:** Confirms project presentation approach, impact metrics, telemetry/logging questions
- **Adil Shamim (100+ AI interviews):** Confirms "eval framework or vibes-based" question, "what would you do differently," "describe a failure"
- **Web searches:** Confirm role-specific question trends (e.g., 66 RAG questions, 100 React questions, 120 Node.js questions)
