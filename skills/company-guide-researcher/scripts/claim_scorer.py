#!/usr/bin/env python3
"""
claim_scorer.py — deterministic aggregation for Section 10 (Deep Insights).

Takes a JSON list of "claim atoms" (see references/pattern_recognition_engine.md
for the schema) and produces confidence-scored, clustered patterns. This exists
because tier-weighted confidence math should never be left to an LLM eyeballing
it across long context — it drifts. This script is the fixed, auditable version.

Usage:
    python3 claim_scorer.py atoms.json [--role "SDE Intern"]

Input format: a JSON array of objects, each with at least:
    claim, source_tier (A-E), date (YYYY-MM or YYYY), role (optional)
"""

import json
import sys
import argparse
import re
from collections import defaultdict

TIER_WEIGHTS = {"O": 4.0, "A": 3.0, "B": 2.0, "C": 1.5, "D": 1.5, "E": 0.25}

STOPWORDS = {
    "a", "an", "the", "is", "in", "on", "of", "to", "for", "and", "or", "was",
    "were", "with", "this", "that", "it", "its", "as", "by", "at", "be", "are",
    "asked", "problem", "question", "round", "interview", "again", "which",
    "same", "one", "had", "has", "have", "i", "my",
}

RECENCY_MULTIPLIERS = {
    2026: 1.5,
    2025: 1.2,
    2024: 1.0,
    2023: 0.7,
}
RECENCY_FLOOR = 0.4  # 2022 or earlier

SIMILARITY_THRESHOLD = 0.35  # Jaccard cutoff on significant-keyword sets
CONFLICT_RATIO = 2.0  # if two claims' extracted numbers differ by more than this ratio, never cluster them


def keyword_set(text):
    """Lowercase, strip punctuation, drop stopwords/generic domain words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return set(w for w in words if w not in STOPWORDS and len(w) > 2)


NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "twenty": 20, "thirty": 30, "forty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    "hundred": 100,
}
SCALE_WORDS = {"thousand": 1_000, "lakh": 100_000, "lpa": 100_000, "crore": 10_000_000, "k": 1_000}


def extract_magnitudes(text):
    """Pull out approximate numeric magnitudes from a claim (handles digits and
    Indian-English number words like 'eighty thousand', 'twenty one lakh').
    Returns a list of floats. Deliberately approximate — this only needs to
    catch gross conflicts (2x+ apart), not do precise NLP number parsing.
    """
    text = text.lower()
    magnitudes = []

    # Digit-based numbers with optional scale word right after (e.g. "21 LPA", "30k")
    for match in re.finditer(r"(\d+(?:\.\d+)?)\s*(thousand|lakh|lpa|crore|k)?", text):
        num = float(match.group(1))
        scale = SCALE_WORDS.get(match.group(2), 1) if match.group(2) else 1
        if num > 0:
            magnitudes.append(num * scale)

    # Word-based numbers followed by a scale word (e.g. "eighty thousand", "twenty seven lakh")
    words = re.findall(r"[a-z]+", text)
    i = 0
    while i < len(words):
        if words[i] in NUMBER_WORDS:
            value = NUMBER_WORDS[words[i]]
            j = i + 1
            # allow a second number word directly after (e.g. "twenty seven")
            if j < len(words) and words[j] in NUMBER_WORDS and NUMBER_WORDS[words[j]] < 10:
                value += NUMBER_WORDS[words[j]]
                j += 1
            if j < len(words) and words[j] in SCALE_WORDS:
                magnitudes.append(value * SCALE_WORDS[words[j]])
                i = j + 1
                continue
        i += 1

    return magnitudes


def has_numeric_conflict(claim_a, claim_b):
    """True if both claims contain extractable magnitudes and their largest
    values differ by more than CONFLICT_RATIO — e.g. a ₹30-40K stipend claim
    vs an ₹80-120K stipend claim about the same topic. This is what stops the
    scorer from treating two *contradictory* numbers as one corroborated
    pattern just because they share surrounding keywords like 'stipend' and
    'month' (confirmed failure mode, Sep 2026: those two exact claims
    clustered together at Medium confidence before this guard existed).
    """
    mags_a = extract_magnitudes(claim_a)
    mags_b = extract_magnitudes(claim_b)
    if not mags_a or not mags_b:
        return False
    hi_a, hi_b = max(mags_a), max(mags_b)
    lo, hi = min(hi_a, hi_b), max(hi_a, hi_b)
    if lo == 0:
        return False
    return (hi / lo) > CONFLICT_RATIO


def jaccard(set_a, set_b):
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)


def parse_year(date_str):
    """Extract a 4-digit year from a date string like '2026-02' or '2026'."""
    try:
        return int(str(date_str)[:4])
    except (ValueError, TypeError):
        return None


def recency_multiplier(dates):
    """Use the most recent date in a cluster to compute the recency multiplier."""
    years = [parse_year(d) for d in dates if parse_year(d)]
    if not years:
        return RECENCY_FLOOR
    most_recent = max(years)
    return RECENCY_MULTIPLIERS.get(most_recent, RECENCY_FLOOR)


def cluster_claims(atoms):
    """Group atoms into clusters of near-duplicate claims via keyword overlap.

    NOTE: an earlier version of this function used difflib.SequenceMatcher on
    raw sentence text. Testing against real Juspay research atoms showed it
    scored two clearly-identical claims ("Hackathon Part A is the Tree-of-Space
    locking problem" vs "Tree of Space M-ary tree lock unlock problem in
    hackathon") at 0.16 similarity — far below any usable threshold — because
    it's sensitive to word order and length, and real interview-report phrasing
    varies too much for that to work. Jaccard similarity over significant
    keywords (this version) is order-independent and clusters correctly.
    This is still a heuristic, not semantic understanding — for much larger
    corpora, swap in embedding-based clustering per
    pattern_recognition_engine.md. Keep the scoring math unchanged either way.
    """
    clusters = []  # list of {"claims": [atom, ...], "keywords": set}
    for atom in atoms:
        atom_keywords = keyword_set(atom["claim"])
        placed = False
        for cluster in clusters:
            similarity = jaccard(cluster["keywords"], atom_keywords)
            if similarity < SIMILARITY_THRESHOLD:
                continue
            # Even with high keyword overlap, don't merge claims whose numbers
            # actively disagree (e.g. two different stipend figures) — that's
            # a conflict to surface, not corroboration to score up.
            if any(has_numeric_conflict(atom["claim"], existing["claim"]) for existing in cluster["claims"]):
                continue
            cluster["claims"].append(atom)
            cluster["keywords"] |= atom_keywords
            placed = True
            break
        if not placed:
            clusters.append({"claims": [atom], "keywords": atom_keywords})
    return clusters


def score_cluster(cluster_atoms):
    """Apply confidence = sum(tier_weight) * recency_multiplier * diversity_bonus."""
    tier_sum = sum(TIER_WEIGHTS.get(a.get("source_tier", "E"), 0.25) for a in cluster_atoms)
    dates = [a.get("date", "") for a in cluster_atoms]
    recency = recency_multiplier(dates)

    platforms = set(a.get("source_platform", "unknown") for a in cluster_atoms)
    diversity_bonus = 1.2 if len(platforms) > 1 else 1.0

    score = tier_sum * recency * diversity_bonus

    # Hard rule: Tier E atoms alone can never exceed Low confidence,
    # regardless of how many of them agree with each other.
    non_e_tiers = [a.get("source_tier") for a in cluster_atoms if a.get("source_tier") != "E"]
    if not non_e_tiers:
        score = min(score, 2.9)

    return round(score, 2)


def band(score):
    if score >= 6:
        return "High"
    elif score >= 3:
        return "Medium"
    else:
        return "Low"


def main():
    parser = argparse.ArgumentParser(description="Score claim atoms into confidence-banded patterns.")
    parser.add_argument("atoms_file", help="Path to JSON file containing a list of claim atoms.")
    parser.add_argument("--role", help="Filter to a single role before clustering (e.g. 'SDE Intern').", default=None)
    args = parser.parse_args()

    with open(args.atoms_file) as f:
        atoms = json.load(f)

    if args.role:
        atoms = [a for a in atoms if a.get("role") == args.role]

    clusters = cluster_claims(atoms)

    results = []
    for cluster in clusters:
        claim_atoms = cluster["claims"]
        score = score_cluster(claim_atoms)
        results.append({
            "claim": claim_atoms[0]["claim"],
            "atom_count": len(claim_atoms),
            "tiers": sorted(set(a.get("source_tier", "E") for a in claim_atoms)),
            "platforms": sorted(set(a.get("source_platform", "unknown") for a in claim_atoms)),
            "date_range": f"{min(a.get('date','?') for a in claim_atoms)} to {max(a.get('date','?') for a in claim_atoms)}",
            "confidence_score": score,
            "confidence_band": band(score),
        })

    results.sort(key=lambda r: r["confidence_score"], reverse=True)

    print(f"{'BAND':<8} {'SCORE':<7} {'ATOMS':<6} {'CLAIM'}")
    print("-" * 90)
    for r in results:
        print(f"{r['confidence_band']:<8} {r['confidence_score']:<7} {r['atom_count']:<6} {r['claim'][:65]}")

    print("\nFull JSON output:")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
