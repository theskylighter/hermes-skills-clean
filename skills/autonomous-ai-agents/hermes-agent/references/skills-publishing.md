# Publishing Hermes Skills to GitHub

Curated export of local `~/.hermes/skills/` to a public GitHub repo with automated sanitization, validation, and CI.

## When to Use

- You want to share your Hermes skills publicly
- You need zero sensitive data in the published repo (no Discord IDs, paths, emails, tokens)
- You want automated daily sync with notifications
- You want users to install via `hermes skills tap add` or direct URL

## Architecture

```
~/.hermes/skills/ (source of truth, runtime)
    |
    | sync_publishable_from_runtime.py --apply
    v
~/hermes-skills/ (publish repo, sanitized)
    |-- skills/           # 115+ skills, sanitized
    |-- scripts/          # sync + validate scripts
    |-- routing/          # skill-index.json, skill-index.md, skill-router.md
    |-- .github/workflows/validate.yml  # CI
    |-- README.md, SECURITY.md, .gitignore
    v
GitHub (theskylighter/hermes-skills-public)
```

## Sanitization Rules (Applied by Sync Script)

| Pattern | Replacement |
|---|---|
| AWS keys (`AKIA...`) | `AKIA_EXAMPLE_REDACTED` |
| GitHub tokens (`ghp_...`) | `ghp_EXAMPLE_REDACTED` |
| OpenAI keys (`sk-...`) | `sk-EXAMPLE-REDACTED` |
| Anthropic keys (`sk-ant-...`) | `sk-ant-EXAMPLE-REDACTED` |
| Slack tokens (`xoxb-...`) | `xoxb-EXAMPLE-REDACTED` |
| Private key blocks | `-----BEGIN REDACTED PRIVATE KEY-----` |
| Discord snowflakes (17-19 digits) | `SNOWFLAKE_ID_PLACEHOLDER` |
| Known Discord IDs | `DISCORD_CHANNEL_ID_PLACEHOLDER` / `DISCORD_THREAD_ID_PLACEHOLDER` |
| Absolute paths `~/` | `~/` |
| NTFS mount `~/` | `~/` |
| Git config name/email | `YOUR_NAME` / `YOUR_EMAIL` |
| Frontmatter `author: EXAMPLE_AUTHOR` | `author: YOUR_NAME` |
| Captive portal usernames | `YOUR_USERNAME` |

## Excluded from Publication

- `.archive/`, `.curator_backups/`, `.hub/`, `.locks/`
- Virtualenvs, `node_modules/`, `__pycache__/`, `site-packages/`, `plugins/`, `examples/`
- Binary suffixes: `.db`, `.key`, `.pem`, `.gz`, `.zip`, `.so`, `.dylib`, `.ttf`, `.otf`, `.sqlite`, `.tar`
- Files: `.env`, `.env.*`, `.DS_Store`, `.python-version`, `.curator_ledger.jsonl`, `.curator_state`, `.bundled_manifest`, `.usage.json`
- Skill prefixes: `identity/`, `reward-ops/`, `web3/`

## Publishing Workflow

### 1. Initial Setup (one time)

```bash
# Create clean publish repo (no history of sensitive data)
mkdir -p ~/hermes-skills
cd ~/hermes-skills
python3 ~/.hermes/skills/autonomous-ai-agents/hermes-agent/scripts/sync_publishable_from_runtime.py --apply
# Copy scripts, workflow, README, SECURITY.md, .gitignore from template or existing publish repo
cp -r ~/.hermes/skills/autonomous-ai-agents/hermes-agent/scripts/ .
cp -r ~/.hermes/skills/autonomous-ai-agents/hermes-agent/.github/ .
# Add README.md, SECURITY.md, .gitignore
# Then:
git init && git branch -m main
git config user.name "YOUR_NAME" && git config user.email "YOUR_EMAIL"
git add -A && git commit -m "Initial publish: N Hermes skills with sanitization pipeline"
gh repo create YOUR_HANDLE/hermes-skills --public --source=. --push
```

### 2. Daily Auto-Sync (Cron)

```bash
# Create cron job via Hermes
cronjob_manage action=create \
  name="auto-sync-hermes-skills-repo" \
  script="auto_sync_hermes_skills.py" \
  schedule="0 2 * * *" \
  timezone="Asia/Kolkata" \
  no_agent=true \
  deliver="origin" \
  failure_deliver="origin"
```

The script (`~/.hermes/scripts/auto_sync_hermes_skills.py`):
1. Runs `sync_publishable_from_runtime.py --apply`
2. Runs `validate_skills.py` (must pass with 0 errors)
3. If changes: `git add -A && git commit -m "auto-sync: YYYY-MM-DD" && git push`
4. Sends Discord notification to origin chat (success/failure with stats)

### 3. Manual Sync

```bash
cd ~/hermes-skills
python3 scripts/sync_publishable_from_runtime.py --apply
python3 scripts/validate_skills.py
git add -A && git commit -m "sync: description" && git push
```

## Validation (CI + Local)

`validate_skills.py` checks:
- Every `SKILL.md` has YAML frontmatter with `name` and `description`
- No duplicate skill names
- No embedded `.git` directories under `skills/`
- No literal secret patterns (AWS, GitHub, OpenAI, Anthropic, Slack, private keys)
- Risk patterns flagged as warnings: `pip install`, `curl|sh`, `sudo`, `crontab`, writes to `~/.hermes`, credential setup, `eval/exec`
- Routing index parity with published `skills/` tree

Run locally before push:
```bash
python3 scripts/validate_skills.py
```

CI (`.github/workflows/validate.yml`) runs on every push/PR.

## User Installation

```bash
# Via skills tap (recommended)
hermes skills tap add YOUR_HANDLE/hermes-skills
hermes skills install YOUR_HANDLE/hermes-skills/autonomous-ai-agents/claude-code

# Direct from raw URL
hermes skills install https://raw.githubusercontent.com/YOUR_HANDLE/hermes-skills/main/skills/autonomous-ai-agents/claude-code/SKILL.md

# Manual clone
mkdir -p ~/.hermes/skills/external && cd $_
git clone https://github.com/YOUR_HANDLE/hermes-skills.git
hln -s $(pwd)/hermes-skills/skills/autonomous-ai-agents/claude-code ~/.hermes/skills/autonomous-ai-agents/claude-code
```

## Adding New Skills Later

1. Create/edit skill in `~/.hermes/skills/category/skill-name/` as normal
2. Run sync: `python3 scripts/sync_publishable_from_runtime.py --apply && python3 scripts/validate_skills.py`
3. Commit + push (or let cron handle it)

## Pitfalls

- **Never push the old repo with sensitive history** — create a fresh repo from sanitized files
- **Always run validation before push** — CI will catch secrets, but local catch is faster
- **Discord snowflakes are 17-19 digits** — the generic pattern catches most, but add known IDs explicitly
- **Author fields in frontmatter** — must be sanitized to `YOUR_NAME`
- **`routing/skill-index.json` must match `skills/`** — sync script regenerates it
- **Cron job script path** — must be in `~/.hermes/scripts/` (relative), not absolute
- **Notifications** — `deliver: origin` sends to the chat where cron was created; use `deliver: telegram` for Telegram

## Files to Keep in Publish Repo Template

```
.github/workflows/validate.yml      # CI validation
scripts/sync_publishable_from_runtime.py
scripts/validate_skills.py
scripts/auto_sync_hermes_skills.py  # cron script (copy to ~/.hermes/scripts/)
README.md                           # category table + install instructions
SECURITY.md                         # publishing checklist + threat model
.gitignore                          # Python, OS, IDE
routing/                            # generated by sync
```

## Cron Script Template (`~/.hermes/scripts/auto_sync_hermes_skills.py`)

```python
#!/usr/bin/env python3
import json, subprocess, sys
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path("~/hermes-skills")

def run(cmd):
    r = subprocess.run(cmd, shell=True, cwd=REPO_ROOT, capture_output=True, text=True)
    return r.returncode == 0, r.stdout, r.stderr

def notify(msg):
    subprocess.run(["hermes", "chat", "-q", f"Send Discord message: {msg}"], timeout=30)

def main():
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    ok, out, err = run("python3 scripts/sync_publishable_from_runtime.py --apply")
    if not ok: notify(f"❌ [{ts}] sync FAILED\n```{err[:500]}```"); return 1
    ok, out, err = run("python3 scripts/validate_skills.py")
    if not ok: notify(f"❌ [{ts}] validation FAILED\n```{err[:500]}```"); return 1
    ok, out, err = run("git status --porcelain")
    if not out.strip(): notify(f"✅ [{ts}] sync OK — no changes"); return 0
    run("git add -A"); run(f"git commit -m 'auto-sync: {datetime.now().strftime('%Y-%m-%d')}'"); run("git push")
    summary = json.loads(subprocess.run("python3 scripts/sync_publishable_from_runtime.py --json", shell=True, cwd=REPO_ROOT, capture_output=True, text=True).stdout)
    cats = '\n'.join(f"  • {k}: {v}" for k,v in sorted(summary.get('categories',{}).items()))
    notify(f"✅ [{ts}] hermes-skills auto-synced & pushed\n**Skills:** {summary.get('publishable_entries','?')}\n**Categories:** {len(summary.get('categories',{}))}\n{cats}")
    return 0

if __name__ == "__main__": sys.exit(main())
```
