#!/usr/bin/env python3
"""Image-Place Verifier for itinerary-pdf-generator skill.

Phase 1: L0 (integrity) + L1 (provenance) + report generation.
Vision layer (L2) is pluggable and optional.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from PIL import Image

# Reuse the image_fetcher's credit loading
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from image_fetcher import ImageFetcher


# ──────────────────────────────────────────────────────────────────────
# Data structures
# ──────────────────────────────────────────────────────────────────────

@dataclass
class Slot:
    key: str                 # "cover", "places[3]", "days[2]"
    names: list[str]         # primary name + aliases
    scene: list[str]         # expected scene keywords
    path: Path | None        # absolute path to image file
    record: dict | None      # credit record from credits.json


@dataclass
class Evidence:
    source: str              # "integrity", "provenance", "vision", "browser"
    kind: str                # "identity" | "scene"
    result: Literal["match", "mismatch", "unknown"]
    detail: str              # human-readable explanation


@dataclass
class Verdict:
    slot: Slot
    evidence: list[Evidence]
    decision: Literal["PASS", "FAIL", "UNSURE"]
    score: float             # 0.0 - 1.0


# ──────────────────────────────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────────────────────────────

DEFAULT_CONFIG = {
    "mode": "strict",
    "layers": ["integrity", "provenance", "vision"],
    "vision": {
        "backends": ["moondream", "gemini"],
        "moondream": {"url": "http://localhost:11434", "model": "moondream", "timeout_s": 120},
        "gemini": {"model": "gemini-2.5-flash", "timeout_s": 60},
        "lexicon_path": "vision_lexicon.json",
    },
    "min_width": 800,
    "geo_radius_km": 5,
    "autocorrect": False,
    "max_candidates": 5,
    "reverse_image_search": False,
}


def load_config(base: Path) -> dict:
    cfg_path = base / "verifier.json"
    if cfg_path.is_file():
        return {**DEFAULT_CONFIG, **json.loads(cfg_path.read_text())}
    return DEFAULT_CONFIG


# ──────────────────────────────────────────────────────────────────────
# Credit record handling
# ──────────────────────────────────────────────────────────────────────

def load_records(base: Path) -> dict[str, dict]:
    """Load credits.json files, return mapping sha1 -> record."""
    records = {}
    for cred_file in (base / "images" / "credits.json", base / "credits.json"):
        if cred_file.is_file():
            for rec in json.loads(cred_file.read_text()):
                if "sha1" in rec:
                    records[rec["sha1"]] = rec
    return records


def sha1_of(path: Path) -> str:
    h = hashlib.sha1()
    h.update(path.read_bytes())
    return h.hexdigest()


def find_record(path: Path, records: dict[str, dict]) -> dict | None:
    return records.get(sha1_of(path))


# ──────────────────────────────────────────────────────────────────────
# Slot collection
# ──────────────────────────────────────────────────────────────────────

GENERIC_WORDS = {"waterfall", "falls", "temple", "mandir", "shrine", "viewpoint",
                 "view", "point", "fort", "peak", "summit", "mountain", "meadow",
                 "valley", "lake", "church", "cathedral", "sanctuary", "wildlife",
                 "forest", "national", "park", "sunset", "sunrise", "river", "front"}


def normalize_name(name: str) -> set[str]:
    """Return set of distinctive tokens from a place name."""
    tokens = re.findall(r"[a-z]+", name.lower())
    return {t for t in tokens if t not in GENERIC_WORDS and len(t) > 2}


def names_match(slot_names: list[str], record_names: list[str]) -> bool:
    """Check if slot names and record names share a distinctive token."""
    slot_tokens = set()
    for n in slot_names:
        slot_tokens |= normalize_name(n)
    rec_tokens = set()
    for n in record_names:
        rec_tokens |= normalize_name(n)
    return bool(slot_tokens & rec_tokens)


def collect_slots(trip: dict, base: Path, records: dict) -> list[Slot]:
    slots = []

    # Cover
    cover = trip.get("cover", {})
    if cover.get("image"):
        p = (base / cover["image"]).resolve()
        rec = find_record(p, records)
        slots.append(Slot(
            key="cover",
            names=cover.get("title_lines", [trip.get("destination", "")]),
            scene=[],
            path=p if p.is_file() else None,
            record=rec,
        ))

    # Places
    for i, pl in enumerate(trip.get("places", [])):
        if pl.get("image"):
            p = (base / pl["image"]).resolve()
            rec = find_record(p, records)
            slots.append(Slot(
                key=f"places[{i}]",
                names=[pl.get("name", "")] + pl.get("aliases", []),
                scene=pl.get("scene", []),
                path=p if p.is_file() else None,
                record=rec,
            ))

    # Days
    for i, day in enumerate(trip.get("days", [])):
        if day.get("image"):
            p = (base / day["image"]).resolve()
            rec = find_record(p, records)
            # Subject derived from day title + places mentioned
            names = [day.get("title", ""), day.get("heading", "")]
            slots.append(Slot(
                key=f"days[{i}]",
                names=names,
                scene=day.get("scene", []),
                path=p if p.is_file() else None,
                record=rec,
            ))

    return slots


# ──────────────────────────────────────────────────────────────────────
# L0: File Integrity
# ──────────────────────────────────────────────────────────────────────

def check_integrity(slot: Slot, cfg: dict) -> Evidence:
    if not slot.path or not slot.path.is_file():
        return Evidence("integrity", "identity", "mismatch", f"file missing: {slot.path}")

    try:
        with Image.open(slot.path) as im:
            im.verify()
        with Image.open(slot.path) as im:
            w, h = im.size
    except Exception as e:
        return Evidence("integrity", "identity", "mismatch", f"corrupt image: {e}")

    if w < cfg["min_width"]:
        return Evidence("integrity", "identity", "mismatch",
                        f"too narrow: {w}px < {cfg['min_width']}")

    # Check for duplicate hashes across slots (will be done after collection)
    return Evidence("integrity", "identity", "match", f"OK {w}x{h}")


# ──────────────────────────────────────────────────────────────────────
# L1: Provenance
# ──────────────────────────────────────────────────────────────────────

def check_provenance(slot: Slot, cfg: dict) -> Evidence:
    if not slot.record:
        return Evidence("provenance", "identity", "unknown",
                        "no credit record for this file")

    # Record may have: query, matched_name, place_id, lat, lon, credit, source
    rec = slot.record

    # Name match
    rec_names = []
    if rec.get("matched_name"):
        rec_names.append(rec["matched_name"])
    if rec.get("query"):
        rec_names.append(rec["query"])
    if rec.get("source") and "google" in rec["source"].lower():
        # Google record may have displayName in credit
        pass

    if names_match(slot.names, rec_names):
        return Evidence("provenance", "identity", "match",
                        f"name match with record: {rec_names}")

    # Geo check if coordinates available
    if rec.get("lat") and rec.get("lon") and rec.get("place_id"):
        # Could check distance if we had slot geo, but we don't yet
        pass

    return Evidence("provenance", "identity", "mismatch",
                    f"name mismatch — slot: {slot.names} vs record: {rec_names}")


# ──────────────────────────────────────────────────────────────────────
# L2: Vision (pluggable backends) - skeleton only in Phase 1
# ──────────────────────────────────────────────────────────────────────

def check_vision(slot: Slot, cfg: dict) -> Evidence:
    # Phase 1: stub - returns unknown
    # Real implementation will try backends in order
    if not slot.scene:
        return Evidence("vision", "scene", "unknown", "no scene type defined")

    return Evidence("vision", "scene", "unknown",
                    "vision layer not implemented in Phase 1")


# ──────────────────────────────────────────────────────────────────────
# Decision engine
# ──────────────────────────────────────────────────────────────────────

SCORE_MAP = {
    ("integrity", "mismatch"): 0.0,
    ("provenance", "mismatch"): 0.1,
    ("provenance", "match", "vision", "mismatch"): 0.4,
    ("provenance", "unknown", "vision", "mismatch"): 0.2,
    ("provenance", "unknown", "vision", "match"): 0.5,
    ("provenance", "match", "vision", "unknown"): 0.6,
    ("provenance", "match", "vision", "match"): 0.9,
}


def decide(slot: Slot, evidence: list[Evidence], approvals: dict) -> Verdict:
    # Human approval overrides
    if slot.path:
        sha = sha1_of(slot.path)
        if approvals.get((sha, slot.key)):
            return Verdict(slot, evidence, "PASS", 1.0)

    # Check for L0 failure
    for ev in evidence:
        if ev.kind == "identity" and ev.result == "mismatch":
            return Verdict(slot, evidence, "FAIL", 0.0)

    # Combine evidence
    kinds = {ev.kind for ev in evidence}
    if "scene" not in kinds:
        kinds.add("scene")  # treat missing as unknown

    # Simple rule-based scoring
    score = 0.0
    for ev in evidence:
        if ev.kind == "identity":
            if ev.result == "match":
                score = max(score, 0.6)
            elif ev.result == "unknown":
                score = max(score, 0.3)
        elif ev.kind == "scene":
            if ev.result == "match":
                score = max(score, score + 0.3)
            elif ev.result == "mismatch":
                score = max(score, 0.4)

    # Determine decision
    if score >= 0.85:
        decision = "PASS"
    elif score >= 0.4:
        decision = "UNSURE"
    else:
        decision = "FAIL"

    return Verdict(slot, evidence, decision, round(score, 2))


def load_approvals(base: Path) -> dict:
    appr_file = base / "approvals.json"
    if appr_file.is_file():
        data = json.loads(appr_file.read_text())
        return {(k[0], k[1]): True for k in data}
    return {}


# ──────────────────────────────────────────────────────────────────────
# Cross-slot duplicate detection
# ──────────────────────────────────────────────────────────────────────

def cross_slot_duplicates(verdicts: list[Verdict]) -> list[Verdict]:
    """Check if same image (by hash) used for different places."""
    by_hash = {}
    for v in verdicts:
        if v.slot.path:
            h = sha1_of(v.slot.path)
            by_hash.setdefault(h, []).append(v)

    extra = []
    for h, vs in by_hash.items():
        if len(vs) > 1:
            places = [v.slot.key for v in vs]
            for v in vs:
                extra.append(Verdict(
                    v.slot, v.evidence + [Evidence("integrity", "identity", "mismatch",
                        f"duplicate image used for: {', '.join(places)}")],
                    "FAIL", 0.0
                ))
    return extra


# ──────────────────────────────────────────────────────────────────────
# Report generation
# ──────────────────────────────────────────────────────────────────────

def write_report(base: Path, verdicts: list[Verdict]) -> Path:
    report = {
        "summary": {
            "total": len(verdicts),
            "PASS": sum(1 for v in verdicts if v.decision == "PASS"),
            "FAIL": sum(1 for v in verdicts if v.decision == "FAIL"),
            "UNSURE": sum(1 for v in verdicts if v.decision == "UNSURE"),
        },
        "details": [
            {
                "slot": v.slot.key,
                "decision": v.decision,
                "score": v.score,
                "evidence": [
                    {"source": e.source, "kind": e.kind, "result": e.result, "detail": e.detail}
                    for e in v.evidence
                ],
            }
            for v in verdicts
        ],
    }
    out = base / "verifier_report.json"
    out.write_text(json.dumps(report, indent=2))
    return out


def make_contact_sheet(base: Path, verdicts: list[Verdict]) -> Path | None:
    """Create a contact sheet image for quick visual review."""
    try:
        imgs = []
        for v in verdicts:
            if v.slot.path and v.slot.path.is_file():
                with Image.open(v.slot.path) as im:
                    im.thumbnail((300, 300))
                    imgs.append(im.copy())
        if not imgs:
            return None

        cols = 4
        rows = (len(imgs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 310, rows * 340), "white")
        for i, im in enumerate(imgs):
            x = (i % cols) * 310 + 5
            y = (i // cols) * 340 + 5
            sheet.paste(im, (x, y))
            # Add label
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(sheet)
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
            except:
                font = ImageFont.load_default()
            draw.text((x, y + im.height + 2), f"{v.slot.key}: {v.decision}", fill="black", font=font)

        out = base / "contact_sheet.jpg"
        sheet.save(out, "JPEG", quality=85)
        return out
    except Exception:
        return None


# ──────────────────────────────────────────────────────────────────────
# Main entry point
# ──────────────────────────────────────────────────────────────────────

def verify_trip(trip_path: str | Path, base: str | Path | None = None, cfg: dict | None = None) -> list[Verdict]:
    trip_path = Path(trip_path)
    base = Path(base) if base else trip_path.parent
    cfg = cfg or load_config(base)

    trip = json.loads(trip_path.read_text())
    records = load_records(base)
    slots = collect_slots(trip, base, records)
    approvals = load_approvals(base)

    verdicts = []
    for slot in slots:
        evidence = [
            check_integrity(slot, cfg),
            check_provenance(slot, cfg),
        ]
        if "vision" in cfg.get("layers", []):
            evidence.append(check_vision(slot, cfg))

        verdicts.append(decide(slot, evidence, approvals))

    verdicts += cross_slot_duplicates(verdicts)

    write_report(base, verdicts)
    make_contact_sheet(base, verdicts)

    return verdicts


def is_blocked(verdicts: list[Verdict], mode: str) -> bool:
    if mode == "off":
        return False
    if mode == "report":
        return False
    if mode == "lenient":
        return any(v.decision == "FAIL" for v in verdicts)
    # strict
    return any(v.decision in ("FAIL", "UNSURE") for v in verdicts)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python -m scripts.verifier <trip.json> [base_dir]")
        sys.exit(1)

    verdicts = verify_trip(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    for v in verdicts:
        print(f"{v.decision:5} {v.score:.2f} {v.slot.key}")
        for e in v.evidence:
            print(f"  {e.source:12} {e.kind:8} {e.result:8} {e.detail}")

    cfg = load_config(Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).parent)
    if is_blocked(verdicts, cfg["mode"]):
        sys.exit(2)
    sys.exit(0)