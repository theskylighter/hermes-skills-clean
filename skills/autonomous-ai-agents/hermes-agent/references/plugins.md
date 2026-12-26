# Plugin Research & Recommendations

## Plugin Catalog API

**Authoritative source:** `https://hermes-agent.nousresearch.com/docs/api/plugin-catalog.json`

Fetch this JSON for the complete, up-to-date catalog. It contains every entry with:
- `name` — catalog key for `hermes plugins install <name>`
- `title` — human-readable name
- `tier` — `official` | `verified` | `community`
- `category` — `desktop`, `memory`, `platform`, `web`, `tools`, `voice`, `automation`, `models`, `general`
- `description` — full description with disclosures
- `repo`, `sha` — pinned commit
- `capabilities` — tools, hooks, middleware, required env vars
- `requires_hermes` — minimum version
- `docs_url`, `image`, `screenshots`

```bash
# Quick fetch
curl -s https://hermes-agent.nousresearch.com/docs/api/plugin-catalog.json | jq '.entries[] | {name, title, tier, category}'
```

## Tier System

| Tier | Meaning | Maintainer | Trust Level |
|---|---|---|---|
| `official` | Maintained by Nous Research | Nous team | Highest — core infrastructure |
| `verified` | Reputable company integration | Company (Apify, Tavily, NVIDIA, etc.) | High — first-party MCP/server |
| `community` | Reviewed by Nous, not endorsed | Community authors | Reviewed for capability declarations only |

**Install preference order:** Official → Verified → Community (high-signal picks only)

## High-Signal Picks by Category

### Official (21) — Core Infrastructure
| Plugin | Category | Purpose |
|---|---|---|
| `advanced-delegation` | tools | Extra `delegate_task` modes (model-routed, skill-routed) |
| `agent-importers` | tools | Import OpenClaw, Claude Code, Codex, Copilot, OpenCode configs |
| `bubblewrap` | tools | Sandboxed terminal backend (Linux bwrap per command) |
| `camofox` | web | Anti-detection Firefox backend for scraping |
| `hermes-security` | tools | Automated security review (threat model + chunked review) |
| `langfuse` | general | Full observability (traces, costs, usage per turn) |
| `mcp-serve` | tools | Run Hermes **as an MCP server** for Claude Code, Cursor, Codex |
| `rea` | tools | Reverse engineering (binaries, .NET, Electron, Android, Java) |
| `singularity` | tools | Rootless container backend (Apptainer) for terminal/file/code |
| `snyk` | tools | SAST, deps, containers, IaC, SBOM via Snyk MCP |
| `homeassistant` | platform | HA gateway (state events in, notifications out) |
| `xchat` | platform | X/Twitter DM gateway (E2E encrypted) |

### Verified (13) — Company Integrations
| Plugin | Category | Company |
|---|---|---|
| `apify` | web | Apify (thousands of Actors) |
| `tavily-plugin` | web | Tavily (search/extract/crawl) |
| `tinyfish` | web | **Free** search/fetch backend for `web_search`/`web_extract` |
| `nvidia-app` / `nvidia-broadcast` | tools | NVIDIA (overlay, driver, Broadcast effects) |
| `nvidia-switchyard` | models | Local↔cloud routing with verification gating |
| `cua-spaces` | tools | Cua (isolated Linux/macOS/Windows VMs) |
| `coreweave` | models | Serverless inference with live model discovery |
| `reka-provider` | models | Reka agent-capable models |
| `tripo` | tools | VAST (Tripo 3D generation) |
| `adaption` | tools | Dataset import/augmentation/translation/AutoScientist |
| `pay` / `pay-cli` | tools | HTTP 402/x402/MPP payments in stablecoins |

### Community — High-Signal Picks
| Category | Plugin | What it does |
|---|---|---|
| **Desktop** | `1guy` | Kanban desk over sessions/jobs/todos; cards open titled sessions |
| | `agent-galaxy` | 3D galaxy dashboard of tools, skills, memory, projects |
| | `accessible-session-list` | Keyboard-first, screen-reader session picker |
| **Memory** | `adapt` | Episodic/semantic/procedural/working memory infrastructure |
| | `agent-si` | Anti-hallucination — answers only from stored facts |
| **Web** | `anysearch` | Multi-backend search with fallback chains |
| | `a11y-lens` | Accessibility testing (axe-core + headless Chromium) |
| | `aeorank` | 62-rule Technical SEO + AEO/GEO audit engine |
| **Automation** | `abeyance` | Cron jobs that wait for you (pause at approval steps) |
| | `accountability-partner` | Saves promises, checks in on them |
| **Tools** | `pilot` | Real TTY via tmux (ssh, vim, REPLs, interactive CLIs) |
| | `piloterr` | 54 web scraping tools via Piloterr API |
| | `1toolring` | One key → thousands of pay-per-call tools (search, maps, shopping) |
| **Voice** | `airpods-approvals` | Hear approvals in AirPods, nod/shake to approve |
| **Platform** | `agentline` | Real phone number for Hermes (voice calls → transcripts) |
| | `3ds-platform` | Chat from a Nintendo 3DS (homebrew) |

## Install / Enable Workflow

```bash
# Browse visually: https://hermes-agent.nousresearch.com/docs/plugins

# Install by catalog name
hermes plugins install <name>
# Prompts for required env vars, then asks "Enable now?"

# Or install + enable in one step
hermes plugins install <name> --enable

# Enable later
hermes plugins enable <name>

# List installed
hermes plugins list
# Shows: catalog:<tier>@<sha> for catalog installs

# Update to latest catalog pin
hermes plugins update <name>

# Disable / remove
hermes plugins disable <name>
hermes plugins remove <name>
```

## Pilot Plugin Detail (TTY via tmux)

**`pilot`** — gives Hermes a real interactive TTY via private `tmux` server.

### What it enables (built-in `terminal` cannot do)
| Scenario | Built-in `terminal` | With `pilot` |
|---|---|---|
| `ssh` → multiple commands | ❌ Connection closes | ✅ Persistent session |
| `vim` / `nano` / `htop` / `fzf` / `lazygit` | ❌ No TTY | ✅ Full TUI support |
| Python/Node REPL → keep variables | ❌ Fresh process each call | ✅ State persists |
| `gh auth login` (interactive OAuth) | ❌ Prompts fail | ✅ Types keys, waits |
| Installer prompts (`npm create`, `cargo init`) | ❌ Can't answer | ✅ `pilot_expect` scripts flow |
| Scrollback search / history | ❌ Last stdout only | ✅ `pilot_search` regex |
| Human takes over mid-task | ❌ Impossible | ✅ `hermes pilot attach` |
| File transfer to/from remote shell | ❌ | ✅ `pilot_upload` / `pilot_download` |

### Tools (24)
`pilot` (full loop), `pilot_open`, `pilot_screen`, `pilot_type`, `pilot_wait`, `pilot_list`, `pilot_status`, `pilot_attach`, `pilot_close`, `pilot_killall`, `pilot_run`, `pilot_expect`, `pilot_search`, `pilot_diff`, `pilot_log`, `pilot_signal`, `pilot_resize`, `pilot_rename`, `pilot_health`, `pilot_upload`, `pilot_download`, `pilot_send`, `pilot_snapshot`, `pilot_cleanup`

### Backend mode
```bash
hermes pilot backend on      # makes every `terminal` call use persistent tmux shell
hermes gateway restart       # required once
hermes pilot backend off     # revert
```
Requires `tmux` 3.x on PATH. No Python deps. MIT license.

## Verification Checklist

- [ ] Catalog entry exists at `https://hermes-agent.nousresearch.com/docs/plugins/<name>`
- [ ] Tier matches need (Official/Verified for production, Community for experimentation)
- [ ] `requires_hermes` ≤ your version
- [ ] Capabilities declared (tools, hooks, middleware, required env vars)
- [ ] Disclosure read — know what data leaves your machine
- [ ] `hermes plugins validate` passes (run on plugin dir)
- [ ] Install with `--enable` or enable after
- [ ] Test with `hermes plugins list` → shows `catalog:<tier>@<sha>`
