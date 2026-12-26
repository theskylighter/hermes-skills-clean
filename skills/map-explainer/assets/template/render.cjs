// Usage: node render.cjs                  -> out/video.mp4 (muxes FILM.audio if set)
//        node render.cjs --stills 1,5,12  -> out/sheet.jpg (look at this before a full render)
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('node:child_process');
const { pathToFileURL } = require('node:url');
const path = require('node:path'), fs = require('node:fs');

(async () => {
  const args = process.argv.slice(2), si = args.indexOf('--stills');
  fs.mkdirSync(path.join(__dirname, 'out'), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('page error:', e.message));
  page.on('console', m => { if (m.type() !== 'log') console.error('console:', m.text()); });
  await page.goto(pathToFileURL(path.join(__dirname, 'index.html')).href + '?render=1');
  await page.evaluate(() => window.READY);
  const { DURATION, FPS, SIZE, AUDIO } = await page.evaluate(() => ({ DURATION: window.DURATION, FPS: window.FPS, SIZE: window.SIZE, AUDIO: window.FILM.audio || null }));
  await page.setViewportSize({ width: SIZE[0], height: SIZE[1] });
  const shot = async t => { await page.evaluate(t => window.seek(t), t); return page.screenshot({ type: 'jpeg', quality: 92 }); };

  if (si >= 0) {
    const times = args[si + 1].split(',').map(Number), files = [];
    for (const t of times) { const f = path.join(__dirname, 'out', `still_${t}.jpg`); fs.writeFileSync(f, await shot(t)); files.push(f); }
    const cols = Math.min(times.length, 6), rows = Math.ceil(times.length / cols);
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...files.flatMap(f => ['-i', f]), '-filter_complex',
      files.map((_, i) => `[${i}]scale=360:-1[v${i}]`).join(';') + ';' + files.map((_, i) => `[v${i}]`).join('') + (files.length > 1 ? `xstack=inputs=${files.length}:layout=${files.map((_, i) => `${(i % cols) * 360}_${Math.floor(i / cols) * 640}`).join('|')}:fill=black` : 'null'),
      path.join(__dirname, 'out', 'sheet.jpg')]);
    console.log('wrote out/sheet.jpg', `(${cols}x${rows}, times ${times.join(', ')})`);
  } else {
    const out = path.join(__dirname, 'out', 'video.mp4'), frames = Math.round(DURATION * FPS);
    const a = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-'];
    if (AUDIO) a.push('-i', path.join(__dirname, AUDIO));
    a.push('-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21');
    if (AUDIO) a.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
    a.push(out);
    const ff = spawn('ffmpeg', a, { stdio: ['pipe', 'ignore', 'inherit'] });
    for (let i = 0; i < frames; i++) {
      const buf = await shot(i / FPS);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 90 === 0) console.log(`frame ${i}/${frames}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    console.log('wrote', out);
  }
  await browser.close();
})();
