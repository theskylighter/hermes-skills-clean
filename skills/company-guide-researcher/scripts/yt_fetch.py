#!/usr/bin/env python3
"""Fetch YouTube transcripts/metadata via yt-dlp for Accenture OA research."""
import subprocess, sys, json, re, os

def fetch(vid):
    """Return dict with meta + transcript text for one video id."""
    out = {"id": vid, "ok": False, "title": None, "upload_date": None,
           "duration": None, "channel": None, "views": None,
           "description": None, "transcript": None, "error": None}
    tmp = f"/tmp/yt_{vid}"
    # metadata
    try:
        r = subprocess.run(
            ["yt-dlp", "--skip-download", "--dump-single-json",
             "--no-warnings", f"https://www.youtube.com/watch?v={vid}"],
            capture_output=True, text=True, timeout=180)
        if r.returncode == 0 and r.stdout.strip():
            j = json.loads(r.stdout)
            out["title"] = j.get("title")
            out["upload_date"] = j.get("upload_date")
            out["duration"] = j.get("duration")
            out["channel"] = j.get("channel")
            out["views"] = j.get("view_count")
            d = (j.get("description") or "").strip()
            out["description"] = d[:3000]
            out["ok"] = True
        else:
            out["error"] = "meta: " + (r.stderr or "")[-300:]
    except Exception as e:
        out["error"] = f"meta exc: {e}"
    # subtitles: try the ORIGINAL-language track too.
    # Indian OA channels record in Hindi with an auto-translated English
    # track named "en-orig" -- a plain "en.*" glob misses it and yields
    # transcript_chars=0 even though captions exist.
    for args in (
        ["--write-auto-subs", "--sub-langs", "en-orig", "--sub-format", "vtt"],
        ["--write-auto-subs", "--sub-langs", "en.*", "--sub-format", "vtt"],
        ["--write-subs", "--sub-langs", "en.*", "--sub-format", "vtt"],
        ["--write-auto-subs", "--sub-langs", "hi-orig,hi,en", "--sub-format", "vtt"],
    ):
        try:
            r2 = subprocess.run(
                ["yt-dlp", "--skip-download", "--no-warnings", "-o", tmp,
                 *args, f"https://www.youtube.com/watch?v={vid}"],
                capture_output=True, text=True, timeout=240)
            files = [f for f in os.listdir("/tmp")
                     if f.startswith(os.path.basename(tmp)) and f.endswith(".vtt")]
            if files:
                raw = open("/tmp/" + files[0], encoding="utf-8", errors="replace").read()
                # de-duplicate VTT: strip cue metadata, collapse repeated rolling lines
                lines = []
                for ln in raw.split("\n"):
                    if "-->" in ln or ln.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")):
                        continue
                    ln = re.sub(r"<[^>]+>", "", ln).strip()
                    if not ln:
                        continue
                    # rolling auto-caption repeats: skip if line extends previous
                    if lines and (ln == lines[-1] or lines[-1].endswith(ln[:20])):
                        continue
                    lines.append(ln)
                text = " ".join(lines)
                text = re.sub(r"\s+", " ", text).strip()
                if len(text) > 200:
                    out["transcript"] = text
                    break
        except Exception:
            continue
    return out

if __name__ == "__main__":
    ids = sys.argv[1:]
    res = [fetch(v) for v in ids]
    dest = "~/.hermes/cache/scratch/yt_out.json"
    json.dump(res, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in res:
        print(f"{r['id']}: ok={r['ok']} title={r['title']!r} "
              f"date={r['upload_date']} dur={r['duration']} "
              f"transcript_chars={len(r['transcript']) if r['transcript'] else 0} "
              f"err={(r['error'] or '')[:120]}")
