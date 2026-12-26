# Fast-Track Blitz Overlay (2-3 day prep)

Sits on top of the full guide without replacing it: 7+ days → full guide; 2-3 days → Blitz sections only; night before → cheat sheet only. Section 0b, first thing after At a Glance.

## Learn before Speed
- Split DSA time into LEARN (messy first solve, brute force OK, notes allowed, >5 min fine) then SPEED (no notes, back-to-back, timed). Never schedule speed targets on first contact with a problem.
- End Day 1 with pattern recognition + edge-case ritual (empty, single element, duplicates), not more new problems. Long problems (e.g. multi-source BFS) are LEARN-only, never speed-drilled.

## Pattern decoder (OA meta-skill)
- Teach statement-keyword → pattern mapping (longest/minimum window → sliding window; merge/combine → sort+scan; count/duplicates → hash map; brackets → stack; grid rot/levels → multi-source BFS; rotated search → modified binary search) plus a 30-sec-read / 30-sec-match / code / 60-sec-edge-test tactic.

## Data-driven diagnostic
- Never route on self-reported 1-5 scores. Cold-test one canonical Easy (e.g. Two Sum, no hints): <5 min → automatic; 5-10 → slow coder; 10-15 → unoptimized; 15-30 → needs hints; fail → fundamentals gap. Route time split off the result.
- Route by candidate type: strong-coder/weak-storyteller → majority HR; weak-coder/good-storyteller → majority DSA; balanced-rushed → Blitz as written minus Skim topics.

## Story templates, not memorization
- Stories are internalized via a labeled 60-90 sec skeleton (Setup 10s → Challenge 15s → YOUR Action 20s → Outcome 10s → Value link 15s), with one weak vs one strong worked example and a blank-line fallback ("Let me think of a specific example..."). Say internalize-and-practice, never memorize.

## Confidence thermometer
- Close each Blitz day with green/yellow/red benchmarks stating what is EXPECTED to still be weak (notes still needed, robotic delivery = normal Day 1-2) plus the exact triage if red (no new problems, re-solve slowest two, keep HR/values as-is). Calibrates progress anxiety with permission, not just rules.

## Night-before ritual (not studying)
- Hard stop ~5 PM; one cheat-sheet skim (no coding), one story + one values scenario, then zero prep and 8 hrs sleep. Warn that opening the sheet and panic-cramming a forgotten topic destroys recall.

## Contingencies as exact scripts
- Write freeze/unknown-topic/slow-code contingencies as verbatim say-this lines with a when-to-deploy trigger and a physical anchor (re-read the problem title), and have the candidate rehearse them until automatic — one-liners are forgotten under panic.

## CS triage justification + study pattern
- Rank CS topics by company-specific frequency (e.g. HSBC TR leans OOP + DBMS/SQL + OS-threads + CN-basics; CN deep internals and BCNF proofs are rare). Justify each topic choice with the frequency source, not just "high frequency."
- For each CS topic, give a 60-min study pattern: 10 min definition + mnemonic → 30 min 2-3 real code/query examples aloud → 20 min practice Q. This tells the candidate HOW to deep-dive, not just WHAT to study.
- Route by project strength: strong project portfolio → less DSA cramming, more tech interview storytelling; weak projects → full DSA grind with minimum viable HR.
