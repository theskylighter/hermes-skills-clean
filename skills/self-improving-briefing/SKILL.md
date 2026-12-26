---
name: self-improving-briefing
description: "Self-improving research briefing agent that learns your signal-vs-noise preferences from labeled data and recursively improves via an optimizer agent."
compatibility: "Requires Hermes Agent. Runs on any harness (Claude Code, Codex, Hermes)."
metadata:
  tags: [research, agent, self-improvement, eval, briefing]
---

# Self-Improving Research Briefing Agent

**Core insight:** LLMs handle execution; humans define what "good" looks like. The goal, success criteria, and verification logic stay human-owned. The agent learns your personal judgment from labeled data.

## Key Concepts (from 100x Engineers webinar)

- **Verifier = Evals** — A rubric + labeled examples defining signal vs noise. This is the ground truth.
- **Harness vs Agent** — The harness is the runtime (Claude Code, Codex, Hermes); the agent is the instruction file (`agent.md`/`claude.md`). You don't rebuild the harness — you improve the instruction files.
- **Human-only tasks** — Writing the goal, defining success criteria, labeling data, writing traces after each run. LLMs cannot substitute here.
- **Optimizer is separate** — Reads traces, rewrites `agent.md`; never writes briefs itself.
- **Tool-agnostic** — Claude Code / Codex / Hermes interchangeable; only the `.md` filename changes.
- **30-day threshold** — Links saved yesterday can't be evaluated; you need hindsight to know if you acted. 30 days is the minimum reliable window.
- **Trace** — Documented record of one run: model prediction vs human label vs delta. Traces are the optimizer's training material.
- **95% agreement / 23 runs** — Production threshold from practice (100x Engineers reached this after 23 iterations).
- **79% week-over-week self-improvement** — Optimizer-driven improvement rate once traces accumulate.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Human Labels   │────▶│  Verifier        │────▶│  Briefing Agent │
│  (links.csv)    │     │  (score.py)      │     │  (agent.md)     │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                         │
                              ┌──────────────────────────┘
                              ▼
                     ┌──────────────────┐
                     │  Optimizer Agent │
                     │  (optimizer.md)  │
                     └────────┬─────────┘
                              │
                              ▼
                     ┌──────────────────┐
                     │  Updated agent.md│
                     └──────────────────┘
```

## The Loop

1. **Label** — 30 days of saved links → CSV → manual signal/noise + decision labels
2. **Score** — Run agent on labeled data; score with rubric (+1 link mattered, +2 correct decision, −0.5 false positive)
3. **Trace** — Document every mismatch as a trace (learning after run N)
4. **Optimize** — Optimizer reads traces, rewrites agent.md instructions
5. **Repeat** — Until 95% agreement with human labels (~23 runs in practice)

## Files

| File | Purpose |
|------|---------|
| `agent.md` | Briefing agent instructions (What changed / Who disagrees / What to do) |
| `optimizer.md` | Optimizer agent: reads traces, rewrites agent.md, never writes briefs |
| `score.py` | Scoring rubric implementation |
| `links.csv` | Human-labeled dataset (template) |
| `decisions.csv` | Optional decisions log |
| `journal.md` | Change journal for optimizer (avoid reverts) |

## Usage

```bash
# 1. Export your last 30 days of bookmarks/history to links.csv
# 2. Manually label each row: signal/noise + decision (adopt/wait/ignore)
# 3. Run the briefing agent on historical data
# 4. Score with score.py
# 5. Document traces, feed to optimizer
# 6. Repeat until satisfied
```

## Scoring Formula

$$\text{Score} = \sum (+1_{\text{link mattered}}) + \sum (+2_{\text{correct decision}}) - \sum (0.5_{\text{false positive}})$$

Threshold: **95% agreement** with human labels = production ready.

## Brief Output Format

Three sections per brief:
1. **What changed** — New signal items
2. **Who disagrees** — Contrarian takes
3. **What to do** — One decision per item: `Adopt` / `Wait` / `Ignore`

Each link cited by ID.