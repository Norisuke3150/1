// node build.mjs            全工程(描画 → 音声 → 結合 → 720p)
// node build.mjs --jobs 3   描画だけ並列化(RAMに余裕があるPC向け。既定は1)
// node build.mjs --probe    18フレームおきに150枚だけ描く(RAM・再現性の検査用)
// node build.mjs --post     描画済みの work/video.mp4 から音声・書き出しだけやり直す
// node build.mjs --stills 9,14.5   指定秒の静止画だけ work/ に出す
import fs from 'node:fs'; import path from 'node:path'; import { once } from 'node:events';
import { createHash } from 'node:crypto'; import { spawn, spawnSync } from 'node:child_process'; import { fileURLToPath, pathToFileURL } from 'node:url';
import puppeteer from 'puppeteer-core';
import './timeline.js'; import { buildAudio } from './audio.mjs';
const OUT = 'ep2_species_act1_p2', SRC = 'ep2_species_act1_p2.wav';
const DIR = path.dirname(fileURLToPath(import.meta.url)), WORK = path.join(DIR, 'work'); fs.mkdirSync(WORK, { recursive: true });
const FF = process.env.FFMPEG || 'ffmpeg';
const chrome = [process.env.CHROME_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  process.env.LOCALAPPDATA && path.join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe'), 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome'].find((p) => p && fs.existsSync(p));
if (!chrome) throw new Error('Chromeが見つかりません。環境変数 CHROME_PATH に chrome.exe のパスを指定してください。');
// ffmpegは常に1プロセスずつ(max_concurrent_ffmpeg=1)
function ff(args) { const r = spawnSync(FF, ['-hide_banner', '-y', ...args], { cwd: DIR, encoding: 'utf8', maxBuffer: 1 << 26 }); if (r.error) throw r.error; if (r.status) throw new Error(r.stderr.slice(-2000)); return r.stderr; }

const arg = (n, d) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : d; };
const POST = process.argv.includes('--post'), PROBE = process.argv.includes('--probe'), STILLS = arg('--stills'), JOBS = POST ? 0 : STILLS ? 1 : +arg('--jobs', 1);
const open = async () => {
const browser = await puppeteer.launch({ executablePath: chrome, headless: true, protocolTimeout: 120000,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb', ...(process.platform === 'linux' ? ['--no-sandbox'] : [])] });
const page = await browser.newPage(); page.on('pageerror', (e) => console.error('PAGE', e.message));
await page.goto(pathToFileURL(path.join(DIR, 'index.html')).href); await page.evaluate(() => window.ready);
return { browser, png: async (f) => Buffer.from(await page.evaluate((n) => window.framePNG(n), f), 'base64') };
};
const workers = await Promise.all(Array.from({ length: JOBS }, open)), png = workers[0]?.png;
const closeAll = () => Promise.all(workers.map((w) => w.browser.close()));

if (STILLS) {
  for (const s of STILLS.split(',')) fs.writeFileSync(path.join(WORK, `still_${s.padStart(5, '0')}.png`), await png(Math.round(+s * TL.FPS)));
  await closeAll(); process.exit(0);
}
if (!POST) {
const total = Math.round(TL.FPS * TL.DUR), list = Array.from({ length: PROBE ? 150 : total }, (_, i) => (PROBE ? i * 18 : i)), hashes = [], t0 = Date.now();
const enc = spawn(FF, ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(TL.FPS), '-i', '-',
  '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-threads', '2',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', PROBE ? 'work/probe.mp4' : 'work/video.mp4'], { cwd: DIR, stdio: ['pipe', 'inherit', 'inherit'] });
const done = once(enc, 'close');
for (let i = 0; i < list.length; i += JOBS) {
  const got = list.slice(i, i + JOBS), bufs = await Promise.all(got.map((f, k) => workers[k].png(f)));
  for (const [k, b] of bufs.entries()) {
    hashes.push(`${got[k]} ${createHash('sha256').update(b).digest('hex')}`);
    if (!enc.stdin.write(b)) await once(enc.stdin, 'drain');
  }
  if (Math.floor(i / 150) !== Math.floor((i + JOBS) / 150)) console.log(`${i + got.length}/${list.length}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
fs.writeFileSync(path.join(WORK, PROBE ? 'hash_probe.txt' : 'hash_full.txt'), hashes.join('\n') + '\n');
enc.stdin.end(); const [code] = await done; await closeAll(); if (code) throw new Error('映像エンコード失敗');
if (PROBE) process.exit(0);
}

buildAudio(ff, DIR, SRC);
ff(['-i', 'work/video.mp4', '-i', 'work/mix.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', `${OUT}_1080p.mp4`]);
// 720p: 9MB未満を2パスで保証。グレインは圧縮を圧迫するので軽く抑える。音はAACの跳ねを見込んで0.35dB下げる
const vb = Math.floor((8.5e6 * 8) / TL.DUR / 1000) - 132, two = (n, tail) => ff(['-i', `${OUT}_1080p.mp4`, '-vf', 'scale=1280:720:flags=lanczos,hqdn3d=2:1.5:4:4', '-c:v', 'libx264', '-preset', 'slow', '-b:v', `${vb}k`, '-pass', String(n), '-passlogfile', 'work/pass', '-pix_fmt', 'yuv420p', ...tail]);
two(1, ['-an', '-f', 'null', '-']); two(2, ['-af', 'volume=-0.35dB', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', `${OUT}_720p.mp4`]);
for (const q of ['1080p', '720p']) console.log(q, (fs.statSync(path.join(DIR, `${OUT}_${q}.mp4`)).size / 1e6).toFixed(2), 'MB');
