#!/bin/bash
# WakeAgent Gate for YouTube Engagement Agent
# Returns JSON with wakeAgent: true/false based on whether any video is eligible for nudging

python3 -c "
import json
import sys
from datetime import datetime, timedelta, timezone

STATE_FILE = 'data.json'

try:
    with open(STATE_FILE) as f:
        data = json.load(f)
except Exception as e:
    print(json.dumps({'wakeAgent': True, 'error': str(e)}))
    sys.exit(0)

now = datetime.now(timezone.utc)
eligible = False

for v in data.get('youtube_videos', []):
    if v.get('status') != 'unwatched':
        continue
    last = v.get('last_nudged')
    if last:
        try:
            last_dt = datetime.fromisoformat(last.replace('Z', '+00:00'))
            if (now - last_dt) < timedelta(hours=24):
                continue
        except Exception:
            pass
    eligible = True
    break

print(json.dumps({'wakeAgent': eligible}))
"