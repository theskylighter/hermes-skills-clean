"""Render an itinerary dict to a PDF that follows the sample design system.

    from itinerary_generator import ItineraryGenerator
    warnings = ItineraryGenerator().generate(trip_dict, "out.pdf", base_dir="folder/of/trip.json")
"""
import io, json, re
from pathlib import Path

from PIL import Image, ImageOps
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent


class ItineraryError(ValueError):
    pass


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


class ItineraryGenerator:
    def __init__(self, brand="trekshrek", tokens=ROOT / "design_tokens.json"):
        self.t = load_json(tokens)
        self.brand_dir = Path(brand) if Path(brand).is_dir() else ROOT / "assets" / "brands" / brand
        if not (self.brand_dir / "brand.json").is_file():
            raise ItineraryError(f"unknown brand: {brand}")
        self.brand = load_json(self.brand_dir / "brand.json")
        self.W, self.H = self.t["page"]["width"], self.t["page"]["height"]
        for name in self.t["fonts"].values():
            pdfmetrics.registerFont(TTFont(name, str(ROOT / "assets" / "fonts" / f"{name}.ttf")))

    # ---------- primitives (all coordinates are top-left px) ----------
    def font(self, key):
        return self.t["fonts"][key]

    def color(self, key):
        return HexColor(self.t["colors"][key])

    def width(self, text, font, size):
        return pdfmetrics.stringWidth(text, self.font(font), size)

    def fit(self, text, font, size, max_width):
        return min(size, size * max_width / max(self.width(text, font, size), 1))

    def text(self, x, y, text, font="regular", size=58, color="ink", align="left"):
        w = self.width(text, font, size)
        x -= {"left": 0, "center": w / 2, "right": w}[align]
        self.c.setFillColor(self.color(color))
        self.c.setFont(self.font(font), size)
        self.c.drawString(x, self.H - y, text)
        return w

    def stretched(self, cx, y, text, font, size, color, sx):
        """Centred text with horizontal scaling."""
        self.c.saveState()
        self.c.translate(cx, 0)
        self.c.scale(sx, 1)
        self.text(0, y, text, font, size, color, "center")
        self.c.restoreState()

    def rect(self, x0, y0, x1, y1, color, radius=0):
        self.c.setFillColor(self.color(color))
        self.c.roundRect(x0, self.H - y1, x1 - x0, y1 - y0, radius, stroke=0, fill=1)

    def line(self, x0, y0, x1, y1, color="orange", width=8, dash=None):
        self.c.saveState()
        self.c.setStrokeColor(self.color(color))
        self.c.setLineWidth(width)
        if dash:
            self.c.setDash(*dash)
        self.c.line(x0, self.H - y0, x1, self.H - y1)
        self.c.restoreState()

    def resolve(self, ref):
        """Image reference -> existing file (trip folder first, then brand folder) or None."""
        if not ref:
            return None
        for base in (self.base_dir, self.brand_dir):
            p = base / ref
            if p.is_file():
                return p
        self.warnings.append(f"image not found: {ref}")
        return None

    def photo(self, ref, box, preset="place_card", credit=None, **override):
        """Draw image using a preset from design_tokens.json.
        
        presets: cover_hero, cover_partial, place_card, day_hero, day_secondary, 
                 accom_thumb, timeline_thumb, divider_hero, places_hero
        override: any preset key can be overridden (fit_mode, radius, border, color, etc.)
        """
        p = dict(self.t["image_presets"][preset])
        p.update(override)
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        path = self.resolve(ref)
        self.c.saveState()
        clip = self.c.beginPath()
        clip.roundRect(x0, self.H - y1, w, h, p.get("radius", 0))
        self.c.clipPath(clip, stroke=0, fill=0)
        if path:
            with Image.open(path) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                fit_mode = p.get("fit_mode", "cover")
                if fit_mode == "contain":
                    im.thumbnail((int(w), int(h)), Image.LANCZOS)
                    paper_color = HexColor(self.t["colors"].get("paper", "#FAF6F0"))
                    canvas = Image.new("RGB", (int(w), int(h)), (250, 246, 240))
                    cx = (int(w) - im.width) // 2
                    cy = (int(h) - im.height) // 2
                    canvas.paste(im, (cx, cy))
                    im = canvas
                elif fit_mode == "fill":
                    im = im.resize((int(w), int(h)), Image.LANCZOS)
                else:
                    im = ImageOps.fit(im, (int(w), int(h)), Image.LANCZOS, centering=tuple(p.get("focus", (0.5, 0.5))))
                buf = io.BytesIO()
                im.save(buf, "JPEG", quality=90)
            buf.seek(0)
            self.c.drawImage(ImageReader(buf), x0, self.H - y1, w, h)
        else:
            self.rect(x0, y0, x1, y1, "row_tint")
            self.text((x0 + x1) / 2, (y0 + y1) / 2, "PHOTO REQUIRED", "semibold", 60, "blue", "center")
            if not ref:
                self.warnings.append(f"page {self.page_no}: no photo supplied")
        self.c.restoreState()
        border = p.get("border", 0)
        if border:
            self.c.setStrokeColor(self.color(p.get("color", "blue")))
            self.c.setLineWidth(border)
            self.c.roundRect(x0, self.H - y1, w, h, p.get("radius", 0), stroke=1, fill=0)
        if credit and path:
            size = self.fit(credit, "regular", 24, w - 2 * p.get("radius", 0))
            self.text(x1 - p.get("radius", 0), y1 + 34, credit, "regular", size, "timeline", "right")

    def sprite(self, name, x, y, w=None, h=None):
        """Draw a transparent PNG with its top-left at (x, y), keeping aspect ratio."""
        path = self.resolve(name)
        if not path:
            return
        with Image.open(path) as im:
            iw, ih = im.size
        scale = min(w / iw if w else 9e9, h / ih if h else 9e9)
        scale = 1 if scale == 9e9 else scale
        self.c.drawImage(str(path), x, self.H - y - ih * scale, iw * scale, ih * scale, mask="auto")

    def logo_in(self, box):
        path = self.resolve(self.brand.get("logo"))
        if not path:
            self.text((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, self.brand["name"], "bold",
                      self.fit(self.brand["name"], "bold", 100, box[2] - box[0]), "blue", "center")
            return
        with Image.open(path) as im:
            iw, ih = im.size
        s = min((box[2] - box[0]) / iw, (box[3] - box[1]) / ih)
        self.sprite(self.brand["logo"], (box[0] + box[2] - iw * s) / 2, (box[1] + box[3] - ih * s) / 2, iw * s, ih * s)

    # ---------- page furniture ----------
    def new_page(self):
        self.c.saveState()
        self.c.scale(self.t["page"]["pt_per_px"], self.t["page"]["pt_per_px"])
        self.page_no += 1

    def end_page(self):
        self.c.restoreState()
        self.c.showPage()

    def framed_page(self, cover=False):
        self.new_page()
        if cover:
            self.c.drawImage(str(ROOT / "assets/brands/trekshrek/paper.jpg"), 0, 0, self.W, self.H)
        f = self.t["frame"]
        for seg in ((f["left"], f["top"], f["right"], f["top"]), (f["left"], f["top"] - 4, f["left"], 2900),
                    (f["right"], f["top"] - 4, f["right"], 2900)):
            self.line(*seg, width=f["stroke"])
        wave = load_json(ROOT / "assets/brands/trekshrek/wave.json")
        p = self.c.beginPath()
        p.moveTo(0, 0)
        for x, y in wave:
            p.lineTo(x, self.H - y)
        p.lineTo(self.W, 0)
        p.close()
        self.c.setFillColor(self.color("orange"))
        self.c.drawPath(p, stroke=0, fill=1)
        ft = self.t["footer"]
        name = self.brand["name"]
        size = self.fit(name, "footer", ft["size"], 900 / ft["stretch"])
        self.stretched(ft["center"], ft["baseline"], name, "footer", size, "white", ft["stretch"])

    def title(self, label, offset=0, compact=False, font="semibold"):
        t = dict(self.t["title"])
        if compact:
            t.update(t["compact"])
        size = self.fit(label, font, t["size"], t["max_width"] if not compact else 1800)
        self.line(t["top_rule"][0], t["rule_top"] + offset, t["top_rule"][1], t["rule_top"] + offset, width=t["stroke"])
        self.text(self.W / 2, t["baseline"] + offset, label, font, size, "blue", "center")
        self.line(t["bottom_rule"][0], t["rule_bottom"] + offset, t["bottom_rule"][1], t["rule_bottom"] + offset, width=t["stroke"])

    # ---------- text flow ----------
    def wrap(self, text, font, size, width):
        lines = []
        for para in str(text).split("\n"):
            cur = ""
            for word in para.split():
                while self.width(word, font, size) > width:  # unbreakable token (URL etc.)
                    n = len(word)
                    while n > 1 and self.width(word[:n], font, size) > width:
                        n -= 1
                    if cur:
                        lines.append(cur)
                    lines.append(word[:n])
                    cur, word = "", word[n:]
                trial = f"{cur} {word}".strip()
                if self.width(trial, font, size) <= width:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            lines.append(cur)
        return lines

    def layout(self, items, bullet, size, spec, font):
        """-> list of blocks; a block is a list of (x_offset, text)."""
        indent = self.width(f"{bullet} ", font, size) if bullet == ">" else 0
        blocks = []
        for item in items:
            if isinstance(item, dict):  # {"heading":..., "lines":[...]}
                head = item.get("heading")
                rows = [(0, s) for s in self.wrap(head.upper(), font, size, spec["width"])] if head else []
                for ln in item.get("lines", []):
                    rows += [(0, s) for s in self.wrap(ln, font, size, spec["width"])]
            elif not bullet:
                rows = [(0, s) for s in self.wrap(item, font, size, spec["width"])]
            elif indent:
                first, *rest = self.wrap(item, font, size, spec["width"] - indent)
                rows = [(0, f"{bullet} {first}")] + [(indent, s) for s in rest]
            else:
                rows = [(0, s) for s in self.wrap(f"{bullet} {item}", font, size, spec["width"])]
            blocks.append(rows)
        return blocks

    def flow(self, items, y, bottom, bullet, spec, font="regular", gap=1.0):
        """Draw as many items as fit between y (first baseline) and bottom; shrink first, return the rest."""
        if not items:
            return []
        size = spec["size"]
        while True:
            lead = size * spec["leading"]
            blocks = self.layout(items, bullet, size, spec, font)
            need = sum(len(b) for b in blocks) * lead + (len(blocks) - 1) * gap * lead - lead
            if y + need <= bottom or size <= spec["min_size"]:
                break
            size -= 2
        for i, block in enumerate(blocks):
            if y + (len(block) - 1) * lead > bottom:
                if i == 0:
                    raise ItineraryError(f"a single entry is too long for one page: {str(items[0])[:60]}...")
                return items[i:]
            for dx, s in block:
                self.text(spec["x"] + dx, y, s, font, size, "ink")
                y += lead
            y += gap * lead
        return []

    def list_pages(self, label, items, bullet, compact=True, font="regular", size=None, gap=1.0, title_font="semibold"):
        spec = dict(self.t["list"], **({"size": size, "min_size": size - 4} if size else {}))
        while items:
            self.framed_page()
            self.title(label, compact=compact, font=title_font)
            items = self.flow(items, 560 if compact else 680, self.t["body"]["bottom"], bullet, spec, font, gap)
            self.end_page()

    # ---------- sections ----------
    def sec_cover(self, d):
        cv = d["cover"]
        style = cv.get("style") or self.template.get("cover_style", "badge")
        g, s = self.t["cover"], self.t["cover"][style]
        self.framed_page(cover=True)
        if cv.get("full_bleed"):
            fit_mode = cv.get("fit_mode", "cover")
            self.photo(cv.get("image"), (0, 0, self.W, self.H), focus=cv.get("focus", (0.5, 0.5)), fit_mode=fit_mode)
        else:
            self.rect(0, 0, self.W, self.H, "sky")
            top, path = g["photo_top"], self.resolve(cv.get("image"))
            if path:
                with Image.open(path) as im:
                    iw, ih = ImageOps.exif_transpose(im).size
                top = min(max(top, self.H - self.W * ih / iw), 1350)
            fit_mode = cv.get("fit_mode", "cover")
            self.photo(cv.get("image"), (0, top, self.W, self.H), focus=cv.get("focus", (0.5, 0.5)), fit_mode=fit_mode)
            sky = HexColor(self.t["colors"]["sky"])
            self.fade(top - 2, top + 520, sky, 1, 0)
        if cv.get("credit"):
            self.text(2370, 2830, cv["credit"], "regular", self.fit(cv["credit"], "regular", 24, 2300), "white", "right")
        shade = HexColor(self.t["colors"]["shade"])
        self.fade(2150, 2620, shade, 0, 0.55)
        self.fade(2620, self.H, shade, 0.55, 0.97)

        if style == "badge":
            cx, cy, r = s["logo_circle"]
            self.c.setFillColor(self.color("white"))
            self.c.circle(cx, self.H - cy, r, stroke=0, fill=1)
            self.logo_in((cx - 80, cy - 78, cx + 80, cy + 78))
        else:
            self.logo_in(s["logo_box"])

        y = s["title_top"]
        lines = cv["title_lines"]
        caps = s["title_caps"] if len(lines) > 1 else s["title_caps"][:1]
        for i, ln in enumerate(lines):
            cap = caps[min(i, len(caps) - 1)]
            sx = s.get("stretch", 1)
            size = self.fit(ln.upper(), "display", cap / 0.7, (self.W - 2 * g["side_margin"]) / sx)
            base = y + size * 0.7
            self.stretched(self.W / 2 + g["shadow"], base + g["shadow"], ln.upper(), "display", size, "shade", sx)
            self.stretched(self.W / 2, base, ln.upper(), "display", size, "white", sx)
            y = base + s["title_gap"]

        duration = cv.get("duration", "")
        if style == "badge":
            self.pill(duration, max(s["pill_top"], y + 20), s["pill_height"], s["pill_size"], "blue", "white", 38)
            self.pill(" -> ".join(cv.get("route", [])).upper(), s["bar_top"], s["bar_height"], s["bar_size"], "white", "ink", 34)
        else:
            sub = cv.get("subtitle") or " - ".join(cv.get("route", []))
            self.pill(sub.upper(), y - s["title_gap"] + s["pill_gap"], s["pill_height"], s["pill_size"], "orange", "white", 28)
            self.pill(duration, s["bar_top"], s["bar_height"], s["bar_size"], "white", "ink", 46)

        cy, size = g["contact_y"], g["contact_size"]
        self.sprite("cover_globe.png", 67, cy - 41)
        self.text(176, cy + 22, self.brand["email"], "semibold", size, "white")
        w = self.text(2332, cy + 22 + 8, self.brand["phone"], "semibold", size, "white", "right")
        self.sprite("cover_phone.png", 2332 - w - 131, cy - 33)
        self.end_page()

    def fade(self, y0, y1, color, a0, a1, steps=80):
        h = (y1 - y0) / steps
        for i in range(steps):
            self.c.setFillColor(Color(color.red, color.green, color.blue, alpha=a0 + (a1 - a0) * (i + 0.5) / steps))
            self.c.rect(0, self.H - y0 - (i + 1) * h, self.W, h + 0.4, stroke=0, fill=1)
        self.c.setFillAlpha(1)

    def pill(self, label, top, height, size, bg, fg, pad):
        if not label:
            return
        size = self.fit(label, "semibold", size, 2100)
        w = self.width(label, "semibold", size)
        self.rect(self.W / 2 - w / 2 - pad, top, self.W / 2 + w / 2 + pad, top + height, bg)
        self.text(self.W / 2, top + height / 2 + size * 0.35, label, "semibold", size, fg, "center")

    def sec_brief(self, d):
        rows = d.get("brief") or [{"day": x["day"], "title": x["title"]} for x in d["days"]]
        t = self.t["timeline"]
        for start in range(0, len(rows), 7):
            chunk = rows[start:start + 7]
            self.framed_page()
            self.title("BRIEF ITINERARY")
            wrapped = [self.wrap(r["title"].upper(), "medium", t["text_size"], t["text_width"]) for r in chunk]
            step = min(t["step"], (t["max_last"] - t["first"]) / max(len(chunk) - 1, 1))
            ys = [t["first"] + i * step for i in range(len(chunk))]
            x, (bw, bh) = t["x"], t["bus"]
            top_bus, end_bus = ys[0] - t["bus_gap"] - bh, ys[-1] + t["bus_gap"]
            self.line(x, top_bus + bh, x, end_bus, "timeline", 7, dash=(24, 14))
            self.sprite("bus.png", x - bw / 2, top_bus, bw, bh)
            self.sprite("bus.png", x - bw / 2, end_bus, bw, bh)
            # Timeline thumbnails
            thumb = t.get("thumb_size", 80)
            gap = t.get("thumb_gap", 16)
            for r, lines, y in zip(chunk, wrapped, ys):
                self.c.setFillColor(self.color("timeline"))
                self.c.circle(x, self.H - y, t["dot"], stroke=0, fill=1)
                self.text(x - t["dot"] - 40, y + 23, f"DAY {r['day']}", "semibold", t["label_size"], "timeline", "right")
                lh = t["text_size"] * 1.35
                for j, ln in enumerate(lines):
                    self.text(t["text_x"], y + 23 + (j - (len(lines) - 1) / 2) * lh, ln, "medium", t["text_size"], "timeline")
                # Thumbnail for this day
                thumb_img = r.get("image")
                if thumb_img:
                    ty = y - thumb // 2
                    tx = x + t["dot"] + gap + 10
                    self.photo(thumb_img, (tx, ty, tx + thumb, ty + thumb), preset="timeline_thumb", credit=r.get("credit"))
            self.end_page()

    def sec_places(self, d):
        places = d.get("places") or []
        p = self.t["places"]
        # Places hero page
        if d.get("places_hero"):
            self.framed_page()
            self.photo(d.get("places_hero"), (0, 0, self.W, p["hero_height"]), preset="places_hero")
            self.end_page()
        for start in range(0, len(places), 6):
            chunk = places[start:start + 6]
            self.framed_page()
            self.title("POPULAR PLACES", font="medium")
            for place, box in zip(chunk, p["layouts"][str(len(chunk))]):
                self.photo(place.get("image"), box, preset="place_card", credit=place.get("credit"))
                name = place["name"].upper()
                cx = (box[0] + box[2]) / 2
                self.text(cx, box[3] + 83, name, "semibold", self.fit(name, "semibold", p["caption_size"], box[2] - box[0] + 100), "blue", "center")
                if place.get("credit"):
                    self.text(cx, box[3] + 122, place["credit"], "regular",
                              self.fit(place["credit"], "regular", 22, box[2] - box[0]), "timeline", "center")
            self.end_page()

    def day_heading(self, day, title, base):
        t = self.t["day"]
        label, title = f"Day {day} :", title.upper()
        lw = self.width(label, "semibold", t["label_size"])
        room = t["max_width"] - lw - t["gap"]
        size = t["title_size"]
        while size > t["title_min"] and self.width(title, "medium", size) > room:
            size -= 1
        if self.width(title, "medium", size) > room:  # needs two lines: keep full size
            size, room = t["title_size"], min(room, t["wrap_width"])
        lines = self.wrap(title, "medium", size, room)
        if len(lines) > 3:
            raise ItineraryError(f"day {day} title is too long (max 3 lines): {title}")
        x = t["center"] - (lw + t["gap"] + max(self.width(s, "medium", size) for s in lines)) / 2
        first = base - (len(lines) - 1) * 26
        self.text(x, first + (len(lines) - 1) * t["line_gap"] / 2, label, "semibold", t["label_size"], "orange")
        for i, s in enumerate(lines):
            self.text(x + lw + t["gap"], first + i * t["line_gap"], s, "medium", size, "blue")
        return (len(lines) - 1) * t["line_gap"] / 2

    def sec_days(self, d):
        t, body = self.t["day"], self.t["body"]
        bullet = d.get("bullet") or self.template.get("bullet", "•")
        for i, day in enumerate(d["days"]):
            rest = list(day.get("bullets", []))
            note = day.get("note")
            first_page, cont = i == 0, False
            while True:
                self.framed_page()
                titled = first_page or (not cont and day.get("show_title", False))
                if titled:
                    self.title("DETAILED ITINERARY")
                key = "first_" if titled else ""
                extra = self.day_heading(day["day"], day.get("heading", day["title"]) + (" (CONTD.)" if cont else ""), t[key + "baseline"])
                if not cont:
                    box = list(t[key + "image"])
                    shift = max(0, extra - 40)
                    box[1] += shift
                    box[3] += shift
                    # Primary day image
                    fit_mode = day.get("fit_mode", "cover")
                    if "instagram" in day.get("credit", "").lower() or "instagram" in day.get("image", "").lower():
                        fit_mode = "contain"
                    self.photo(day.get("image"), box, preset="day_hero", fit_mode=fit_mode, credit=day.get("credit"))
                    y = t[key + "body"] + shift
                else:
                    y = t[key + "baseline"] + 220
                items = rest + ([{"heading": "", "lines": [note]}] if note else [])
                left = self.flow(items, y, body["bottom"], bullet, body)
                # Secondary image (if space on this page)
                if not cont and not left and day.get("image_2"):
                    gallery_box = t.get("gallery_image", [217, 1450, 2128, 1850])
                    gx0, gy0, gx1, gy1 = gallery_box
                    if gy0 > y + 60:  # enough space
                        self.photo(day.get("image_2"), gallery_box, preset="day_secondary", credit=day.get("credit_2"))
                self.end_page()
                if not left:
                    break
                if note and isinstance(left[-1], dict):
                    left = left[:-1]
                else:
                    note = None
                rest, first_page, cont = left, False, True

    def table(self, label, header, rows, fractions, notes=()):
        x0, x1, size, pad = 165, 2235, 50, 26
        widths = [(x1 - x0) * f for f in fractions]
        rows = [[str(v) for v in r] for r in rows]
        notes = list(notes)
        while rows or notes:
            self.framed_page()
            self.title(label, compact=True)
            y = 520
            if rows:
                for idx, row in enumerate([header] + rows[:]):
                    font = "semibold" if idx == 0 else "regular"
                    cells = [self.wrap(v, font, size, w - 2 * pad) for v, w in zip(row, widths)]
                    h = max(map(len, cells)) * size * 1.25 + 2 * pad
                    if y + h > self.t["body"]["bottom"]:
                        if idx <= 1:
                            raise ItineraryError(f"table row too tall in {label}")
                        break
                    self.rect(x0, y, x1, y + h, "blue" if idx == 0 else ("row_tint" if idx % 2 == 0 else "white"))
                    x = x0
                    for lines, w in zip(cells, widths):
                        for j, s in enumerate(lines):
                            self.text(x + pad, y + pad + size * 0.9 + j * size * 1.25, s, font, size, "white" if idx == 0 else "ink")
                        x += w
                    y += h
                    self.line(x0, y, x1, y, "orange" if idx == 0 else "blue", 6 if idx == 0 else 2)
                    if idx:
                        rows.pop(0)
                y += 130
            else:
                y = 560
            if not rows and notes:
                if y > 2500:
                    self.end_page()
                    continue
                notes = self.flow(notes, y, self.t["body"]["bottom"], "•", dict(self.t["list"], size=54))
            self.end_page()

    def sec_accommodation(self, d):
        a = d.get("accommodation")
        if a:
            self.table("ACCOMMODATION", ["Night", "Location", "Stay", "Sharing", "Meals", "Photo"],
                       [[r.get(k, "-") for k in ("night", "location", "property", "sharing", "meals")] + [r.get("image", "")] for r in a],
                       [0.08, 0.15, 0.28, 0.14, 0.15, 0.20])
            # Thumbnail gallery page
            imgs = [r.get("image") for r in a if r.get("image")]
            if imgs:
                self.framed_page()
                self.title("ACCOMMODATION GALLERY")
                p = self.t["image_presets"]["accom_thumb"]
                tw, th = p["size"]
                gap = 30
                cols = 3
                start_x = 165
                start_y = 560
                for i, img in enumerate(imgs):
                    col = i % cols
                    row = i // cols
                    x0 = start_x + col * (tw + gap)
                    y0 = start_y + row * (th + gap)
                    box = (x0, y0, x0 + tw, y0 + th)
                    self.photo(img, box, preset="accom_thumb", credit=d.get("accommodation", [{}])[i].get("credit"))
                self.end_page()

    def sec_pricing(self, d):
        p = d.get("pricing")
        if p:
            self.table("TRIP COST", ["Package", "Price"], [[r["label"], r["price"]] for r in p["rows"]],
                       [0.65, 0.35], p.get("notes", []))

    def sec_inclusions_exclusions(self, d):
        inc = d.get("inclusions", self.template.get("inclusions", []))
        exc = d.get("exclusions", self.template.get("exclusions", []))
        bullet = d.get("bullet") or self.template.get("bullet", "•")
        spec = dict(self.t["list"], size=64, min_size=54, leading=1.22)

        def plan():
            """Largest size / item gap at which both lists share one page, as in the samples."""
            for gap in (0.9, 0.5, 0.2, 0.05):
                for size in range(64, 53 if gap == 0.05 else 57, -2):
                    height = [(sum(map(len, b)) + gap * (len(b) - 1)) * size * 1.22
                              for b in (self.layout(xs, bullet, size, spec, "medium") for xs in (inc, exc))]
                    if sum(height) <= 1750:
                        return size, gap, height

        fitted = plan() if inc and exc else None
        if fitted:
            size, gap, (hi, _) = fitted
            s = dict(spec, size=size, min_size=size)
            self.framed_page()
            self.title("TRIP INCLUSIONS")
            y = 640
            self.flow(inc, y, y + hi + 5, bullet, s, "medium", gap)
            off = max(int(y + hi) - 300, 640)
            self.title("TRIP EXCLUSIONS", off)
            self.flow(exc, off + 640, self.H, bullet, s, "medium", gap)
            self.end_page()
            inc, exc = [], []
        self.list_pages("TRIP INCLUSIONS", inc, bullet, False, "medium")
        self.list_pages("TRIP EXCLUSIONS", exc, bullet, False, "medium")

    def sec_info(self, d):
        self.list_pages("IMPORTANT TRAVEL INFORMATION", d.get("info", []), "•", size=58)

    def sec_points_to_note(self, d):
        self.list_pages("POINTS TO NOTE", d.get("points_to_note", self.brand.get("points_to_note", [])), ">",
                        size=63, gap=0.15, title_font="medium")

    def sec_terms(self, d):
        terms = d.get("terms", self.brand.get("terms", []))
        numbered = any(isinstance(x, dict) for x in terms)
        self.list_pages("TERMS AND CONDITIONS", terms, "" if numbered else ">", size=50 if numbered else 59)

    def sec_payment(self, d):
        pay = self.brand.get("payment")
        if not pay or d.get("payment") is False:
            return
        p = self.t["payment"]
        self.framed_page()
        self.title("PAYMENT MODE")
        for i, s in enumerate(pay.get("lines", [])):
            self.text(p["lines_x"], p["lines_y"] + i * p["lines_step"], s, "medium", self.fit(s, "medium", p["lines_size"], p["lines_width"]), "ink")
        if pay.get("apps_image"):
            self.sprite(pay["apps_image"], *p["apps"])
        if pay.get("upi_number"):
            self.text(p["number_center"], p["number_y"], pay["upi_number"], "semibold", p["number_size"], "ink", "center")
        if pay.get("qr_image"):
            self.sprite(pay["qr_image"], *p["qr"])
        self.end_page()

    def sec_contact(self, d):
        t = self.t["contact"]
        self.framed_page()
        for seg in t["lines"]:
            self.line(*seg, width=9)
        self.text(1185, t["title_baseline"], "REACH US AT", "semibold", t["title_size"], "blue", "center")
        self.logo_in(t["logo_box"])
        for y, icon, key in zip(t["rows"], ("envelope", "phone", "globe"), ("email", "phone", "website")):
            self.sprite(f"icon_{icon}.png", t["icon_x"], y - 52, 120, 104)
            self.line(t["bar_x"], y - 57, t["bar_x"], y + 57, "ink", 9)
            self.text(t["text_x"], y + 34, self.brand[key], "medium", self.fit(self.brand[key], "medium", t["size"], 1420), "ink")
        self.end_page()

    # ---------- entry point ----------
    @staticmethod
    def validate(d):
        errors = []
        if not d.get("cover", {}).get("title_lines"):
            errors.append("cover.title_lines is required")
        if not d.get("days"):
            errors.append("days is required")
        for i, day in enumerate(d.get("days", [])):
            for k in ("day", "title", "bullets"):
                if k not in day:
                    errors.append(f"days[{i}].{k} is required")
        blob = json.dumps(d, ensure_ascii=False)
        for m in sorted(set(re.findall(r"TODO[^\"\\]{0,60}", blob))):
            errors.append(f"unfilled placeholder: {m}")
        return errors

    def generate(self, data, output, base_dir=".", draft=False):
        problems = self.validate(data)
        if problems and not (draft and all(p.startswith("unfilled") for p in problems)):
            raise ItineraryError("invalid itinerary:\n  " + "\n  ".join(problems))
        kind = data.get("type", "leisure")
        tpl = ROOT / "templates" / f"{kind}.json"
        if not tpl.is_file():
            raise ItineraryError(f"unknown template type: {kind}")
        self.template = load_json(tpl)
        self.base_dir, self.warnings, self.page_no = Path(base_dir), list(problems), 0
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        size = (self.W * self.t["page"]["pt_per_px"], self.H * self.t["page"]["pt_per_px"])
        self.c = canvas.Canvas(str(output), pagesize=size)
        self.c.setTitle(" ".join(data["cover"]["title_lines"]) + " itinerary")
        self.c.setAuthor(self.brand["name"])
        for section in data.get("sections") or self.template["sections"]:
            getattr(self, "sec_" + section)(data)
        self.c.save()
        return self.warnings
