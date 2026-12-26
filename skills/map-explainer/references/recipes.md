# Shot recipes

Copy, change the coordinates and times.

**Warm water spreads across an ocean**
```js
{ type: 'zone', lon: 150, lat: 0, rx: 14, ry: 7, color: '#ff5a4a', alpha: .7, in: 12, to: { at: 13, dur: 4, lon: 215, lat: -2, rx: 45, ry: 10 } },
```

**Steady wind, then it weakens** (two wind layers, the second with fewer, slower streaks)
```js
{ type: 'wind', from: [280, -5], dest: [140, 0], spread: 8, count: 26, speed: .3, in: 6, out: 14 },
{ type: 'wind', from: [280, -5], dest: [140, 0], spread: 8, count: 8, speed: .1, in: 14, out: 20 },
```

**Name a place**
```js
{ type: 'ring', lon: 17, lat: 17, r: 4, in: 11.4, out: 15 },
{ type: 'label', text: 'Bodélé Depression', lon: 17, lat: 23.5, in: 11.8, out: 15 },
```

**Effect on several countries at once** (stagger by 0.4 s)
```js
{ type: 'country', name: ['Indonesia', 'Australia'], color: '#f2a03a', in: 30 },
{ type: 'icon', emoji: '☀️', lon: 134, lat: -24, size: 140, in: 30.4 },
{ type: 'country', name: 'Peru', color: '#2f8dff', in: 31.2 },
{ type: 'icon', emoji: '🌧️', lon: -76, lat: -8, size: 140, in: 31.6 },
```

**Temperature rising** (icons swap as the number changes)
```js
{ type: 'icon', emoji: '🌡️', lon: 240, lat: 0, size: 130, in: 40 },
{ type: 'counter', value: 3.4, decimals: 1, prefix: '+', suffix: '°C', x: .5, y: .28, glow: '#ff2d2d', dur: 2.5, in: 40.3 },
```

**History beat**
```js
{ type: 'grade', mode: 'dark', strength: .8, in: 50, out: 60 },
{ type: 'title', text: '1876-1878', x: .5, y: .26, glow: '#888888', in: 50.4, out: 54 },
{ type: 'pulse', lon: 78, lat: 22, r: 6, in: 52 }, { type: 'pulse', lon: 105, lat: 35, r: 6, in: 52.4 },
{ type: 'counter', before: 'about', value: 40000000, after: 'people', x: .5, y: .45, in: 55, out: 60 },
```

**Final shot: the whole planet reacts**
```js
{ type: 'grade', mode: 'heat', strength: .7, in: 70 },
{ type: 'title', text: '2027', x: .5, y: .4, size: 160, glow: '#ff6a1f', in: 70.5 },
```
