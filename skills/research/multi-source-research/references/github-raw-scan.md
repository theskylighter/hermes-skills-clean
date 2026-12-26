---
name: github-raw-scan
description: Deep GitHub repo scanning via raw.githubusercontent.com when the API is unavailable, blocked, or rate-limited.
version: 1.0.0
---
# GitHub Raw URL Deep Scan

Use when the GitHub REST API (`api.github.com`) is unavailable, blocked, rate-limited, or returning empty results, but you need to read actual file contents from a repository.

## When to Use

- GitHub API returns 0 results, empty arrays, or is blocked by network security
- You need actual source code (not just READMEs) from a public GitHub repo
- The `gh` CLI is not available or not authenticated
- You are profiling a user's GitHub portfolio for interview prep, research, or review

## Method: raw.githubusercontent.com

The raw content URL bypasses the API entirely:

```
https://raw.githubusercontent.com/<owner>/<repo>/<branch>/<path-to-file>
```

Default branch is usually `main`. Try `master` if `main` fails.

## Procedure

**1. Get the repo list.** Use whatever method works — web_search for the profile page, web_extract the GitHub profile URL, or terminal `curl` if the API works partially.

**2. For each repo you want to scan, identify key files:**
   - README.md (overview)
   - Source files in the main language (e.g., `.py`, `.js`, `.ts`, `.cpp`)
   - Config files (`package.json`, `requirements.txt`, etc.)
   - Entry points (`main.py`, `app.js`, `index.ts`, etc.)

**3. Fetch each file via raw URL:**

```python
import requests

def get_raw(owner, repo, filepath, branch="main"):
    url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{filepath}"
    r = requests.get(url, timeout=10)
    if r.status_code == 200:
        return r.text
    # fallback to master
    r = requests.get(url.replace(f"/{branch}/", f"/master/"), timeout=10)
    if r.status_code == 200:
        return r.text
    return None
```

**4. Handle common failure modes:**
   - **404**: file doesn't exist at that path/branch. Try the other branch. Try common alternative paths.
   - **403**: file is not accessible (rare for public repos). Skip.
   - **Empty response**: repo may be empty or file may be zero bytes. Skip.
   - **Rate limiting**: raw.githubusercontent.com rarely rate-limits for read-only access, but slow down if you hit it.

**5. Organize findings by repo** — for each repo capture: language, approximate size (from repo listing), key files and their purposes, standout technical details, and interview-relevant depth indicators.

## Pitfalls

- **Branch mismatch.** The default branch may be `master` not `main`, or something else entirely. Always try both.
- **Path depth.** Files in subdirectories need the full path from repo root. A file at `src/utils/helper.py` needs `https://raw.githubusercontent.com/owner/repo/main/src/utils/helper.py`.
- **Large files.** Some repos contain large binaries or generated files (e.g., `node_modules`, build artifacts). Skip anything over a few MB.
- **Forks.** A fork may have diverged from upstream. Check if it's a fork (the GitHub repo listing shows this) — if it is, the content may be closer to upstream than the fork owner's own work.
- **Empty repos / skeleton repos.** Some repos have only a README or are template repos with no real code. Identify these early and don't waste depth on them.
- **Missing README.** Not all repos have a README. Don't treat "no README" as "no information" — the source code is the information.

## Example: Scanning a Profile

For a full profile scan, iterate over the repo list and fetch key files for each. Organize output per repo with: name, language, size, created/last pushed dates, list of fetched files with line counts, and a short assessment of what the project demonstrates.

```python
import requests

owner = "theskylighter"
repos_to_scan = {
    "automatic-captive-portal-login": ["src/login.py", "src/service.py", "README.md", "install.sh"],
    "Multi-Agent-Data-Analytics-Engine": ["agents/sql_analyst.py", "Models/schema.py", "README.md"],
    # ... etc
}

for repo_name, files in repos_to_scan.items():
    print(f"\n{'='*60}")
    print(f"PROJECT: {repo_name}")
    for filepath in files:
        content = get_raw(owner, repo_name, filepath)
        if content:
            print(f"\n--- {filepath} ({len(content)} chars) ---")
            print(content[:2000])
```

## See Also

- `github` skill for `gh` CLI-based workflows when the API is available
- `multi-source-research` for the broader research sweep methodology
