# Hermes Skill Router

This is the public routing catalog for the skills in this repository.
For an exhaustive machine-readable list, use `routing/skill-index.json`; for human scanning, use `routing/skill-index.md`.

## Routing Policy

1. For any external repo, URL, MCP, plugin, installer, credential, wallet, browser-session, or production-system task, load a security-review skill first.
2. Prefer project-specific and domain-specific skills over broad generic skills.
3. If no exact route is obvious, search `routing/skill-index.json` first, then `routing/skill-index.md`.
4. If a new durable skill is added, update both routing indexes in the same change.
5. Do not invent a route alias that is not present in the index; use `original_path_key` as the stable fallback route.

## Category Summary

| Category | Skills |
|---|---:|
| `productivity` | 24 |
| `software-development` | 15 |
| `research` | 13 |
| `creative` | 11 |
| `autonomous-ai-agents` | 9 |
| `devops` | 7 |
| `apple` | 4 |
| `media` | 4 |
| `travel` | 3 |
| `email` | 2 |
| `social-media` | 2 |
| `activity-pusher-agent` | 1 |
| `btech-os-loop` | 1 |
| `cdp-browser-control` | 1 |
| `company-guide-researcher` | 1 |
| `cron-job-management` | 1 |
| `cron-scheduler` | 1 |
| `daily-task-management` | 1 |
| `discord-api-posting` | 1 |
| `discord-quiz-integration` | 1 |
| `folder-metadata-generator` | 1 |
| `hermes-skills-publishing` | 1 |
| `image-text-transcription` | 1 |
| `indian-fashion-buyer` | 1 |
| `interview-prep` | 1 |
| `latex-resume-compilation` | 1 |
| `latex-tectonic` | 1 |
| `life-coach` | 1 |
| `map-explainer` | 1 |
| `niri-computer-use` | 1 |
| `note-taking` | 1 |
| `notion-page-editing` | 1 |
| `omniroute-web-backend` | 1 |
| `personal-life-coach` | 1 |
| `self-improving-briefing` | 1 |
| `subject-primer-builder` | 1 |
| `tv-home-theatre-india-buyer` | 1 |
| `verified-beginner-guide-creation` | 1 |
| `video-frame-text-extraction` | 1 |
| `vox-reel-maker` | 1 |
| `web-form-automation` | 1 |
| `web` | 1 |
| `youtube-watchlater-reminder` | 1 |
| `zack-style-explainer` | 1 |

## High-Value Route Families

- Hermes / skills / routing / governance / MCP -> search `software-development`, `mcp`, and `autonomous-ai-agents` routes.
- Security research / audit / forensics / malware / cloud security -> search `red-teaming` routes.
- Research papers / literature / source intake -> search `research`, `paper2code`, and related community routes.
- Coding process / plans / TDD / debugging / review -> search `software-development`, `aegis`, and community engineering routes.
- Finance / markets / modeling -> search `finance`, `data-science`, and finance community routes.
- Browser, desktop, automation, and devops tools -> search `devops`, `apple`, `mcp`, and `productivity` routes.

## Maintenance Rule

After any skill add/remove/rename, regenerate this router and both indexes with:

```bash
python3 scripts/sync_publishable_from_runtime.py --apply
python3 scripts/validate_skills.py
```

Do not publish local runtime-only paths, credentials, virtualenvs, vendored `.git` trees, or generated dependency artifacts.
