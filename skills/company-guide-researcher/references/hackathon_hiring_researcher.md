---
title: Hackathon Hiring Researcher — A sub-skill of company-guide-researcher
purpose: Build a targeted prep/strategy guide for hackathon-NATIVE campus hiring (e.g. HCLTech AMPlified AI Challenge, Adobe University Hackathon, Flipkart GRiD, HackOn with Amazon, Smart India Hackathon). Adapts the company-guide-researcher pipeline (Phase 0–3 fan-out, claim-scoring, modular synthesis, PDF delivery) to the three things that make hackathon hiring structurally different: multi-stage token/scoring accumulation, the team round (and the solo→team transition), and demo-day/judge psychology.
---

> **Use when:** A company's campus hiring pipeline is hackathon-native — the selection round itself *is* a hackathon (solo challenge + team prototype + demo/pitch day + hiring-funnel follow-up) rather than a classic OA + tech interview. The trigger is a JD that lists hackathons as an evaluation/selection mechanism (not just a "nice-to-have") and an attached or referenced campus hackathon with a live leaderboard.
>
> **Behavior:** Runs the same Phase 0 (Pipeline Discovery) → Phase 2 (parallel research fan-out) → Phase 3 (modular synthesis) loop as `company-guide-researcher`, but with three hackathon-specific research streams and three hackathon-specific module types. Always checks whether the hackathon is a genuine **hiring funnel** (player card reviewed by hiring at a tier threshold; offers/PPOs handed out) versus a brand event with prizes only — only the former gets the full hiring-guide treatment.

# Hackathon Hiring Researcher — Sub-skill plan

## 1. Why a hackathon sub-skill is needed — Agentic AI Lens

The hackathon is explicitly an **Agentic AI** challenge (leveraging HCLTech's AI Force 2.0 ecosystem: multi-agent workflows, autonomous reasoning, tool use, RAG, guardrails, and enterprise governance). A generic machine learning or standard DSA guide fails here because:

1. **Autonomous reasoning & tool orchestration over static prediction.** The build round requires multi-agent coordination (e.g. planner agent, executor agent, critic/refinement agent) rather than just training an isolated classification model.
2. **Deterministic guardrails & RAG grounding.** Enterprise platforms like HCLTech AI Force demand strict responsible AI, hallucination checks, and context grounding, not just raw LLM output.
3. **Demo-day agent autonomy showcase.** Judges evaluate how well the agent recovers from failures, uses external tools dynamically, and executes complex multi-step workflows live without human intervention.

## 2. What the sub-skill requires — the planning skeleton

### Phases (mirrors base skill, re-scoped for hackathons)

| Phase | Name | Time | Output | Hack note |
|---|---|---|---|---|
| **P0** | Pipeline Discovery — hackathon shape | 15 min | JSON: rounds, scoring model, team model, hiring funnel, CTC linkage | "hackathon-native" means the *assessment IS the event* |
| **P0.5** | Verify the EXACT edition + band | 15 min | The precise season/edition + what tier links to hiring | AMPlified Season 1 vs 2 vs 3; Legend-tier player card = hiring signal |
| **P1** | Judging criteria + problem statements | 30 min | Rubric weights, problem-statement archive, team-size rules | Read the rubric BEFORE the problem statement |
| **P2** | Winning/losing patterns (5 parallel sa) | 60 min | 5 flat JSON outputs | sa-W (winning moves), sa-L (losing mistakes), sa-T (tech stacks), sa-D (demo+pitch), sa-H (hiring outcomes) |
| **P2.5** | Company-specific hack depth | 30 min | HCLTech-specific scoring/team/rubric/candidates | AMPlified internals |
| **P3** | Modular synthesis + PDF | 30 min | md+pdf per module | Same audit/PDF rules as base skill |

### The 5 parallel research streams in Phase 2 (why these five, not the base skill's eight)

The base skill runs sa-0..sa-7. A hackathon sub-skill condenses to five streams because team-formation, demo-day, and hiring-outcome data are hackathon-specific and must be fanned out hard:

- **sa-W — Winning-moves mining.** Across Indian hackathons (SIH, AMPlified, Adobe U, Flipkart GRiD, Code for Good, college jams). Goal: the recurring *behaviors* that separate winners — not project ideas (which are event-specific) but *process moves*: scope-ruthlessly, end-to-end-before-depth, demo-rehearsal, hard checkpoint at 50%, lock-code-before-submit. Sources: thita.ai strategy guide, AngelHack repeat-winner tips, zaidsayyed SIH playbook, sirtbhopal comparison table, scrumb "why projects fail."

- **sa-L — Losing-pattern autopsies.** The single most actionable part of any hackathon guide (cf. the base skill's Section 10 rejection autopsies). Goal: the *mechanisms* of failure — decision-paralysis at hour 0 (stack debate), scope-creep past the halfway mark, integration-at-the-end, velocity drift on a critical-path task with no commits, demo-link-on-a-free-host-that-sleeps. Sources: scrumb failure taxonomy, thita.ai mistakes list, zaidsayyed "80% eliminated before a line of code."

- **sa-T — Tech-stack / AI-tool stack.** What actually shipped in winning entries, with language/framework counts so the user can pick a *rehearsed* stack pre-event (never learn at the event — AngelHack + sirtbhopal + scrumb all flag this). Goal: a vetted "stack checklist" — frameworks you have run end-to-end before handoff.

- **sa-D — Demo + pitch + judge-Q&A.** The scored lens. Goal: judge question taxonomy ("why this over X?", "what happens at scale?", "what did YOU build?", "what broke?", "two more weeks"), demo-defensive rules (mock external services, cache responses, screenshots as fallback, lock code 4h before submit), and the presentation structure that works for a mixed judge room. Sources: thita.ai judge-Q table, AngelHack demo tips.

- **sa-H — Hiring-funnel outcomes.** The bridge from "won a prize" to "got the offer." Goal: for each company's hackathon, (a) what score/tier triggers hiring visibility (e.g. AMPlified Legend-tier player card → reviewed by HCLTech hiring), (b) the post-event loop (timed coding round + interview loop, per thita.ai), (c) whether non-winners can still convert. Sources: company career pages, candidate LinkedIn debriefs, Glassdoor.

### Phase 1 output: judge the hackathon's *structure*, not its surface

A "hackathon-native" hiring pipeline always has these four shape-questions. P0/P0.5 exist to answer them precisely:

1. **Is it a hiring funnel or a brand event?** (Prizes-only → brand event; tier-threshold player card → hiring funnel.)
2. **Is scoring cumulative or per-round?** (Per-round: each round is an independent cutoff. Cumulative: earlier-round tokens feed the final total — the HCLTech trap.)
3. **Is the scoring gate (solo) or build (team) weighted first for the shortlist?** (AMPlified: Top 25 = Round 2 scores only; final winners = R1+R2+Pitch. Two different shortlists.)
4. **What band/tier links to the job offer and at what CTC?** (AMPlified: Legend tier → hiring visibility; AMP program: Ascend ₹4.5 LPA → Momentum ₹6 → Polaris ₹10 via "hackathons or technical tests.")

### Module architecture (the output set)

The base skill ships `Module 01 Index → Module 02 Company & Pipeline → per-round modules`. The hackathon sub-skill re-uses that ordering principle (index first, modules in pipeline order) but the *modules* are hackathon-shaped:

- **Module 01 — Hackathon Index & Playbook.** The entry point. Module table (which file for which round), the N-day conduct playbook (Day-0 prep → Round-1 gate → team-formation window → build → demo-day), sleep/planning checkpoints.
- **Module 02 — Company Fit + Hackathon-Hiring Pipeline.** Company snapshot, the hackathon's *actual* role/CTC linkage (Ascend→Momentum→Polaris at HCLTech), eligibility + partner-college gate, and the scoring model table (cumulative? per-round? shortlist = which round?).
- **Module 03 — Round 1 / Gate (solo challenge).** The "get past the door" round. For AMPlified: AI/ML challenge scored out of 100 on HackerEarth, proctored, webcam-on. Prep = the DSA gate + the ML/AI problem types the challenge actually draws on. (If there's no coding gate, this module becomes "Round 1 = Idea Generation & Scoping" and folds winning-moves #1–#3 in.)
- **Module 04 — Round 2 (team prototype build).** The highest-leverage module. Team formation, role-coverage table (builder-core/surface, integrator, storyteller), architecture-before-deep rule, the 50% hard checkpoint, integration-every-day discipline, stack checklist.
- **Module 05 — Demo Day / Pitch / Hiring Funnel.** Demo-defensive playbook (lock code 4h out, mock externals, screenshots as fallback), judge-Q&A scriptbank (the 5 canned questions + answer templates), the player-card → hiring pipeline, and the post-event loop (coding round + interviews).
- **Module 06 — Deep Insights (winning vs losing patterns).** The Section-10 equivalent. The winning/losing tables, with a confidence band per pattern (the pattern engine applies, but recency-weighting flips for hackathons — a 2023 winning move may be extinct by 2026 when everyone copies it).

Per-round cheat sheets ship inside each module; a cross-module rapid-revision sheet is optional in Module 01.

### Answer formats — what gets re-used vs re-built

| Base-skill format | Hackathon reuse? | Hackathon-adapted shape |
|---|---|---|
| 12-step DSA walkthrough | Reused verbatim | Only for the **Round 1 coding gate** (HCLTech: AI/ML challenge). |
| 9-part Core CS | Reused | Only for the gate round's CS fundamentals (if asked). |
| 6-part HR behavioral | Discarded | Replaced by **STAR-for-hackathons**: Situation (the failed demo) → Task (what you were building) → Action (specific fix you shipped) → Result (did the demo run) → Learning (prevention checklist). Framed as "my hackathon post-mortem." |
| Deep-insight table | Reused | Same claim-atom → scorer pipeline, but valence = `winning-move` / `losing-mistake` / `hiring-outcome` instead of `selection-signal`/`rejection-signal`. |

A new format the base skill has no analogue for: **the demo-day spoken script** (candidate's actual demo narration + judge Q&A) and **the team-formation post-mortem** (who owned what, what broke at integration, what you'd re-divvy).

### Special hackathon pitfalls (these are the bugs that sink teams and that a generic guide misses)

1. **Cumulative-scoring trap.** Don't treat early rounds as "practice." At AMPlified, Round 1 tokens count toward the *final winner* even though they don't count toward the Top-25 shortlist. A Round-2 win can't save you if Round 1 scored zero. → *Treat every round as a scored component of the final total.*

2. **Storyteller is the first role to be dropped — and the one whose absence loses teams.** (thita.ai.) A 3-person team that is "3 backend engineers" has no one to frame the problem, rehearse the demo, or answer judges. → *Lock role coverage before ideating; never start without a storyteller.*

3. **Demo-first, not feature-first.** Judges score what they see running, not what you claim. "Value invisible on screen is invisible to judges." → *MVP = one end-to-end flow a judge can click; everything else is the stretch list you refuse at hour 20.*

4. **Hour-30 code is a liability, not an asset.** No sleep plan → brittle code → the demo breaks at showcase. → *Schedule the last 3h as demo rehearsal, not feature work.*

5. **Learning a stack at the event.** Flagged by four independent sources (thita.ai, AngelHack, sirtbhopal, scrumb). → *Pre-event, rehearse scaffold→deploy as a team once. Ship your hello-world live by hour 3.*

6. **"Integrating at the end" is a forfeit.** The #1 cause of "no submission." → *End-to-end skeleton by the one-quarter mark, then thicken.*

7. **Judge room mismatch.** Engineers ask "how did you build it"; PMs ask "who is this for"; sponsors ask "did you use our platform?" → *Build the demo for the room you're actually in; research the panel.*

8. **Repo rot kills post-event value.** The project's career value depends on someone being able to open it in March. → *README + clean repo within a week; this is a scored criterion at several hiring hackathons.*

### Confidence-scoring adaptation (per `pattern_recognition_engine.md`)

Apply the same `confidence = Σ(tier_weight) × recency × diversity_bonus` formula, but with two hackathon-specific adjustments:

- **Tier O (highest):** the event's own Participant Handbook + rubric + problem-statement archive (verbatim). At AMPlified these live on `amplified.hackerearth.com` and as a Scribd-hosted participant handbook. These outrank candidate *reports* on all structural facts (round count, scoring weights, team size, eligibility).
- **Recency flips to a cliff at hackathons.** Because winning strategies are copied within one season, a 2023-24 winning move at 2026 recency-weight is 0.4x *and* is likely extinct (everyone now does "build a learning recommender" too). Label 2024-and-earlier pattern claims as `"historical — verify, probably copied"`, not merely "stale."

## 3. India-wide winning-vs-losing data (Phase 2 sa-W / sa-L synthesis)

### What winning teams do differently (cross-source, High confidence)

| Winning move | Confidence | Sources |
|---|---|---|
| Scope ruthlessly — ship a working demo of a *smaller* idea than the team wanted | High (5) | thita.ai "scope ruthlessly"; AngelHack "winners scope, losers dream"; sirtbhopal comparison table; scrumb scope-creep |
| Build end-to-end before depth — thin complete path first, then thicken | High (5) | thita.ai golden rule; "deployed hello-world by hour 3"; 24h plan hour 0-3 gate |
| Read the judging rubric BEFORE the problem statement | High (3) | AngelHack "read rubric first"; thita.ai "do homework on judging" |
| Team role coverage — never four backend engineers; never drop the storyteller | High (3) | thita.ai role table; AngelHack team tips |
| Demo rehearsal — demo runs 3× without failing before judging | High (3) | thita.ai "demo rehearsal" rule; AngelHack "lock code 4h before" |
| Don't learn tools at the event — pre-rehearse scaffold→deploy as a team | High (4) | AngelHack; sirtbhopal; scrumb (stack debate = failure) |
| Hard checkpoint at 50% — "if we stopped now, do we have something demoable?" | Medium-High (2) | thita.ai 48h version |
| Lock code, hardcode demo path, mock/cache externals, screenshot fallback | High (2) | AngelHack tip 9 |
| Pitch the problem harder than the solution | Medium-High (2) | AngelHack tip 10 |
| Answer judge Qs with named alternatives + trade-offs ("why this over X") | Medium (2) | thita.ai judge-Q table |
| Test on the happy path — nothing crashes in the main flow | High (2) | sirtbhopal; thita.ai "bug fixing hour 18-21" |
| Stay calm when something breaks and adapt (demo what works, honestly) | Medium (2) | thita.ai "what if demo breaks"; sirtbhopal "giving up" |

> thita.ai's 24-hour gate plan: **0–3** idea+scope+arch → **3–8** core technical piece → **8–12** interface → **12–15** integration + realistic data → **15–18** depth → **18–21** bug fix → **21–23** demo rehearsal+slides → **23–24** buffer.

### What loses teams (cross-source, High confidence)

| Losing mistake | Why it loses | Confidence | Sources |
|---|---|---|---|
| Idea you can't demo / value invisible on screen | Judges score what they see | High (5) | thita.ai; AngelHack |
| Skipping the scoping conversation | → 4 half-features by hour 20 | High (4) | thita.ai; scrumb |
| Building in isolation, integrating at the end | most common "no submission" cause | High (4) | thita.ai; scrumb |
| Adding features after the halfway point | polish beats scope, every time | High (4) | thita.ai; AngelHack; scrumb |
| Zero demo rehearsal | built 24h, improvised 4min = lost | High (3) | thita.ai |
| Ignoring the judging criteria | don't know where the points are | High (3) | thita.ai; AngelHack |
| Learning new tools/frameworks mid-event | the deliverable dies | High (4) | AngelHack; sirtbhopal; scrumb |
| Decision paralysis at hour 0 (stack debate, idea generator) | 47h left, nothing written | High (2) | scrumb |
| Scope creep to fill available time | MVP forgotten, deadline still real | High (2) | scrumb |
| No real task ownership / nobody owned the backend | integration crisis at 4am | High (2) | scrumb |
| Velocity drift — key task "in progress" 14h, no commits | discovered too late, on critical path | High (2) | scrumb |
| No sleep / hour-30 code | brittle, breaks at showcase | High (3) | thita.ai |
| Demo link on a free host that sleeps / placeholder text on slides / empty README | demo breaks the moment a judge opens it | Medium-High (2) | zaidsayyed |
| Letting the repo rot after submission | kills post-event career value | Medium (2) | thita.ai |

> **zaidsayyed's SIH data point:** >80% of teams are eliminated *before writing a single line of code* — missed college SPOC dates, wrong 6-person team, or dead problem statements. For SIH, **team formation + problem statement choice** gate more teams than the 36-hour build.

### Judge question taxonomy (the 5 canned questions) + what they really test

| Judge asks | Really testing | Good answer frame |
|---|---|---|
| "Why this approach over X?" | Decision-making, not default | "We considered X and Y; X trades Y's property for Z; we picked Y because the demo needed W." |
| "What happens at scale?" | Honest understanding of own system | "Real bottleneck is V; at 10× we'd shard Y and cache Z." |
| "What did YOU personally build?" | Not a single hand off 4 people's work | Everyone has a specific module + one line on integration |
| "What broke?" | Engineering maturity | "The extraction pipeline worked; the UI integration wasn't done; here the pipeline on real input." |
| "Two more weeks — what next?" | Product judgment | ONE prioritized thing, not a wishlist |

## 4. HCLTech AMPlified — company-specific data (Phase P2.5)

### 4.1 The program in one table

| Fact | Detail | Source / tier |
|---|---|---|
| Flagship campus hackathon name | **AMPlified: The AI Challenge** (on HackerEarth) | amplified.hackerearth.com (O) |
| Parent program | **AMP** — Ascend / Momentum / Polaris; "top 10% of Ascend candidates evaluated further through additional interviews, hackathons, or technical tests" → upgrade to Momentum ₹6.0 LPA or Polaris ₹10.0 LPA | hcltech.com/careers/campus-hiring (O) |
| Linked JD | "AI Engineer Elite Talent Program" (this doc) — lists hackathons as evidence under Desired Qualities; Assessment Indicators include prompt-engineering, real-projects, responsible-AI tool use | user-supplied JD (O) |
| CTC linkage | Ascend base ₹4.5 LPA (₹3.75 in NV cities) → Momentum ₹6.0 → Polaris ₹10.0; **Elite Engineer cadre** (IIT/NIT, AI/semiconductors/quantum) at ₹18 LPA | hcltech.com (O); metaintro.com (B) |
| Hiring gate on hackathon | Reaching **Legend tier (3,000+ tokens)** → "HCLTech hiring teams see your Player Card" | amplified.hackerearth.com FAQ (O) |
| Eligibility | Students from partner colleges on the college's official 50-student roster; B.E/B.Tech/M.E/M.Tech | amplified FAQ (O) |
| Scale (Season 1) | 4,839 students, 97 partner colleges, 97 colleges | amplified.hackerearth.com (O) |

### 4.2 The AMPlified Season 1 (AI & ML) scoring model — the trap in detail

**Three rounds. NOT a simple gate cascade — scores accumulate.**

```
Round 1  (solo, HackerEarth AI/ML Challenge, scored /100)   → Up to 350 T + 50 T Top-50 bonus
Weekly   (3 weekly challenges, each /100)                  → Up to 75 T each (225 T)
Leaderboard boost (Top 50)                                 → +50 T
Streak (return for next season)                            → +150 T
  [Season 1 max = 1,000 T; quarterly max stated = 775 T before streak/legend]

Round 2  (team build, judged /100)                        → score × 3 = tokens per member
Top 25   announced Sep 4 — **shortlist on Round 2 scores ONLY** (Round 1 tokens not used)
Demo Day Sep 10      (Top 25 pitch to HCL panel)          → extra points

Winners (Top 3, Sep 11) =  sum(member Round 1 tokens) + sum(team Round 2 tokens) + Pitch Day
```

**The trap (verified by candidate debrief):** Abhishek Rajdhar's team "Epoch" **won Round 2 (1st place)** but did *not* make the overall Top 3, because Round 1 tokens were weak and dragged the cumulative total. → Round 1 is a *real* scoring component of the final winner, even though it is *not* what shortlists you to Top 25.

**5 tiers → hiring visibility:** Rookie 0–499 · Challenger 500–999 · Elite 1,000–1,799 · Pro 1,800–2,999 · **Legend 3,000+** ("HCLTech hiring teams see your Player Card"). → Target Legend, not just prizes.

### 4.3 Round-by-round conduct + what each tests

| Round | Mode | Who | Team size | Timebox | What it tests | Prep target |
|---|---|---|---|---|---|---|
| Round 1 AI/ML Challenge + 3 weekly quests | Solo, proctored, HackerEarth, webcam on | Individual | — | Jul 24–Aug 8 | AI/ML problem solving, coding, clean error handling (matches JD "Python coding challenge", "ML fundamentals discussion") | DSA gate + ML/AI patterns + prompt-engineering |
| Round 2 Pathfinder Prototype | Team build | 3–5, same college | Aug 14–30 | Architecture, integration, handoff, end-to-end build, team role-coverage | Team-formation playbook, the integrator's checklist, stack lock-in |
| Top 25 shortlist | — | — | — | Sep 4 | Round-2 score only | (just ship Round 2) |
| Demo Day / Pitch | Top 25, pitch to HCL panel | Team | 3–5 | Sep 10 | Demo defense, judge Q&A, communication maturity (JD: "Communication maturity", "responsible use of AI tools") | Demo-defensive playbook + judge-Q scriptbank |
| Final winner | Cumulative | — | — | Sep 11 | R1 tokens + R2 tokens + Pitch | **Do not skip Round 1** |

### 4.4 Season calendar (all 4 seasons — HCLTech runs this as a quarterly championship)

| Season | Domain | Dates | Theme | Prizes | Tokens |
|---|---|---|---|---|---|
| S1 AI & ML | AI/ML | Jul 24 – Sep 11, 2026 | Personalized Learning Recommender | MacBook 13" / iPad Air M4 / iPad A16 + HCLTech AI lab visit | up to 1,000 T |
| S2 Cybersecurity | Cyber | Sep 18 – Oct 23, 2026 | Lightweight Vulnerability Assessment Tool | same | up to 1,150 T |
| S3 Enterprise Security | Sec | Nov 13 – Dec 18, 2026 | Automated Pen Testing Dashboard | same | up to 1,150 T |
| S4 Sustainability | IoT/AI | Jan 25 – Mar 5, 2027 | Waste Segregation via Image Classification | same | up to 1,150 T |

**Streak bonus (+150 T) for returning:** the championship spans all 4 seasons, so a single-season push to Legend (3,000 T) is near-impossible — you *must* return. → Prep = build a rehearsed stack team once, reuse across seasons (stack lock-in pays twice).

### 4.5 Candidate debriefs mined (sa-H + sa-D signals)

- **Hariharan N (Top 100, Rank #14, Elite tier, 1,173 XP, 3/4 matches):** reached Top 25 Round 2 with team, praised learning across Python, Java, GraphQL, Redux Toolkit, XState, Next.js. *Not* a winner but a strong mid-pack — note the explicit "learning → trying → failing → improving" framing that HCLTech rewards. Mentor-driven (Vineet Tandon, Sudarsana Ganguly = Campus Ambassadors).
- **Neha Mishra (Top 50, Team "Bugweiser", Top 25 Round 2):** clean team-shoutout to Charvi/Vikas/Vedik for "ideas, collaboration, problem-solving." Signal: HCLTech values stated collaboration, not solo heroics.
- **Abhishek Rajdhar (team "Epoch", 1st in Round 2, missed overall Top 3):** the canonical illustration of the cumulative-scoring trap — Round 2 win didn't save a weak Round 1 token total.

### 4.6 What the JD tells us about AMPlified evaluation (map to assessment indicators)

| JD Assessment Indicator | AMPlified round that evaluates it |
|---|---|
| Python coding challenge (DS, APIs, modularity, testing, error handling) | Round 1 AI/ML Challenge |
| SQL + data pipeline exercise | Implied in weekly challenges / Round 2 data work |
| ML fundamentals discussion (metrics, overfitting, bias/variance, monitoring) | Round 1 AI/ML Challenge |
| Effective prompting, reusable prompt templates | Round 1 / weekly AI challenges |
| Real projects, not theory | Round 2 prototype |
| Responsible use of AI tools (explain what AI generated, how validated, human judgement) | Demo Day pitch + Round 2 (explain-your-build) |
| Communication maturity | Demo Day judge Q&A |
| Evidence of hackathons | This is the hackathon — the JD explicitly lists it as a Desired Quality |

→ The JD and AMPlified are *the same funnel*. The hackathon IS the campus-assessment round. This is why a hackathon sub-skill is the right abstraction: you can't get the HCLTech "AI Engineer" role's prep guidance from a generic OA+interview template, because the assessment *is* the AMPlified challenge.

## 5. Research gaps — what still needs chasing (next pass)

| Gap | Why it matters | Suggested source |
|---|---|---|
| Exact AI/ML Challenge problem statement + sample solution from Season 1 | Round 1 is the gate that sinks cumulative scores if ignored | amplified.hackerearth.com past challenge archives / HackerEarth challenge page |
| Round 2 "Pathfinder Prototype" task spec (the team build) | The actual build target for Round 2 / Demo Day | participant handbook PDF (Scribd), Season-1 finalist GitHub repos |
| Judging rubric with *exact* weights (innovation × impact × tech × presentation split) | P1 research target; "read rubric before problem statement" | participant handbook, challenge rules |
| Legend-tier threshold mechanics — is it 3,000 tokens absolute, or relative %? What does "player card reviewed by hiring" concretely trigger? | The actual hiring gate | HCLTech recruiting contact / campus-ambassador post |
| Team-size rule exact (sources say 3-5 and also "teams of 3") | Affects Module 04 prep | participant handbook |
| Competitor hackathons with real hiring funnels (Adobe U, Flipkart GRiD, Code for Good, HackOn Amazon) | Cross-pattern validity — is the cumulative trap HCL-only or generic? | thita.ai hackathon calendar 2026-27 |
| Winning Round-2 / winning project write-ups + GitHub links | Concrete artifact for sa-W "demo what worked" | finalist LinkedIn posts, GitHub links in profiles |
| Whether Demo Day is a *hiring gate* (coding round + interview) or prize-only | Determines Module 05 depth | post-Demo-Day candidate LinkedIn debriefs |

## 6. Source tier cheat-sheet (adapted from base skill)

| Tier | Examples for hackathons |
|---|---|
| **O** (verified, verbatim) | Event Participant Handbook + rubric + problem-statement archive (amplified.hackerearth.com, HackerEarth challenge pages); company career pages |
| **A** (firsthand) | Candidate LinkedIn debriefs (read in full), GFG/LeakCode, SIH winner posts, HackerEarth leaderboard screenshots |
| **B** (secondary) | Placement-cell notices, campus-ambassador LinkedIn posts seen in full |
| **C** (inferred/single) | Prep-blog walkthroughs, "top 10 tips" listicles |
| **D** (low) | Generic career advice that never names the company/event |

> Two traps the base skill's caution list still bites here: (a) a YouTube *title* is not a checked transcript — verify each hackathon walkthrough video's transcript actually describes the HCLTech/SIH judging, and (b) a subagent returning `confidence: low` with empty arrays often *extracted* useful content (e.g. a competitor's winning demo script) and then dropped it — read the live transcript, don't re-dispatch.

## 7. How Phase 3 synthesis adapts the module shell

The base skill's per-round shell (`# Company — Round Name`) still works; two insertions:

- Under `## What gets tested`, add a **Scoring-model row**: cumulative or per-round? Which round shortlists, which decides the winner? What tier = hiring visibility?
- Add a **## Demo & Judge Q&A** section (replaces the generic "tips" slot): the 5 canned judge questions with candidate-voice answers, the demo-defensive checklist, and a worked mini-scriptbank (30-60-90 sec) — at the depth standard the base skill demands for worked examples.

And a rule unique to hackathon synthesis: **when a module has no question bank** (e.g. Demo Day, Team Formation), the depth standard is met by a *worked demo script + a worked post-mortem of a real losing team's breakdown* — not by padding with generic prompts. The demo-day module's "question bank" is the judge-Q scriptbank; the team-formation module's is the role-coverage + integration-failure scenarios.

---

*Next action:* this document is the sub-skill **planning + research-foundations** artifact. The remaining Phase P0/P1/P2.5/P3 steps for the *full* HCLTech AMPlified hackathon guide (locked problem statement, exact rubric weights, finalist write-ups, competitor cross-check) populate Module 03–06 content. This file should be `skill_view`'d before authoring any HCLTech hackathon module, exactly as `company-guide-researcher/SKILL.md` is loaded before a standard campus guide.
