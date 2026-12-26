"""Shared HTTP + credential helpers."""
import os
from pathlib import Path

import requests

# Generic client name on purpose: no personal contact details in requests.
UA = "itinerary-pdf-generator/1.0"


def get_key(name):
    """Environment first, then that one variable from ~/.hermes/.env."""
    if os.environ.get(name):
        return os.environ[name]
    env = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes")) / ".env"
    if env.is_file():
        for line in env.read_text(errors="ignore").splitlines():
            k, _, v = line.strip().removeprefix("export ").partition("=")
            if k.strip() == name:
                return v.strip().strip("\"'") or None
    return None


def request(method, url, **kw):
    headers = {"User-Agent": UA, **kw.pop("headers", {})}
    kw.setdefault("timeout", 30)
    r = requests.request(method, url, headers=headers, **kw)
    if not r.ok:  # never echo the full URL: some providers carry keys in the query
        raise RuntimeError(f"HTTP {r.status_code} from {url.split('?')[0]}: {r.text[:200]}")
    return r


def places_search(query, fields, key, center=None, limit=15):
    """Google Places API (New) text search."""
    body = {"textQuery": query, "pageSize": limit}
    if center:
        body["locationBias"] = {"circle": {"center": {"latitude": center[0], "longitude": center[1]}, "radius": 50000.0}}
    return request("POST", "https://places.googleapis.com/v1/places:searchText", json=body,
                   headers={"X-Goog-Api-Key": key, "X-Goog-FieldMask": ",".join(f"places.{f}" for f in fields)}).json().get("places", [])
