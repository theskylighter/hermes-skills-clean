#!/usr/bin/env python3
import json, re
from datetime import datetime

DATA_FILE = 'data.json'

def main(urls):
    with open(DATA_FILE) as f:
        data = json.load(f)
    existing = {v['url'] for v in data['youtube_videos']}
    now = datetime.now().strftime('%Y-%m-%d')
    added = skipped = 0
    for title, url in urls:
        if url in existing:
            skipped += 1
            continue
        m = re.search(r'(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})', url)
        item = {
            'url': url, 'title': title, 'category': 'General',
            'added': now, 'video_id': m.group(1) if m else url,
            'status': 'unwatched', 'transcript_summary': '',
            'hooks_generated': [], 'last_nudged': None, 'watch_count': 0
        }
        data['youtube_videos'].append(item)
        added += 1
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f'Added: {added}, Skipped: {skipped}, Total: {len(data["youtube_videos"])}')

if __name__ == '__main__':
    import sys
    # urls passed as: title|url title|url ...
    urls = []
    for arg in sys.argv[1:]:
        parts = arg.split('|', 1)
        if len(parts) == 2:
            urls.append((parts[0], parts[1]))
    main(urls)
