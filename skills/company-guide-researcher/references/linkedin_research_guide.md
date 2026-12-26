# LinkedIn Research Guide for Interview Experience Extraction

LinkedIn is a rich but unstructured source of interview experiences. Unlike GFG (curated, structured) or LeakCode (compact), LinkedIn posts contain detailed narratives, exact questions asked, hiring manager perspectives, and insider process information.

## Why LinkedIn?

- **Volume:** Thousands of candidates post daily about interviews at specific companies
- **Depth:** Full stories with multiple rounds, exact questions, panel composition
- **Freshness:** Real-time updates (unlike PDF handbooks that are 6-12 months stale)
- **Hiring Manager Insights:** Recruiters and hiring managers share what they look for
- **Compensation:** Salary/CTC discussions in comments

## Search Queries (run in parallel)

Use `web_search` with these query patterns:

```
LinkedIn posts "[Company Name] interview experience" software engineer
LinkedIn "[Company Name] interview questions" campus placement
LinkedIn "[Company Name] hiring process" 2025 2026
LinkedIn "[Company Name] technical interview" coding round
LinkedIn "[Company Name] HR interview" behavioral questions
LinkedIn "[Company Name] SDE interview" trainee associate
LinkedIn "[Company Name] aptitude test" online assessment
```

Also search for company-specific hashtags:
```
"#[CompanyName]Interview" OR "#[CompanyName]Hiring"
"#[CompanyName]Placement" OR "#[CompanyName]Placement2026"
```

## Extraction Strategy

### Direct web_search hits

For each search result, extract:
1. **Round structure** (number of rounds, OA + tech + HR pattern)
2. **Exact questions** (verbatim when possible)
3. **Topics covered** (per round)
4. **Difficulty level** (Easy/Medium/Hard)
5. **Timeline** (how many days between rounds)
6. **Selection ratio** (if mentioned)
7. **Preparation tips** (what worked for successful candidates)
8. **Compensation mentioned** (CTC, base, bonus, stocks)

### Content structure patterns

Most LinkedIn interview posts follow this structure:

```
"I just completed my [Company] interview process — here's what to expect"
- Round 1: Online Assessment (Platform: CoCubes/HackerRank/etc.)
  - 3 coding questions (Easy/Medium/Hard)
  - Topics: Arrays, DP, Trees
- Round 2: Technical Interview (45 min)
  - OOP questions: encapsulation, inheritance
  - DSA: longest substring without repeating chars
  - SQL: second highest salary
- Round 3: HR Interview (20 min)
  - Tell me about yourself
  - Why [Company]?
  - Salary negotiation tips

✅ Result: Selected! Package: ₹X LPA
```

Extract this structure into structured JSON.

### Comment section mining

LinkedIn comments often contain:
- Follow-up questions from other candidates
- Responses from employees/hiring managers
- Alternative perspectives on same process
- Timeline corrections ("actually they added a new round in 2026")
- Salary benchmarking discussions

Use `web_extract` on individual post URLs to get comments.

## Cross-Verification Rules

| Source | Trust Level | Use For |
|--------|-------------|---------|
| LinkedIn post (detailed, verifiable) | High | Primary question source |
| LinkedIn post (vague, no specifics) | Low | Process outline only |
| LinkedIn comment from employee | Medium | Confirmation/correction |
| Cross-posted on GFG + LinkedIn | Verified | Definitive |

## Deduplication Strategy

1. Extract question text from LinkedIn post
2. Search GFG for same question — if exists, merge sources
3. If LinkedIn has unique details (panel composition, exact timing), preserve those
4. If question appears in multiple LinkedIn posts with different answers, flag as "needs verification"

## Phase 2 sa-4 Output Format

```json
{
  "linkedin_research": {
    "searches_conducted": 8,
    "posts_found": 23,
    "posts_analyzed": 15,
    "unique_questions_extracted": 47,
    "rounds_verified": [
      {
        "round": 1,
        "type": "OA",
        "platform": "CoCubes",
        "questions": [
          {
            "text": "Find the longest substring without repeating characters",
            "topic": "Sliding Window",
            "difficulty": "Medium",
            "sources": ["linkedin_post_url_1", "linkedin_post_url_2"]
          }
        ]
      }
    ],
    "compensation_reports": [
      {
        "role": "SDE Trainee",
        "ctc": "9.5 LPA",
        "base": "7 LPA",
        "location": "Pune",
        "source": "linkedin_post_url"
      }
    ],
    "process_insights": [
      {
        "insight": "They added a new system design round in 2026",
        "source": "linkedin_post_url",
        "confidence": "high"
      }
    ],
    "hiring_manager_quotes": [
      {
        "quote": "We look for problem-solving approach, not just correct answers",
        "source": "linkedin_post_url"
      }
    ]
  }
}
```

## Tools & Techniques

### web_search operators for LinkedIn

```
LinkedIn "company interview" 2025 2026
LinkedIn "[company] interview" campus placement
LinkedIn "[company] hiring" software engineer
site:linkedin.com/posts "[company] interview"
site:linkedin.com "[company] interview experience"
```

### web_extract for individual posts

Use `web_extract` on:
- Full post URLs from search results
- Profile URLs of frequent posters (interview prep coaches, HR consultants)
- Company career pages (sometimes they share candidate stories)

## Integration with Document Architecture

LinkedIn-sourced content feeds into:

| Section | How |
|---------|-----|
| Sec 4: Round-by-Round | Verify round structure, add LinkedIn-specific details |
| Sec 5: Core CS | Add questions unique to LinkedIn |
| Sec 6: DSA | Merge LinkedIn question reports with GFG/LeetCode |
| Sec 9: HR | Add behavioral questions from LinkedIn narratives |
| Sec 10: Company Research | Add compensation reports, hiring manager quotes |
| Sec 13: Interview Day Playbook | Add timeline and logistics from LinkedIn |

## Pitfalls to Avoid

1. **Selection bias:** Successful candidates post more than failed ones — adjust expectations
2. **Recency bias:** Old posts may describe outdated processes — prioritize 2025-2026
3. **Fake posts:** Some are engagement bait or clickbait — verify with other sources
4. **Vague posts:** "I got an offer! AMA!" with no details — skip
5. **Coach spam:** Interview prep coaches post generalized content — deprioritize vs. real candidates

## Ethics & Privacy

- Only extract publicly shared information
- Do not scrape private profiles or connection-only content
- Respect LinkedIn's terms of service
- Cross-verify with at least one other source before including in final guide

### Mandatory De-identification (do not skip)

LinkedIn posts are attached to real names and photos, unlike anonymous Glassdoor/GFG posts. A post being public does not mean its author consented to being named in a redistributed PDF studied by strangers. Before any claim from a LinkedIn source enters guide prose:

- Strip the person's name and profile handle. Never write "As [Full Name] described on LinkedIn..."
- Attribute by role and recency instead: "a 2026 SDE Intern candidate reported...", "per a public LinkedIn post from an engineer on the interview panel..."
- The `hiring_manager_quotes` field in the output JSON (below) may retain the source URL for the team's own verification, but that URL and any name must never surface in the final guide's visible text.
- This rule applies even to flattering or neutral mentions — the point is not reputational protection from criticism, it's not exposing a private individual's personal story at scale without their say.