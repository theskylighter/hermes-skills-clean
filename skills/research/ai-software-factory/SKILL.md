---
name: ai-software-factory
description: Use when running coding tasks through an AI factory via CLI.
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [software-factory, ai-agent, cli, superplane, automation, pricing]
related_skills: [product-psychology-principles]
metadata:
  hermes:
    tags: [software-factory, ai-agent, cli, superplane, automation, pricing]
    related_skills: [product-psychology-principles]
---

## When to Use

- Running a coding task through an AI software factory (SuperPlane, zeroshot, qualitylayer, etc.) via CLI
- Connecting a GitHub repo to a factory workspace and dispatching an agent task
- Monitoring factory run cost, tokens, and result before reviewing the PR
- Deciding whether a factory run stays within a $0 budget

## Workflow (always in this order)

### 1. Install the factory CLI
Each factory ships its own installer. Download it from the factory's docs or releases page, review it, then execute. Never pipe an untrusted installer directly to a shell.

Verify: `superplane --version`. Upgrade if prompted.

### 2. Authenticate (user types token — never in chat)
The user creates a personal API token in the factory web UI (Profile → API tokens) and pastes it in a pilot TTY:

```bash
superplane connect https://<factory-domain>.com <TOKEN>
superplane whoami --output json
```

Never type the token in chat. Use `pilot_open`/`pilot_type` with `enter: false` up to the token, then the user pastes it and presses Enter. The token belongs in `~/.superplane.yaml` after connect.

### 3. Discover organization and workspace
```bash
superplane organizations list --output json
superplane organizations get --output json   # check enabledExperimentalFeatures (e.g. "factories")
superplane workspace list --output json
superplane workspace active <WORKSPACE_KEY>
```

**Pitfall:** Workspace key must be 2–5 uppercase letters — not the org slug. Use `workspace list` to find it.

### 4. Create the task (draft state)
Write the task spec to a file first, then create:

```bash
superplane tasks create --title "<title>" -f <spec-file.md> --workspace <WORKSPACE_KEY> --output json
```

The task is created in `STATE_DRAFT` with cost $0. Record the task key (e.g. `NEWWO-2`).

### 5. Dispatch to start the agent
```bash
superplane tasks dispatch --task <TASK_KEY> --line <LINE_NAME> --workspace <WORKSPACE_KEY> --output json
```

The task moves to `STATE_OPEN`; the first dispatch starts execution on the target line (e.g. `implement`). Watch `planningSession.runnerState` → `running`.

### 6. Monitor the run
```bash
superplane tasks list --output json
```

Check per task: `state`, `totalCostCents`, `totalTokens`, `totalDurationSeconds`, and each `lineDispatch[].stepExecutions[]` for `costCents`, `tokens`, `models`, `failureReason`, `result`.

**Pitfall:** Managed agent runs (`AGENT_HARNESS_SUPERPLANE`) may not appear in `automations list` — it returns `[]`. Use `tasks list` instead.

**Pitfall:** Cost starts at $0 and climbs as tokens are consumed. Check `totalCostCents` at 60–90s intervals during long runs — the initial $0 reading is not final.

**Pitfall:** `superplane runs list` requires `--automation` or an active automation set via `superplane automations active`. Without it, the command errors out. Use `tasks list` or `tasks describe <TASK_KEY>` instead to check run state, cost, tokens, and model usage.

### 7. Review the PR
```bash
cd /path/to/repo && gh pr list --state all --limit 10
gh pr diff <PR_NUMBER>
gh pr checks <PR_NUMBER>
```

Verify CI passes on all required checks. The PR stays OPEN awaiting human review.

**Standing rule:** Never merge or push without explicit user confirmation (`"merge"` / `"push"`).

## Billing Constraints (Pay-as-you-go)

| Charge | Pay-as-you-go | Team | Enterprise |
|--------|--------------|------|------------|
| Monthly fee | $0 | $20/seat | Custom |
| Your own API keys | Not included | Included | Included |
| Managed models | API rate +10% from credits | API rate +10% from credits | Custom |
| Hosted machines | Per-minute from credits | Per-minute from credits | Custom |
| Budget/spend cap | Not included | Included | Included |
| Self-hosted runners | Not included | Included | Included |

**Pitfall:** Pay-as-you-go requires a payment card to fund usage — the card prompt is real billing, not identity verification. BYO API keys (e.g. OpenRouter) are Team-only. On Pay-as-you-go, the run uses SuperPlane's managed models at API rate +10%. Always check `totalCostCents` after the run.

## Output Format

Report: factory name, task key, PR URL, CI status (pass/fail), cost (cents + tokens), time to PR, acceptance criteria met (✅/❌ per criterion), deviations from plan, and whether the PR was merged (user-gated).

## Pitfalls

- **Credential handling:** Never type or paste API tokens in chat. Drive a pilot TTY so the user types the token themselves.
- **Workspace key:** Must be 2–5 uppercase letters — `workspace active <org-slug>` will fail.
- **Task lifecycle:** `create` makes a draft; `dispatch` starts the agent. A task never runs without an explicit dispatch.
- **Cost visibility:** Cost is per-task (`totalCostCents`), not per-run. Check `tasks list` after the agent finishes.
- **No auto-merge:** The factory opens a PR; a human must review and merge. Never auto-merge.
- **$0 budget:** If the user requires strictly $0, verify BYO API keys are supported before dispatching. On SuperPlane Pay-as-you-go, they are not.
