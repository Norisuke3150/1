// node build.mjs            全工程(描画 → 音声 → 結合 → 720p)
// node build.mjs --jobs 3   描画だけ並列化(RAMに余裕があるPC向け。既定は1)
// node build.mjs --probe    9フレームおきに150枚だけ描く(RAM・再現性の検査用)
// node build.mjs --post     描画済みの work/video.mp4 から音声・書き出しだけやり直す
// node build.mjs --stills 9,14.5   指定秒の静止画だけ work/ に出す
import fs from 'node:fs'; import path from 'node:path'; import { once } from 'node:events';
import { createHash } from 'node:crypto'; import { spawn, spawnSync } from 'node:child_process'; import { fileURLToPath, pathToFileURL } from 'node:url';
import puppeteer from 'puppeteer-core';
import './timeline.js'; import { writeSfx } from './audio.mjs';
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
const total = TL.FPS * TL.DUR, list = Array.from({ length: PROBE ? total / 9 : total }, (_, i) => (PROBE ? i * 9 : i)), hashes = [], t0 = Date.now();
const enc = spawn(FF, ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(TL.FPS), '-i', '-',
  '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '2',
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

// ドローン 62/73/87Hz を実測して -28 LUFS に合わせる
writeSfx(path.join(WORK, 'sfx.wav'));
const D = TL.DUR;
ff(['-f', 'lavfi', '-i', `aevalsrc='(0.5*sin(2*PI*62*t)+0.32*sin(2*PI*73.2*t+0.7)*(0.75+0.25*sin(2*PI*0.09*t))+0.22*sin(2*PI*87*t+1.9)*(0.7+0.3*sin(2*PI*0.06*t+1)))*0.5:s=48000:d=${D}'`, '-af', 'lowpass=f=140', 'work/drone.wav']);
const I = +ff(['-i', 'work/drone.wav', '-af', 'ebur128', '-f', 'null', '-']).match(/I:\s+(-?[\d.]+) LUFS/g).at(-1).match(/-?[\d.]+/)[0];
console.log('drone raw', I, 'LUFS');
ff(['-i', 'work/drone.wav', '-i', 'work/sfx.wav', '-filter_complex',
  `[0]volume=${(-28 - 3.01 - I) /* モノ→ステレオ化で+3.01LU */.toFixed(2)}dB,afade=t=in:d=2,asetnsamples=n=64:p=0,volume='(1-0.85*clip((t-13.95)/0.06,0,1)*(1-clip((t-14.28)/0.1,0,1)))*(1-0.45*clip((t-39.5)/1.5,0,1))':eval=frame,afade=t=out:st=43:d=2[d];[d][1]amix=inputs=2:normalize=0,alimiter=limit=0.7:level=0,pan=stereo|c0=c0|c1=c0[a]`,
  '-map', '[a]', '-t', String(D), 'work/mix.wav']);
ff(['-i', 'work/video.mp4', '-i', 'work/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '13M', '-bufsize', '26M', '-threads', '4', '-c:a', 'aac', '-b:a', '192k', '-t', String(D), '-movflags', '+faststart', 'species_poc_45s.mp4']);
ff(['-i', 'species_poc_45s.mp4', '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '1350k', '-bufsize', '2700k', '-threads', '2', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', 'species_poc_45s_720p.mp4']);
for (const f of ['species_poc_45s.mp4', 'species_poc_45s_720p.mp4']) console.log(f, (fs.statSync(path.join(DIR, f)).size / 1e6).toFixed(2), 'MB');
