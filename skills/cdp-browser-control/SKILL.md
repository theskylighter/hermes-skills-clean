---
name: cdp-browser-control
description: "Control a visible Chromium browser via CDP."
version: 2.0.0
author: Hermes Agent
platforms: [linux]
metadata:
  hermes:
    tags: [browser, cdp, chrome, automation]
    homepage: https://chromedevtools.github.io/devtools-protocol/
---

# CDP Browser Control

Control a real Chromium-based browser (Ungoogled Chromium, Chrome, Brave, Edge) via the Chrome DevTools Protocol. The browser runs visibly on the user's display while the agent navigates, clicks, types, and extracts content.

## Architecture

**Primary tool: `agent-browser`** (Rust CLI) — token-efficient (~1,000 tokens/snapshot vs 15,000 for Playwright MCP). Connects to the existing browser via CDP.

**Vision: Moondream 2** (Ollama) — local model for screenshot analysis when cloud APIs are unavailable or rate-limited.

**Fallback: cloud vision API** (Gemini) — for complex UI understanding when local model isn't sufficient.

## Prerequisites

```bash
# Install agent-browser
npm install -g agent-browser

# Install Ungoogled Chromium (lightest Chromium, ~200MB)
flatpak install flathub io.github.ungoogled_software.ungoogled_chromium

# Install Moondream 2 (1.7GB, ~4GB VRAM)
ollama pull moondream
```

## Quick Start

### 1. Launch Browser with CDP

```bash
flatpak run io.github.ungoogled_software.ungoogled_chromium \
  '--remote-debugging-port=9222' \
  '--remote-allow-origins=*' \
  '--no-first-run' '--no-default-browser-check' &
```

> IMPORTANT: The `--remote-allow-origins=*` flag MUST be quoted (single quotes) to prevent shell glob expansion. Without it, CDP connections are rejected with 403.

### 2. Connect agent-browser to the Browser

```bash
# All agent-browser commands use --cdp to connect to the running browser
agent-browser --cdp http://localhost:9222 open https://example.com
agent-browser --cdp http://localhost:9222 snapshot -i
agent-browser --cdp http://localhost:9222 click @e5
```

Or set an alias:
```bash
alias ab='agent-browser --cdp http://localhost:9222'
```

### 3. Basic Workflow (Token-Efficient)

```bash
agent-browser --cdp http://localhost:9222 open https://example.com
agent-browser --cdp http://localhost:9222 snapshot -i -c    # interactive elements only, compact
agent-browser --cdp http://localhost:9222 click @e3         # click by ref
agent-browser --cdp http://localhost:9222 fill @e2 "text"  # type into field
agent-browser --cdp http://localhost:9222 screenshot /tmp/screen.png
```

## Snapshot Flags (Token Efficiency)

```bash
agent-browser snapshot -i          # interactive elements only (preferred)
agent-browser snapshot -i -c      # compact (no empty structural nodes)
agent-browser snapshot -i -d 3    # cap depth at 3 levels
agent-browser snapshot -i -u      # include href urls on links
agent-browser snapshot -s "#main"   # scope to a CSS selector
agent-browser snapshot -i --json  # machine-readable output
agent-browser snapshot -i --delta # full state once, then compact changes
```

## Local Vision (Moondream 2)

When cloud vision APIs are unavailable or for simple screen checks:

```python
import base64, json, urllib.request

def ask_moondream(image_path, prompt):
    with open(image_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()
    
    payload = json.dumps({
        "model": "moondream",
        "messages": [{"role": "user", "content": prompt, "images": [img_b64]}],
        "stream": False
    }).encode()
    
    req = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
        return data.get("message", {}).get("content", "no content")

# Vision + UI automation loop:
# 1. agent-browser screenshot /tmp/screen.png
# 2. ask_moondream("/tmp/screen.png", "Find the Download button. Where is it?")
# 3. agent-browser click @ref (based on vision output)
# 4. Repeat
```

**Reality check:** Moondream 2 (~1.86B params, 4GB VRAM) can identify basic UI elements but struggles with complex layouts. For critical tasks, fall back to cloud vision API.

## Downloading Files (Google Drive, etc.)

**METHOD THAT WORKS:**
1. Navigate to the page containing the attachment
2. Click the attachment link (opens Drive viewer in new tab)
3. Take snapshot to find the Download button ref:
   ```bash
   agent-browser --cdp http://localhost:9222 snapshot -i -c | grep -i download
   ```
4. Click the Download button:
   ```bash
   agent-browser --cdp http://localhost:9222 click @e460
   ```
5. Verify download:
   ```bash
   agent-browser --cdp http://localhost:9222 open chrome://downloads
   # Or check the download directory:
   ls -la ~/Downloads/ | grep -i filename
   ```

**Download paths:**
- Flatpak Chromium saves to the sandbox: `~/.var/app/io.github.ungoogled_software.ungoogled_chromium/Downloads/`
- This maps to the host: `~/Downloads/`
- Verify actual file content with `file ~/Downloads/filename.pdf`

**When programmatic click fails:**
- Use `agent-browser click @ref --human` for human-like movement
- As last resort, ask the user to click the visible button

**Why some approaches fail:**
- CDP `Page.setDownloadBehavior` doesn't capture Drive's internal blob downloads
- `agent-browser download @ref` times out on Drive's signed-URL mechanism
- JavaScript `a.click()` injection doesn't trigger the native download flow
- Direct curl with cookies gets HTML confirmation pages (Drive requires session tokens)

## Google Classroom Attachment Download (Specific)

1. Navigate to class stream:
   ```bash
   agent-browser --cdp http://localhost:9222 open https://classroom.google.com/c/CLASS_ID
   ```
2. Click attachment link (opens Drive viewer in new tab):
   ```bash
   agent-browser --cdp http://localhost:9222 click @ATTACHMENT_REF --new-tab
   ```
3. Find and click Download button:
   ```bash
   agent-browser --cdp http://localhost:9222 snapshot -i -c | grep -i download
   agent-browser --cdp http://localhost:9222 click @DOWNLOAD_REF
   ```
4. File lands in `~/Downloads/`

## Stopping the Browser

```bash
pkill -9 -f 'ungoogled_chromium|/app/chromium'
```

## PDF Generation with KaTeX Math Rendering

**Use case:** Convert markdown with LaTeX math ($...$, $$...$$) to PDF with properly rendered formulas. WeasyPrint and similar tools cannot render KaTeX/MathJax; they only see raw LaTeX. The browser CDP path renders math client-side, then prints to PDF.

### Proven workflow

1. **Convert markdown to HTML with KaTeX-ready delimiters**
   ```python
   import markdown
   html = markdown.markdown(md_content, extensions=[
       'tables', 'fenced_code', 'codehilite', 'toc',
       'pymdownx.arithmatex', 'pymdownx.superfences'
   ], extension_configs={
       'pymdownx.arithmatex': {'generic': True, 'preview': False}
   })
   ```
   `generic: True` outputs `\(...\)` and `\[...\]` delimiters that KaTeX auto-renders.

2. **Wrap in complete HTML with KaTeX CDN**
   ```html
   <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
   <script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
   <script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"></script>
   <script>
   document.addEventListener('DOMContentLoaded', () => {
       renderMathInElement(document.body, {
           delimiters: [
               {left: '$$', right: '$$', display: true},
               {left: '$', right: '$', display: false},
               {left: '\\(', right: '\\)', display: false},
               {left: '\\[', right: '\\]', display: true}
           ],
           throwOnError: false
       });
   });
   </script>
   ```

3. **Load via CDP, wait for render, print to PDF**
   ```python
   # In browser_exec (browser-use harness)
   new_tab("file:///path/to/complete.html")
   wait_for_load()
   import time; time.sleep(5)  # wait for KaTeX async render
   result = cdp('Page.printToPDF', format='A4', marginTop=2, marginBottom=2,
                marginLeft=2, marginRight=2, printBackground=True)
   import base64
   pdf_data = base64.b64decode(result['data'])
   with open("output.pdf", "wb") as f:
       f.write(pdf_data)
   ```

**Key points:**
- `printBackground=True` preserves KaTeX CSS styling
- Wait 3-5 seconds after load for KaTeX to finish (it's async)
- Use `file://` protocol for local HTML; serve via HTTP if CORS blocks CDN
- Output PDF size ~700KB for 30-page doc with 200+ formulas (vs ~170KB raw)

**Image handling for Obsidian markdown:**
- Convert wikilinks `![[image.png|width]]` to markdown `![alt](assets/image.png)` before markdown→HTML conversion
- Copy the `assets/` folder to the browser workspace so relative paths resolve
- Constrain image size in PDF with CSS `max-height` using viewport units:
  ```css
  img { max-width: 100%; max-height: 50vh; height: auto; page-break-inside: avoid; }
  img[src$=".svg"] { max-height: 40vh; max-width: 80%; }
  img[alt*="Table"], img[alt*="table"] { max-height: 60vh; max-width: 90%; }
  ```
  `vh` units scale relative to page height, preventing full-page images while keeping readability.

**Pitfall:** WeasyPrint/pandoc/LaTeX toolchains fail on this system due to dependency conflicts (cffi version mismatch, missing system packages). Browser CDP is the only reliable path here.

## Security Notes

- `--remote-allow-origins=*` allows ANY local process to control the browser
- The browser runs with the user's full profile — all cookies, sessions, and authenticated pages are accessible
- Use `--allowed-domains` with agent-browser for production to restrict navigations

## Alternatives

- **Raw CDP script** (`scripts/cdp_control.py`): For tasks agent-browser can't handle. Uses `websocket-client` Python library.
- **playwright-cli attach**: `playwright-cli attach --cdp=http://localhost:9222` — Python ecosystem
- **chrome-devtools-mcp**: Google's official MCP server, wraps CDP into MCP tools
- **pasky/chrome-cdp-skill**: Lightweight skill for live Chrome control with 13 commands
- **ClassFetch** (https://github.com/DeeptejD/ClassFetch): Browser extension for bulk Classroom file downloads
- **Classroom Quick Downloader** (Chrome extension): Adds "Download All" button to assignments
