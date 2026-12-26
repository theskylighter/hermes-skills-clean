# Configuration, Toolsets & Voice

Edit with `hermes config edit` or `hermes config set section.key value`.
Full reference: https://hermes-agent.nousresearch.com/docs/user-guide/configuration

### Config Sections (most-used keys)

| Section | Key options |
|---------|-------------|
| `model` | `default`, `provider`, `base_url`, `api_key`, `context_length`, `aliases` |
| `agent` | `max_turns` (90), `tool_use_enforcement`, `service_tier`, `verify_on_stop` |
| `terminal` | `backend` (local/docker/ssh/modal/daytona/singularity), `cwd`, `timeout` (180) |
| `compression` | `enabled`, `threshold` (0.50), `target_ratio` (0.20) |
| `display` | `skin`, `interface` (cli/tui), `language`, `show_reasoning`, `show_cost`, `pet` |
| `approvals` | `mode` (smart/manual/off), `timeout`, `cron_mode` |
| `stt` | `enabled`, `provider` (local/groq/openai/mistral/elevenlabs/deepinfra) |
| `tts` | `provider` (edge/elevenlabs/openai/minimax/mistral/neutts/gemini/piper/kittentts/deepinfra/xai) |
| `memory` | `memory_enabled`, `user_profile_enabled`, `provider`, `write_approval` |
| `security` | `redact_secrets`, `tirith_enabled`, `website_blocklist` |
| `delegation` | `model`, `provider`, `max_concurrent_children`, `max_iterations` (50), `max_spawn_depth` |
| `checkpoints` | `enabled`, `max_snapshots` (50) |
| `curator` | `enabled`, `consolidate` (false, opt-in aux-model consolidation), `interval_hours`, `stale_after_days` |
| `fallback_providers` | Array of `{provider, model, base_url, api_mode}` — fallback chain when primary model fails. Order = priority. |
| `custom_providers` | Named custom endpoints (e.g., OmniRoute proxy) with `key_env` for auth |

`hermes config check` reports sections missing from an older config.

### Fallback Providers & OmniRoute

When the primary model fails, Hermes tries `fallback_providers` in order:

```yaml
fallback_providers:
  - api_mode: chat_completions
    base_url: https://opencode.ai/zen/v1
    model: deepseek-v4-flash-free
    provider: opencode-free
  - provider: custom
    model: "auto/cheap"
    base_url: http://localhost:20128/v1
```

- `provider: custom` uses a `custom_providers` entry (matched by `base_url`)
- The `model` value is passed to that endpoint (e.g., `auto/coding`, `auto/cheap`)
- `api_mode` can be `chat_completions` or `responses`

**OmniRoute proxy** (`localhost:20128`): A local OpenAI-compatible proxy that routes to multiple providers. Configured via `custom_providers` with `key_env: HERMES_CUSTOM_LOCALHOST_20128_API_KEY`. Model IDs like `auto/coding`, `auto/cheap`, `auto/best-free` are virtual routers — they map to actual provider/model combos in OmniRoute's database.

**Debugging fallback issues**: See `references/troubleshooting.md` → "Fallback model returns errors/deprecation (OmniRoute proxy)".

`hermes config check` reports sections missing from an older config.

### Toolsets

Enable/disable via `hermes tools` (interactive) or `hermes tools enable/disable NAME`.
Full enumeration: `TOOLSETS` dict in `toolsets.py` (`_HERMES_CORE_TOOLS` is the default bundle most platforms inherit).

| Toolset | What it provides |
|---------|-----------------|
| `web` / `search` | Web search + extraction / search-only subset |
| `browser` | Browser automation (Browserbase, Camofox, or local Chromium) |
| `terminal` | Shell commands and process management |
| `file` | File read/write/search/patch |
| `code_execution` | Sandboxed Python execution |
| `coding` | Code-editing helpers (LSP-backed) |
| `computer_use` | Desktop GUI control (cua-driver) |
| `vision` | Image analysis |
| `image_gen` | Image generation and image-to-image editing |
| `video` / `video_gen` | Video analysis / video generation |
| `x_search` | X (Twitter) search (X OAuth or API key) |
| `tts` | Text-to-speech |
| `skills` | Skill browsing and management |
| `memory` | Persistent cross-session memory |
| `session_search` | Search past conversations |
| `context_engine` | Pluggable context-engine hooks |
| `project` | Named multi-folder workspace tools |
| `delegation` | Subagent task delegation |
| `cronjob` | Scheduled task management |
| `clarify` | Ask user clarifying questions |
| `todo` | In-session task planning |
| `kanban` | Multi-agent work-queue tools (gated to workers) |
| `debugging` | Extra introspection tools (off by default) |
| `safe` | Minimal low-risk toolset for locked-down sessions |
| `spotify`, `homeassistant`, `discord`, `discord_admin`, `feishu_doc`, `feishu_drive`, `yuanbao` | Service integrations (gated on their credentials) |

Tool changes take effect on `/reset` (new session) — never mid-conversation, to preserve prompt caching.

## Voice

### STT (Voice → Text)

Voice messages from messaging platforms are auto-transcribed.

```yaml
stt:
  enabled: true
  provider: local   # local (faster-whisper, free) | groq | openai | mistral | elevenlabs | deepinfra
  local:
    model: base     # tiny, base, small, medium, large-v3
```

Auto-detect priority: local faster-whisper (`pip install faster-whisper`) → Groq (`GROQ_API_KEY`, free tier) → OpenAI (`VOICE_TOOLS_OPENAI_KEY`) → Mistral Voxtral (`MISTRAL_API_KEY`).

### TTS (Text → Voice)

| Provider | Env var | Free? | Notes |
|----------|---------|-------|-------|
| Edge TTS (default) | None | Yes | Cloud, 322 voices, 74 langs |
| ElevenLabs | `ELEVENLABS_API_KEY` | Free tier | Best quality, voice cloning |
| OpenAI | `VOICE_TOOLS_OPENAI_KEY` | Paid | Fast, 6 voices |
| MiniMax | `MINIMAX_API_KEY` | Paid | |
| Mistral | `MISTRAL_API_KEY` | Paid | Voxtral TTS |
| Gemini | `GOOGLE_API_KEY` | Free tier | |
| NeuTTS (local) | None | Free | Voice cloning, needs espeak-ng |
| Piper (local) | None | Free | 44 languages, CPU-first, GPL-3.0 |
| KittenTTS (local) | None | Free | Tiny (25 MB), 8 voices, Apache 2.0 |

Voice commands: `/voice on` (voice-to-voice), `/voice tts` (always voice), `/voice off`.

#### Local TTS: Kokoro-82M (community favorite)

Not built into Hermes yet; install manually for best CPU/GPU quality:

```bash
# Install
pip install kokoro-onnx onnxruntime --index-url https://pypi.tuna.tsinghua.edu.cn/simple

# Download model (86 MB q8f16) + voices (27 MB .npz)
wget https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model_q8f16.onnx -O kokoro.onnx
wget https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin -O voices-v1.0.bin

# Test
python3 -c "
import kokoro_onnx, soundfile as sf
model = kokoro_onnx.Kokoro('kokoro.onnx', 'voices-v1.0.bin')
audio, sr = model.create('Hello Kokoro!', voice='af_heart')
sf.write('test.wav', audio[0], sr, subtype='PCM_16')
"
```

**Known kokoro-onnx bugs (patch locally):**
1. `np.load(voices_path)` → `np.load(voices_path, allow_pickle=True)` (voices are `.npz`)
2. `speed` dtype `int32` → `float32` in `_create_audio` inputs dict

**Advantages:** Apache 2.0, 82M params, runs on CPU/GPU, 54 voices (English strongest), RTF ~0.03 on GPU, real-time on CPU. **No voice cloning** (54 built-in only).
