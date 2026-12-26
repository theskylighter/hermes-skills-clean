---
title: YouTube Data API Research Guide (Local Agent / Google Cloud API Key)
purpose: API-key-based YouTube research for local agents with Google Cloud Console access — supersedes youtube_research_guide.md's search-snippet workaround when this access is available
---

# YouTube Data API Research Guide (Local Agent)

## When to use this instead of `youtube_research_guide.md`

That guide exists because a hosted chat environment without API access hit a real, tested wall: direct video-page fetches were rate-limited, so it works around that via search snippets and follow-on searches. If your local agent has a Google Cloud Console project with the YouTube Data API v3 enabled, you don't need that workaround — this guide replaces it with direct, reliable, cheap API calls. Use whichever matches your actual runtime's access; don't assume API access is available just because this guide exists.

**Honesty note carried over from how this whole skill has been built:** everything below is verified against current official Google documentation and pricing pages, not live-tested against the real API — the environment this was written in has no network path to `googleapis.com`. Test the actual calls in your local agent's environment before trusting quota numbers or field names blindly; APIs and quota structures do change (the upload-quota bucket, for instance, changed as recently as June 2026).

## Setup — getting an API key

1. Create (or use an existing) project in Google Cloud Console.
2. Enable the "YouTube Data API v3" for that project.
3. Create credentials → API key. No OAuth consent screen needed for anything in this guide — every call here reads public data with a plain API key.
4. Restrict the key to the YouTube Data API v3 (Cloud Console lets you scope a key to specific APIs) — good practice, not strictly required for this to work.

## The quota trap — read this before writing any code

Default quota is **10,000 units/day** per project, resetting at midnight Pacific. The three calls relevant here cost wildly differently:

- `search.list`: **100 units per call** — only ~100 searches/day before you're out of quota for everything else
- `videos.list`: **1 unit per call**
- `commentThreads.list`: **1 unit per call**

**The strategy this dictates:** never use `search.list` for discovery. Use free `web_search` (as the non-API guide does) to find candidate video IDs first, then spend your entire API quota on the cheap per-ID calls. That turns a ~100-video/day budget into a several-thousand-video/day budget.

## Step 1 — Discovery (free, no API quota spent)

Use `web_search` exactly as in `youtube_research_guide.md` to find candidate videos, then extract the video ID from each result URL (the `v=` parameter, or the path segment for `youtu.be/` short links). Dedupe IDs before proceeding — no point spending even 1-unit calls twice on the same video.

```python
import re

def extract_video_id(url: str) -> str | None:
    """Pull the 11-character YouTube video ID out of a watch or short URL."""
    patterns = [
        r"(?:v=|/videos/|youtu\.be/|/v/|/embed/)([A-Za-z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

# video_ids = {extract_video_id(url) for url in search_result_urls} - {None}
```

## Step 2 — Full description via `videos.list` (1 unit/call, no rate limit)

This is the direct fix for the rate-limiting problem found earlier — same data (full, untruncated description), reliable, cheap.

```python
import requests

API_KEY = "YOUR_KEY_HERE"  # from Cloud Console; never commit this to a public repo

def get_video_details(video_ids: list[str]) -> list[dict]:
    """videos.list accepts up to 50 IDs per call, still just 1 unit total —
    always batch, never call once per video."""
    results = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i+50]
        resp = requests.get(
            "https://www.googleapis.com/youtube/v3/videos",
            params={
                "part": "snippet,statistics",
                "id": ",".join(batch),
                "key": API_KEY,
            },
        )
        resp.raise_for_status()
        results.extend(resp.json().get("items", []))
    return results

# Each item: item["snippet"]["description"] is the FULL text, title, channelTitle,
# publishedAt. item["statistics"]["viewCount"] is a useful cheap popularity signal
# for prioritizing which videos are worth reading closely.
```

**Batching matters for the quota math:** batching 50 IDs into one call still costs 1 unit total, not 50 — always batch, never loop one-call-per-video.

## Step 3 — Comments via `commentThreads.list` (1 unit/call) — and the pinned-comment reality

```python
def get_top_comments(video_id: str, max_results: int = 20) -> list[dict]:
    resp = requests.get(
        "https://www.googleapis.com/youtube/v3/commentThreads",
        params={
            "part": "snippet",
            "videoId": video_id,
            "order": "relevance",  # NOT "time" — see pinned-comment note below
            "maxResults": max_results,
            "key": API_KEY,
        },
    )
    resp.raise_for_status()
    return resp.json().get("items", [])

def likely_pinned_comment(comments: list[dict], channel_id: str) -> dict | None:
    """Best-effort heuristic ONLY — the official API has no isPinned field.
    A creator's pinned comment usually surfaces first under order=relevance,
    and is often (not always) posted by the channel owner themselves, or is a
    reply-style comment addressed to viewers. This is inference, not a fact —
    treat its output as 'worth checking first', never as confirmed-pinned."""
    if not comments:
        return None
    top = comments[0]
    author_channel = top["snippet"]["topLevelComment"]["snippet"].get("authorChannelId", {}).get("value")
    return top if author_channel == channel_id else comments[0]  # still return top as best guess either way
```

**Be explicit in whatever you build on top of this that "likely pinned" is a guess.** If you need to *know*, not guess, the only paths are: (a) unofficial scrapers hitting YouTube's private "InnerTube" API (what tools exposing a real `isPinned` field actually do — undocumented, can break, outside official API ToS coverage), or (b) opening the video manually. Don't silently upgrade a heuristic into a stated fact in whatever guide content this feeds.

## Step 4 — Transcripts (optional, unofficial, use only if you accept the trade-off)

The *official* path (`captions.download`) costs 200 units **and** requires OAuth as the video's owner — it cannot read a third-party candidate's transcript at all, so skip it entirely for this use case.

What most tools actually use instead: an undocumented endpoint that serves the same caption data with no auth and no quota cost.

```python
def get_transcript_unofficial(video_id: str, lang: str = "en") -> str | None:
    """Unofficial, undocumented Google endpoint — not part of the YouTube Data
    API, can change or break without notice, use at your own judgment. Not
    required for the rest of this workflow (descriptions + comments alone
    already cover most of what this skill needs)."""
    resp = requests.get(
        "https://video.google.com/timedtext",
        params={"lang": lang, "v": video_id},
    )
    if resp.status_code == 200 and resp.text.strip():
        return resp.text  # XML with timed <text> tags — strip tags for plain text
    return None
```

Treat this as optional. Descriptions + comments via the official API already solve the core "find leads" problem this skill needs; only reach for this if a specific video's spoken content (not its description/comments) is the thing you actually need.

## Quota budget — worked example

On the default 10,000 units/day, spending zero on `search.list` (discovery stays on free `web_search`):

- 1 `videos.list` call per 50 videos (batched) = 1 unit per 50 videos
- 1 `commentThreads.list` call per video (not batchable the same way — one call per video ID) = 1 unit per video

For 500 candidate videos found via free search: ~10 units for all descriptions (batched) + 500 units for all comment threads = **510 units total** — about 5% of one day's default quota. The practical limit here is how many videos your free `web_search` discovery turns up, not the API quota.

## Extraction — same claim-atom schema as every other guide in this skill

```json
{
  "claim": "...",
  "source_tier": "D",
  "source_platform": "YouTube",
  "date": "...",
  "role": "...",
  "valence": "...",
  "url": "..."
}
```
No schema change from `youtube_research_guide.md` — the only difference is you now have full descriptions and real comment text to extract atoms from, instead of search-snippet fragments. Score it the same (Tier D) — full API access improves *reliability of extraction*, not the underlying source's evidentiary weight relative to a written first-person report (Tier A).

## De-identification — same rule, now with more to redact

`youtube_research_guide.md`'s de-identification rule applies with more force here, precisely because you're no longer working from a short snippet — full descriptions and full comment threads mean far more identifying detail (names, colleges, employers, other commenters' names) is now actually in your hands to accidentally carry into guide prose. The rule is unchanged: paraphrase, never quote a name/handle/college/employer into the delivered guide, regardless of how completely public and how thoroughly you can now access the source.

---
*Guide complete.*
