---
name: opencode
description: "Delegate coding to OpenCode CLI (features, PR review)."
version: 1.2.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, OpenCode, Autonomous, Refactoring, Code-Review]
    related_skills: [claude-code, codex, hermes-agent]
---

# OpenCode CLI

Use [OpenCode](https://opencode.ai) as an autonomous coding worker orchestrated by Hermes terminal/process tools. OpenCode is a provider-agnostic, open-source AI coding agent with a TUI and CLI.

## When to Use

- You have made 2+ unsuccessful attempts to fix a technical problem (compilation errors, debugging, code issues) — delegate to OpenCode rather than continuing to iterate alone. A fresh-agent context with the full error transcript often finds the fix faster than repeated hand-edits.
- You want an external coding agent to implement/refactor/review code
- You need long-running coding sessions with progress checks
- You want parallel task execution in isolated workdirs/worktrees

## Prerequisites

- OpenCode installed: `npm i -g opencode-ai@latest` or `brew install anomalyco/tap/opencode`
- Auth configured: `opencode auth login` or set provider env vars (OPENROUTER_API_KEY, etc.)
- Verify: `opencode auth list` should show at least one provider
- Git repository for code tasks (recommended)
- `pty=true` for interactive TUI sessions

## Binary Resolution (Important)

Shell environments may resolve different OpenCode binaries. If behavior differs between your terminal and Hermes, check:

```
terminal(command="which -a opencode")
terminal(command="opencode --version")
```

If needed, pin an explicit binary path:

```
terminal(command="$HOME/.opencode/bin/opencode run '...'", workdir="~/project", pty=true)
```

## One-Shot Tasks

Use `opencode run` for bounded, non-interactive tasks:

```
terminal(command="opencode run 'Add retry logic to API calls and update tests'", workdir="~/project")
```

Attach context files with `-f`:

```
terminal(command="opencode run 'Review this config for security issues' -f config.yaml -f .env.example", workdir="~/project")
```

Show model thinking with `--thinking`:

```
terminal(command="opencode run 'Debug why tests fail in CI' --thinking", workdir="~/project")
```

Force a specific model:

```
terminal(command="opencode run 'Refactor auth module' --model openrouter/anthropic/claude-sonnet-4", workdir="~/project")
```

## Interactive Sessions (Background)

For iterative work requiring multiple exchanges, start the TUI in background:

```
terminal(command="opencode", workdir="~/project", background=true, pty=true)
# Returns session_id

# Send a prompt
process(action="submit", session_id="<id>", data="Implement OAuth refresh flow and add tests")

# Monitor progress
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")

# Send follow-up input
process(action="submit", session_id="<id>", data="Now add error handling for token expiry")

# Exit cleanly — Ctrl+C
process(action="write", session_id="<id>", data="\x03")
# Or just kill the process
process(action="kill", session_id="<id>")
```

**Important:** Do NOT use `/exit` — it is not a valid OpenCode command and will open an agent selector dialog instead. Use Ctrl+C (`\x03`) or `process(action="kill")` to exit.

### TUI Keybindings

| Key | Action |
|-----|--------|
| `Enter` | Submit message (press twice if needed) |
| `Tab` | Switch between agents (build/plan) |
| `Ctrl+P` | Open command palette |
| `Ctrl+X L` | Switch session |
| `Ctrl+X M` | Switch model |
| `Ctrl+X N` | New session |
| `Ctrl+X E` | Open editor |
| `Ctrl+C` | Exit OpenCode |

### Resuming Sessions

After exiting, OpenCode prints a session ID. Resume with:

```
terminal(command="opencode -c", workdir="~/project", background=true, pty=true)  # Continue last session
terminal(command="opencode -s ses_abc123", workdir="~/project", background=true, pty=true)  # Specific session
```

## Common Flags

| Flag | Use |
|------|-----|
| `run 'prompt'` | One-shot execution and exit |
| `--continue` / `-c` | Continue the last OpenCode session |
| `--session <id>` / `-s` | Continue a specific session |
| `--agent <name>` | Choose OpenCode agent (build or plan) |
| `--model provider/model` | Force specific model |
| `--format json` | Machine-readable output/events |
| `--file <path>` / `-f` | Attach file(s) to the message |
| `--thinking` | Show model thinking blocks |
| `--variant <level>` | Reasoning effort (high, max, minimal) |
| `--title <name>` | Name the session |
| `--attach <url>` | Connect to a running opencode server |

## Boosting Reasoning Power

When a task demands deep analysis, multi-step reasoning, or research (firmware reverse-engineering, security audit, complex refactoring, research synthesis), do not default to the cheapest model — explicitly raise reasoning effort.

### Two knobs

**Model selection** (`--model`): pick a model known for strong reasoning. With the Google API credential configured, concrete options include:
- `google/gemini-3.1-pro-preview` — newest high-reasoning model
- `google/gemini-2.5-pro` — well-established reasoning model
- `google/deep-research-max-preview-04-2026` — purpose-built for deep research tasks

**Reasoning effort** (`--variant`): provider-specific knob that trades latency/cost for reasoning depth. Levels: `high`, `max`, `minimal`. Use `max` for the hardest analysis; `high` as the default for non-trivial work; `minimal` only for quick, well-scoped tasks.

Combine both for maximum depth:
```bash
opencode run 'Reverse-engineer this firmware binary and document every finding' \
  --model google/gemini-3.1-pro-preview \
  --variant max \
  -f wr702nv1-en-up.bin
```

### When to raise reasoning
- Reverse-engineering unknown binary formats
- Security review with attack-surface analysis
- Multi-constraint optimization (size, boot time, memory, power simultaneously)
- Research synthesis across many sources
- Any task where a wrong turn costs a lot of rework

### Pitfalls
- Not every provider/model supports every `--variant` level — if OpenCode errors on variant, drop it and rely on model selection alone.
- `--variant max` increases per-token cost and latency; reserve it for tasks where depth clearly pays off.
- The TUI's `Ctrl+X M` (switch model) works mid-session but does NOT change `--variant` — to raise reasoning mid-session you must restart with the flag, or rely on the model alone.

## Procedure

1. Verify tool readiness:
   - `terminal(command="opencode --version")`
   - `terminal(command="opencode auth list")`
2. For bounded tasks, use `opencode run '...'` (no pty needed).
3. For iterative tasks, start `opencode` with `background=true, pty=true`.
4. Monitor long tasks with `process(action="poll"|"log")`.
5. If OpenCode asks for input, respond via `process(action="submit", ...)`.
6. Exit with `process(action="write", data="\x03")` or `process(action="kill")`.
7. Summarize file changes, test results, and next steps back to user.

## PR Review Workflow

OpenCode has a built-in PR command:

```
terminal(command="opencode pr 42", workdir="~/project", pty=true)
```

Or review in a temporary clone for isolation:

```
terminal(command="REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW && cd $REVIEW && opencode run 'Review this PR vs main. Report bugs, security risks, test gaps, and style issues.' -f $(git diff origin/main --name-only | head -20 | tr '\n' ' ')", pty=true)
```

## Parallel Work Pattern

Use separate workdirs/worktrees to avoid collisions:

```
terminal(command="opencode run 'Fix issue #101 and commit'", workdir="~/.hermes/cache/scratch/issue-101", background=true, pty=true)
terminal(command="opencode run 'Add parser regression tests and commit'", workdir="~/.hermes/cache/scratch/issue-102", background=true, pty=true)
process(action="list")
```

## Session & Cost Management

List past sessions:

```
terminal(command="opencode session list")
```

Check token usage and costs:

```
terminal(command="opencode stats")
terminal(command="opencode stats --days 7 --models anthropic/claude-sonnet-4")
```

## When the Agent is a Hermes Subagent (delegate_task)

When you spawn a long-running subagent via Hermes `delegate_task` (background subagent), that subagent IS the Hermes model (e.g. Solar Pro4) running in an isolated context with its own terminal, file tools, web_search, etc. — NOT an OpenCode harness.

**OpenCode CLI is just one tool the subagent can call** from its terminal — like `python3` or `curl`. The subagent cannot "switch models" itself (that only works inside an interactive OpenCode TUI via `Ctrl+X M`). To use a stronger model for a specific heavy subtask, the subagent spawns an `opencode run` subprocess:

```bash
opencode run 'Reverse-engineer this firmware header and document every field' \
  --model google/gemini-3.1-pro-preview \
  --variant max \
  -f header_dump.bin
```

That subprocess uses OpenCode's own auth (GitHub Copilot oauth + Google API key) and its own model selection. The subagent reads the result and incorporates it.

**Free-model routing pattern** (when only free OpenCode models are available): route the heavy reasoning to a strong free model, let the subagent (Solar Pro4) handle planning/orchestration/progress logging. With the Google API key configured, concrete free options from `opencode models` include `google/gemini-3.1-pro-preview`, `google/gemini-2.5-pro`, `google/gemini-2.5-flash`, and the `opencode/*-free` tier models. Use `--variant max` with the strongest model for the hardest analysis; `high` as the default for non-trivial work.

**Pitfall — don't confuse the two kinds of "OpenCode subagent":**
- **Hermes delegate_task subagent** = Solar Pro4 brain, isolated context, can call OpenCode CLI as a tool. This is what `delegate_task` spawns.
- **OpenCode TUI/CLI process** = an actual OpenCode session running OpenCode's own models, started via `terminal(opencode ..., background=true, pty=true)` or `opencode run`.

A user asking for an "OpenCode subagent" may mean either. Clarify before spawning: do you want a Hermes subagent that CAN call OpenCode for heavy subtasks, or an actual OpenCode process with OpenCode's own models?

**Pitfall — don't steer a Hermes subagent to "switch models"** as if it were an OpenCode TUI. It can't. Steer it to either (a) do the work directly with its own reasoning, or (b) spawn an `opencode run` subprocess with `--model` + `--variant` for a specific heavy subtask and read the result.


## Verification

Smoke test:

```
terminal(command="opencode run 'Respond with exactly: OPENCODE_SMOKE_OK'")
```

Success criteria:
- Output includes `OPENCODE_SMOKE_OK`
- Command exits without provider/model errors
- For code tasks: expected files changed and tests pass

## Rules

1. Prefer `opencode run` for one-shot automation — it's simpler and doesn't need pty.
2. Use interactive background mode only when iteration is needed.
3. Always scope OpenCode sessions to a single repo/workdir.
4. For long tasks, provide progress updates from `process` logs.
5. Report concrete outcomes (files changed, tests, remaining risks).
6. Exit interactive sessions with Ctrl+C or kill, never `/exit`.
