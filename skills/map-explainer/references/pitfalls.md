# Pitfalls

- **Longitude jumps.** Going from lon 170 to lon -170 makes the camera fly the long way round. Write the second one as 190.
- **Pacific-centred shots.** Use longitudes from 120 to 290 for everything in the shot, camera and layers alike.
- **Zooming too far.** The map is 4096 px wide. Below `span: 20` it is visibly soft. Stay wider and use a `ring` to point at small places.
- **Near the poles.** Past 70 degrees of latitude the map is stretched and the frame can run off the top. Keep the camera between -55 and 60 unless the story is about the Arctic.
- **Zone sizes are in degrees.** `rx: 40` is a third of the Pacific. Check a still.
- **Props left behind.** A label from shot 2 drifting through shot 5 looks like a bug. Give every layer an `out` unless it should stay to the end.
- **Everything at once.** If three layers share an `in`, the viewer reads none of them. 0.3 to 0.6 s apart.
- **Emoji differ by system.** The render uses the fonts of the machine that renders. Look at the stills on that machine.
- **Captions vs. voice.** Caption timing is linear inside a sentence. If the voice pauses mid-sentence, split it into two caption entries.
- **Opening index.html directly** works (no server needed) because the country data is a plain script. Keep it that way: do not switch to fetch().
