# X/Twitter Research Guide for Interview Experience Extraction

X (formerly Twitter) is a surprisingly rich source of interview intelligence. Engineers, hiring managers, and recruiters share detailed threads about their interviewing experiences, what they look for, and company-specific process details.

## Why X?

- **Real-time:** More recent than LinkedIn posts (posts within hours/days of interview)
- **Hiring manager direct access:** Engineers who sit on interview panels share unfiltered takes
- **Thread culture:** Detailed 10-20 tweet threads breaking down entire interview processes
- **Engagement:** Reply threads often contain follow-up clarifications
- **Campus-specific:** Many Indian engineering students share placement experiences on X

## Search Queries (run in parallel)

```
X "[Company Name] interview" campus placement
"[Company Name] interview experience" thread
"[Company Name] OA" online assessment
"[Company Name] technical interview" questions asked
"[Company Name] HR interview" round
"[Company Name] hiring" 2025 2026
site:x.com "[Company Name] interview"
site:twitter.com "[Company Name] placement"
```

Also search for interview prep accounts and hiring managers:
```
"@handle" interview tips hiring manager
"[Company] hiring" process 2025
interview experience thread [Company]
"just had my [Company] interview"
"[Company] rejection" interview round
```

## Extraction Strategy

### Web search hits

For each result, extract:
1. **Full thread content** — use `web_extract` on the thread URL
2. **Round-by-round breakdown** (most X threads structure this way)
3. **Exact questions asked** — often quoted verbatim
4. **Panel composition** — "2 senior engineers + 1 HR"
5. **Difficulty assessment** — "Q1 was LeetCode Medium, Q2 was Hard"
6. **Preparation that worked** — "Grind 75 saved me"
7. **Preparation that didn't** — "I focused too much on Hard DP, they asked SQL"
8. **Timeline** — "OA on Monday, Tech on Thursday, results Friday"

### Reply thread mining

Replies to interview experience posts often contain:
- Other candidates sharing their same/different experience
- Hiring managers chiming in with corrections
- Follow-up questions from job seekers
- Salary/CTC discussions
- Timeline updates

### Key accounts to monitor

| Account Type | What They Share | Example Searches |
|--------------|-----------------|------------------|
| Interview prep coaches | Common patterns, tips | "interview prep" "Amazon" |
| Hiring managers | What they look for | "hiring manager" "Google" |
| Recent candidates | Fresh interview details | "just interviewed at" |
| Company employees | Internal perspective | "at [Company] we" |

## Output JSON Template

```json
{
  "x_research": {
    "searches_conducted": 8,
    "threads_found": 15,
    "threads_analyzed": 10,
    "unique_questions_extracted": 32,
    "hiring_manager_insights": [
      {
        "insight": "We care more about how you approach the problem than the final answer",
        "author": "@seniorengineer",
        "source_url": "https://x.com/...",
        "role": "Senior SDE at Company"
      }
    ],
    "selection_patterns": [
      {
        "pattern": "Candidates who explain before coding get 10+ min extra",
        "source": "https://x.com/...",
        "confidence": "high"
      }
    ],
    "rejection_patterns": [
      {
        "pattern": "Can't explain your own code = instant rejection",
        "source": "https://x.com/...",
        "frequency": "mentioned 5 times"
      }
    ],
    "compensation_reports": [
      {
        "role": "SDE Trainee",
        "ctc": "8.5 LPA",
        "source": "https://x.com/..."
      }
    ],
    "process_updates": [
      {
        "update": "Added a 4th round (Managerial) in 2026",
        "source": "https://x.com/...",
        "confidence": "high"
      }
    ]
  }
}
```

## Cross-Verification Rules

| Source | Trust Level | Use For |
|--------|-------------|---------|
| Detailed thread (10+ tweets) | High | Primary process source |
| Single tweet claim | Low | Needs corroboration |
| Verified account (company employee) | High | Direct insight |
| Anonymous account | Medium | Use with other sources |
| Prep coach (generalized advice) | Low | Patterns only |

## Integration with Document Architecture

| Section | How X Content Feeds In |
|---------|----------------------|
| Sec 4: Round-by-Round | Verify timeline, add process details from fresh threads |
| Sec 10: Deep Insights | Selection/rejection patterns, hiring manager mindset |
| Sec 14: Interview Day | Day-of logistics, timeline expectations |
| Sec 17: Rapid Revision | Quick tips from threads |

## Pitfalls

1. **Recency bias:** Prioritize posts from 2025-2026 (process changes fast)
2. **Bravado:** Some candidates exaggerate ("I solved Hard in 5 min") — trust specifics over claims
3. **Generalization:** One person's experience may not be the standard process
4. **Deleted posts:** X posts get deleted; archive important ones
5. **Follow-up threads:** Always check the full thread — important details often in tweet 8/15

## Ethics

- Only use public posts
- No scraping of protected accounts
- Respect X/Twitter ToS
- Verify with at least one other source before including in final guide

### Mandatory De-identification (do not skip)

Same rule as the LinkedIn guide: handles and display names never appear in final guide prose, even when the account is verified or the post is flattering. The JSON schema above stores `"author": "@handle"` for the team's internal verification trail only — when a claim from that atom reaches the actual guide, it's rewritten as "a senior engineer at [Company], per a public X post" or similar. A public post is not a blanket license to attach someone's identity to a document built for mass redistribution.