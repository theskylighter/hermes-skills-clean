# map-explainer

A Claude Code skill for vertical map explainer videos where every frame is drawn by code: a satellite map, a camera that flies between places, glowing zones, winds, arrows, highlighted countries, emoji props, big titles, counters and captions.

![Frames from the example film](docs/preview.jpg)

## Install

Unzip into your skills folder so that this file is at `~/.claude/skills/map-explainer/README.md` (or `.claude/skills/map-explainer/` inside a project).

Needs Node 18+, `ffmpeg` on the PATH, and Playwright with Chromium (`npm i playwright && npx playwright install chromium`).

## Use

Open Claude Code in an empty folder and say:

> Make a 45 second map explainer about why the Suez Canal matters. Research the facts, show sources on screen.

Or try the template as it is:

```bash
cd assets/template
npm i playwright
node render.cjs --stills 2,10,17,23,28   # out/sheet.jpg
node render.cjs                          # out/video.mp4
```

The map is NASA's Blue Marble (public domain), colour graded. Country shapes are Natural Earth (public domain).
