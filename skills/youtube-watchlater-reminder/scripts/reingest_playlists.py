#!/usr/bin/env python3
"""Re-ingest both Watch Later playlists into data.json.

Fetches current playlist contents via yt-dlp --flat-playlist and syncs
against data.json: adds missing playlist videos (status: unwatched),
marks data.json videos no longer in either playlist as 'removed',
keeps existing status/title/url for videos still present.

Usage:
    ~/.hermes/venvs/activity-pusher/bin/python3 \
        ~/.hermes/scripts/weekly_reminder/reingest_playlists.py
"""
import json
import re
from datetime import date

DATA_FILE = '~/.hermes/scripts/weekly_reminder/data.json'
PLAYLISTS = {
    'PLNO1iTTxMJ44': '~/.hermes/cache/scratch/pl1.txt',
    'PLKJx-CSsAuj0': '~/.hermes/cache/scratch/pl2.txt',
}


def parse_playlist_file(path):
    out = {}
    vid_re = re.compile(r'(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})')
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split('||')
            if len(parts) < 3:
                continue
            title, vid, url = parts[0], parts[1], parts[2]
            m = vid_re.search(url)
            if m:
                vid = m.group(1)
            out[vid] = (title, url)
    return out


def main():
    current = {}
    for pid, path in PLAYLISTS.items():
        current.update(parse_playlist_file(path))

    with open(DATA_FILE) as f:
        data = json.load(f)

    now = date.today().isoformat()
    existing_by_id = {v.get('video_id'): v for v in data['youtube_videos']}

    added, removed, unchanged = 0, 0, 0
    current_ids = set(current)

    for vid, v in existing_by_id.items():
        if vid not in current_ids and v.get('status') != 'removed':
            v['status'] = 'removed'
            v['removed'] = now
            removed += 1

    for vid, (title, url) in current.items():
        if vid not in existing_by_id:
            data['youtube_videos'].append({
                'url': url,
                'title': title,
                'category': 'General',
                'added': now,
                'video_id': vid,
                'status': 'unwatched',
                'transcript_summary': '',
                'hooks_generated': [],
                'last_nudged': None,
                'watch_count': 0,
                'source_playlist': pid,
            })
            added += 1
        else:
            unchanged += 1

    data['youtube_videos'].sort(key=lambda v: v.get('added', ''))
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f'Current playlist videos: {len(current)}')
    print(f'Added: {added} | Removed (marked): {removed} | Unchanged: {unchanged}')
    print(f'Total youtube_videos now: {len(data["youtube_videos"])}')


if __name__ == '__main__':
    main()