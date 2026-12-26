# Troubleshooting

### Voice not working
1. Check `stt.enabled: true` in config.yaml
2. Verify provider: `pip install faster-whisper` or set API key
3. In gateway: `/restart`. In CLI: exit and relaunch.

**Discord/Telegram voice message pipeline:**
- Incoming voice → Opus/OGG → converted to WAV 16kHz mono → STT (local `voxtype`/faster-whisper or cloud) → text response → TTS → audio file → sent as attachment
- Local STT: `voxtype` (system install at `/usr/bin/voxtype`, uses whisper.cpp) or `faster-whisper` (Python)
- TTS output: Edge TTS (default, cloud) or local (Piper, KittenTTS, NeuTTS) → MP3/WAV → uploaded via Discord API
- To send TTS audio to Discord: use `discord-api-posting` skill's upload script (`scripts/discord_upload.py`) with the gateway venv's Python (has `discord.py`)

### Tool not available
1. `hermes tools` — check if toolset is enabled for your platform
2. Some tools need env vars (check `.env`)
3. `/reset` after enabling tools

### Model/provider issues
1. `hermes doctor` — check config and dependencies
2. `hermes auth` — re-authenticate OAuth providers (or `hermes auth add <provider>`)
3. Check `.env` has the right API key
4. **Copilot 403**: `gh auth login` tokens do NOT work for Copilot API. You must use the Copilot-specific OAuth device code flow via `hermes model` → GitHub Copilot.

### Fallback model returns errors/deprecation (OmniRoute proxy)
When the primary model fails and Hermes falls back to a custom provider (e.g., `auto/coding` via `localhost:20128`), but the fallback ALSO returns errors:

1. **Test the fallback endpoint directly**:
   ```bash
   curl -H "Authorization: Bearer $HERMES_CUSTOM_LOCALHOST_20128_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{"model":"auto/coding","messages":[{"role":"user","content":"test"}],"max_tokens":10}' \
     http://localhost:20128/v1/chat/completions
   ```

2. **List available models at the proxy**:
   ```bash
   curl -H "Authorization: Bearer $HERMES_CUSTOM_LOCALHOST_20128_API_KEY" \
     http://localhost:20128/v1/models
   ```

3. **Test alternative model IDs** at the same endpoint to find working ones:
   ```bash
   for m in auto/cheap auto/coding:free auto/coding:cheap auto/best-free; do
     echo "=== $m ==="
     curl -s -H "Authorization: Bearer $HERMES_CUSTOM_LOCALHOST_20128_API_KEY" \
       -H "Content-Type: application/json" \
       -d "{\"model\":\"$m\",\"messages\":[{\"role\":\"user\",\"content\":\"test\"}],\"max_tokens\":10}" \
       http://localhost:20128/v1/chat/completions | jq -r '.choices[0].message.content'
   done
   ```

4. **If a provider returns "Antigravity" deprecation notices**: The Antigravity provider (Google internal) is deprecated — ALL its models return a canned notice. Check the OmniRoute routing rules in its SQLite database:
   ```bash
   python3 -c "
   import sqlite3
   conn = sqlite3.connect('~/.omniroute/storage.sqlite')
   cursor = conn.cursor()
   cursor.execute('SELECT * FROM key_value WHERE key LIKE \"%auto/coding%\"')
   for row in cursor.fetchall(): print(row)
   "
   ```
   Look for `lkgp` keys mapping `auto/coding` to `antigravity` provider. Update the routing to a working provider (openrouter, cohere, google AI Studio) that's already configured in OmniRoute.

5. **Fix at OmniRoute level** (same endpoint, different backend): Update the `key_value` entry for `lkgp:auto/coding:auto/coding` from `antigravity` to a working provider:
   ```json
   {"provider":"openrouter","connectionId":"4647c68a-767a-4cd0-867c-d3147c330177"}
   ```
   Or via OmniRoute dashboard → Providers → Model Routing.

### Changes not taking effect
- **Tools/skills:** `/reset` starts a new session with updated toolset
- **Config changes:** In gateway: `/restart`. In CLI: exit and relaunch.
- **Code changes:** Restart the CLI or gateway process

### web_extract shows a stale page (result caching)
`web_search`/`web_extract` cache results for 20 minutes (PR #94618) — a
repeat fetch of the same URL within the TTL is served from cache, which
can look like "my website changes aren't showing up."

Automatic carveouts (always fetched live, never cached):
- localhost / 127.0.0.1 / `*.local` / `*.localhost` / single-label LAN
  hostnames / private + link-local IP ranges (dev servers, hot-reload
  builds, chat-GUI artifact previews)
- URLs matched by `security.website_blocklist`
- failed responses and keyless-rescue-served responses

Developing a site tested over the PUBLIC internet (Vercel/Netlify
preview, ngrok/cloudflared tunnel, staging domain)? Public DNS isn't
auto-carved-out — list the host in config.yaml:

```yaml
web:
  cache_exempt_hosts:      # always fetched live; effective immediately
    - mysite.vercel.app
    - "*.ngrok-free.app"
    - mysite.dev           # suffix match: also covers preview.mysite.dev
```

Blunt instruments: `web.cache_ttl_minutes: 1` (min) or
`web.cache_enabled: false` disables both caches entirely.

### Skills not showing
1. `hermes skills list` — verify installed
2. `hermes skills config` — check platform enablement
3. Load explicitly: `hermes -s name` (or the skill's own `/<name>` slash command)

### Gateway issues
Check logs first:
```bash
grep -i "failed to send\|error" ~/.hermes/logs/gateway.log | tail -20
```

Common gateway problems:
- **Gateway dies on SSH logout**: Enable linger: `sudo loginctl enable-linger $USER`
- **Gateway dies on WSL2 close**: WSL2 requires `systemd=true` in `/etc/wsl.conf` for systemd services to work. Without it, gateway falls back to `nohup` (dies when session closes).
- **Gateway crash loop**: Reset the failed state: `systemctl --user reset-failed hermes-gateway`

### Platform-specific issues
- **Discord bot silent**: Must enable **Message Content Intent** in Bot → Privileged Gateway Intents.
- **Slack bot only works in DMs**: Must subscribe to `message.channels` event. Without it, the bot ignores public channels.
- **Windows-specific issues** (`Alt+Enter` newline, WinError 10106, UTF-8 BOM config, line endings): see `references/windows-quirks.md`.

### Auxiliary models not working
If `auxiliary` tasks (vision, compression, session_search) fail silently, the `auto` provider can't find a backend. Either set `OPENROUTER_API_KEY` or `GOOGLE_API_KEY`, or explicitly configure each auxiliary task's provider:
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

### Vision returns 404 on images (Nous free tier)
The default Nous free model (`poolside/laguna-s-2.1:free`) is TEXT-ONLY. `vision_analyze` 404s are caused by model incompatibility, NOT file paths. Check with:
```bash
python3 -c "from agent.auxiliary_client import resolve_vision_provider_client; print(resolve_vision_provider_client())"
```
The only free vision model on Nous is `stepfun/step-3.7-flash:free` — it gets fair-share rate-limited (429, retry_after ~500s). Paid VL models (Qwen3-VL, Gemini, Claude) require credits.

**Workaround for vision when stepfun is rate-limited:**
1. Wait for retry_after to expire (check response body)
2. Use OCR as fallback: `tesseract` + `pytesseract` (installed but fails on handwritten Devanagari/mixed scripts)
3. Google Drive OCR for handwritten notes (3 taps)
4. Switch model: `hermes model` → pick a vision-capable provider

**Images from Telegram/WhatsApp:** cached to `~/.hermes/cache/images/`. `vision_analyze` works with `file://` paths IF the model supports vision. The `_http_block_reason()` blocks `127.0.0.1`/`localhost` URLs — cannot bypass.

### Vision returns 404 via tool call but works in execute_code
If `vision_analyze` succeeds in `execute_code` (Python with direct API calls) but returns 404 via the `vision_analyze` tool call, the auxiliary client has cached an unhealthy model state. Clear and re-resolve:
```bash
python3 -c "from agent.auxiliary_client import resolve_vision_provider_client; print(resolve_vision_provider_client())"
```
If this resolves to a text-only model (e.g., Nous `poolside/laguna-s-2.1:free`), the `auxiliary.vision` config was not picked up. Set explicitly:
```bash
hermes config set auxiliary.vision.provider openrouter
hermes config set auxiliary.vision.model google/gemini-2.5-flash-image
```
Then `/reset` the session to reload the toolset.

### OpenRouter 402 credits exhausted (vision)
OpenRouter models showing `N/A` pricing in the catalog are NOT free — they require account credits. An API key alone is insufficient; a payment method must be topped up. When all vision calls return 402 while other OpenRouter calls work, credits are exhausted. Check balance at https://openrouter.ai/account/billing. The `stepfun/step-3.7-flash:free` on Nous is the only free vision option but rate-limits aggressively.

### Model switching quick check
```bash
# Check which model aux vision resolves to
python3 -c "from agent.auxiliary_client import resolve_vision_provider_client; p,c,m = resolve_vision_provider_client(); print(f'{p} -> {m}')"

# Check Nous catalog for vision models
curl -s https://portal.nousresearch.com/api/nous/recommended-models | python3 -c "import sys,json; [print(m['modelName']) for m in json.load(sys.stdin).get('freeRecommendedModels',[]) if m.get('isVisionModel')]"
```

### "Reset permissions" / auto-approving everything
See `references/security-privacy.md` — wipe the "Always allow" stores, don't touch yolo mode.

### NTFS mount handling across OSes
On Linux, NTFS partitions mount at `/mnt/<label>` via fstab. Use `pkexec` for mount/fstab edits when password required. Verify mount with `ls -la /mnt/<label>/path` before assuming access. Papers/downloads on Windows partition accessible at `~/...` when labeled "OS".
- Mount command: `pkexec mount /mnt/OS`
- Fstab edit: `pkexec sed -i 's|/mnt/windows|/mnt/OS|' /etc/fstab`
- Check: `mount | grep ntfs && lsblk -f | grep ntfs`

### Research paper downloads
Use `curl -L -o <name>.pdf https://arxiv.org/pdf/<id>.pdf` for arXiv papers (wget may not be installed). Store in project-local `papers/` directory for offline access. Batch downloads with error checking.

### Academic report generation with LaTeX templates
When building reports from templates (e.g., MNIT B.Tech Minor), read the template fully first, then write complete content in one pass. Use Tectonic (`tectonic file.tex`) for compilation on Linux — it handles font downloads automatically. Escape special chars in verbatim text (`^` → `\textasciicircum`, `_` → `\_`, `%` → `\%`). Run Tectonic twice for TOC/references. Fix overfull hboxes by reducing verbatim font or breaking long lines.

### Plagiarism checking approach
- Local: TF-IDF cosine similarity + n-gram overlap vs source docs
- Web: Search 10 distinctive sentences for verbatim matches
- Official: Request Turnitin/iThenticate access from department
- Placeholder results in report must be replaced with real data before submission

### Live demo preparation for coding agents
- Restore intentional bugs before demo (agent may have already fixed them)
- Add rate limiting for free-tier APIs: `time.sleep(12)` between calls (5 req/min)
- Prefer local model adapter (Ollama + Qwen2.5-Coder-7B) to avoid quotas
- Record backup video with asciinema if live demo risky
- 30-second pitch: explore → read → write → test → pass

### Consolidating scattered context
Before professor meetings: gather chat discussions, PPT/HTML decks, repo code, paper notes → single consolidated document with Table of Contents. Sections: Assumptions, Ablation Matrix, Research Evidence, Implementation Status, Presentation Content, Professor Options, Next Steps, Feasibility Analysis.

