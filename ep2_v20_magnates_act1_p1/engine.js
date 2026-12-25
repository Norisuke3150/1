// 共通エンジン: 素材読込 / 2.5D視差(Three.js 1シェーダー) / トランジション / 質感 / 字幕
import * as THREE from 'three';
import { W, H, FPS, C } from './timeline.js';
export const cv = document.getElementById('c'), g = cv.getContext('2d', { alpha: false });
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
export const ss = (x, a, b) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const out = (x) => 1 - Math.pow(1 - clamp(x), 3);
export const rng = (s) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
export const layer = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), c); return c; };
export const NS = (w, s) => `${w} ${s}px NS`, NF = (w, s) => `${w} ${s}px NF`;
const cache = new Map();
export async function img(url, keep = true) {
  if (cache.has(url)) return cache.get(url);
  const im = new Image(); im.src = url; await im.decode(); if (keep) cache.set(url, im); return im;
}
// ---- 2.5D視差 ----
const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.setSize(W, H, false); R.outputColorSpace = THREE.LinearSRGBColorSpace;
const U = { tex: { value: null }, dep: { value: null }, cen: { value: new THREE.Vector2() }, span: { value: new THREE.Vector2() }, pan: { value: new THREE.Vector2() }, dolly: { value: 0 }, blr: { value: null }, focus: { value: 0 }, dof: { value: 0 } };
const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: U, depthTest: false,
  vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }',
  fragmentShader: `varying vec2 v; uniform sampler2D tex,dep,blr; uniform float focus,dof; uniform vec2 cen,span,pan; uniform float dolly;
  void main(){ vec2 q=v-.5, base=cen+q*span, off=(pan-q*dolly)*span; vec2 p=base, pp=base; float h=1., ph=1.; const int N=22;
    for(int i=0;i<=N;i++){ h=1.-float(i)/float(N); p=base+off*(h-.45); if(texture2D(dep,clamp(p,.001,.999)).r>=h) break; pp=p; ph=h; }
    vec2 lo=p, hi=pp; for(int i=0;i<4;i++){ vec2 m=(lo+hi)*.5; float mh=(h+ph)*.5; if(texture2D(dep,m).r>=mh){lo=m;h=mh;} else {hi=m;ph=mh;} }
    vec2 c=clamp(lo,.001,.999); vec3 col=texture2D(tex,c).rgb; if(dof>0.) col=mix(col,texture2D(blr,c).rgb,smoothstep(.10,.42,abs(texture2D(dep,c).r-focus))*dof); gl_FragColor=vec4(col,1.); }` })));
const texs = new Map();
async function tex(url) { if (!texs.has(url)) { const [u, bl] = url.split('#'), im = await img(u, false), t = new THREE.Texture(bl ? layer(960, Math.round(960 * im.naturalHeight / im.naturalWidth), (x, c) => { x.filter = 'blur(9px)'; x.drawImage(im, -14, -14, c.width + 28, c.height + 28); }) : im); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true;
  if (texs.size > 7) { const [k, o] = texs.entries().next().value; o.dispose(); texs.delete(k); } texs.set(url, t); } return texs.get(url); }
// a,b = [中心x, 中心y, 倍率] を線形補間。par = 視差の強さ
export async function parallax(id, k, a, b, par = 1, x = 0, y = 0, w = W, h = H, focus = null) {
  const t = await tex(`assets/photos/${id}.jpg`), d = await tex(`assets/depth/${id}.png`), iw = t.image.width, ih = t.image.height;
  const z = lerp(a[2], b[2], k), ar = w / h, cover = iw / ih > ar ? [ar * ih / iw, 1] : [1, iw / ih / ar], sp = [cover[0] / z, cover[1] / z];
  const m = 0.012, cx = clamp(lerp(a[0], b[0], k), sp[0] / 2 + m, 1 - sp[0] / 2 - m), cy = clamp(lerp(a[1], b[1], k), sp[1] / 2 + m, 1 - sp[1] / 2 - m);
  U.tex.value = t; U.dep.value = d; U.dof.value = focus === null ? 0 : 1; if (focus !== null) { U.blr.value = await tex(`assets/photos/${id}.jpg#b`); U.focus.value = focus; } U.cen.value.set(cx, 1 - cy); U.span.value.set(...sp);
  const dir = Math.sign(b[0] - a[0]) || 1; U.pan.value.set(dir * lerp(-0.021, 0.021, k) * par, 0.006 * par * Math.cos(k * Math.PI)); U.dolly.value = (b[2] > a[2] ? 1 : -1) * lerp(-0.03, 0.05, k) * par;
  R.render(scene, cam); g.drawImage(R.domElement, x, y, w, h);
}
export function flat(im, k, a, b, x = 0, y = 0, w = W, h = H, ctx = g) {
  const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height, z = lerp(a[2], b[2], k), s = Math.max(w / iw, h / ih) * z, sw = w / s, sh = h / s;
  const sx = clamp(lerp(a[0], b[0], k) * iw - sw / 2, 0, iw - sw), sy = clamp(lerp(a[1], b[1], k) * ih - sh / 2, 0, ih - sh);
  ctx.imageSmoothingQuality = 'high'; ctx.drawImage(im, sx, sy, sw, sh, x, y, w, h);
}
// 色を3色に寄せる共通グレード
export function grade(mono = false) {
  g.save(); if (mono) { g.globalCompositeOperation = 'color'; g.fillStyle = 'rgba(150,128,92,.55)'; g.fillRect(0, 0, W, H); }
  g.globalCompositeOperation = 'soft-light'; const G = g.createLinearGradient(0, 0, W, H); G.addColorStop(0, 'rgba(29,62,99,.34)'); G.addColorStop(1, 'rgba(212,162,76,.24)'); g.fillStyle = G; g.fillRect(0, 0, W, H); g.restore();
}
// ---- 質感 ----
const GR = Array.from({ length: 6 }, (_, n) => layer(960, 540, (x) => { const im = x.createImageData(960, 540), r = rng(n * 977 + 5); for (let i = 0; i < im.data.length; i += 4) { im.data[i] = im.data[i + 1] = im.data[i + 2] = 128 + (r() + r() - 1) * 150; im.data[i + 3] = 255; } x.putImageData(im, 0, 0); }));
const VIG = layer(960, 540, (x) => { const G = x.createRadialGradient(480, 270, 250, 480, 270, 590); G.addColorStop(0, 'rgba(13,17,20,0)'); G.addColorStop(1, 'rgba(13,17,20,.62)'); x.fillStyle = G; x.fillRect(0, 0, 960, 540); });
const DUST = (() => { const r = rng(31); return Array.from({ length: 46 }, () => [r() * W, r() * H, 1 + r() * 2.4, r() * 6.28, 8 + r() * 16]); })();
export function finish(f, vig = 1) {
  const t = f / FPS; g.save(); g.fillStyle = '#e8d9b8';
  for (const [x, y, s, p, v] of DUST) { g.globalAlpha = 0.12 + 0.12 * Math.sin(t * 1.3 + p); g.beginPath(); g.arc((x + t * v + W) % W, (y - t * v * 0.6 + H * 20) % H, s, 0, 7); g.fill(); }
  g.globalAlpha = vig; g.drawImage(VIG, 0, 0, W, H);
  g.globalAlpha = 0.13; g.globalCompositeOperation = 'overlay'; g.imageSmoothingEnabled = false; g.drawImage(GR[(f >> 1) % 6], 0, 0, W, H); g.restore();
}
export function text(s, x, y, font, fill = '#fff', o = {}) {
  g.save(); g.globalAlpha = o.a ?? 1; g.font = font; g.letterSpacing = (o.ls ?? 0) + 'px'; g.textAlign = o.al ?? 'left'; g.textBaseline = o.bl ?? 'alphabetic';
  if (o.sh !== 0) { g.shadowColor = `rgba(0,0,0,${o.sh ?? 0.6})`; g.shadowBlur = o.sb ?? 14; g.shadowOffsetY = 2; } g.fillStyle = fill; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
}
export function credit(s, dark, plate) { if (!s) return; if (plate) { g.save(); g.font = NS(500, 19); const w = g.measureText(s).width; g.fillStyle = `rgba(13,17,20,${plate})`; g.fillRect(W * 0.95 - w - 12, H * 0.95 - 23, w + 24, 34); g.restore(); } text(s, W * 0.95, H * 0.95, NS(500, 19), dark ? '#26313a' : 'rgba(255,255,255,.95)', { al: 'right', sh: dark ? 0 : 0.95, sb: 7 }); }
export function subtitle(lines, a = 1, plate = 0.6) {
  g.save(); g.globalAlpha = a; g.font = NS(700, 50); g.letterSpacing = '2px'; g.textAlign = 'center'; g.textBaseline = 'middle';
  const n = lines.length, lh = 68, y0 = 938 - (n - 1) * lh;
  lines.forEach((s, i) => { const w = g.measureText(s).width + 40, y = y0 + i * lh; g.shadowBlur = 0; g.fillStyle = `rgba(13,17,20,${plate})`; g.fillRect(W / 2 - w / 2, y - (plate > 0.8 ? 34 : 33), w, plate > 0.8 ? 68 : 66); });
  lines.forEach((s, i) => { g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 4; g.fillStyle = '#fff'; g.fillText(s, W / 2 + 1, y0 + i * lh + 1); }); g.restore();
}
// ---- トランジション ----
const buf = layer(W, H, () => {}), bx = buf.getContext('2d'), buf2 = layer(W, H, () => {}), b2 = buf2.getContext('2d');
export const TR = {
  flash: (u, T) => { g.save(); g.globalAlpha = Math.pow(1 - u, 1.3); g.fillStyle = T.c; g.fillRect(0, 0, W, H); g.restore(); },
  // u: -1..0 切替前, 0..1 切替後
  zoom: (u) => { const s = Math.pow(1 - Math.abs(u), 1.5); if (s < 0.01) return; bx.globalAlpha = 1; bx.drawImage(cv, 0, 0); g.save(); const N = 16;
    for (let i = 1; i <= N; i++) { const z = 1 + (0.95 * s * i) / N; g.globalAlpha = 1 / (i + 1); g.drawImage(buf, W / 2 - (W * z) / 2, H / 2 - (H * z) / 2, W * z, H * z); } g.restore(); },
  glitch: (u, T, f) => { bx.drawImage(cv, 0, 0); const r = rng(f * 131 + 7), s = 1 - Math.abs(u) * 0.6; g.save();
    b2.globalCompositeOperation = 'source-over'; b2.drawImage(buf, 0, 0); b2.globalCompositeOperation = 'multiply'; b2.fillStyle = '#ff2040'; b2.fillRect(0, 0, W, H);
    g.globalCompositeOperation = 'screen'; g.globalAlpha = 0.55 * s; g.drawImage(buf2, 16 * s, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    for (let i = 0; i < 9; i++) { const y = r() * H, h = 8 + r() * 80, dx = (r() - 0.5) * 220 * s; g.drawImage(buf, 0, y, W, h, dx, y, W, h); }
    g.fillStyle = 'rgba(0,0,0,.22)'; for (let y = f % 4; y < H; y += 4) g.fillRect(0, y, W, 1.6);
    g.fillStyle = 'rgba(255,255,255,.3)'; for (let i = 0; i < 26; i++) g.fillRect(r() * W, H * (0.72 + 0.2 * r()), 30 + r() * 200, 2); g.restore(); },
};
const EDGE = (() => { const r = rng(77); let x = 0; return Array.from({ length: 61 }, () => (x = clamp(x + (r() - 0.5) * 60, -110, 110))); })(), FUZZ = (() => { const r = rng(99); return Array.from({ length: 61 }, () => 14 + r() * 26); })();
// 紙破れ: 前カット(old)を左右に裂いて下から次のカットを見せる
export function tear(old, u) {
  const k = u * u * (3 - 2 * u), d = 1250 * k * k + 30 * u;
  for (const s of [-1, 1]) { g.save(); g.translate(W / 2 + s * d, H); g.rotate(s * 0.16 * k); g.translate(-W / 2, -H);
    const path = (o) => { g.beginPath(); g.moveTo(s < 0 ? -400 : W + 400, -100); for (let i = 0; i <= 60; i++) g.lineTo(W / 2 + (i - 30) * 5 + EDGE[i] - s * o * FUZZ[i], -100 + (i * (H + 200)) / 60); g.lineTo(s < 0 ? -400 : W + 400, H + 100); g.closePath(); };
    g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 40; path(1); g.fillStyle = '#efe9dc'; g.fill(); g.shadowBlur = 0; path(0); g.clip(); g.drawImage(old, 0, 0); g.restore(); }
}
// 動くスポットライト: 周囲を落とし、光の芯をわずかに足す
export function spot(x, y, r, a = 0.6, warm = 0.16) {
  g.save(); let G = g.createRadialGradient(x, y, r * 0.35, x, y, r * 1.5); G.addColorStop(0, 'rgba(9,12,16,0)'); G.addColorStop(1, `rgba(9,12,16,${a})`); g.fillStyle = G; g.fillRect(-W, -H, 3 * W, 3 * H);
  G = g.createRadialGradient(x, y, 0, x, y, r); G.addColorStop(0, `rgba(255,226,165,${warm})`); G.addColorStop(1, 'rgba(255,226,165,0)'); g.globalCompositeOperation = 'screen'; g.fillStyle = G; g.fillRect(-W, -H, 3 * W, 3 * H); g.restore();
}
// Layer 1: ぼかした暗い実写背景 + 手前に浮く大きなボケ粒子
const BGC = new Map(), BOKEH = (() => { const r = rng(404); return Array.from({ length: 16 }, () => [r() * W, r() * H, 10 + r() * 34, r() * 6.28, 14 + r() * 26]); })();
const DOT = layer(64, 64, (x) => { const G = x.createRadialGradient(32, 32, 0, 32, 32, 32); G.addColorStop(0, 'rgba(255,228,175,.9)'); G.addColorStop(0.6, 'rgba(255,220,160,.5)'); G.addColorStop(1, 'rgba(255,220,160,0)'); x.fillStyle = G; x.fillRect(0, 0, 64, 64); });
export async function blurBg(src, t, k, br = 0.5) {
  let b = typeof src === 'string' ? BGC.get(src) : null;
  if (!b) { const im = typeof src === 'string' ? await img(src, false) : src; b = layer(480, 270, (x) => { x.filter = `blur(9px) brightness(${br}) saturate(.75)`; flat(im, 0, [.5, .5, 1.1], [.5, .5, 1.1], -20, -20, 520, 310, x); }); if (typeof src === 'string') { BGC.set(src, b); if (BGC.size > 4) BGC.delete(BGC.keys().next().value); } }
  const z = lerp(1.08, 1.2, k); g.imageSmoothingQuality = 'high'; g.drawImage(b, W / 2 - (W * z) / 2 - lerp(-50, 50, k), H / 2 - (H * z) / 2, W * z, H * z);
  g.save(); g.globalCompositeOperation = 'screen'; for (const [x, y, s, p, v] of BOKEH) { g.globalAlpha = 0.10 + 0.08 * Math.sin(t * 0.9 + p); g.drawImage(DOT, (((x + t * v) % (W + 100)) + W + 100) % (W + 100) - 50 - s, (((y - t * v * 0.7) % (H + 100)) + H + 100) % (H + 100) - 50 - s, 2 * s, 2 * s); } g.restore();
}
export { C };
