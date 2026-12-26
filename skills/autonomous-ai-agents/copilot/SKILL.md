---
name: copilot
description: "Delegate coding to GitHub Copilot CLI."
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [Coding-Agent, Copilot, Autonomous, Refactoring, Code-Review]
related_skills: [opencode, claude-code, codex]
---

# GitHub Copilot CLI

Use [GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli) as an autonomous coding worker orchestrated by Hermes terminal/process tools.

## When to Use

- You have made 2+ unsuccessful attempts to fix a technical problem — delegate to Copilot rather than continuing to iterate alone.
- You want an external coding agent to implement, refactor, or review code.
- You need long-running coding sessions with progress checks.
- You want parallel task execution in isolated workdirs.
- You want to use Copilot's GitHub MCP integration to operate on PRs, issues, repos.

## Binary Resolution

The Copilot CLI is installed via npm in the nvm Node.js toolchain:

```
~/.nvm/versions/node/v24.13.0/bin/copilot
```

Pin this path explicitly in all `terminal()` calls — do not rely on `$PATH` resolution, which may differ between interactive shells and Hermes' session.

Verify:

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot --version")
```

## Prerequisites

- Copilot CLI installed and authenticated.
- Auth check: `~/.copilot/config.json` shows `lastLoggedInUser.login: theskylighter` — already authenticated.
- Trusted dirs in config: `["~"]` — full `~` tree is trusted.
- Git repository for code tasks (recommended).
- `pty=true` for interactive TUI sessions.

## Quick Test

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Respond with exactly: COPILOT_SMOKE_OK'")
```

Success: output contains `COPILOT_SMOKE_OK`, no auth/provider errors, AI credits charged.

## One-Shot Tasks

Use `-p`/`--prompt` for bounded, non-interactive tasks. The CLI completes the task and exits.

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Add retry logic to all API calls in src/ and update the tests'")
```

**Permissions for one-shot tasks:** By default the CLI will ask for approval before running shell commands or modifying files. For scripted/automated use, pre-approve with `--allow-tool` or `--allow-all`:

```
# Approve specific tools only
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Run the test suite and report results' --allow-tool='shell'")

# Approve all tools, paths, and URLs (equivalent to --yolo)
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Refactor the auth module' --allow-all")
```

⚠️ `--allow-all`/`--yolo` gives Copilot full access to files and shell commands without confirmation. Only use for trusted tasks. Prefer scoped `--allow-tool` when possible.

### Attach directories to a prompt

Use `--add-dir` to open a directory as a trusted context (loads `.github/skills` and `.github/agents` from that dir):

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Review this module for bugs' --add-dir ~/project/src/auth")
```

## Interactive Sessions (Background)

For iterative work requiring multiple exchanges, start the TUI in background:

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot", workdir="~/project", background=true, pty=true)
# Returns session_id
```

### Driving the session via process tools

Once the TUI is running in background:

```
# Send a prompt
process(action="submit", session_id="<id>", data="Implement OAuth refresh flow and add tests")

# Monitor progress
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")

# Send follow-up input
process(action="submit", session_id="<id>", data="Now add error handling for token expiry")

# Exit cleanly — Ctrl+C
process(action="write", session_id="<id>", data="\x03")
# Or kill the process
process(action="kill", session_id="<id>")
```

### TUI Modes and Keybindings

| Key / Action | Effect |
|---|---|
| `Enter` | Submit message |
| `Shift+Tab` | Cycle modes: ask → plan → autopilot |
| `Tab` | Switch between agents/panels |
| `Ctrl+C` | Exit Copilot |
| `/allow-all` or `/yolo` | Grant all permissions mid-session |
| `/context` | Show context window usage |
| `/compact` | Manually trigger context compaction |
| `/sandbox enable` | Enable local sandboxing |
| `/skills list` | List available skills |
| `/skills reload` | Reload skills after adding new ones |
| `/research` | Turn Copilot into a research assistant |
| `/fleet` | Run tasks in parallel |

### Plan Mode

Plan mode (`Shift+Tab` to cycle to it) makes Copilot build a structured implementation plan before writing any code. Useful for complex multi-step tasks:

1. Start interactive session.
2. Press `Shift+Tab` until in plan mode.
3. Enter prompt describing the goal.
4. Copilot asks clarifying questions, builds a plan.
5. Accept the plan — Copilot offers to "Accept plan and build on autopilot".

### Autopilot Mode

Autopilot lets Copilot work through a task autonomously without waiting for input after each step. Best for well-defined, multi-step tasks.

**Via TUI:** Press `Shift+Tab` to cycle to autopilot mode, then enter prompt.

**Programmatically (one-shot):**

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot --autopilot --yolo --max-autopilot-continues 10 -p 'Implement the full authentication module with tests'")
```

Key options:

| Flag | Effect |
|---|---|
| `--autopilot` | Run in autopilot mode |
| `--yolo` / `--allow-all` | Grant all tool/path/URL permissions |
| `--max-autopilot-continues N` | Max autonomous continuation steps (default 5) |

⚠️ Autopilot consumes AI credits at each autonomous step. Use `--max-autopilot-continues` to prevent runaway loops in scripted contexts.

### Resuming Sessions

After a session ends, Copilot prints a resume ID. Resume later:

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot --resume <session-id>", workdir="~/project")
```

List past sessions:

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot session list")
```

## Tool Permissions Model

Copilot CLI gates file writes, shell commands, and URL access behind approval. Understanding the model is critical for scripting.

| Level | Flag | Effect |
|---|---|---|
| Default (interactive) | (none) | CLI asks before each file write / shell command / URL fetch |
| Single tool | `--allow-tool='shell(git)'` | That one tool runs without asking |
| All tools | `--allow-all` or `--yolo` | Everything runs without asking |
| No permission upgrades | `--no-allow-all` | Blocks `/allow-all` slash command |

For one-shot `-p` usage where you want the CLI to act without prompts, `--allow-tool='shell'` or `--allow-all` is typically required.

## GitHub MCP Integration

Copilot CLI has built-in access to the GitHub MCP server. This lets it operate on PRs, issues, repos, and Actions workflows directly.

Examples of GitHub-aware tasks:

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'List my open PRs and summarize each one' --allow-tool='shell'")
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Create a PR that updates the README title' --allow-all")
```

## Custom Agents

Copilot CLI supports custom agents — standalone agent definitions that Copilot can invoke. Configure with `--agent`:

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Fix the login bug' --agent my-custom-reviewer")
```

Custom agents live in `.github/agents/` (per-repo) or `~/.copilot/agents/` (personal). See [About custom agents](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-custom-agents).

## Skills (Copilot-side)

Copilot CLI has its own skill system, separate from Hermes skills. Skills are folders with a `SKILL.md` placed in:

- `~/.copilot/skills/<skill-name>/SKILL.md` — personal skills
- `.github/skills/<skill-name>/SKILL.md` — project skills

Manage from the CLI:

```
~/.nvm/versions/node/v24.13.0/bin/copilot skill list
~/.nvm/versions/node/v24.13.0/bin/copilot skill add <path-or-url>
~/.nvm/versions/node/v24.13.0/bin/copilot skill enable <name>
~/.nvm/versions/node/v24.13.0/bin/copilot skill disable <name>
```

Or inside an interactive session: `/skills list`, `/skills reload`, `/skills info <name>`.

This Hermes skill is separate — it tells **Hermes** how to use the Copilot CLI. Copilot's own skills tell **Copilot** how to behave on specific tasks. They don't conflict.

## Sandboxing

To restrict what Copilot can touch:

| Option | Scope | How |
|---|---|---|
| Local sandbox | Current session | `/sandbox enable` inside TUI, or `--sandbox` flag |
| Cloud sandbox | Isolated cloud env | `copilot --cloud` — runs in an isolated cloud-hosted environment |

Cloud sandboxes are useful when you want to run code without affecting your local machine, keep session state between uses, or run multiple tasks in parallel.

## Context Management

Long sessions accumulate context (messages, tool calls, responses). Copilot handles this automatically:

- At ~80% context usage, Copilot auto-compacts (summarizes conversation history).
- At ~95%, Copilot pauses until compaction finishes.
- Tool output > 20 KiB is saved to a temp file; model gets path + preview.
- Manual compaction: `/compact` slash command.
- Check usage: `/context` slash command.
- Checkpoints are created at each compaction — review with `/session checkpoints`.

When to start fresh vs. resume:
- **Fresh session:** switching to unrelated task, too many compactions, work went in wrong direction.
- **Resume:** multi-phase task, want to retain context of what's been tried.

## Parallel Work Pattern

Use separate workdirs to avoid collisions:

```
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Fix issue #101 and commit' --allow-all", workdir="~/.hermes/cache/scratch/issue-101")
terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot -p 'Add parser regression tests' --allow-all", workdir="~/.hermes/cache/scratch/issue-102")
```

Or use the `/fleet` slash command inside an interactive session for parallel task execution.

## Custom Model Provider

Copilot CLI can use your own model provider instead of GitHub-hosted models. Configure via environment variables:

| Variable | Description |
|---|---|
| `COPILOT_PROVIDER_BASE_URL` | API endpoint base URL |
| `COPILOT_PROVIDER_TYPE` | `openai` (default, works with Ollama/vLLM too), `azure`, or `anthropic` |
| `COPILOT_PROVIDER_API_KEY` | API key (not needed for local Ollama) |
| `COPILOT_MODEL` | Model name to use |

Override per-command with `--model`.

## Cost and Credits

Copilot CLI uses **AI credits**, charged per token processed. Each model interaction consumes credits — one-shot `-p` tasks and autopilot steps both charge.

After every command, the CLI prints a summary:

```
AI Credits  0.32 (37s)
Tokens      ↑ 14.4k (14.4k written) • ↓ 8
Resume      copilot --resume=<session-id>
```

| Field | Meaning |
|---|---|
| `AI Credits` | Credits consumed this turn (time in parentheses) |
| `Tokens ↑` | Input tokens: total, cached (re-used), written (new) |
| `Tokens ↓` | Output tokens: total, reasoning tokens |
| `Resume` | Session ID to resume this session later |

### Local usage tracker

A tracking wrapper is available at:

```
~/.hermes/scripts/copilot_usage_tracker.py
```

It wraps `copilot -p <prompt>`, parses the AI Credits + Tokens from the CLI output, and appends a timestamped row to a cumulative CSV ledger.

**Usage:**

```
# Run a tracked prompt (same flags as copilot -p)
python3 ~/.hermes/scripts/copilot_usage_tracker.py "Add retry logic to API calls" --allow-tool=shell

# View cumulative usage from the ledger
python3 ~/.hermes/scripts/copilot_usage_tracker.py --summary
```

**Ledger location:** `~/.hermes/scripts/copilot_usage.csv`

**Ledger columns:**

| Column | Description |
|---|---|
| `timestamp` | UTC ISO timestamp of the call |
| `prompt_preview` | First 80 chars of the prompt |
| `ai_credits` | Credits burned this turn |
| `duration_s` | Wall-clock seconds |
| `input_tokens` | Total input tokens |
| `cached_tokens` | Cached (re-used) input tokens |
| `written_tokens` | New input tokens |
| `output_tokens` | Output tokens produced |
| `reasoning_tokens` | Reasoning tokens (if reported) |
| `session_id` | Copilot session UUID |
| `exit_code` | Process exit code |

**What it tracks:**
- Per-turn credits, tokens in/out, duration, session ID
- Cumulative totals across all tracked runs (via `--summary`)
- Append-only CSV — safe to run in any directory, no side effects

**How to use it going forward:**
- Replace direct `copilot -p '...'` calls with `python3 ~/.hermes/scripts/copilot_usage_tracker.py '...'` when you want usage logged.
- Use `--summary` anytime to see total credits, tokens, duration, and session count.
- The wrapper prints Copilot's full response to stdout (identical to native Copilot) — only the tracker summary goes to stderr, so piping and scripting are unaffected.

**Caveat:** The tracker only logs calls that go through it. Any Copilot calls made directly (not via the wrapper) won't appear in the ledger. For a complete picture, run everything through the wrapper.

### Where usage data lives on disk (Copilot's own storage)

| Path | Contents |
|---|---|
| `~/.copilot/session-state/<id>/workspace.yaml` | Per-session metadata: cwd, client_name, created_at, updated_at |
| `~/.copilot/command-history-state.json` | Command history (`commandHistory` array — 39 entries as of now) |
| `~/.copilot/logs/copilot.log` | Main Copilot log (debug-level, single line per run) |
| `~/.copilot/logs/process-*.log` | Per-process logs (one per CLI invocation — 27 files) |

### Account-level quota

There is **no `copilot quota` CLI command**. Quota lives at the account level and is accessible two ways:

**1. GitHub web UI (easiest):**
- [github.com/settings/copilot](https://github.com/settings/copilot) — Copilot-specific usage
- [github.com/settings/billing](https://github.com/settings/billing) → scroll to "Metered usage" → click **Copilot** — full billing overview
- For detailed analytics: Billing settings → sidebar **Premium request analytics** — filter by timeframe, group by, download as CSV

**2. Copilot SDK `account.getQuota` RPC** (for programmatic access):

Returns `quotaSnapshots.premium_interactions` with:

| Field | Type | Meaning |
|---|---|---|
| `usedRequests` | number | Premium interactions consumed this period |
| `entitlementRequests` | number | Total included in your plan |
| `remainingPercentage` | number | Quota left as a percentage |
| `resetDate` | string (RFC3339) | When the quota resets |

**Why the local tracker matters:** The GitHub web dashboard shows plan-level quota (premium requests included in your subscription), but it doesn't give you a per-task breakdown. The local CSV ledger fills that gap — you can see exactly which prompts burned how many credits.

### Billing model (since June 1, 2026)

GitHub moved all Copilot plans to **usage-based billing** on June 1, 2026:

| Plan | Monthly price |
|---|---|
| Copilot Free | $0 (limited) |
| Copilot Pro | $10/month |
| Copilot Pro+ | $39/month |
| Copilot Business | per-seat |

Key points:
- **Copilot CLI counts as a premium feature** — unlike IDE Chat with default models (which can be free), CLI usage consumes premium requests/credits.
- Premium request counters **reset on the 1st of each month at 00:00 UTC**.
- Business plan: ~300 premium requests/month — a CLI-heavy workflow can burn through that in 1–2 weeks.
- Set a budget at [github.com/settings/budgets](https://github.com/settings/budgets) to get alerts at 75%, 90%, 100%.
- Avoid re-submitting the same large prompt multiple times — rephrase instead.

### Estimating cost before running work

Read model prices via the SDK's `models.list` RPC before launching expensive tasks. Charged models and reasoning tiers vary in credit cost per token — pick the cheapest model that can do the job.

## AGENTS.md Convention

By early 2026, AGENTS.md is natively read by Copilot CLI (and Claude Code, Codex, Cursor, Aider, Devin, Gemini CLI, Windsurf, Amazon Q). Place an `AGENTS.md` at the repo root to set baseline instructions for Copilot (and other agents) on every task — coding standards, build/test commands, DO NOTs, Definition of Done.

## Procedure

1. Verify readiness:
   - `terminal(command="~/.nvm/versions/node/v24.13.0/bin/copilot --version")`
2. For bounded tasks, use `-p 'prompt'` with appropriate `--allow-tool` or `--allow-all`.
3. For iterative tasks, start TUI with `background=true, pty=true`.
4. Drive session with `process(action="submit", ...)`.
5. Monitor with `process(action="poll"|"log", ...)`.
6. Exit with `process(action="write", data="\x03")` or `process(action="kill")`.
7. Summarize file changes, test results, and next steps back to user.

## Rules

1. Always use the explicit nvm binary path — do not rely on `$PATH`.
2. Prefer `-p` for one-shot automation — no pty needed.
3. Use interactive background mode only when iteration is needed.
4. Scope Copilot sessions to a single workdir to avoid collisions.
5. For long tasks, provide progress updates from process logs.
6. Report concrete outcomes: files changed, tests passed/failed, remaining risks.
7. Exit interactive sessions with Ctrl+C (`\x03`) or kill — never rely on `/exit`.
8. Use `--allow-tool` over `--allow-all` when you know which tools are needed.
9. Use `--max-autopilot-continues` in scripted/autopilot contexts to bound credit spend.
10. When a task demands deep analysis, let Copilot use its plan mode before autopilot execution.