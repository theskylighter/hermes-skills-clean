"""Fetch real photos with attribution. Order: Google Places -> Unsplash -> Wikimedia Commons."""
import hashlib
import html
import io
import json
import re
from pathlib import Path

from PIL import Image

from common import get_key, places_search, request

MAX_BYTES = 30_000_000


class ImageFetcher:
    PROVIDERS = ("google", "unsplash", "wikimedia")

    def __init__(self, out_dir, providers=PROVIDERS, min_width=1200):
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.providers, self.min_width = providers, min_width
        self.used, self.errors = set(), []

    # Each provider yields (download_url, credit, source_page, license) candidates.
    def google(self, query):
        key = get_key("GOOGLE_PLACES_API_KEY")
        if not key:
            return
        for place in places_search(query, ["displayName", "photos", "googleMapsUri"], key, limit=2)[:2]:
            photos = sorted(place.get("photos", []), key=lambda p: p.get("widthPx", 0) <= p.get("heightPx", 0))
            for ph in photos[:3]:
                uri = request("GET", f"https://places.googleapis.com/v1/{ph['name']}/media",
                              params={"maxWidthPx": 2400, "skipHttpRedirect": "true"}, headers={"X-Goog-Api-Key": key}).json()["photoUri"]
                who = ", ".join(a.get("displayName", "") for a in ph.get("authorAttributions", []))
                yield uri, f"Photo: {who or 'contributor'} / Google Maps", place.get("googleMapsUri"), "Google Maps Platform terms"

    def unsplash(self, query):
        key = get_key("UNSPLASH_ACCESS_KEY")
        if not key:
            return
        auth = {"Authorization": f"Client-ID {key}"}
        for r in request("GET", "https://api.unsplash.com/search/photos", headers=auth,
                         params={"query": query, "per_page": 5, "orientation": "landscape"}).json()["results"]:
            request("GET", r["links"]["download_location"], headers=auth)  # required by Unsplash API guidelines
            yield r["urls"]["raw"] + "&w=2400&fm=jpg&q=85", f"Photo: {r['user']['name']} / Unsplash", r["links"]["html"], "Unsplash License"

    def wikimedia(self, query):
        pages = request("GET", "https://commons.wikimedia.org/w/api.php", params={
            "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 10,
            "gsrsearch": f"{query} filetype:bitmap", "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 2400,
        }).json().get("query", {}).get("pages", {})
        for p in sorted(pages.values(), key=lambda p: p["index"]):
            i = p["imageinfo"][0]
            meta = i.get("extmetadata", {})
            lic = meta.get("LicenseShortName", {}).get("value", "")
            if i["width"] < self.min_width or i["width"] < i["height"] or not re.match(r"(?i)(cc0|cc by|public domain)", lic) or " NC" in lic.upper():
                continue
            who = html.unescape(re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "unknown"))).strip()[:60]
            yield i.get("thumburl", i["url"]), f"Photo: {who} / Wikimedia Commons, {lic}", i["descriptionurl"], lic

    def download(self, url):
        r = request("GET", url, stream=True, timeout=60)
        data = bytearray()
        for chunk in r.iter_content(65536):
            data += chunk
            if len(data) > MAX_BYTES:
                raise ValueError("image too large")
        im = Image.open(io.BytesIO(bytes(data)))
        im.load()
        if im.width < 800:
            raise ValueError(f"image too small ({im.width}px)")
        return im.convert("RGB"), hashlib.sha1(data).hexdigest()[:12]

    def fetch(self, query):
        """-> {"path", "credit", "source", "license", "provider", "query"} or None."""
        for name in self.providers:
            try:
                for url, credit, page, lic in getattr(self, name)(query):
                    try:
                        im, digest = self.download(url)
                    except Exception as e:
                        self.errors.append(f"{name} '{query}': {e}")
                        continue
                    if digest in self.used:
                        continue
                    self.used.add(digest)
                    path = self.out / f"{digest}.jpg"
                    im.thumbnail((2400, 2400))
                    im.save(path, "JPEG", quality=90)
                    return {"path": str(path), "credit": credit, "source": page, "license": lic, "provider": name, "query": query}
            except Exception as e:
                self.errors.append(f"{name} '{query}': {e}")
        self.errors.append(f"no image found for '{query}'")
        return None

    def fill(self, trip, base_dir):
        """Give every cover/place/day without an "image" a fetched one. Returns the credit records."""
        base = Path(base_dir).resolve()
        dest = trip.get("destination") or " ".join(trip["cover"]["title_lines"])
        slots = [(trip["cover"], f"{dest} landscape")]
        slots += [(p, f"{p['name']} {dest}") for p in trip.get("places", [])]
        slots += [(d, f"{d['title']} {dest}") for d in trip.get("days", [])]
        records = []
        for item, default in slots:
            if item.get("image"):
                continue
            hit = self.fetch(item.get("image_query") or default)
            if hit:
                p = Path(hit["path"]).resolve()
                item["image"] = str(p.relative_to(base)) if p.is_relative_to(base) else str(p)
                item["credit"] = hit["credit"]
                records.append(hit)
        log = self.out / "credits.json"
        old = json.loads(log.read_text()) if log.is_file() else []
        log.write_text(json.dumps(old + records, indent=2, ensure_ascii=False))
        return records
