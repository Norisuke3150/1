// node render.mjs prep              動画フレーム切出し + 地図の事前描画(1タブ)
// node render.mjs sheet             2秒刻みコンタクトシート work/sheet_*.jpg
// node render.mjs stills 12.3,45    指定秒の静止画
// node render.mjs full [--from 秒 --to 秒]   本番描画 → work/video.mp4 (1タブ・ffmpeg 1本)
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import { once } from 'node:events'; import { spawn, spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
import { FPS, DUR, SHOTS } from './timeline.js';
let chromium; try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_DIR || spawnSync('npm', ['root', '-g'], { encoding: 'utf8', shell: process.platform === 'win32' }).stdout.trim() + '/playwright')); }
const DIR = path.dirname(fileURLToPath(import.meta.url)); process.chdir(DIR); fs.mkdirSync('work', { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg', '.png': 'image/png', '.ttf': 'font/ttf', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(DIR, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(DIR) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
await once(srv, 'listening'); const BASE = `http://127.0.0.1:${srv.address().port}/`;
const proxy = process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY, bypass: '127.0.0.1' } : undefined;
const open = async (page0) => { const b = await chromium.launch({ proxy, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', (e) => console.error('PAGE', e.message)); p.on('console', (m) => { if (/ERR|rror/.test(m.text())) console.error('LOG', m.text()); });
  await p.goto(BASE + page0); await p.waitForFunction(() => window.ready); await p.evaluate(() => window.ready); return [b, p]; };
const jpg = (s) => Buffer.from(s.slice(s.indexOf(',') + 1), 'base64'), arg = (n, d) => { const i = process.argv.indexOf(n); return i > 0 ? +process.argv[i + 1] : d; };
const ff = (a) => { const r = spawnSync('ffmpeg', ['-v', 'error', '-y', ...a]); if (r.status) throw new Error(String(r.stderr)); };
const mode = process.argv[2];
if (mode === 'prep' || mode === 'videos') for (const s of SHOTS.filter((x) => x.type === 'video')) { const d = `work/vf/${s.src}`; if (fs.existsSync(d)) continue; fs.mkdirSync(d, { recursive: true });
  ff(['-ss', String(s.o.from), '-i', `assets/video/px_${s.src}.mp4`, '-t', String(s.end - s.t + 0.3), '-vf', `scale=1920:1080:flags=lanczos,fps=${FPS}`, '-q:v', '2', '-start_number', '0', `${d}/%04d.jpg`]); }
if (mode === 'prep' || mode === 'map') { const [b, p] = await open('map.html'); const labels = {};
  for (const id of ['fly', 'inside']) { const [a, z] = await p.evaluate((i) => window.frames(i), id), n = z - a, d = `work/map/${id}`; fs.mkdirSync(d, { recursive: true }); labels[id] = [];
    const only = arg('--every', 1); for (let i = 0; i < n; i += only) { const k = i / (n - 1); fs.writeFileSync(`${d}/${String(i).padStart(4, '0')}.jpg`, jpg(await p.evaluate(([x, y]) => window.shot(x, y), [id, k]))); labels[id].push(await p.evaluate(([x, y]) => window.labels(x, y), [id, k])); } console.log('map', id, n); }
  fs.writeFileSync('work/map/labels.json', JSON.stringify(labels)); await b.close(); }
if (mode === 'prep' || mode === 'tops') { const [b, p] = await open('map.html'); for (const id of ['top', 'school']) fs.writeFileSync(`work/map/${id}.jpg`, jpg(await p.evaluate((i) => window.shot(i, 0), id))); await b.close(); }
if (mode === 'sheet' || mode === 'stills') { const [b, p] = await open('index.html'); const T = mode === 'stills' ? process.argv[3].split(',').map(Number) : Array.from({ length: Math.ceil(DUR / 2) }, (_, i) => i * 2 + 1).filter((x) => x < DUR); fs.rmSync('work/st', { recursive: true, force: true }); fs.mkdirSync('work/st', { recursive: true });
  for (const [i, t] of T.entries()) fs.writeFileSync(`work/st/${String(i).padStart(3, '0')}.jpg`, jpg(await p.evaluate((f) => window.frame(f), Math.round(t * FPS)))); await b.close();
  ff(['-framerate', '1', '-i', 'work/st/%03d.jpg', '-vf', `scale=${mode === 'stills' ? 960 : 480}:-2,tile=${mode === 'stills' ? '2x4' : '4x7'}:padding=6`, '-q:v', '3', 'work/sheet_%d.jpg']); console.log(T.map((x) => x.toFixed(1)).join(' ')); }
if (mode === 'full') { const [b, p] = await open('index.html'), a = Math.round(arg('--from', 0) * FPS), z = Math.round(arg('--to', DUR) * FPS), t0 = Date.now(), out = process.argv.includes('--out') ? process.argv[process.argv.indexOf('--out') + 1] : 'work/video.mp4';
  const e = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '16M', '-bufsize', '32M', '-g', '60', '-threads', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', out], { stdio: ['pipe', 'inherit', 'inherit'] }), done = once(e, 'close');
  for (let f = a; f < z; f++) { if (!e.stdin.write(jpg(await p.evaluate((n) => window.frame(n), f)))) await once(e.stdin, 'drain'); if (f % 150 === 0) console.log(`${f}/${z} ${((Date.now() - t0) / 1000).toFixed(0)}s`); }
  e.stdin.end(); const [c] = await done; await b.close(); if (c) throw new Error('エンコード失敗'); console.log('完了', out); }
srv.close();
