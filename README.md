# 🧠 Hermes Agent Skills

> **115 production-ready skills** for [Hermes Agent](https://github.com/nousresearch/hermes-agent) — covering software development, research, productivity, creative tooling, autonomous AI agents, devops, and more.

[![Skills](https://img.shields.io/badge/skills-115-blue)](https://github.com/theskylighter/hermes-skills-public/tree/main/skills)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Hermes](https://img.shields.io/badge/powered%20by-Hermes%20Agent-purple)](https://github.com/nousresearch/hermes-agent)
[![Validation](https://img.shields.io/badge/validated-CI%20passing-brightgreen)](#validation--safety)
[![Last Updated](https://img.shields.io/badge/updated-December%202026-orange)](https://github.com/theskylighter/hermes-skills-public/commits/main)

---

## 🚀 Quick Install (3 Ways)

### Method 1: Hermes Skills Hub CLI (Recommended) ⚡
Install any skill directly from your agent — with security scan and confirmation prompt:

```bash
# Preview a skill (installs nothing)
hermes skills inspect theskylighter/hermes-skills-public/skills/software-development/github

# Install a skill
hermes skills install theskylighter/hermes-skills-public/skills/software-development/github

# Add this repo as a permanent tap for auto-updates
hermes skills tap add theskylighter/hermes-skills-public

# Browse all available skills from all taps
hermes skills browse

# Search across all hub sources
hermes skills search "github"
```

### Method 2: Direct URL Install
Install a single skill via raw GitHub URL:

```bash
hermes skills install https://raw.githubusercontent.com/theskylighter/hermes-skills-public/main/skills/software-development/github/SKILL.md
```

### Method 3: Manual Clone (Full Control)
Clone locally, validate, then copy only what you need:

```bash
# 1. Clone & validate
git clone https://github.com/theskylighter/hermes-skills-public.git
cd hermes-skills-public
python3 scripts/validate_skills.py

# 2. Install ONE reviewed skill (safest)
mkdir -p ~/.hermes/skills/software-development
rsync -a skills/software-development/github/ \
     ~/.hermes/skills/software-development/github/

# 3. Or bulk install with DRY-RUN first
rsync -an skills/ ~/.hermes/skills/   # preview changes
rsync -a  skills/ ~/.hermes/skills/   # apply (remove -n after confirming)
```

> 💡 **Tip:** After installing, restart Hermes or run `/skills reload` in your agent. Skills auto-discover on startup.

---

## 📚 Skills Catalog (115 Skills × 39 Categories)

| Category | Skills | Highlights |
|----------|-------:|------------|
| **Productivity** | 20 | Airtable, Box, Google Workspace, Notion, Microsoft Office, PDF, PowerPoint, xlsx, financial analysis, itinerary PDF, maps, meeting actions, discount codes, career pivot |
| **Software Development** | 18 | GitHub PR/issues/review, code review, systematic debugging, TDD, spike, simplify-code, dogfood QA, reverse engineering, Node/Python debugging, codebase inspection, C++ design patterns, OOAD projects |
| **Creative** | 13 | Architecture diagrams, Manim animations, ASCII video, Excalidraw, p5js, GSAP, Baoyu infographics, LaTeX Beamer, frontend slides, humanizer, songwriting/Suno, popular web designs (54 systems), study site builder |
| **Research** | 9 | arXiv, multi-source research, grounded citations, LLM wiki, academic course collection, defense guides, competitor news monitor, consumer purchase guide, daily research brief |
| **Autonomous AI Agents** | 9 | Hermes, Claude Code, Codex, OpenCode, Copilot, computer-use, intelligent engagement, YouTube engagement, CLI agents |
| **DevOps** | 4 | GPU OOM guard, SDLC review, sysaudit, systemd user daemons |
| **Apple/macOS** | 4 | Apple Notes, Reminders, FindMy, iMessage via CLI |
| **Media** | 4 | GIF search (Tenor), image OCR, audio spectrograms (songsee), YouTube content/transcripts |
| **Travel** | 3 | Google Places, Google Weather, Indian trip planner |
| **Life Coach** | 3 | Personal life coach, daily task management, weekly review |
| **Vox Reel Maker** | 3 | Vox-style animated reels with Claude |
| **Email** | 2 | Inbox triage, Himalaya CLI (IMAP/SMTP) |
| **Interview Prep** | 2 | Resume-based prep, resume roast + question tree |
| **Discord** | 2 | API posting, quiz integration for cron |
| **Company Guide Researcher** | 2 | Campus interview-prep guide builder |
| **Cron** | 2 | Scheduler + job management/debugging |
| **Note Taking** | 1 | Obsidian vault read/search/create/edit |
| **Web** | 1 | Blocked page recovery (403/429, paywall, WAF, bot wall) |
| **Social Media** | 1 | X/Twitter via xurl CLI |
| **CDP Browser Control** | 1 | Control visible Chromium via CDP |
| **GitHub Readme Automation** | 1 | Automate README with screenshots/video |
| **Document Processing** | 1 | Technical markdown formatting |
| **Document Restructuring** | 1 | Reorder/merge large markdown docs |
| **Latex** | 1 | Compile with tectonic/XeTeX, Beamer template matching |
| **Niri Computer Use** | 1 | Control Niri Wayland compositor |
| **Omniroute Web Backend** | 1 | Route web search/extract via local gateway |
| **Personal Life Coach** | 1 | AI life coach & tracking system |
| **Subject Primer Builder** | 1 | Exam-prep primer for any university course |
| **Resume Interview Simulation** | 1 | Resume roast + interview question tree |
| **Self-Improving Briefing** | 1 | Self-improving research briefing agent |
| **Web Form Automation** | 1 | Pitfalls & best practices |
| **YouTube WatchLater Reminder** | 1 | Weekly playlist digest to Discord |

> **Full skill list** → [`skills/`](skills/) directory | **Search skills** → `hermes skills search "<keyword>"`

---

## ⚡ Quick Start Examples

Once skills are installed, just **ask naturally** — Hermes auto-discovers the right skill:

```bash
# Software Development
"Review this GitHub PR for security issues"          → loads github + requesting-code-review
"Debug this Python script remotely"                   → loads python-debugpy
"Generate a changelog from git history"               → loads changelog-from-git (community)
"Set up TDD for a new feature"                        → loads test-driven-development

# Research & Analysis
"Find papers on transformer architectures"            → loads arxiv
"Research competitor pricing for our product"         → loads competitor-news-monitor
"Build a citation-backed brief on this topic"         → loads grounded-citations + multi-source-research

# Creative & Content
"Create an architecture diagram for our system"       → loads architecture-diagram
"Make a Manim animation explaining this algorithm"    → loads manim-video
"Generate a presentation from this outline"           → loads frontend-slides / latex-beamer-presentation

# Productivity & Automation
"Extract action items from this meeting transcript"   → loads meeting-action-items
"Convert this PDF to structured data"                 → loads pdf + document-to-action-items
"Plan my week with adaptive nudges"                   → loads weekly-review-planning + daily-task-management

# DevOps & Infrastructure
"Check my GPU memory before training"                 → loads oom-gpu-memory-guard
"Audit this docker-compose for security"              → loads docker-compose-auditor (community)
"Set up a systemd user service"                       → loads systemd-user-daemons

# Autonomous Agents
"Delegate this task to Claude Code"                   → loads claude-code
"Run this with OpenCode"                              → loads opencode
"Schedule a cron job that posts to Discord"           → loads cron-scheduler + discord-api-posting
```

> **Pro tip:** Skills expose slash commands too (e.g., `/github`, `/arxiv`, `/manim-video`). Type `/` in Hermes to see all available commands.

---

## 🔍 Discover & Search Skills

| Method | Command | Best For |
|--------|---------|----------|
| **Natural language** | Just ask Hermes | "Help me debug this" — agent picks the skill |
| **CLI search** | `hermes skills search "keyword"` | Finding skills by topic across all taps |
| **CLI browse** | `hermes skills browse` | Exploring all installed + hub skills visually |
| **GitHub repo** | Browse [`skills/`](skills/) | Reading full skill docs before install |
| **Category index** | See table above | Quick category-level overview |

### Skill Discovery Tips
- **Descriptions matter:** Hermes matches your request to skill `description` fields — be specific
- **Tags help:** Skills include `tags: [tag1, tag2]` in frontmatter for finer discovery
- **Multiple skills compose:** Complex tasks often chain 2-3 skills automatically

---

## 🛡️ Security & Trust Model

> **Treat every external skill as untrusted until you review it.**

### Repository Safeguards
- ✅ **Automated validation** on every commit (`scripts/validate_skills.py`)
- ✅ **Secret scanning** — catches API keys, tokens, passwords in skills
- ✅ **Risk pattern detection** — flags pipe-to-shell, package installs, persistence hooks, credential setup, dynamic execution
- ✅ **No embedded `.git` repos** — prevents supply-chain surprises
- ✅ **Strict mode available** — `python3 scripts/validate_skills.py --strict` for curated subsets

### Your Responsibility
- 🔍 **Read the skill** before installing — check `SKILL.md`, `scripts/`, `references/`
- 🔐 **Never hardcode credentials** — skills should use environment variables
- ⚠️ **Review commands** that write to `~/.hermes`, `~/.config`, browser state, MCP config, credential stores
- 🚫 **Don't auto-execute** installer scripts, browser automation, MCP servers, trading/funds workflows, or destructive commands just because a skill mentions them

> See [SECURITY.md](SECURITY.md) for the full security policy, publishing checklist, and vulnerability reporting.

---

## 🤔 Why This Repo?

| Feature | This Repo | Typical Skill Repos |
|---------|-----------|---------------------|
| **Skill count** | 115 curated skills | 10-50 (often unmaintained) |
| **Validation pipeline** | CI + secret scan + risk patterns | Manual or none |
| **Install methods** | 3 (Hub CLI, URL, manual) | 1 (manual copy) |
| **Categories** | 39 organized domains | Flat or messy |
| **Skill format** | Strict SKILL.md standard (triggers, steps, pitfalls, verification) | Inconsistent |
| **Maintenance** | Synced from live runtime + auto-publish | Sporadic |
| **Documentation** | Per-skill README + this index | Often missing |
| **License clarity** | MIT + per-folder attribution | Often unclear |

**Built for real workflows:** These skills are extracted from a production Hermes runtime — they're not theoretical examples. Each has been validated, used, and refined in actual agent operations.

---

## 📖 Documentation & Links

| Resource | Link |
|----------|------|
| **Hermes Agent (core framework)** | https://github.com/nousresearch/hermes-agent |
| **Hermes Agent Docs** | https://hermes-agent.nousresearch.com/docs |
| **Skills Hub CLI Reference** | `hermes skills --help` |
| **Skill Authoring Guide** | [`skills/software-development/hermes-agent-skill-authoring/`](skills/software-development/hermes-agent-skill-authoring/) |
| **Validation Script** | [`scripts/validate_skills.py`](scripts/validate_skills.py) |
| **Sync from Runtime** | [`scripts/sync_publishable_from_runtime.py`](scripts/sync_publishable_from_runtime.py) |

---

## 🛠️ Contributing

We welcome new skills, fixes, and improvements!

### Quick Contribution Steps
1. **Fork** this repository
2. **Create** your skill in the appropriate `skills/<category>/<skill-name>/` directory
3. **Follow the standard format** (see below)
4. **Validate** locally: `python3 scripts/validate_skills.py`
5. **Submit a PR** with a clear description

### Skill Format (Required)
Every skill **must** be a `SKILL.md` with YAML frontmatter + these sections:

```markdown
---
name: skill-name-kebab-case
description: One-line summary of what this skill does and when to use it
tags: [tag1, tag2, tag3]
---

## Triggers
When to load this skill (natural language patterns, keywords, contexts)

## Steps
1. First concrete step with exact command
2. Second step with exact command
3. Verification: `command to confirm it worked`

## Pitfalls
- Watch out for X (common mistake)
- Avoid Y (anti-pattern)
- Note about Z (edge case)

## Verification
How to verify the skill executed correctly (output, file, state change)
```

### Quality Checklist
- [ ] Clear `description` for auto-discovery
- [ ] Specific `triggers` (not "when you need X")
- [ ] Numbered steps with **exact commands** (copy-paste runnable)
- [ ] `Pitfalls` section with real gotchas
- [ ] `Verification` step that proves success
- [ ] No hardcoded secrets — use `${ENV_VAR}` patterns
- [ ] Passes `python3 scripts/validate_skills.py` (zero errors)
- [ ] License noted in folder if not MIT

### Skill Template
```bash
# Quick scaffold
mkdir -p skills/your-category/your-skill-name
cat > skills/your-category/your-skill-name/SKILL.md << 'EOF'
---
name: your-skill-name
description: What this skill does
tags: [tag1, tag2]
---

## Triggers
When to use this skill

## Steps
1. Step one
2. Step two
3. Verify: `command`

## Pitfalls
- Gotcha 1
- Gotcha 2

## Verification
How to confirm success
EOF
```

---

## 📄 License

**MIT License** — free to use, share, and modify.

> ⚠️ **Attribution note:** Individual skill folders may contain third-party references, generated examples, or copied upstream material with their own licenses. Check each skill's folder for license files or attribution notes. Do not assume all content shares the same license unless explicitly stated.

---

## 🙏 Acknowledgments

- **[Hermes Agent](https://github.com/nousresearch/hermes-agent)** — The AI agent framework by Nous Research
- **[RobinBeraud/hermes-skills](https://github.com/RobinBeraud/hermes-skills)** — Daily skill publishing pipeline inspiration
- **[ciberjohn/Hermes-Skills](https://github.com/ciberjohn/Hermes-Skills)** — Natural-language install pattern & slash commands
- **[itgoyo/hermes-skills](https://github.com/itgoyo/hermes-skills)** — Category organization & badge style
- **[Undermybelt/hermes-skills](https://github.com/Undermybelt/hermes-skills)** — Security model & validation rigor
- **[addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)** — Production-grade skill engineering standards
- **Community contributors** — Skills, fixes, feedback, and real-world testing

---

## 📊 Repository Stats

![Stars](https://img.shields.io/github/stars/theskylighter/hermes-skills-public?style=social)
![Forks](https://img.shields.io/github/forks/theskylighter/hermes-skills-public?style=social)
![Issues](https://img.shields.io/github/issues/theskylighter/hermes-skills-public)
![Last Commit](https://img.shields.io/github/last-commit/theskylighter/hermes-skills-public)

---

<p align="center">
  <strong>Made with ❤️ for the Hermes Agent community</strong><br>
  <em>Star ⭐ this repo if it helps you build better agents!</em>
</p>