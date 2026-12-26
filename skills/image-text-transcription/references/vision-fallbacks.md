# Vision Fallback Chain

## Order of attempts
1. vision_analyze (full image, verbatim transcription request)
   - Retry exactly once on 503 (NVIDIA content-safety screening outage)
   - If 503s twice → proceed to step 2
2. tesseract OCR with ImageMagick preprocessing (references/tesseract-preprocessing.md)
3. Local Ollama vision (only if a model is already pulled: curl -s localhost:11434/api/tags)
   - Do not attempt model pulls — outbound network is typically blocked
4. Codex CLI vision via pilot_run (codex exec "<transcription instruction>")
   - Do not use pilot_send (requires user consent)

## Service-specific notes
- NVIDIA nemotron-3.5-super-vl:free via OpenRouter: returns 503 when content-safety screening is down. Transient; retry once.
- Ollama at localhost:11434: check /api/tags first. No models = skip.
- Moondream2 on Ollama fails on handwritten text — don't use for handwriting.
- Codex CLI: ~/.npm-global/bin/codex, auth at ~/.codex/auth.json