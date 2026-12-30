---
name: daily-research-brief
description: "Use when running the daily AI research digest cron."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Digest, Obsidian, HackerNews, arXiv, GitHub, Cron]
    category: research
    related_skills: multi-source-research, grounded-citations, arxiv
---

# Daily AI Research Brief

Produces the daily enriched research brief for the `daily-research-brief` Hermes cron:
raw HN/GitHub/arXiv index from the pre-run script -> **enriched brief** in the Obsidian vault -> Discord summary.

## When to Use

- The `daily-research-brief` Hermes cron fires and the pre-run script has written
  `Daily_Research_Index.md` with raw HN/GitHub/arXiv listings.
- The task is to turn that raw index into an **enriched** brief with verified detail, write it into
  the Obsidian vault, and deliver a summary to Discord.

Skip when: the index already has an enriched brief for today (the script itself skips regeneration
after 9 AM), or the user just wants a one-off fact check (use `grounded-citations` instead).

## Fixed paths and identifiers

| Thing | Value |
|---|---|
| Vault root | `~/Documents/Obsidian Vault` |
|| Index file (script-written) | `$VAULT/Hermes/Daily_Research/Daily_Research_Index.md` ||
|| Enriched brief (agent-written) | `$VAULT/Hermes/Daily_Research/Daily_Research_Brief_<YYYY-MM-DD>.md` ||
| Pre-run script | `~/.hermes/scripts/daily_research_brief.sh` |
| Discord channel | `SNOWFLAKE_ID_PLACEHOLDER` |
| Git remote | `git@github.com:theskylighter/Obsidian-Vault.git` |

**Never** write the deliverable to `~/`. The vault is on the NTFS mount; `~/` is not the deliverable location.

## Procedure

**⓪ Check the index is not an empty shell before enriching.** The pre-run script's curl fetches
(HN, GitHub, arXiv) can all time out silently; it then writes a skeleton with empty sections
("No Hacker News stories available", "GitHub fetch failed") and the cron delivers that hollow brief
as if it were real. Read `Daily_Research_Index.md` first: if the HN/GitHub/arXiv sections are empty,
regenerate the raw material yourself with `web_search` (queries: today's top AI news; HN front page;
arXiv cs.AI weekly picks) and `web_extract` of `https://ai.info/daily/<YYYY-MM-DD>` — then rewrite
the index and continue with step ①. Never deliver or enrich a brief whose sections are empty.

**① Read the script output, then verify every headline.** The pre-run script gives titles, URLs, and
point counts only. The job is to fetch and verify the *content* of each item before writing it.
For each story: `web_extract` the primary URL, and `web_search` for independent coverage.

**② Batch aggressively.** One `web_extract` call takes up to 5 URLs. One `web_search` call takes one
query and returns up to 5 results. Issue independent calls in parallel in a single turn — do not
serialize fetches that don't depend on each other.

**③ Get live GitHub numbers, never the script's counts.** The script's star counts are from fetch time.
Use a Python file + `terminal` (piping curl into python3 is blocked by the security scanner in cron mode):

```python
# ~/.hermes/cache/scratch/gh.py
import urllib.request, json
for r in ["owner/repo"]:
    req = urllib.request.Request(f"https://api.github.com/repos/{r}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "HermesResearchBrief"})
    d = json.load(urllib.request.urlopen(req, timeout=20))
    print(d["full_name"], d["stargazers_count"], d["forks_count"], d["language"],
          d["created_at"][:10], d["pushed_at"][:10], d["description"])
```

**④ arXiv: use the HTML abstract, not the API.** `https://arxiv.org/abs/<id>` returns chrome without
the abstract; `https://arxiv.org/html/<id>v1` returns the **full abstract** and is far more reliable.
The `export.arxiv.org` API is aggressively rate-limited (HTTP 429 / "Rate exceeded" / timeouts) and
`curl | python3` parsing is blocked in cron mode anyway. Fall back to `web_search` on the paper title
if the HTML route fails.

**⑤ Write the brief.** Front-matter + sections. See "Brief format" below.

**⑥ Backlink from the index.** Append `- **Enriched brief**: [[Daily_Research_Brief_<date>]]` to the
Metadata block of `Daily_Research_Index.md` via `patch`.

**⑦ Commit and push the vault yourself.** The Obsidian-git plugin runs inside the Obsidian desktop app
on the *Windows* side of the NTFS mount. On this Linux host there is **no Obsidian process**, so the
plugin never commits and the vault goes stale (observed: last desktop commit 2026-10-17, last remote
sync 2026-10-18 from mobile). Always commit manually:

```bash
cd "~/Documents/Obsidian Vault"
git fetch origin
git add <changed files>
git commit -m "vault backup: $(date +'%Y-%m-%d %H:%M:%S')"
git pull --rebase origin main     # MUST come after commit; rebase needs a clean tree
git push origin main
```

Order matters: `git pull --rebase` fails on unstaged changes, so commit first, then rebase, then push.
Use the same commit-message format the plugin uses (`vault backup: YYYY-MM-DD HH:MM:SS`) so history
stays readable. The plugin has `pullBeforePush: true`, so the Windows side will pull cleanly on next open.

## Index output format (pre-run script)

GitHub repo names in `Daily_Research_Index.md` (and in the Discord summary the script emits) must render as clickable links, not plain text:

`- **[fursonek/smooth](https://github.com/fursonek/smooth)** (12129★) — description`

Never `**fursonek/smooth** (12129★) — description`. The script's Python `print(f'...')` line inside `python3 -c "..."` builds this; after any edit to that line, verify exactly one backslash before each double quote (`[\"full_name\"]`, not `\\\"full_name\\\"`) and run `bash -n ~/.hermes/scripts/daily_research_brief.sh` to confirm the script still parses.

## Brief format

Follow the house style established by `Daily_Research_Brief_2026-10-17.md`:

- YAML front-matter: `title`, `date`, `tags`, `source`, `related`.
- `## The one that actually matters` — one story, ~150-250 words, with the counterweight
  (what critics say, what is unverified) not just the vendor framing.
- `## 🛠️ Tools & Systems Infrastructure` — repos and systems, with *why it matters to this user*.
- `## 📚 Academic Pulse` / paper-specific sections — one bullet per arXiv paper: problem, method,
  the number that makes it memorable, and a transferable takeaway.
- `## 🔐 Security & Policy` and `## 🌍 Policy & Platform` as needed.
- `## 📋 Action Items` — concrete, runnable, tied to the user's own stack.
- `## Metadata` — generator, vault location, related index, **sources verified** list.

Tone rules:
- **Never** present vendor benchmark numbers as truth. Report them as self-reported, then find the
  skeptical take in the HN comments and give it equal weight.
- Every claim needs a named source. Prefer primary (the blog, the paper abstract, the GitHub API)
  over aggregators, and corroborate anything consequential.
- Include the specific numbers. "$0.15/$0.60 per 1M tokens" beats "significantly cheaper".
- Close each section with a *transferable* lesson — what the user can apply to their own work.

## Obsidian formatting

The user's vault renders math via LaTeX only. **Never** put Unicode math symbols (`→`, `×`, `≈`, `σ`,
`∞`, `≤`, `≥`, `%`) inside backticks — they render as missing-glyph monospace. Use `$...$` inline and
`$$...$$` display. Plain-text percentages outside backticks are fine.

## Pitfalls

- **`execute_code` is blocked in cron mode** (`approvals.cron_mode` is not `approve`). Use `terminal`
  with a written `.py` file, `web_extract`, `web_search`, and `write_file` instead.
- **`curl ... | python3` is blocked** by the security scanner (pipe-to-interpreter). Write the parser
  to a file and run it, or use `urllib` inside a written script.
- **Plain-HTTP URLs in a command** trigger the scanner. Use `https://` everywhere, including inside
  Python string literals in the same command.
- **`web_extract` dedupes by content hash.** Fetching the same URL twice with different `char_limit`
  values can return `[dedup:ref sha=...]` instead of the body. Vary the URL (e.g. `?#fragment`) or use
  `web_search` for a second angle on the same topic.
- **Paywalled/cookie-walled pages** (efe.com, some blogs) return consent banners instead of article
  text. Switch to `web_search` coverage from another outlet rather than reporting the banner.
- **arXiv HTML route** — `arxiv.org/html/<id>v1` sometimes 404s for papers without an HTML build
  (older submissions). Fall back to `arxiv.org/abs/<id>` + `web_search` on the exact title.
- **`web_search` result payloads can be enormous** (230KB+ for a query with big PDF descriptions).
  The full output is saved to a spillover file; read it with `read_file` rather than re-requesting.
- **The script's "Top Story" is just the first HN item**, not the most important. Do not auto-feature it.
- **Patching the GitHub repo line in `daily_research_brief.sh` over-escapes double quotes.** The line lives inside `python3 -c "..."`, so each double quote needs exactly one backslash before it. A fuzzy patch can leave three backslashes — the file still passes `bash -n` but Python fails at runtime. After editing that line, count backslashes before each quote and confirm with `bash -n`.
- **A delivered brief can be silently empty.** After a network-bad morning the script still exits 0 and
the cron posts "today's brief" with zero content — check section emptiness (step ⓪), and when the user
asks for a missed brief, regenerate from live sources instead of reposting the skeleton. A regenerated
brief delivered via the Discord API must be split under the 2000-char limit; build each chunk's JSON
with `jq -n --arg c "$TEXT" '{content: $c}'` rather than inlining the markdown into the curl `-d` string
(quotes, backticks and emoji in inline JSON break the shell).

## See Also

- `multi-source-research` — the 3-source verification strategy and source-priority table.
- `grounded-citations` — citation ledger mechanics.
- `arxiv` — arXiv search API (use the HTML abstract route instead, see above).
