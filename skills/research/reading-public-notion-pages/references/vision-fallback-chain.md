# Vision fallback chain

Used when `vision_analyze` cannot transcribe a screenshot (503 content-safety screening outage on the Nvidia Super VL endpoint, timeout, or any error).

## Order

1. Retry `vision_analyze` once (503s are often transient provider outages).
2. **Codex CLI** — `codex exec --skip-git-repo-check "Transcribe ALL text visible in the screenshot at <absolute-path> ... write the full transcription to <scratch-path>. Print DONE when finished."`
   - Always pass `--skip-git-repo-check` or Codex refuses outside trusted dirs.
   - If Codex reports a usage limit, stop — do not fabricate a transcription.
3. **Local Ollama vision** — `curl -s -m 10 http://localhost:11434/api/tags`; use a pulled vision model (e.g. Moondream2) only if one is actually present. An empty models list means no local vision fallback exists.

## What to capture

Save the screenshot from `capture_screenshot()` first, then pass its absolute path to the fallback. Never transcribe from memory — the image path is the source of truth.

## Do not harden

Do not write "browser/vision tools do not work" as a standing constraint — outages resolve and models get installed. Record only the retry/fallback pattern above.
