# Instagram Login-Gated Carousel Extraction

## Cookie extraction (Zen / Firefox)
Zen Browser (Firefox-based) stores cookies in plaintext SQLite at:
  ~/.var/app/app.zen_browser.zen/.zen/<profile>/cookies.sqlite
Table: moz_cookies (host, name, value, path, expiry, isSecure, isHttpOnly)

Extract Instagram cookies:
  SELECT host, name, value, path, expiry, isSecure, isHttpOnly
  FROM moz_cookies WHERE host LIKE '%instagram%'

Save as JSON with fields: name, value, domain, path, secure, httpOnly, expires.

## Shortcode → media PK
Instagram shortcodes (e.g. DhX3L5XgeAO) encode the media primary key in base-64:
  Alphabet: ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_

Decode: pk = 0; for ch in shortcode: pk = pk * 64 + alphabet.index(ch)

## Media API (logged-in context required)
Endpoint: /api/v1/media/{pk}/info/
Headers: X-IG-App-ID: 936619743392459, credentials: same-origin
Response: items[0].carousel_media[] with image_versions2.candidates —
pick the largest width candidate for full resolution (typically 720×900 for portrait slides).

## Workflow
1. Copy cookies.sqlite from the user's logged-in browser profile to scratch.
2. Query moz_cookies for Instagram domain cookies.
3. Inject each cookie via CDP Network.setCookie into the automated browser.
4. Load the post page, decode shortcode to PK, call /api/v1/media/{pk}/info/.
5. Extract full-resolution URLs from carousel_media[].image_versions2.candidates.
6. Download each slide and OCR with tesseract (multiple PSM modes).