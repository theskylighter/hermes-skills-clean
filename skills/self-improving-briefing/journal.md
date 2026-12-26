# Change Journal — Optimizer Agent

Tracks every rule change to the briefing agent (`agent.md`) to avoid regressions and reverted fixes.

---

## Format

```
## Run N — YYYY-MM-DD
- Added rule: [exact rule text appended to agent.md]
- Predicted fix: [what mismatch this prevents]
- Trace evidence: [run_N/link_IDs that motivated this]
- Status: proposed | applied | reverted
```

---

## Run 1 — 2026-11-22
- Added rule: (initial version — no optimizer rules yet)
- Predicted fix: N/A
- Trace evidence: N/A
- Status: applied

---

## Run 2 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 3 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 4 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 5 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 6 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 7 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 8 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 9 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 10 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 11 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 12 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 13 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 14 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 15 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 16 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 17 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 18 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 19 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 20 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 21 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 22 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Run 23 — YYYY-MM-DD
- Added rule: 
- Predicted fix: 
- Trace evidence: 
- Status: proposed

---

## Reverting Rules

If a rule causes regressions (verified on subsequent runs):
1. Append new entry with `Status: reverted`
2. Reference the original run number
3. Add a replacement rule if needed

Example:
```
## Run 15 — 2026-12-01
- Added rule: Ignore all links from source="Reddit" unless subreddit in [r/MachineLearning, r/LocalLLaMA]
- Predicted fix: Reduce false positives from low-signal subreddits
- Trace evidence: run_14 links 8,12,19 (all noise from r/programming)
- Status: reverted (run_16: killed true positive from r/cscareerquestions HSBC thread)
- Replacement: Ignore all links from source="Reddit" unless subreddit in [r/MachineLearning, r/LocalLLaMA, r/cscareerquestions] AND title contains [OA, assessment, drive, package]
```