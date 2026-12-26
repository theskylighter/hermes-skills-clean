---
name: omniroute-web-backend
description: "Route Hermes web search/extract via local OmniRoute gateway."
version: 1.0.0
author: YOUR_NAME
license: MIT
metadata:
  hermes:
    tags: [omniroute, web-search, web-extract, plugins, gateway]
---

## When to Use

- Wiring Hermes `web_search` / `web_extract` through the local OmniRoute gateway.
- A `web_search` backend is needed but every direct vendor is exhausted, rate-limited, or keyless-blocked.
- Debugging an OmniRoute-backed search that returns nothing, or that silently lands on `ollama-search`.

# OmniRoute as a Hermes web backend

Local OmniRoute gateway (`http://localhost:20128`, npm `-g omniroute`, runs as a tray app) can
back Hermes' `web_search` and `web_extract` via a **user web-backend plugin** — not a shim, not
a new core tool. Install: `~/.hermes/plugins/web/omniroute/{plugin.yaml,__init__.py,provider.py}`,
then `hermes plugins enable web-omniroute` and `hermes config set web.backend omniroute`.

## Keyless

`POST /v1/search` and `POST /v1/web/fetch` both return 200 with **no auth header** on a default
local install. So `is_available()` is a config read, not a credential check, and the provider
sets `KEYLESS = False` deliberately — `is_keyless_available()` True would enrol it in
`plugins.web.keyless_mcp._KEYLESS_RING`, which is built for vendor-specific MCP endpoints.

## Upstream selection: the gateway will NOT rotate for you

Verified on v3.8.50 by direct probe:

- `/v1/search` accepts **one concrete upstream id**. `auto`, `combo`, `chain`, `round-robin`,
  `free` all answer `400 Unknown search provider`.
- `GET /v1/combos` lists chat-**model** combos (e.g. `for-claude-code`), not search chains.
- The route handler has a fallback, but it is one alternate, retriable-errors-only.
- Auto-selection (omit `provider`) is **cheapest-wins**, not round-robin — it lands on
  `ollama-search` by default.

=> Round-robin over search upstreams must live in the plugin. Mirror
`keyless_mcp._ring_order`: a module-level cursor advanced once per call under a `threading.Lock`,
seeded from `os.getpid()` so successive processes start on different upstreams.

## Search upstream rotation (measured on this install)

All of these returned real rows: `perplexity-search` (0.73s), `duckduckgo-free` (1.06s),
`ollama-search` (1.10s, ~7k-char snippets but weakest ranking), `youcom-search` (1.74s),
`linkup-search` (2.74s), `tavily-search` (3.78s), `context7` (1.43s).

Order the ring by latency. `context7` is NOT in this ring — see the docs-rescue section below.

Rotate on: HTTP >=400 (missing credential, upstream down) AND HTTP 200 with zero rows. A 200
with an empty list is a real upstream outcome, not a transport error — reporting it as "no
matches" is a silent wrong answer. When the whole ring fails, name each upstream and its error.

## `context7` is a docs rescue, never a ring member

`context7` indexes **library documentation** (npm/Python/React references), not the general web.
Left in the rotation it hijacks generic queries: searching "OmniRoute gateway search upstream
rotation" returned three `context7.com` rows, one an unrelated Infinispan Jekyll theme. That is
worse than an error — a successful lookup of the wrong corpus reads like a real answer.

So it runs as a **post-ring rescue**: only after every general upstream has genuinely produced
nothing, AND only when the query looks like a library/API lookup. Docs can turn an empty search
into an answer but can never displace a general-web result.

Classifier (`_looks_like_docs_query`), biased toward precision because a false positive misroutes
a general question while a false negative only skips a rescue:

- an unambiguous docs marker (`api`, `docs`, `npm`, `traceback`, `howto`, `tutorial`, ...) → docs
- a tech hint AND an ambiguous docs word co-occur (`react hooks`, `pandas error`) → docs
- otherwise general web

## Do NOT rotate the fetch reader

Readers are not interchangeable. On this install `tavily-search` was the only one that converted
sqlite.org to markdown; `jina-reader` returned 42k of raw HTML twice even with `provider`
pinned, `jina-ai` rejected the shape (400), and `firecrawl` inside OmniRoute was rate-limited
("reset after 503h"). Rotating readers makes extract quality a coin flip — pin one
(`OMNIROUTE_FETCH_PROVIDER`).

## Gateway quirks to code around

1. **`/v1/web/fetch` ignores `format` and `max_characters`.** Asked for 600 chars of markdown,
   got 43,556 bytes. Truncate client-side against `web.extract_char_limit`, and treat an
   HTML-looking body as a page-level error naming `OMNIROUTE_FETCH_PROVIDER` — passing raw HTML
   to the model burns context and reads as noise.
2. **Missing credential is 400; gateway failure is 503.** Surface the body verbatim so the
   operator learns *which upstream* needs a key.

## Pitfalls that cost real time

- **User plugins are opt-in.** After writing the files, `hermes plugins list` shows
  `not enabled` until `hermes plugins enable web-omniroute`. Silently absent from the registry
  otherwise.
- **User plugins are NOT inside the `plugins` package.** `from plugins.web.omniroute.provider
  import X` fails with `ModuleNotFoundError`. Use a try/except falling back to `from .provider
  import X`.
- **The plugin's runtime module name is mangled**: `hermes_plugins.web__omniroute.provider`.
  Reach it via `sys.modules[type(provider).__module__]`, not `import_module("plugins.web...")`.
- **`provider_env()` strips unset to `""`**, so "unset" and "explicitly empty" are the same
  string. An `if raw is None` check never fires and silently yields an empty ring. Use a
  sentinel (`auto`) to mean "let the gateway choose".
- `web_extract_tool` is a **coroutine** — `asyncio.run(...)` it.
- Test with the project venv (`venv/bin/python`); bare `python3` lacks `ruamel`.

## Verify through the real path, not curl

```python
from tools.web_tools import _ensure_web_plugins_loaded
_ensure_web_plugins_loaded()
from agent.web_search_registry import get_active_search_provider, get_active_extract_provider
get_active_search_provider().name   # -> 'omniroute'
```

Then exercise `search()` / `extract()` on that instance and check which upstream served
(the provider logs `OmniRoute search served by <id>`).

## Reversal

`hermes config set web.backend ''` + `hermes plugins disable web-omniroute`.