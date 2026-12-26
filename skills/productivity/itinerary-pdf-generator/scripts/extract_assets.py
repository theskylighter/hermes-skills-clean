#!/usr/bin/env python3
"""Rebuild the brand assets from the extracted sample pages (page JPGs at 2400x3000).
Usage: extract_assets.py <auli_dir> <munsiyari_dir> <out_brand_dir>"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

auli, mun, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
load = lambda d, i: Image.open(d / f"page-{i:03d}.jpg").convert("RGB")

# 1. Paper texture: per-pixel median of the paper-coloured pixels over many text pages.
pages = [load(auli, i) for i in (1, 2, 5, 6, 7, 8, 9, 10)] + [load(mun, i) for i in (1, 3, 6, 7, 10, 11)]
bands = []
for y in range(0, 3000, 250):  # banded to keep memory low
    s = np.stack([np.asarray(p.crop((0, y, 2400, y + 250)), dtype=np.float32) for p in pages])
    paper = (s.min(3) > 222) & ((s.max(3) - s.min(3)) < 14)
    s[~paper] = np.nan
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore")
        m = np.nanmedian(s, 0)
    m[np.isnan(m)] = 245
    bands.append(m.astype(np.uint8))
tex = Image.fromarray(np.vstack(bands)).filter(ImageFilter.MedianFilter(5))
tex.save(out / "paper.jpg", quality=92)

# 2. Footer wave: topmost orange pixel per column on a page with clean footer.
a = np.asarray(load(mun, 6), dtype=int)
org = (abs(a[..., 0] - 247) < 16) & (abs(a[..., 1] - 106) < 20) & (abs(a[..., 2] - 18) < 24)
wave = [[x, int(np.argmax(org[2800:, x]) + 2800)] for x in range(0, 2400, 24)
        if not 28 <= x <= 46 and not 2346 <= x <= 2372]
wave.append([2399, 2 * wave[-1][1] - wave[-2][1]])
(out / "wave.json").write_text(json.dumps(wave))

def keyed(img, lo=12, hi=45):
    """Make the near-white paper transparent."""
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    alpha = np.clip((np.sqrt(((a - 245) ** 2).sum(2)) - lo) / (hi - lo), 0, 1)
    rgba = Image.fromarray(np.dstack([a, alpha * 255]).astype(np.uint8), "RGBA")
    return rgba.crop(rgba.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox())

 
contact = load(mun, 11)
keyed(contact.crop((690, 940, 1720, 1625))).save(out / "logo.png")
keyed(load(mun, 1).crop((350, 770, 570, 975)), 40, 120).save(out / "bus.png")
keyed(contact.crop((650, 1890, 800, 2430))).save(out / "contact_icons.png")
for n, box in {"envelope": (660, 1890, 795, 2000), "phone": (650, 2095, 795, 2215), "globe": (655, 2290, 795, 2430)}.items():
    keyed(contact.crop(box)).save(out / f"icon_{n}.png")
(out / "contact_icons.png").unlink()
pay = load(mun, 9)
pay.crop((1325, 925, 2210, 2100)).save(out / "payment_qr.png")
keyed(pay.crop((220, 1430, 1160, 1665))).save(out / "payment_apps.png")
cover = load(auli, 0)
for name, (cx, cy) in {"cover_globe": (108, 2908), "cover_phone": (1755, 2924)}.items():
    r = 41
    disc = cover.crop((cx - r, cy - r, cx + r, cy + r)).convert("RGBA")
    m = Image.new("L", (8 * r, 8 * r), 0)
    ImageDraw.Draw(m).ellipse((6, 6, 8 * r - 6, 8 * r - 6), fill=255)
    disc.putalpha(m.resize((2 * r, 2 * r), Image.LANCZOS))
    disc.save(out / f"{name}.png")
print("assets written to", out)
