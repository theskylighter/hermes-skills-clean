#!/usr/bin/env python3
"""Auto-sync skills repo and notify via Hermes messaging."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
HERMES_CLI = "hermes"

def run(cmd, cwd=None):
    result = subprocess.run(cmd, shell=True, cwd=cwd or REPO_ROOT, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr

def notify(message, platform="discord"):
    """Send notification via Hermes CLI."""
    try:
        if platform == "discord":
            subprocess.run([HERMES_CLI, "chat", "-q", f"Send Discord message: {message}"], timeout=30)
        elif platform == "telegram":
            subprocess.run([HERMES_CLI, "chat", "-q", f"Send Telegram message: {message}"], timeout=30)
    except Exception:
        pass  # Best effort

def main():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    
    # Step 1: Sync
    ok, out, err = run("python3 scripts/sync_publishable_from_runtime.py --apply")
    if not ok:
        msg = f"❌ [{timestamp}] hermes-skills sync FAILED\n```\n{err[:500]}\n```"
        notify(msg)
        return 1
    
    # Step 2: Validate
    ok, out, err = run("python3 scripts/validate_skills.py")
    if not ok:
        msg = f"❌ [{timestamp}] hermes-skills validation FAILED\n```\n{err[:500]}\n```"
        notify(msg)
        return 1
    
    # Step 3: Check if there are changes
    ok, out, err = run("git status --porcelain")
    if not out.strip():
        msg = f"✅ [{timestamp}] hermes-skills sync OK — no changes"
        notify(msg)
        return 0
    
    # Step 4: Commit & push
    ok, out, err = run("git add -A")
    if not ok:
        notify(f"❌ [{timestamp}] git add failed: {err}")
        return 1
    
    commit_msg = f"auto-sync: {datetime.now().strftime('%Y-%m-%d')}"
    ok, out, err = run(f"git commit -m '{commit_msg}'")
    if not ok:
        notify(f"❌ [{timestamp}] git commit failed: {err}")
        return 1
    
    ok, out, err = run("git push")
    if not ok:
        notify(f"❌ [{timestamp}] git push failed: {err}")
        return 1
    
    # Success notification with summary
    try:
        summary = json.loads(subprocess.run(
            "python3 scripts/sync_publishable_from_runtime.py --json",
            shell=True, cwd=REPO_ROOT, capture_output=True, text=True
        ).stdout)
        skills_count = summary.get("publishable_entries", 0)
        categories = summary.get("categories", {})
    except Exception:
        skills_count = "?"
        categories = {}
    
    cat_lines = "\n".join(f"  • {k}: {v}" for k, v in sorted(categories.items()))
    msg = f"""✅ [{timestamp}] hermes-skills **auto-synced & pushed**

**Skills:** {skills_count} published
**Categories:** {len(categories)}
{cat_lines}
**Commit:** `{commit_msg}`"""
    
    notify(msg)
    return 0

if __name__ == "__main__":
    sys.exit(main())
