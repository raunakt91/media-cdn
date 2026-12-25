const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const [, , dataPath, audioPath, outPath, onlyFrames] = process.argv;
(async () => {
  const data = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
  const FPS = 30, N = Math.ceil(data.total * FPS);
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'page.html'));
  await page.evaluate(d => window.setup(d), data);
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => Promise.all([...document.fonts].map(f => f.load())));
  if (onlyFrames) { // preview stills: comma list of seconds
    for (const s of onlyFrames.split(',')) {
      await page.evaluate(t => window.renderAt(t), +s);
      await page.screenshot({ path: `${outPath}_${s}.jpg`, type: 'jpeg', quality: 80 });
    }
    await browser.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', audioPath,
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '160k',
    '-shortest', '-movflags', '+faststart', outPath], { stdio: ['pipe', 'inherit', 'inherit'] });
  let ffDone = false; ff.on('close', () => { ffDone = true; }); ff.stdin.on('error', () => {}); // -shortest may end ffmpeg a few frames early
  for (let f = 0; f < N && !ffDone; f++) {
    await page.evaluate(t => window.renderAt(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 90 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  if (!ffDone) await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('wrote', outPath, N, 'frames');
})();
