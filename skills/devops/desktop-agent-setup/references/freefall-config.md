# Freefall Configuration Details

## Config location

`~/.config/freefall/config.toml`

Example:

```
provider = "openai-compatible:openrouter/particle-ai/particle-1:free"

[base_urls]
openai-compatible = "http://127.0.0.1:20128/v1"
```

## Credentials

`~/.config/freefall/credentials.env` (chmod 600)

Freefall does not auto-source this file. Export before launching:

```
export OPENAI_COMPATIBLE_API_KEY=$(grep -o '...' ~/.config/freefall/credentials.env)
```

## Control socket

`~/.freefall/control-8765.sock` — check this exists to confirm the brain is listening.

## Voice

Voice STT needs configuration (e.g., `--stt parakeet:v3` or a local speech model). Not configured by default.

## Verified by Copilot resume session

- `GET /v1/models` succeeded
- Fake-screen dry run with Particle-1 completed
- Real-screen dry run timed out waiting for a PipeWire frame (no clicks typed) — this is upstream freefall issue #1853, not a local misconfiguration: niri sets PipeWire `maxsize=1` for DMA-BUFs so freefall rejects every frame. Fix in review as PR #1857; retest on niri once freefall ≥ v0.3.1 ships.
- No Freefall process currently running