// Frame capture: loads runtime/page.html in headless Chromium, seeks the GSAP timeline per frame and streams PNGs
// to render/encode.py (which averages motion-blur sub-frames and feeds ffmpeg).
//   node capture.mjs --tl timeline.json --scene scenes.js --cfg cfg.json --qa out.json
//   node capture.mjs --tl ... --scene ... --cfg ... --from 0 --to 480 --out chunk.mp4
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");   // globally installed (NODE_PATH)
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const TL = JSON.parse(fs.readFileSync(arg("tl"), "utf8"));
const CFG = arg("cfg") ? JSON.parse(fs.readFileSync(arg("cfg"), "utf8")) : {};
const fps = TL.fps || 24;
const nTotal = Math.round(TL.total * fps);

const browser = await chromium.launch({ args: ["--allow-file-access-from-files", "--disable-web-security", "--force-color-profile=srgb", "--hide-scrollbars"] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
page.on("pageerror", (e) => console.error("[page]", e.message));
await page.addInitScript(([tl, cfg]) => { window.__TL = tl; window.__CFG = cfg; }, [TL, CFG]);
const url = pathToFileURL(path.join(here, "..", "runtime", "page.html")).href + "?scene=" + encodeURIComponent(pathToFileURL(path.resolve(arg("scene"))).href);
await page.goto(url);
await page.waitForFunction(() => window.__READY || window.__ERROR, null, { timeout: 120000 });
const err = await page.evaluate(() => window.__ERROR);
if (err) { console.error(err); process.exit(2); }

if (arg("qa")) {
  // pre-render QA data: event log, motion-blur windows, warnings, linear tweens, text load sampled every 0.5 s
  const info = await page.evaluate(() => ({ events: K.events, blur: K.blur, warnings: K.warnings, linear: K.linearTweens(),
    shots: K.shots.map((s) => ({ id: s.id, t0: s.t0, t1: Math.min(s.t1, K.TL.total), trans: s.trans.type })) }));
  info.text = [];
  for (let t = 0; t < TL.total; t += 0.5) {
    const r = await page.evaluate((t) => { K.seek(t); return K.textLoad(); }, t);
    info.text.push({ t: +t.toFixed(2), ...r });
  }
  info.total = TL.total; info.fps = fps;
  fs.writeFileSync(arg("qa"), JSON.stringify(info, null, 1));
  await browser.close();
  process.exit(0);
}

if (arg("stills")) {
  // QA stills: --stills 1.5,7.2,... --outdir dir  (PNG per time, no motion blur)
  const od = arg("outdir"); fs.mkdirSync(od, { recursive: true });
  for (const ts of arg("stills").split(",")) {
    await page.evaluate((x) => K.seek(x), +ts);
    await page.screenshot({ path: path.join(od, `t${(+ts).toFixed(2).padStart(6, "0")}.png`) });
  }
  await browser.close();
  process.exit(0);
}

const f0 = +arg("from", 0), f1 = Math.min(+arg("to", nTotal), nTotal);
const blur = await page.evaluate(() => K.blur);
const enc = spawn("python3", [path.join(here, "encode.py"), "--out", arg("out"), "--fps", String(fps), "--crf", arg("crf", "17")], { stdio: ["pipe", "inherit", "inherit"] });
const cdp = await page.context().newCDPSession(page);
const write = (buf) => new Promise((res) => { if (!enc.stdin.write(buf)) enc.stdin.once("drain", res); else res(); });
const shot = async () => Buffer.from((await cdp.send("Page.captureScreenshot", { format: "png", optimizeForSpeed: true })).data, "base64");
const t0 = Date.now();
for (let f = f0; f < f1; f++) {
  const t = f / fps;
  const w = blur.find((b) => t >= b.a && t <= b.b);
  const n = w ? w.samples : 1;
  for (let k = 0; k < n; k++) {
    const ts = n === 1 ? t : t + ((k + 0.5) / n - 0.5) * (w.shutter / fps);
    await page.evaluate((x) => K.seek(x), ts);
    const png = await shot();
    const hdr = Buffer.alloc(12); hdr.writeUInt32LE(f, 0); hdr.writeUInt16LE(n, 4); hdr.writeUInt16LE(k, 6); hdr.writeUInt32LE(png.length, 8);
    await write(hdr); await write(png);
  }
  if ((f - f0) % 240 === 0) console.error(`[cap ${path.basename(arg("out"))}] frame ${f}/${f1} ${((Date.now() - t0) / 1000 / Math.max(1, f - f0)).toFixed(3)} s/f`);
}
enc.stdin.end();
await new Promise((res) => enc.on("close", res));
await browser.close();
