"""Fetch real, sourced facts about a destination.

Providers: Nominatim (geocode), Google Places (attractions/stays, if GOOGLE_PLACES_API_KEY),
Wikipedia geosearch (fallback + summaries), Firecrawl web search (if FIRECRAWL_API_KEY),
Wikivoyage (travel text), Open-Meteo (weather), OSRM (road distance).
Every failure is recorded in result["errors"]; nothing is invented to fill a gap.
"""
import datetime as dt
import math

from common import get_key, places_search, request

PLACE_FIELDS = ["displayName", "formattedAddress", "location", "rating", "userRatingCount", "editorialSummary",
                "googleMapsUri", "primaryTypeDisplayName"]


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


class LocationResearcher:
    def __init__(self, destination, origin="Delhi", start_date=None, days=3, radius_km=60):
        self.destination, self.origin, self.days, self.radius = destination, origin, days, radius_km
        self.start = dt.date.fromisoformat(start_date) if isinstance(start_date, str) else start_date
        self.errors = []

    def safe(self, label, fn, default):
        try:
            return fn()
        except Exception as e:  # network/provider errors are reported, not fatal
            self.errors.append(f"{label}: {e}")
            return default

    def geocode(self, name):
        hits = request("GET", "https://nominatim.openstreetmap.org/search",
                       params={"q": name, "format": "json", "limit": 1, "accept-language": "en"}).json()
        if not hits:
            raise ValueError(f"place not found: {name}")
        return {"name": hits[0]["display_name"], "lat": float(hits[0]["lat"]), "lon": float(hits[0]["lon"])}

    def places(self, query, center, limit=15):
        key = get_key("GOOGLE_PLACES_API_KEY")
        if not key:
            raise RuntimeError("GOOGLE_PLACES_API_KEY not set")
        out = []
        for p in places_search(query, PLACE_FIELDS, key, center, limit):
            loc = (p["location"]["latitude"], p["location"]["longitude"])
            if km(center, loc) > self.radius:
                continue
            out.append({"name": p["displayName"]["text"], "address": p.get("formattedAddress"), "lat": loc[0], "lon": loc[1],
                        "rating": p.get("rating"), "ratings_count": p.get("userRatingCount", 0),
                        "summary": p.get("editorialSummary", {}).get("text"),
                        "type": p.get("primaryTypeDisplayName", {}).get("text"), "distance_km": round(km(center, loc), 1),
                        "source": p.get("googleMapsUri")})
        return sorted(out, key=lambda x: -(x["rating"] or 0) * math.log10(x["ratings_count"] + 1))

    def wikipedia_nearby(self, center, limit=15):
        pages = request("GET", "https://en.wikipedia.org/w/api.php", params={
            "action": "query", "format": "json", "generator": "geosearch", "ggscoord": f"{center[0]}|{center[1]}",
            "ggsradius": 10000, "ggslimit": limit, "prop": "extracts|coordinates|info", "exintro": 1, "explaintext": 1,
            "exsentences": 2, "exlimit": "max", "inprop": "url"}).json().get("query", {}).get("pages", {})
        out = []
        for p in pages.values():
            c = (p.get("coordinates") or [None])[0]
            if c:
                out.append({"name": p["title"], "lat": c["lat"], "lon": c["lon"], "summary": p.get("extract"),
                            "rating": None, "ratings_count": 0, "distance_km": round(km(center, (c["lat"], c["lon"])), 1),
                            "source": p.get("fullurl")})
        return out

    def web_search(self, query, limit=5):
        key = get_key("FIRECRAWL_API_KEY")
        if not key:
            raise RuntimeError("FIRECRAWL_API_KEY not set (use the agent's own web search and add results)")
        data = request("POST", "https://api.firecrawl.dev/v1/search", json={"query": query, "limit": limit},
                       headers={"Authorization": f"Bearer {key}"}).json().get("data", [])
        return [{"title": d.get("title"), "url": d.get("url"), "snippet": d.get("description")} for d in data]

    def wikivoyage(self):
        pages = request("GET", "https://en.wikivoyage.org/w/api.php", params={
            "action": "query", "format": "json", "titles": self.destination.split(",")[0].strip(), "redirects": 1,
            "prop": "extracts|info", "explaintext": 1, "inprop": "url"}).json()["query"]["pages"]
        p = next(iter(pages.values()))
        return {"url": p.get("fullurl"), "text": p["extract"][:6000]} if p.get("extract") else None

    def weather(self, center):
        """Forecast when the trip is within 16 days, otherwise the same dates averaged over 3 past years."""
        daily = "temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum"
        start = self.start or dt.date.today()
        base = {"latitude": center[0], "longitude": center[1], "daily": daily, "timezone": "auto"}
        end = start + dt.timedelta(days=self.days - 1)
        if 0 <= (start - dt.date.today()).days and (end - dt.date.today()).days <= 15:
            sets = [request("GET", "https://api.open-meteo.com/v1/forecast",
                            params={**base, "start_date": start, "end_date": end}).json()["daily"]]
            kind = "forecast"
        else:
            sets, year = [], dt.date.today().year
            while len(sets) < 3:
                year -= 1
                s = start.replace(year=year, day=min(start.day, 28))
                if s + dt.timedelta(days=13) < dt.date.today() - dt.timedelta(days=7):
                    sets.append(request("GET", "https://archive-api.open-meteo.com/v1/archive",
                                        params={**base, "start_date": s, "end_date": s + dt.timedelta(days=13)}).json()["daily"])
            kind = "typical (3-year average of the same fortnight)"
        avg = lambda k: [v for d in sets for v in d[k] if v is not None]
        mean = lambda k: round(sum(avg(k)) / len(avg(k)), 1)
        return {"kind": kind, "from": str(start), "avg_max_c": mean("temperature_2m_max"), "avg_min_c": mean("temperature_2m_min"),
                "avg_precip_mm": mean("precipitation_sum"), "avg_snow_cm": mean("snowfall_sum"), "source": "https://open-meteo.com/"}

    def route(self, a, b):
        r = request("GET", f"https://router.project-osrm.org/route/v1/driving/{a['lon']},{a['lat']};{b['lon']},{b['lat']}",
                    params={"overview": "false"}).json()["routes"][0]
        return {"from": self.origin, "to": self.destination, "distance_km": round(r["distance"] / 1000),
                "drive_hours_free_flow": round(r["duration"] / 3600, 1), "source": "OSRM / OpenStreetMap"}

    def research(self):
        geo = self.geocode(self.destination)  # fatal if this fails
        c = (geo["lat"], geo["lon"])
        attractions = self.safe("places attractions", lambda: self.places(f"tourist attractions in {self.destination}", c), [])
        if not attractions:
            attractions = self.safe("wikipedia", lambda: self.wikipedia_nearby(c), [])
        activities = self.safe("places activities", lambda: self.places(f"treks and viewpoints near {self.destination}", c, 10), [])
        stays = self.safe("places stays", lambda: self.places(f"hotels and homestays in {self.destination}", c, 10), [])
        when = self.start.strftime("%B %Y") if self.start else str(dt.date.today().year)
        web = {}
        for label, q in {"things_to_do": f"things to do in {self.destination} itinerary",
                         "transport": f"how to reach {self.destination} from {self.origin} road status {when}",
                         "advisories": f"{self.destination} permits entry fee closure advisory {when}",
                         "costs": f"{self.destination} tour package price per person {when}"}.items():
            web[label] = self.safe(f"web search ({label})", lambda q=q: self.web_search(q), [])
        start = self.safe("geocode origin", lambda: self.geocode(self.origin), None)
        return {"destination": self.destination, "origin": self.origin, "days": self.days,
                "start_date": str(self.start) if self.start else None, "retrieved": str(dt.date.today()), "geo": geo,
                "attractions": attractions, "activities": activities, "stays": stays,
                "wikivoyage": self.safe("wikivoyage", self.wikivoyage, None), "web": web,
                "weather": self.safe("weather", lambda: self.weather(c), None),
                "transport": self.safe("route", lambda: self.route(start, geo), None) if start else None,
                "errors": self.errors}


def draft_trip(r, trip_type="leisure"):
    """Turn research into an editable trip JSON. Anything research cannot know is marked TODO."""
    n, dest, origin = r["days"], r["destination"].split(",")[0].strip(), r["origin"]
    seen, pool = set(), []
    for p in r["attractions"] + r["activities"]:
        k = p["name"].lower()
        if k not in seen and k != dest.lower() and (p["rating"] is None or p["ratings_count"] >= 10):
            seen.add(k)
            pool.append(p)
    pool = pool[: n * 3]
    # order geographically so one day's stops sit together
    ordered, here = [], (r["geo"]["lat"], r["geo"]["lon"])
    while pool:
        nxt = min(pool, key=lambda p: km(here, (p["lat"], p["lon"])))
        pool.remove(nxt)
        ordered.append(nxt)
        here = (nxt["lat"], nxt["lon"])
    tr = r.get("transport")
    leg = f" (about {tr['distance_km']} km by road)" if tr else ""
    days = [{"day": 0, "title": f"{origin} to {dest} — Departure", "image_query": f"{dest} mountain road",
             "bullets": [f"Depart from {origin} for {dest}{leg}.", "TODO: pickup point, reporting time and halts."]}]
    for i in range(n):
        stops = ordered[i * len(ordered) // n: (i + 1) * len(ordered) // n]
        names = " & ".join(s["name"] for s in stops[:2]) or f"Explore {dest}"
        bullets = [f"Visit {s['name']}" + (f": {s['summary'].strip().rstrip('.')}." if s.get("summary") else
                   f" ({s['distance_km']} km from {dest} centre).") for s in stops]
        bullets = bullets or ["TODO: plan activities for this day."]
        if i == 0:
            bullets.insert(0, f"Arrive in {dest}, check in and freshen up.")
        bullets.append(f"Check out and begin the return journey to {origin}." if i == n - 1 else "Overnight stay. TODO: confirm meals.")
        days.append({"day": i + 1, "title": names, "image_query": f"{stops[0]['name'] if stops else dest} {dest}", "bullets": bullets})
    info = []
    if tr:
        info.append(f"Road distance: {origin} to {dest} is about {tr['distance_km']} km. Mountain traffic and halts add to driving time.")
    w = r.get("weather")
    if w:
        label = "Forecast" if w["kind"] == "forecast" else "Typical weather"
        info.append(f"{label} from {w['from']}: days around {w['avg_max_c']}°C, nights around {w['avg_min_c']}°C"
                    + (f", fresh snow about {w['avg_snow_cm']} cm per day" if w["avg_snow_cm"] >= 0.1 else "") + ". Pack accordingly.")
    info.append("Access to sites is subject to weather, road conditions and local administration permissions.")
    stays = [s for s in r["stays"] if s["ratings_count"] >= 10][:3]
    return {
        "type": trip_type, "destination": dest,
        "cover": {"title_lines": [dest.upper()], "duration": f"{n} DAYS / {n} NIGHTS" if n else "", "route": [origin, dest, origin],
                  "subtitle": " - ".join(p["name"] for p in ordered[:2]), "image_query": f"{dest} landscape"},
        "places": [{"name": p["name"], "image_query": f"{p['name']} {dest}"} for p in
                   sorted(ordered, key=lambda p: -p["ratings_count"])[:5]],
        "days": days,
        "accommodation": [{"night": f"1-{max(n - 1, 1)}", "location": dest, "property": f"TODO confirm (candidate: {s['name']}, rated {s['rating']})",
                           "sharing": "TODO", "meals": "TODO"} for s in stays[:1]],
        "pricing": {"rows": [{"label": f"{s} sharing (per person)", "price": "TODO price"} for s in ("Quad", "Triple", "Double")],
                    "notes": ["GST as applicable."]},
        "info": info,
        "_review": {"candidate_stays": stays, "web": r["web"], "errors": r["errors"], "retrieved": r["retrieved"]},
    }
