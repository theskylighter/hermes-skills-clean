# Image-Place Verifier Design

## Status

**Phase 1 implemented** (2026-12-03). L0 (integrity), L1 (provenance), report generation, contact sheet, and render gate are working. Phase 2 (Moondream L2 + cache + lexicon) pending. Phase 3 (fetcher records + auto-correct) pending. Phase 4 (browser handshake + optional sources) pending.

## Problem
Auto-assigned images from Google Places API research were mismatched:
- Panchpula Waterfall (Dalhousie) → showed Aghanjar Mahadev Temple (Dharamshala)
- Dainkund Peak (Dalhousie) → showed State War Memorial Gardens (Dharamshala)
- Kangra Fort (Dharamshala) → showed State War Memorial (Dharamshala)
- Khajjiar (Dalhousie) → showed Sunset View Point (Dharamshala)
- Kalatop (Dalhousie) → showed Kalachakra Temple (Dharamshala)
- St. John's Church (McLeodganj) → showed Dalai Lama Temple (McLeodganj)

Root cause: `image_query` field in research JSON fetched photos for nearby/related places, not the exact POI. **Google Places doesn't respect district boundaries** — Dalhousie and Dharamshala are in the same district (Kangra) but 120km apart; the API returns photos from either town for either query.

## Architecture

```
trip.json + credits.json
      |
  collect slots (cover, places[], days[])
      |
  L0 file integrity  --fail--> FAIL
      |
  L1 provenance      --conflict--> FAIL
      |
  L2 scene type (vision)
      |
  L3 optional extra (browser, geotag, human)
      |
  decide -> verify_report.json + contact_sheet.jpg
      |
  gate: render | block | auto-correct, then re-verify
```

### Verification Layers

| Layer | Checks | Cost | Catches |
|-------|--------|------|---------|
| L0 integrity | exists, non-zero, decodes, width >= 800, aspect usable, not duplicate hash | ms | 0-byte files, logos, thumbnails |
| L1 provenance | credit record exists; recorded place matches slot; coordinates within radius; credit/licence traceable | ms | wrong-slot assignment, wrong search hit |
| L2 scene | description contains expected scene type | ~5s/image | temple in waterfall slot, flower in forest slot |
| L3 extra | reverse image search, source-page check, human approval | variable | right type, wrong place |

Reusing one image between a place and its own day page is allowed.

### Vision Backends (Pluggable, No Hard Dependency)

The vision layer is a **Source** with multiple backends. The verifier tries them in order; the first `available()` runs. If none available, L2 = `unknown` (not a failure).

| Backend | Name | Requires | Use Case |
|---------|------|----------|----------|
| **Moondream (Ollama)** | `moondream` | Ollama + `moondream` model | Default local (free, ~4 GB VRAM) |
| **Gemini (cloud)** | `gemini` | `GOOGLE_API_KEY` | Fallback when local down |
| **Claude (cloud)** | `claude` | `ANTHROPIC_API_KEY` | High-accuracy |
| **GPT-4V (cloud)** | `gpt4v` | `OPENAI_API_KEY` | High-accuracy |
| **Codex CLI (local/auto)** | `codex` | Codex CLI + OpenAI auth | GPT-4o vision via Codex, no extra API key if Codex auth exists |
| **Local text LLM (judge)** | `local_llm` | Ollama + `qwen2.5:3b-instruct` | Judges descriptions (optional) |
| **None** | `none` | — | Skip vision layer |

**Codex CLI command**: `codex exec --skip-git-repo-check "Analyze this image: path.jpg"` provides GPT-4o vision when Codex auth exists. Add to `verifier.json` backends list after Moondream/Gemini.

**Prompt strategy (all backends):** Ask only to **describe**: `Describe this image.` Do NOT ask yes/no or multiple-choice — Moondream gives garbage on those. Parse description with lexicon in our code.

**Lexicon (configurable, extendable):**
```json
{"waterfall": {"need": ["waterfall", "cascad"]},
 "fort":      {"need": ["fort", "castle", "rampart", "ruins"]},
 "peak":      {"need": ["mountain", "peak", "summit", "ridge"]},
 "meadow":    {"need": ["meadow", "field", "grassland"]},
 "forest":    {"need": ["forest", "woods", "trees"], "reject": ["close-up", "temple", "monument"]},
 "church":    {"need": ["church", "chapel"]}}
```

**Rejection heuristics:** logo, text overlay, poster, screenshot, person as main subject.

**Cache key:** `sha1 + backend_name + prompt_hash`. Run one request at a time for local models.

**Configuration (`verifier.json`):**
```json
{"vision": {
  "backends": ["moondream", "gemini"],
  "moondream": {"url": "http://localhost:11434", "model": "moondream", "timeout_s": 120},
  "gemini": {"model": "gemini-2.5-flash", "timeout_s": 60},
  "lexicon_path": "vision_lexicon.json"
}}
```

If first backend unavailable, tries next. If all unavailable, L2 = `unknown` — skill works on any machine.

## Decisions and Confidence

| Evidence | Verdict | Score |
|---|---|---|
| L0 failure | FAIL | 0.0 |
| L1 conflict | FAIL | 0.1 |
| L1 match, L2 mismatch | UNSURE | 0.4 |
| No provenance, L2 mismatch | FAIL | 0.2 |
| No provenance, L2 match | UNSURE | 0.5 |
| L1 match, L2 unknown | UNSURE | 0.6 |
| L1 match, L2 match | PASS | 0.9 |
| Human approval | PASS | 1.0 |

## Configuration

`verifier.json`, overridable by CLI flags:
```json
{"mode": "strict", "layers": ["integrity", "provenance", "vision"],
 "vision": {"backends": ["moondream", "gemini"],
           "moondream": {"url": "http://localhost:11434", "model": "moondream", "timeout_s": 120},
           "gemini": {"model": "gemini-2.5-flash", "timeout_s": 60}},
 "min_width": 800, "geo_radius_km": 5,
 "autocorrect": false, "max_candidates": 5,
 "reverse_image_search": false}
```

| Mode | FAIL | UNSURE | Ollama down | Use |
|---|---|---|---|---|
| `strict` (default for final render) | block | block | block | customer PDFs |
| `lenient` | block | warn | warn | working drafts |
| `report` | warn | warn | warn | calibration |
| `off` | skipped | skipped | skipped | debugging |

L0 failures block in every mode except `off`.

## Auto-Correction (Opt-in)

1. For each failed slot, search `"{place} {region}"`, then aliases, across providers.
2. Reject candidates whose `matched_name` does not match (before downloading).
3. Run every candidate through the same layers.
4. Take the best PASS. Never take FAIL or UNSURE.
5. If none, leave slot empty (renderer shows "PHOTO REQUIRED") and list search URLs in report.
6. One round per slot; remember rejected hashes.
7. Write to `trip.verified.json`; never overwrite input.

Licences: auto-correct uses only providers with real author/licence. Instagram/Google Images are suggestions for manual review.

## Integration Points

| File | Change |
|---|---|
| `scripts/image_fetcher.py` | Record `matched_name`, `place_id`, `location` in credit record; skip non-matching hits |
| `scripts/generate_itinerary.py` | New `verify` subcommand; call `verify_trip()` in `do_render()`; flags `--verify-mode`, `--autocorrect` |
| `scripts/itinerary_generator.py` | Call verifier in its CLI too |
| `SKILL.md` | Replace manual "cross-reference credits.json" step |

```bash
generate_itinerary.py verify trip.json [--mode strict] [--autocorrect]
generate_itinerary.py verify approve trip.json --slot places[6] --reason "..."
generate_itinerary.py render trip.json -o out.pdf --verify-mode strict
```

Exit codes: 0=pass, 2=blocked by verification, 1=other error.

Existing fixtures (`auli.json`, `munsiyari.json`) have cropped sample photos with no provenance. Strict mode would block them; they need approvals or `--verify-mode report`.

## Source Extension API

```python
@dataclass
class Slot:
    key: str            # "places[6]"
    names: list[str]    # subject + aliases
    scene: list[str]
    path: Path | None
    record: dict | None

@dataclass
class Evidence:
    source: str
    kind: str           # "integrity" | "identity" | "scene"
    result: str         # "match" | "mismatch" | "unknown"
    detail: str

class Source(Protocol):
    name: str
    kind: str
    def available(self) -> bool: ...
    def check(self, slot: Slot) -> Evidence: ...

SOURCES: dict[str, type] = {}
def register(cls):
    SOURCES[cls.name] = cls
    return cls
```

Contract: source returns `unknown` on errors, never raises, never modifies trip. `decide()` combines by `kind`.

## Implementation Phases

| Phase | Scope | Done When |
|---|---|---|
| 1 | L0, L1, report, contact sheet, render gate | Flags the 6 wrong files and 3 logos |
| 2 | Moondream L2, cache, lexicon | Also flags hydrangea; false positive rate measured |
| 3 | Fetcher records, auto-correct | No unverified image ever auto-assigned |
| 4 | Browser handshake, optional sources | UNSURE slots resolvable without editing JSON |

## Decisions for User

1. Default final-render mode: `strict` (recommended) or `lenient`?
2. Auto-correct: opt-in (recommended) or on by default?
3. Approve phase 1 alone first? (Small, needs no model.)
4. May reverse image search upload images to third party? Default no.