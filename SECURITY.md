# Security Policy

## Supported Versions

Only the latest `main` branch receives security attention.

## Reporting a Vulnerability

If you discover a security issue in a published skill (e.g., a command that exfiltrates data, a hardcoded secret, or an unsafe default), please open a private security advisory on GitHub or email the maintainer directly. Do not file a public issue until the issue is assessed and mitigated.

## Publishing Checklist (for maintainers)

Before merging any skill addition or update:

1. **Run the validator**
   ```bash
   python3 scripts/validate_skills.py
   ```
   Must pass with zero errors. Warnings are acceptable but should be reviewed.

2. **Verify no literal secrets**
   - The validator scans for AWS keys (`AKIA...`), GitHub tokens (`ghp_...`), OpenAI keys (`sk-...`), Anthropic keys (`sk-ant-...`), Slack tokens (`xoxb-...`), and private key blocks.
   - If a match is found, the build fails. Sanitize the skill before publishing.

3. **Check for embedded `.git` directories**
   - Vendored repositories under `skills/` are forbidden. The validator catches these.

4. **Review risk patterns**
   - The validator flags: `pip install`, `curl|sh`, `sudo`, `crontab`, writes to `~/.hermes|~/.config|~/.ssh|~/.aws`, credential setup keywords, `eval/exec`.
   - These are warnings, not errors. They indicate the skill documents or uses privileged operations. Ensure the skill's documentation makes the risk clear to users.

5. **Confirm routing indexes are current**
   - `routing/skill-index.json`, `routing/skill-index.md`, and `routing/skill-router.md` must match the published `skills/` tree.
   - Run `python3 scripts/sync_publishable_from_runtime.py --apply` to regenerate.

6. **No runtime artifacts**
   - The sync script excludes: `.archive`, `.curator_backups`, `.git`, `.hub`, `.locks`, virtualenvs, `node_modules`, `__pycache__`, `site-packages`, `venv`, `plugins`, `examples`.
   - Binary suffixes excluded: `.db`, `.dylib`, `.gz`, `.key`, `.o`, `.otf`, `.pack`, `.pem`, `.pyc`, `.pyo`, `.so`, `.sqlite`, `.tar`, `.ttc`, `.ttf`, `.zip`.

7. **Sanitization applied**
   - Absolute paths (`~/...`) replaced with `~`.
   - NTFS mount paths (`~/...`) replaced with `~`.
   - Secret patterns redacted to `*_EXAMPLE_REDACTED` placeholders.

## Threat Model

This repository is a **distribution point for automation skills**. The skills themselves are not executed by the repository CI — they are copied by end users into their local Hermes runtime (`~/.hermes/skills/`). The risk surface is:

- **Supply chain**: A malicious skill could be published that, when loaded by a user, executes harmful commands.
- **Credential leakage**: A skill could contain hardcoded secrets that get published.
- **Misleading documentation**: A skill could claim to do X but actually do Y.

The validator and sync script are the primary mitigations. They are not a substitute for user review.

## User Responsibility

**You are responsible for what you install.** Before adding a skill to your runtime:

1. Read the `SKILL.md` front-to-back.
2. Check any referenced scripts, templates, or supporting files.
3. Verify commands that write to your filesystem, install packages, or handle credentials.
4. Test in a sandbox or disposable environment if the skill touches sensitive areas.

## License

This repository uses the MIT license for its own tooling (scripts, routing, README). Individual skills may have their own licenses — see each skill's folder for details.