---
name: static-site-deployment
description: Use when deploying a static site via an authenticated CLI.
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [deployment, static-site, cli, netlify, cloudflare, wrangler]
related_skills: []
metadata:
  hermes:
    tags: [deployment, static-site, cli, netlify, cloudflare, wrangler]
    related_skills: []
---

## When to Use

- Deploying a static site (HTML, JS, CSS, no build step or frontend build output)
- Publishing a frontend project's dist/ folder to a live URL
- Re-deploying after changes to a previously connected site
- Checking whether an authenticated deployment CLI already exists before assuming cloud billing

Behavior: inventory authenticated CLIs first, then deploy via the appropriate one. Never assume a cloud provider's billing UI is the only path.

## Workflow (always in this order)

### 1. Inventory authenticated CLIs
Check what's already configured before installing anything:

```bash
# Netlify
cat ~/.config/netlify/config.json
# Cloudflare/Wrangler
cat ~/.wrangler/config/default.toml
# Render CLI
render whoami 2>&1 | head -5
# Vercel
vercel whoami 2>&1 | head -5
```

If a CLI config exists with a valid token, use it. Do not sign up for a new cloud billing account just to deploy.

### 2. Netlify (authenticated CLI present)

```bash
npm config set prefix ~/.npm-global
export PATH=~/.npm-global/bin:$PATH
npm install -g netlify-cli
netlify deploy --dir=<dist-or-project-dir> --prod --auth=<token-from-config>
```

The `--auth` flag accepts the token from `~/.config/netlify/config.json` → `users.<id>.auth.token`. Output includes the Production URL.

### 3. Cloudflare Pages / Wrangler (authenticated CLI present)

```bash
npm config set prefix ~/.npm-global
export PATH=~/.npm-global/bin:$PATH
npx wrangler@latest pages deploy <dist-dir> --project-name=<name>
```

Requires valid Wrangler auth (`~/.wrangler/config/default.toml` with `oauth_token` + `refresh_token`). If the token has expired, run `wrangler login` in an interactive terminal (pilot TTY — user types credentials) or set `CLOUDFLARE_API_TOKEN`.

### 4. Deploy target selection
- Netlify: best for simple HTML/JS/CSS static sites, instant deploys, free tier
- Cloudflare Pages: best when Wrangler auth is already valid, free tier with `pages:write` scope
- Pick whichever has valid auth — don't install a second provider just because one is more familiar

## Pitfalls

- **Check auth before billing:** Always inventory authenticated CLIs (Netlify, Wrangler, etc.) before assuming you need to sign up for cloud billing. Authenticated CLIs mean $0 deploy.
- **Expired tokens:** Wrangler `oauth_token` expires and cannot refresh in non-interactive environments. Use `wrangler login` via pilot TTY (user types credentials) or `CLOUDFLARE_API_TOKEN` env var.
- **Netlify `--auth` flag:** Pass the token explicitly; the CLI won't always pick up the stored config automatically.
- **Build output directory:** Deploy the built output (`dist/`, `build/`, or `.` for no-build static sites), not the source root.

## Output Format

Report: provider, deploy URL, files uploaded, build time, cost ($0 for free tier), and whether auth was already present or required setup.
