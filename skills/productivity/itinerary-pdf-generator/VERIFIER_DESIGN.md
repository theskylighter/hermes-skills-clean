# Image-Place Verifier: Design

Status: **proposed, awaiting approval. Nothing is implemented.** Date: 2026-12-03.

## 0. Findings that shape the design

### 0.1 `trip_final_v4.json` and the v4 PDF are still broken

| Slot | File | Problem |
|---|---|---|
| Tsuglagkhang (place + day 1) | `tsuglagkhang.jpg` | 50x50 logo, 1928 bytes |
| Bhagsu Nag (place) | `bhagsu_waterfall_wiki.jpg` | same 50x50 logo |
| Naddi View Point (place) | `naddi_viewpoint.jpg` | same 50x50 logo |
| Kalatop Wildlife Sanctuary | `kalatop_sanctuary.jpg` | close-up of a hydrangea |

The logo is visible in the v4 preview pages. The v4 credits include the generic "Wikimedia Commons contributor / CC BY-SA", and I found no matching records in the `credits.json` files, so author and licence are untraceable there. **Do not send v4 to a customer.**

### 0.2 The known mismatches were visible in metadata

`images/credits.json` shows what each v3 file was fetched for:

| v3 slot | File | Fetched for (`query`) |
|---|---|---|
| Panchpula Waterfall | `683aa86290c6` | Shiva Temple Dharamshala |
| Dainkund Peak | `6d35eb0ad255` | State War Memorial Dharamshala |
| Kangra Fort | `472335e70399` | State War Memorial Dharamshala |
| Khajjiar | `29148740ed1c` | Sunset View Point Dharamshala |
| Kalatop | `516687e52a4a` | Kalachakra temple Dharamshala |
| St. John's Church | `0e11e0724647` | Dalai Lama Temple, Tsuglagkhang Complex |

So for these files the photo was fetched for one place and put in another place's slot. Comparing slot name to provenance would flag all six with no model at all (reasoned from the table, not yet run).

A second, real risk remains in `image_fetcher.google()`: it takes photos from the top 2 text-search hits and never compares the returned `displayName` with the requested place.

### 0.3 Moondream measurements (this machine: GTX 1650 4 GB, Ollama 0.23.3)

| Prompt style | Result |
|---|---|
| `Describe this image.` | 12 of 12 images got a description matching the main subject (judged by eye), about 5 s each |
| Yes/no, "is this a photo of X?", multiple choice, "name this place" | Mostly empty or garbage (including Thai script and "urn"); a few chat-API yes/no answers were sensible |

I did not find the cause of the failures. **Design rule: ask Moondream only to describe, and make the decision in our own code.** The sample is small and from one trip.

A description can say "this is a temple, not a waterfall". It cannot say *which* waterfall. Identity must come from provenance.

## 1. Architecture

```
trip.json + credits
      |
  collect slots (cover, places[], days[])
      |
  L0 file integrity  --fail--> FAIL
      |
  L1 provenance      --conflict--> FAIL
      |
  L2 scene type (Moondream describe)
      |
  L3 optional extra sources (browser, geotag, human)
      |
  decide -> verify_report.json + contact_sheet.jpg
      |
  gate: render | block | auto-correct, then re-verify
```

| Layer | Checks | Cost | Catches |
|---|---|---|---|
| L0 integrity | exists, non-zero, decodes, width >= 800, aspect usable for the slot, not the same hash on different places | ms | 0-byte files, logos, thumbnails |
| L1 provenance | credit record exists for the file; recorded place name matches slot; coordinates within radius; credit and licence traceable | ms | wrong-slot assignment, wrong search hit |
| L2 scene | description contains the expected scene type | ~5 s/image | temple in a waterfall slot, flower in a forest slot |
| L3 extra | reverse image search, source-page check, human approval | variable | right type, wrong place |

Reusing one image between a place and its own day page is allowed.

### Layout

```
scripts/verifier/
  __init__.py     # verify_trip()
  checks.py       # L0, L1
  vision.py       # L2
  decide.py       # verdicts, policy, report
  correct.py      # auto-correction
verifier.json     # config
```

Phase 1 can be a single `scripts/image_verifier.py`; split only when it grows.

## 2. Verification methods

### 2.1 Provenance (primary identity evidence)

Extend the credit record written by `ImageFetcher.fetch()`:

```json
{"path": "...", "query": "...", "provider": "google",
 "matched_name": "Panchpula", "place_id": "...", "lat": 0, "lon": 0,
 "source": "...", "credit": "...", "license": "...", "sha1": "..."}
```

Records are looked up by content hash, so renaming a file does not lose or fake its history.

Name match: lowercase, drop punctuation, the destination and region words, and generic words (waterfall, temple, view, point, fort, peak). Require an exact match on at least one remaining distinctive token. No prefix fuzziness: "Kalatop" must not match "Kalachakra". Place `aliases` handle alternative spellings.

If nothing distinctive remains ("Sunset View Point"), require `place_id` or coordinates; otherwise UNSURE.

`query` alone is weak evidence, because it is what we asked for. `matched_name`, `place_id` or a source page title is what we got. Old records with only `query` can prove a conflict but not a match.

Day and cover slots use an explicit `subject` list (e.g. `["Dainkund Peak", "Kalatop"]`); if absent, derive it from `places[]` names found in the day title. Generic slots ("overnight journey", destination cover) get L0 and L2 only.

### 2.2 Vision Backends (pluggable, no hard dependency)

The vision layer is a **Source** (see §8) with multiple backends. The verifier tries them in order; the first that is `available()` runs. If none are available, the result is `unknown` (not a failure).

| Backend | Name | Requires | Use Case |
|---------|------|----------|----------|
| **Moondream (Ollama)** | `moondream` | Ollama + `moondream` model | Default local option (free, ~4 GB VRAM) |
| **Gemini (cloud)** | `gemini` | `GOOGLE_API_KEY` | Fallback when local model down/unavailable |
| **Claude (cloud)** | `claude` | `ANTHROPIC_API_KEY` | High-accuracy option |
| **GPT-4V (cloud)** | `gpt4v` | `OPENAI_API_KEY` | High-accuracy option |
| **Codex CLI (local/auto)** | `codex` | Codex CLI + OpenAI auth | GPT-4o vision via Codex, no extra API key if Codex auth exists |
| **Local text LLM (judge)** | `local_llm` | Ollama + `qwen2.5:3b-instruct` | Judges Moondream descriptions (optional) |
| **None** | `none` | — | Skip vision layer entirely |

**Prompt strategy (all backends):**  
Ask only to **describe** the image: `Describe this image.`. Do NOT ask yes/no or multiple-choice — Moondream (and some others) give garbage on those. Parse the description with our lexicon in our own code.

**Lexicon (configurable, extendable):**

```json
{"waterfall": {"need": ["waterfall", "cascad"]},
 "fort":      {"need": ["fort", "castle", "rampart", "ruins"]},
 "peak":      {"need": ["mountain", "peak", "summit", "ridge"]},
 "meadow":    {"need": ["meadow", "field", "grassland"]},
 "forest":    {"need": ["forest", "woods", "trees"], "reject": ["close-up", "temple", "monument"]},
 "church":    {"need": ["church", "chapel"]}}
```

**Rejection heuristics (all backends):** logo, text overlay, poster, screenshot, person as main subject.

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

If the first backend is unavailable (Ollama down, model missing, API key missing), the verifier transparently tries the next. If all are unavailable, L2 result is `unknown` — the verifier does NOT fail, it just loses that evidence layer. This keeps the skill usable on any machine.

### 2.3 Browser automation

Uses the Hermes `browser_exec` tool, which the CLI cannot call by itself. The verifier therefore writes `pending_browser.json` (slot, image, search URLs), the agent fills in `browser_results.json`, and the next run reads it.

- Source-page check: open the recorded `source` and compare its title with the place. Preferred.
- Reverse image search: uploads the image to a third party and can hit CAPTCHAs. Off by default.

### 2.4 Hybrid (recommended)

L0 and L1 on every image, L2 on every image that survives, L3 only for UNSURE slots. A vision `match` never overrides a provenance conflict.

## 3. Decisions and confidence

Moondream gives no calibrated probability, so the score is a rule-based summary of evidence, not a likelihood.

| Evidence | Verdict | Score |
|---|---|---|
| L0 failure | FAIL | 0.0 |
| L1 conflict | FAIL | 0.1 |
| L1 match, L2 mismatch | UNSURE | 0.4 |
| No provenance, L2 mismatch | FAIL | 0.2 |
| No provenance, L2 match | UNSURE | 0.5 |
| L1 match, L2 unknown | UNSURE | 0.6 |
| L1 match, L2 match | PASS | 0.9 |
| Human approval for this (sha1, place) | PASS | 1.0 |

## 4. Configuration

`verifier.json`, overridable by CLI flags:

```json
{"mode": "strict", "layers": ["integrity", "provenance", "vision"],
 "vision": {"model": "moondream", "url": "http://localhost:11434", "timeout_s": 120},
 "min_width": 800, "geo_radius_km": 5,
 "autocorrect": false, "max_candidates": 5,
 "reverse_image_search": false}
```

| Mode | FAIL | UNSURE | Ollama down | Use |
|---|---|---|---|---|
| `strict` (default for final render) | block | block | block | customer PDFs |
| `lenient` | block | warn | warn | working drafts |
| `report` | warn | warn | warn | calibration |
| `off` | skipped | skipped | skipped | debugging; PDF named as unverified |

L0 failures block in every mode except `off`. Geo radius needs per-place override for large areas such as sanctuaries.

## 5. False positives and negatives

**False positives (good image rejected)**
- Unusual angle, fog, night, interior shot: human approval, or per-place `scene` list (a temple may allow `temple` and `statue`).
- Local or alternative names: `aliases`.
- Manually supplied photos with no record: register with `verify approve`.

**False negatives (bad image accepted)**
- Right type, wrong place (another waterfall): only L1 or a human can catch it. PASS therefore requires both L1 and L2.
- Mislabelled upstream photos (user uploads on Google Maps): remains possible. The contact sheet is the backstop.
- Weak subject match, e.g. a bare mountain view for a specific viewpoint: report shows the description so a reviewer can judge.

I did not independently confirm that the v4 Panchpula, Dainkund, Kangra, Khajjiar or church photos show those exact places. Their scene types fit.

**Approvals** live in `approvals.json`, keyed by `(sha1, place)`, with who, when and why. Changing the file or the slot voids them. Approval cannot override L0, and the agent must not approve on the user's behalf.

## 6. Auto-correction

Opt-in (`--autocorrect`).

1. For each failed slot, search `"{place} {region}"`, then aliases, across providers.
2. Reject candidates whose `matched_name` does not match (before downloading).
3. Run every candidate through the same layers.
4. Take the best PASS. Never take FAIL or UNSURE.
5. If none, leave the slot empty (renderer shows "PHOTO REQUIRED") and list search URLs in the report. Strict mode blocks.
6. One round per slot; remember rejected hashes.
7. Write to `trip.verified.json`; never overwrite the input.

Licences: auto-correct uses only providers that return a real author and licence. Instagram and Google Images results are suggestions for manual review, since we cannot establish reuse rights automatically.

## 7. Integration points

| File | Change |
|---|---|
| `scripts/image_fetcher.py` | request `id`, `displayName`, `location`; record fields in 2.1; skip non-matching hits; allow `fill()` to refetch one slot |
| `scripts/generate_itinerary.py` | new `verify` subcommand; call `verify_trip()` in `do_render()` before `generate()`; flags `--verify-mode`, `--autocorrect`; `auto` uses `lenient` |
| `scripts/itinerary_generator.py` | its direct CLI (in SKILL.md Quick Start) bypasses the gate: call the verifier there too, or point the docs at `generate_itinerary.py` |
| `scripts/browser_image_fetcher.py` | write the same credit record |
| `SKILL.md` | replace the manual "cross-reference credits.json" step |

```
generate_itinerary.py verify trip.json [--mode strict] [--autocorrect]
generate_itinerary.py verify approve trip.json --slot places[6] --reason "..."
generate_itinerary.py render trip.json -o out.pdf --verify-mode strict
```

Exit codes: 0 pass, 2 blocked by verification, 1 other error.

Existing fixtures (`auli.json`, `munsiyari.json`) have cropped sample photos with no provenance. Strict mode would block them, so they need approvals or an explicit `--verify-mode report`.

## 8. API for new verification sources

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
    detail: str         # shown in the report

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

Contract: a source returns `unknown` on errors and never raises to the caller; it never modifies the trip; `decide()` combines by `kind`, so a new source needs no change there.

## 9. Implementation sketch (not implemented)

```python
def verify_trip(trip, base, cfg):
    results = []
    for slot in collect_slots(trip, base, load_records(base)):
        ev = [check_integrity(slot, cfg)]
        if ev[0].result != "mismatch":
            for name in cfg["layers"][1:]:
                src = SOURCES[name](cfg)
                ev.append(src.check(slot) if src.available()
                          else Evidence(name, src.kind, "unknown", "unavailable"))
        results.append(decide(slot, ev, load_approvals(base)))
    results += cross_slot_duplicates(results)
    write_report(base, results)      # JSON + contact sheet
    return results

class Vision:
    name, kind = "vision", "scene"
    def check(self, slot):
        if not slot.scene:
            return Evidence(self.name, self.kind, "unknown", "no scene type")
        text = describe(slot.path, self.cfg)      # cached
        if not text:
            return Evidence(self.name, self.kind, "unknown", "empty output")
        return Evidence(self.name, self.kind, match_lexicon(text, slot.scene), text)

def do_render(...):
    results = verify_trip(trip, base, cfg)
    if blocked(results, cfg["mode"]):
        raise ItineraryError(summary(results))    # CLI maps to exit code 2
```

Report line:

```
FAIL 0.10 places[6] Panchpula Waterfall  683aa86290c6.jpg
     identity: fetched for "Shiva Temple Dharamshala"
     scene:    mismatch - "a serene temple complex ..."
```

## 10. Rollout and acceptance

| Phase | Scope | Done when |
|---|---|---|
| 1 | L0, L1, report, contact sheet, render gate | flags the 6 v3 wrong files and the 3 v4 logos |
| 2 | Moondream L2, cache, lexicon | also flags the v4 hydrangea; false positive rate measured on a hand-labelled set |
| 3 | Fetcher records, auto-correct | no unverified image is ever auto-assigned |
| 4 | Browser handshake, optional sources | UNSURE slots resolvable without editing JSON |

Tests: build the labelled set from the Dharamshala images (good, wrong-slot, logo, 0-byte), then add other trips before trusting any error rate.

## 11. Decisions for you

1. Default final-render mode: `strict` (recommended) or `lenient`?
2. Auto-correct: opt-in (recommended) or on by default?
3. Approve phase 1 alone first? It is small and needs no model.
4. May reverse image search upload images to a third party? Default is no.
