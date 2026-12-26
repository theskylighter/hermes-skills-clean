# Weekly Content Reminder Pattern

A reusable pattern for a cron job that fetches YouTube transcripts, generates summaries, and delivers a weekly digest to Discord. Combines `youtube-content`, `discord-api-posting`, and `cron-scheduler` skills.

## Architecture

```
weekly_reminder/
├── data.json              # Persistent storage (YouTube videos + read-later items)
├── weekly_reminder.py     # Main script: fetch transcripts → summarize → format → send
├── weekly_reminder_cron.sh # Cron wrapper (logs to ~/.hermes/cron/logs/)
├── add_item.py            # CLI: add youtube/read items
├── list_items.py          # CLI: view all items
└── remove_item.py         # CLI: remove by index
```

## Cron Job Configuration

```bash
cronjob_manage(action='create',
  name='Weekly Reminder',
  schedule='every monday 9am',
  deliver='origin',
  script='weekly_reminder/weekly_reminder_cron.sh',
  no_agent=True)
```

- **no_agent=True**: Script stdout IS the Discord message (avoids agent session credential issues)
- **deliver='origin'**: Posts to the thread where the job was created
- **Wrapper script**: Handles venv Python path, logs exit codes

## Main Script Requirements

1. **Load .env explicitly** — `load_dotenv(os.path.expanduser("~/.hermes/.env"))` so manual runs work
2. **Use Hermes venv Python** — `~/.hermes/hermes-agent/venv/bin/python3` in wrapper
3. **Split long messages** — Discord 2000-char limit; chunk by lines, send sequentially with 0.5s delay
4. **Fetch transcripts via skill script** — Call `youtube-content/scripts/fetch_transcript.py` via subprocess
5. **Generate summaries** — Extractive (first/last N words) or LLM-based; keep under `summary_max_length`
6. **Handle missing transcripts gracefully** — Show error note, continue with other videos

## Data Format (data.json)

```json
{
  "youtube_videos": [
    {"url": "https://youtube.com/watch?v=...", "title": "...", "category": "ML", "added": "2026-11-29", "video_id": "..."}
  ],
  "read_later": [
    {"url": "https://example.com", "title": "...", "category": "Research", "added": "2026-11-29", "notes": "..."}
  ],
  "settings": {
    "discord_channel_id": "DISCORD_CHANNEL_ID_PLACEHOLDER",
    "summary_max_length": 500,
    "max_videos_per_reminder": 10
  }
}
```

## CLI Usage

```bash
# Add YouTube (title auto-fetched via oEmbed)
python3 add_item.py --type youtube --url "https://youtube.com/watch?v=..." --category "ML"

# Add read-later
python3 add_item.py --type read --url "https://example.com" --title "Title" --category "Research" --notes "Key insight"

# List all
python3 list_items.py

# Remove (1-based index)
python3 remove_item.py --type youtube --index 1
```

## Testing

```bash
# Direct run (manual test)
cd ~/.hermes/scripts/weekly_reminder
~/.hermes/hermes-agent/venv/bin/python3 weekly_reminder.py

# Verify Discord delivery
# Check the target thread for the formatted message
```

## Pitfalls

- **Skill script path** — Use absolute path to `~/.hermes/skills/media/youtube-content/scripts/fetch_transcript.py`, not relative
- **Discord.py in venv** — Ensure `discord.py` and `python-dotenv` installed in Hermes venv
- **2000-char limit** — Always chunk output; test with `wc -c` on script stdout
- **Transcript fetch failures** — Network issues, disabled transcripts, private videos; handle gracefully
- **oEmbed title fetch** — Can fail; fall back to video ID
- **Wrapper logging** — Log exit code explicitly; don't rely on wrapper's implicit exit

## Extending

- Add more sources (Pocket, Instapaper, RSS) by extending `data.json` schema and `format_weekly_reminder()`
- Add LLM summaries by calling an API in `generate_summary_from_transcript()`
- Add per-category digests by filtering in formatter
- Schedule multiple jobs for different frequencies (daily, monthly)

## Intelligent Engagement Agent Extension

For active, learning-based engagement (not passive weekly digest), use the **Intelligent Engagement Agent** pattern from the `intelligent-engagement-agent` skill:

- **State file**: Adds `hooks_generated`, `user_profile`, `engagement_log` to `data.json`
- **Cron schedule**: Every 6h (not weekly) — `schedule='every 6h'`
- **Agent prompt**: Enforces one action/run, ≤140 chars with counting, full https:// links
- **Delivery**: `deliver='discord:<channel_id>'` for explicit channel
- **Learning loop**: Updates `user_profile` (interests, responsive_to, ignore_patterns, best_times) and `engagement_log` each run
- **Hook styles**: curiosity_gap, identity_challenge, contrarian_insight, specific_number_claim, youll_miss_this_if
- **Auto-prune**: Matches `ignore_patterns` (e.g., music videos, generic motivational)

See `intelligent-engagement-agent` skill for full agent prompt template, cron job creation, and pitfalls.