# Evidence Grading System

Standardized grading for research claims used in independent audits and master documents.

## Grade Definitions

| Grade | Meaning | When to Use |
|-------|---------|-------------|
| **A** | Primary page or API read in this audit, and it supports the statement | You fetched the page/API on audit date and it confirms the claim |
| **B** | Two or more independent sources agree | Cross-verified across independent origins (e.g., OwnYourCareer + InterviewStack + Levels.fyi) |
| **C** | One plausible source | Single credible source but not cross-verified |
| **D** | Anecdote, aggregator, or search summary only | Forum post, blog roundup, search snippet, LinkedIn thought-leader post |
| **X** | Contradicted or shown wrong | Audit found direct evidence against the claim |
| **U** | Not checked | Claim not verified in this audit |

## Critical Rules

1. **Grade A on a publisher's estimate confirms *what it says*, not that it is true.** OwnYourCareer saying "Junior SRE ₹12-22 LPA" gets Grade A for *what OYC says*, not for market truth.

2. **Grade B requires independence.** Two blogs citing the same primary source = still Grade C. Need independent methodologies (e.g., survey + job board scrape + government data).

3. **Grade X supersedes all.** If audit finds contradiction, the claim is X regardless of original grade.

4. **Grade U is not neutral.** "Not checked" means "do not rely on this for decisions."

5. **Evidence grades apply to specific claims, not whole sources.** A source can have A claims and X claims.

## Required Tables in Master Documents

### Contradiction Register
| # | Contradiction | Resolution Used |
|---|---------------|-----------------|
| 1 | IJP "at Month 10" vs 18-month minimum | IJP no earlier than ~Jan 2029 |
| 2 | Employed at HCL vs 8th semester | Confirmed: joins mid-2027 |

### Salary Cross-Check
| Claim | File | Finding | Grade |
|-------|------|---------|-------|
| Junior AI-SRE ₹10-20 | phase1-2 | No direct source; MLOps entry says 8-15 | C |
| FDE entry ₹18-28 | phase1-2 | Cited OwnYourCareer page 404 | U |

### Single vs Multi-Source Verdict
| Claim | Sources | Verdict |
|-------|---------|---------|
| Linux and networking are core | Interview accounts, tier syllabi, meta-analysis | B, strong |
| AI-SRE "thinnest supply, highest premium" | OwnYourCareer only | C |

### Staleness Log
| Item | File Says | Current Finding |
|------|-----------|-----------------|
| Oracle free A1 | 4 instances, 24 GB | 2 OCPUs, 12 GB (cut June 2026) |
| Kyverno | Incubating | Graduated March 2026 |

## Usage in Master Document

- Every claim in sections 1-5 gets an inline evidence grade: `OwnYourCareer says ₹12-22 LPA (C)`
- Section 6 (Independent Audit) contains the full tables above
- Claims graded X or U are explicitly called out in Decision Summary
- Re-check any Grade C or D figure before it drives a decision