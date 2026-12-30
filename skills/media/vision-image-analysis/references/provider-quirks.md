# Vision Provider Quirks

Known failure modes and behavior for vision providers used via `vision_analyze` (OpenRouter backend).

## Google Gemma-4-31b-it:free (`google/gemma-4-31b-it:free`)
- Free pool is shared: returns **429 rate-limited upstream** when the pool is exhausted.
- Error message mentions adding your own provider key via OpenRouter BYOK or provider routing.
- **Retry behavior:** constant 30s waits, up to 6 attempts. Do not use exponential backoff.
- May clear between retries or may stay rate-limited for extended periods.

## Nvidia Nemotron-3.5-Super-VL:free (`nvidia/nemotron-3.5-super-vl:free`)
- Returns **503 content safety screening is temporarily unavailable** during NVIDIA free endpoint outages.
- Known to 503 on content-safety screening failures, not on image content itself.
- Fallback when this 503s: switch to another model via `hermes config set auxiliary.vision.model <model-id>`.

## Known-good free vision model IDs (OpenRouter)
- `google/gemini-3.6-flash` — successfully analyzed an Instagram profile screenshot via `vision_analyze`

## Known-bad free vision model IDs (OpenRouter)
- `qwen/qwen2.5-vl-72b-instruct:free` — 404, paid-only model, not in the free pool
- `meta-llama/llama-3.2-11b-vision-instruct:free` — 404, no longer available on OpenRouter
- `qwen/qwen2.5-vl-7b-instruct:free` — 400, not a valid model ID

## OmniRoute Gateway (`localhost:20128`)
- Gateway itself can return **503 resource pressure** — even a no-image test request fails.
- Not model-specific; infrastructure-level. Switching model IDs does not help.
- Use native OpenRouter via `vision_analyze` instead of routing through OmniRoute.

## Retry Decision Table

| Error | Provider | Action | Max retries | Wait |
|-------|----------|--------|-------------|------|
| 429 | Any | Retry same call | 6 | Constant 30s |
| 503 content safety | Nvidia | Switch model via `hermes config set` | 1 per model | N/A |
| 503 resource pressure | OmniRoute | Abandon gateway, use `vision_analyze` directly | N/A | N/A |
| All paths blocked | — | Ask user to describe image | N/A | N/A |

## What Not to Do

- Do not use exponential backoff on 429s — user prefers constant waits.
- Do not route vision through OmniRoute gateway — use `vision_analyze` natively.
- Do not recommend Ollama/Moondream as fallback — removed per user instruction.
- Do not fabricate ratings or descriptions when vision is fully blocked.