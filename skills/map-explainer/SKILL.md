---
name: map-explainer
description: Make a vertical (9:16) animated map explainer for Reels, Shorts, TikTok or X, every frame drawn by code. A satellite world map fills the frame, the camera flies between places, and glowing zones, wind streaks, arrows, highlighted countries, emoji props, big glowing titles, counting numbers and 2-3 word captions land on the narration. Use when the user wants a "map explainer", a geography, climate, weather, history, trade or geopolitics short told on a map, a "satellite map animation", or a video "like those map shorts". Needs a shell with Node, Playwright and ffmpeg.
---

# Map explainer

You make a 30 to 90 second vertical video told entirely on a satellite map. The project in `assets/template/` already works: `engine.js` draws any frame as a pure function of time, `film.js` describes one film, `render.cjs` makes stills and the MP4. For a new film you copy the template and write a new `film.js`. You do not rewrite the engine.

## Workflow

1. **Research.** Collect the facts the story needs: places, dates, numbers, cause and effect. Every number on screen needs a source you can name; put it in a `source` layer. If you cannot find a real number, leave the number out. Never invent a statistic, a date or a quote.
2. **Script.** 2.5 words per second (45 s is about 110 words). Structure: a hook the viewer can picture ("Just imagine if..."), what normally happens, what changes, what it causes around the world, one hard number, the stake for the viewer. Short sentences. One place or one idea per sentence, because every sentence becomes one shot.
3. **Shot list.** A table: `time | sentence | where the camera is (lon, lat, span) | what appears and when`. Look up the coordinates of every place. West and south are negative.
4. **Build.** Copy `assets/template/` to the working folder, run `npm i playwright` there if `require('playwright')` fails, and write `film.js`.
5. **Look.** `node render.cjs --stills 1,4,8,...` writes `out/sheet.jpg`. Pick 10 to 12 timestamps, including the middle of every camera move, and open the sheet. Fix what is wrong, then look again. Do not skip this: placement on a map cannot be judged from code.
6. **Render.** `node render.cjs` writes `out/video.mp4` (1080x1920, 30 fps, about 2.5 s of render per second of film). Report the real path and duration.

If the user gave a voiceover file, put it next to `film.js`, set `audio: 'voiceover.mp3'`, and time every caption and layer to the spoken words (use word timestamps from Whisper if it is installed; otherwise ask the user for sentence start times or estimate at 2.5 words per second and say that you estimated). Without a voiceover the captions carry the story and the film works silent.

## film.js

```js
window.FILM = {
  size: [1080, 1920], fps: 30, duration: 31,
  audio: 'voiceover.mp3',                 // optional
  camera: [ { t, lon, lat, span, rot, hold } ... ],
  layers: [ { type, in, out, ... } ... ], // drawn in array order: later = on top
  captions: [ [start, end, 'One sentence'] ... ],
};
```

**Camera.** Keyframes. `span` is how many degrees of longitude fit across the frame: 100 shows an ocean, 50 a continent, 30 a country. Do not go below 20, the map gets soft. `rot` tilts the map a few degrees (-4 to 4) so it never looks like an atlas page. `hold: 1.5` makes the move into that keyframe take 1.5 s and start late, which gives a fast "whip" to a new place; without it the camera glides for the whole gap. The engine adds a slow drift on top, so the camera never stops. To centre on the Pacific use longitudes past 180 (for example 200), and keep longitudes continuous between neighbouring keyframes.

**Layers.** Every layer has `in` and optional `out` (seconds) and fades by itself.

| type | what it is | fields |
|---|---|---|
| `zone` | soft glowing blob: warm or cold water, drought, dust, smoke, rain | `lon lat rx ry` (degrees), `color`, `alpha`, `seed`, `tilt`, `blend:'screen'` for a bright glow, `to:{at,dur,lon,lat,rx,ry}` to make it move or spread |
| `country` | a country fills with colour and glows | `name` (string or array, exact names in `references/countries.txt`), `color`, `alpha` |
| `wind` | streaks that travel along a bent path | `from:[lon,lat] dest:[lon,lat] bend spread count width color speed` |
| `arrow` | thick arrow that draws itself | `from dest bend color width dur` |
| `ring` | hand-drawn circle around a place | `lon lat r` (degrees) |
| `pulse` | expanding rings: something happened here | `lon lat r color` |
| `icon` | an emoji used as a prop on the map | `emoji`, `lon lat` (or screen `x y` in 0..1), `size`, `spin`, `to:{...}` to move it |
| `label` | small place name pinned to the map | `text lon lat size dx dy` |
| `title` | the big glowing word of the shot | `text`, screen `x y` (0..1) or `lon lat`, `size`, `glow` |
| `counter` | a number that counts up | `value from decimals prefix suffix before after x y size glow dur` |
| `grade` | full-frame mood | `mode:'dark'` (history, deaths), `'heat'`, `'cold'`, `strength`. List it first so props stay bright |
| `source` | source line at the bottom | `text` |

**Captions.** One entry per sentence. The engine cuts each into 2-3 word chunks and shows them at 71% of the height. Do not write the chunks yourself.

## The look, and the rules that keep it

- The map is the only background. No cuts to other imagery, no slides, no boxes or panels.
- One shot per sentence. The camera goes to the place the sentence is about and arrives before the key word.
- Something new appears every 1 to 2 seconds: a zone, then an icon, then a label, each on the word that names it. Stagger `in` times; never three things on the same frame.
- Colour means something and stays consistent: warm `#ff5a4a`, hot `#ff2d2d`, cold `#35d6ff`, rain or flood `#2f8dff`, drought or dust `#f2a03a`, growth `#39d353`. One meaning per colour in a film.
- One `title` at a time, 1 to 3 words, upper third of the frame (`y` .22 to .32). It is the term you want remembered.
- Numbers get a `counter` and a `source`. One counter on screen at a time.
- Keep the caption band (65% to 77% of the height) and the bottom 8% free of props. Keep important things out of the top 8% and the outer 6% on each side, where apps put their own interface.
- Emoji are the props (fan, cloud, sun, thermometer, ship, factory). 110 to 160 px, at most three visible at once, each pinned to a real place.
- Put zones before the icons and labels that sit on them, or they will cover them.
- For a past event, add `grade` with `mode:'dark'`, a date `title`, and `pulse` layers on the places affected.

## Check before you hand it over

1. Open the contact sheet. Every shot shows the place it talks about, and nothing sits on the captions.
2. Country names resolved (an unknown name prints a warning during render and draws nothing).
3. No prop is visible while the camera is far away from it; give layers an `out` before the camera leaves.
4. Every number has a source line. The script matches what is on screen.
5. The full render finished and the duration is what you planned.

See `references/recipes.md` for ready-made shots and `references/pitfalls.md` for the mistakes that are easy to make.

## Credits to keep

The map is NASA's Blue Marble (public domain), colour graded. Country shapes are Natural Earth (public domain) via the `world-atlas` package.
