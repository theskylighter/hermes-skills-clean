---
name: hermes-skills-publishing
description: Publish Hermes skills to GitHub with PII sanitization.
version: 0.1.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [skills, publishing, sanitization, pii, github, ci]
    related_skills: [hermes-agent-skill-authoring, cron-scheduler, github]
---

# Publishing Hermes Skills to GitHub

Publish skills from the local Hermes runtime (`~/.hermes/skills/`) to a public GitHub repo without leaking personal info, business data, or git history containing secrets.

## When to Use

- User wants to share their Hermes skills publicly on GitHub
- Adding new skills to an existing public skills repo
- Running the publish pipeline after skills change in the local runtime
- Verifying a public skills repo has zero PII before pushing

Don't use for: writing individual SKILL.md files (use `hermes-agent-skill-authoring`), setting up a cron schedule generally (use `cron-scheduler`), or GitHub auth/PR workflows generally (use `github`).

## Prerequisites

- `gh` CLI authenticated with `repo` scope
- `delete_repo` scope if you may need to delete a leaked repo (`gh auth refresh -h github.com -s delete_repo` — completes via browser device flow, not non-interactive)
- Local runtime skills at `~/.hermes/skills/`
- Auto-sync script at `~/.hermes/scripts/auto_sync_hermes_skills.py` (cronjob_manage needs it there)
- A clean working directory for the publish repo

## Procedure

### 0. Sanitize local source first

The sync script copies FROM `~/.hermes/skills/` verbatim except for patterns it matches. If the source contains real PII (emails, chat IDs, DOB examples, account numbers), the repo gets PII. Sanitize the local source **before** syncing.

```bash
# Edit each affected SKILL.md and reference file in ~/.hermes/skills/
# Replace real PII with placeholders: EMAIL_PLACEHOLDER, TELEGRAM_CHAT_ID_PLACEHOLDER,
# CRON_JOB_ID_PLACEHOLDER, DOB_PLACEHOLDER, USER_NAME, YOUR_USERNAME, ~/
# Then verify with grep across ~/.hermes/skills/
grep -rniE 'shivams\.claw|shivamsinghplays27|shiva\.is\.mtr27|1321684328|a6d3adba47b3|ca4da8323d78|SNOWFLAKE_ID_PLACEHOLDER|15779[0-9]{10,12}|2023[uU][aA][iI]1819|mnit\.ac\.in|\bShivam\b|~|/mnt/OS/Users|50200113981549|HDFC0011602|8077152238|Kshitij Mohanty|04 July 2003' ~/.hermes/skills/ --exclude-dir=.git
# Zero hits required before proceeding
```

### 1. Build the sanitized publish repo

```bash
# Create fresh repo dir (never reuse a repo that had PII in history)
mkdir -p ~/hermes-skills && cd ~/hermes-skills

# Run sync script: copies skills from ~/.hermes/skills/ to skills/, applies sanitization
python3 scripts/sync_publishable_from_runtime.py --apply --json

# Validate
python3 scripts/validate_skills.py
# Expect: 0 errors, empty secret_pattern_counts, 0 routing_missing/stale

# Initialize git with clean history (never force-push over leaked history)
git init -b main
git config user.name "YOUR_NAME"
git config user.email "YOUR_EMAIL"
git add -A
git commit -m "Clean publish: N skills, zero PII"
```

### 2. Create the public repo

```bash
gh repo create theskylighter/hermes-skills --public \
  --description "Curated export of N Hermes Agent skills" \
  --source=. --push
```

Never push to an existing repo that previously contained PII — delete it first (`gh repo delete owner/repo --yes`, needs `delete_repo` scope) and recreate.

### 3. Set up auto-sync cron

```bash
cronjob_manage action=create \
  name="auto-sync-hermes-skills-repo" \
  schedule="0 2 * * *" \
  script="auto_sync_hermes_skills.py" \
  no_agent=true \
  timezone="Asia/Kolkata" \
  deliver="origin"
```

The script runs: sync → validate → git add/commit/push if changes, then notifies via Discord.

## PII Sanitization Rules (zero tolerance)

### Sanitizer scripts must not hardcode real PII

`sync_publishable_from_runtime.py` (and any validator) must use **generic regexes only**. Never hardcode real Discord IDs, Telegram chat IDs, email addresses, roll numbers, personal absolute paths, or captive-portal usernames inside the sanitizer itself — reading the script would leak them.

**Wrong:** `(re.compile(r"\bEXAMPLE_DISCORD_ID\b"), "DISCORD_CHANNEL_ID_PLACEHOLDER")` — the real ID is in source.

**Right:** `(re.compile(r"\b\d{17,19}\b"), "SNOWFLAKE_ID_PLACEHOLDER")` — generic pattern, no real values.

Replace hardcoded literals with generic patterns:
- Discord snowflakes: `r"\b\d{17,19}\b"` → `SNOWFLAKE_ID_PLACEHOLDER`
- Emails: `r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"` → `EMAIL_PLACEHOLDER`
- Paths: `r"/home/[A-Za-z0-9_-]+/"` → `~/` , `r"/mnt/[A-Za-z0-9_-]+/[A-Za-z0-9_-]+/"` → `~/`
- Git config: `r"git config user\.name \"[^"]+\""` → `git config user.name "YOUR_NAME"`
- Roll number (case-insensitive): `r"\b2023[uU][aA][iI]1819\b"` → `YOUR_USERNAME` (catches `YOUR_USERNAME` too)
- Bare usernames (no domain): `r"\bshiva\.is\.mtr27\b"`, `r"\bshivamsinghplays27\b"` → `EMAIL_PLACEHOLDER`
- DOB patterns: `r"\b(0[1-9]|[12][0-9]|3[01])(0[1-9]|1[0-2])[12][0-9]{3}\b"` → `DOB_PLACEHOLDER`

### Routing indexes must sanitize skill descriptions/triggers

`build_runtime_index()` copies skill `description`/`triggers` verbatim into `skill-index.json`. These can contain personal paths (e.g., `~/assessment_oa_db/...`). Apply the same sanitization to description/triggers in `public_index_entry()` / `write_index_md()` before writing index files.

### Skill content docs can contain live production references

Check these for real PII before publishing:
- Real email addresses → `EMAIL_PLACEHOLDER`
- Telegram/Discord chat IDs → `TELEGRAM_CHAT_ID_PLACEHOLDER` / `DISCORD_CHANNEL_ID_PLACEHOLDER`
- Cron job IDs → `CRON_JOB_ID_PLACEHOLDER`
- Personal names → `USER_NAME`
- Absolute paths → `~/`
- Business financial data (account numbers, IFSC, UPI, QR images) → placeholders or exclude

### Binary assets

Exclude `.png`, `.jpg`, `.jpeg`, `.pdf`, `.zip`, `.db`, `.key`, `.pem`, `.sqlite`, `.otf`, `.ttf`, `.so`, `.dylib` via `.gitignore`. Payment QR images and brand assets can contain account numbers/IFSC/UPI.

### Git history must be completely clean

PII in any commit = repo is compromised. **Never force-push over leaked history.** Git history is permanent — even the first commit can contain PII you haven't found yet. Delete the remote repo (`gh repo delete owner/repo --yes`) and recreate from scratch with a single clean commit.

- `gh repo delete` needs the `delete_repo` scope, which requires a browser auth flow. It cannot be done non-interactively.
- Verify the new repo's history is clean with `git log --all -p -S <pattern>` — scan every commit, not just HEAD.

### Verification

Before declaring the repo clean:

```bash
# Clone fresh to a temp dir and scan the tree
rm -rf /tmp/verify-clean
git clone https://github.com/theskylighter/hermes-skills-clean /tmp/verify-clean
cd /tmp/verify-clean

grep -rniE 'shivams\.claw|shivamsinghplays27|shiva\.is\.mtr27|1321684328|a6d3adba47b3|ca4da8323d78|SNOWFLAKE_ID_PLACEHOLDER|15779[0-9]{10,12}|2023[uU][aA][iI]1819|mnit\.ac\.in|\bShivam\b|~|/mnt/OS/Users|50200113981549|HDFC0011602|8077152238|Kshitij Mohanty|04 July 2003' . --exclude-dir=.git
# Zero hits required in the tree

# Scan all git history, not just HEAD — PII in any past commit taints the repo
for pat in shivams\.claw shivamsinghplays27 shiva\.is\.mtr27 1321684328 a6d3adba47b3 ca4da8323d78 SNOWFLAKE_ID_PLACEHOLDER 15779 2023[uU][aA][iI]1819 mnit\.ac\.in \bShivam\b ~ /mnt/OS/Users 50200113981549 HDFC0011602 8077152238; do
  if git log --all -p -S "$pat" -- . 2>/dev/null | grep -q .; then
    echo "❌ $pat found in history"
  fi
done
# Zero hits required in history
```

Also run `python3 scripts/validate_skills.py` — must show 0 errors and empty `secret_pattern_counts`.

## Pitfalls

1. **Hardcoding real PII in the sanitizer script.** The script itself is published; any real ID inside it is a leak. Use generic regexes only.
2. **Routing indexes leaking skill descriptions.** `skill-index.json`/`skill-index.md` copy description text verbatim — sanitize them too (apply `sanitize_description()` to `description`/`triggers` in `public_index_entry()`).
3. **Force-pushing over leaked history.** Git history is permanent; a single leaked commit means the repo must be deleted and recreated from scratch.
4. **Assuming `gh repo delete` works without `delete_repo` scope.** It requires browser auth to add the scope first — not non-interactive.
5. **Committing binary assets.** Payment QR images, brand logos, and screenshots can contain financial data. Exclude via `.gitignore`.
6. **Auto-sync re-leaking after cleanup.** Pause the cron job (`cronjob_manage action=pause job_id=<id>`) during cleanup, resume only after the repo is verified clean.
7. **Syncing local source before sanitizing it.** The sync script copies from `~/.hermes/skills/`; if the source has real PII, the repo gets PII. Sanitize local source first.
8. **Case-insensitive roll numbers.** `YOUR_USERNAME` (uppercase) is different from `YOUR_USERNAME` (lowercase) — match both with `[uU][aA][iI]`.
9. **Bare usernames without domain.** `shivamsinghplays27` and `shiva.is.mtr27` appear without `@gmail.com` — match them separately.

## Quick Reference

```bash
# Full publish cycle
cd ~/hermes-skills
python3 scripts/sync_publishable_from_runtime.py --apply
python3 scripts/validate_skills.py
git add -A && git commit -m "sync: N skills" && git push

# PII scan on fresh clone
git clone <repo-url> /tmp/verify && cd /tmp/verify
grep -rniE 'shivams\.claw|shivamsinghplays27|shiva\.is\.mtr27|1321684328|a6d3adba47b3|ca4da8323d78|SNOWFLAKE_ID_PLACEHOLDER|15779[0-9]{10,12}|2023[uU][aA][iI]1819|mnit\.ac\.in|\bShivam\b|~|/mnt/OS/Users|50200113981549|HDFC0011602|8077152238' . --exclude-dir=.git

# Scan git history too
for pat in shivams\.claw shivamsinghplays27 shiva\.is\.mtr27 1321684328 a6d3adba47b3 ca4da8323d78 SNOWFLAKE_ID_PLACEHOLDER 15779 2023[uU][aA][iI]1819 mnit\.ac\.in \bShivam\b ~ /mnt/OS/Users 50200113981549 HDFC0011602 8077152238; do
  git log --all -p -S "$pat" -- . 2>/dev/null | grep -q . && echo "❌ $pat in history"
done

# Pause/resume cron during cleanup
cronjob_manage action=pause job_id=<id>
cronjob_manage action=resume job_id=<id>
```

## Verification Checklist

- [ ] Sanitizer script uses only generic regexes (no real IDs/emails/paths hardcoded)
- [ ] `skill-index.json` / `skill-index.md` descriptions sanitized
- [ ] All skill content docs free of real emails, chat IDs, cron IDs, names, absolute paths
- [ ] No binary assets committed (.png, .jpg, .pdf, .zip, etc. in .gitignore)
- [ ] Git history has exactly one commit (clean, no leaked predecessors)
- [ ] Fresh clone grep scan: zero PII hits in tree
- [ ] `git log --all -p -S <pattern>`: zero PII hits in history
- [ ] `validate_skills.py`: 0 errors, empty secret_pattern_counts
- [ ] Auto-sync cron paused during cleanup, resumed after verification

---

## Related

- [`hermes-agent-skill-authoring`] — writing individual SKILL.md files (frontmatter, structure, body)
- [`cron-scheduler`] — setting up recurring publish/sync schedules
- [`github`] — GitHub repo creation, PRs, and auth via `gh` CLI
