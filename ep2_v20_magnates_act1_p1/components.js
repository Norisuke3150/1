// 構造PRESS 共通モーション部品 C01〜C10(KOZO_MOTION_COMPONENTS_SPEC v1.0)。
// すべて時刻 t だけで絵が決まる純粋関数。C11(BGM抜き)と C12(効果音±30ms)は 03_mix.py が受け持つ。
import { W, H, C } from './timeline.js';
import { cv, g, clamp, lerp, ss, out, rng, layer, NS, NF, text, plane, flat } from './engine.js';
export const rect = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
export const expo = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));          // easeOutExpo
export function bez(x1, y1, x2, y2) { const B = (a, b, u) => 3 * a * u * (1 - u) ** 2 + 3 * b * u * u * (1 - u) + u ** 3; return (x) => { let a = 0, b = 1; for (let i = 0; i < 22; i++) { const m = (a + b) / 2; if (B(x1, x2, m) < x) a = m; else b = m; } return B(y1, y2, (a + b) / 2); }; }
const eWarp = bez(0.7, 0, 0.2, 1), eWipe = bez(0.4, 0, 0.2, 1), eCam = bez(0.45, 0, 0.15, 1);
// マスクスライド(文字は枠の下からせり上がる。跳ね・揺れなし)
export function mask(k, x, y, w, h, fn, dir = 'up') { if (k <= 0) return; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); const u = 1 - out(k); g.translate(dir === 'left' ? -w * u : dir === 'right' ? w * u : 0, dir === 'up' ? h * u : 0); fn(); g.restore(); }
export function mtext(s, x, y, size, k, col = '#fff', o = {}) { g.font = (o.serif ? NF : NS)(o.wt ?? 800, size); g.letterSpacing = (o.ls ?? 0) + 'px'; const w = g.measureText(s).width; g.letterSpacing = '0px'; const x0 = o.al === 'center' ? x - w / 2 : o.al === 'right' ? x - w : x; mask(k, x0 - 30, y - size * 1.0, w + 60, size * 1.32, () => text(s, x0, y, (o.serif ? NF : NS)(o.wt ?? 800, size), col, { sh: o.sh ?? 0.5, sb: o.sb ?? 12, ls: o.ls })); return w; }

// ---- 下地: 設計図の青(暗すぎない藍 + 方眼 + 紙の繊維) / オフホワイト ----
const tile = (base, line, fine, seed) => layer(960, 960, (x) => { x.fillStyle = base; x.fillRect(0, 0, 960, 960); const r = rng(seed); for (let i = 0; i < 9000; i++) { x.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '0,0,0'},${0.02 + r() * 0.035})`; x.fillRect(r() * 960, r() * 960, 1 + r() * 14, 1); }
  for (let i = 0; i < 960; i += 48) { x.fillStyle = i % 240 ? fine : line; x.fillRect(i, 0, i % 240 ? 1 : 2, 960); x.fillRect(0, i, 960, i % 240 ? 1 : 2); } });
const BLUE = tile('#25486f', 'rgba(190,220,255,.30)', 'rgba(190,220,255,.13)', 3), PAPER = tile('#e6dfcf', 'rgba(29,62,99,.20)', 'rgba(29,62,99,.09)', 4);
export function ground(kind, x0, y0, x1, y1) { const T = kind === 'paper' ? PAPER : BLUE; g.imageSmoothingQuality = 'high'; for (let x = Math.floor(x0 / 960) * 960; x < x1; x += 960) for (let y = Math.floor(y0 / 960) * 960; y < y1; y += 960) g.drawImage(T, x, y, 961, 961); }

// ---- C01 SpatialFrameWarp: 開口部(ap)に次の場面を入れ子にし、scale 1→12 で貫通 ----
const A = layer(W, H, () => {}), ax = A.getContext('2d'), B = layer(W, H, () => {}), bx = B.getContext('2d');
export async function warp(p, ap, outer, inner) { // ap={x,y,w,h,shape:'rect'|'ellipse', max}
  await outer(); ax.drawImage(cv, 0, 0); await inner(); bx.drawImage(cv, 0, 0); g.globalAlpha = 1;
  const e = eWarp(p), S = Math.pow(ap.max ?? 12, e), cx = lerp(ap.x, W / 2, e), cy = lerp(ap.y, H / 2, e), w = ap.w * S, h = ap.h * S, near = ss(p, 1 - 0.15 / ap.d, 1);
  g.save(); if (near > 0.02) g.filter = `blur(${(2 + 6 * near).toFixed(1)}px)`; g.translate(cx, cy); g.scale(S, S); g.translate(-ap.x, -ap.y); g.drawImage(A, 0, 0); g.restore();
  const s = Math.min(1, Math.max(w / W, h / H) * 1.04), a = ap.show === undefined ? 1 : ss(p, 0, ap.show);
  g.save(); g.globalAlpha = a; g.beginPath(); if (ap.shape === 'ellipse') g.ellipse(cx, cy, w / 2, h / 2, 0, 0, 7); else g.rect(cx - w / 2, cy - h / 2, w, h); g.clip(); g.translate(cx, cy); g.scale(s, s); g.drawImage(B, -W / 2, -H / 2); g.restore();
  const f = ss(p, 0.86, 1); if (f > 0) { g.save(); g.globalAlpha = f; g.drawImage(B, 0, 0); g.restore(); }
}
// ---- C02 ForegroundOccluderWipe: 前景(瓦屋根 / 紙)が右→左へ。覆い切った瞬間が切替点 ----
const L2 = 4700; let P5 = 0; for (let i = 0; i < 1000; i++) if (eWipe(i / 1000) >= 0.5) { P5 = i / 1000; break; }
const EDGE = (() => { const r = rng(77); let x = 0; return Array.from({ length: 46 }, () => (x = clamp(x + (r() - 0.5) * 70, -120, 120))); })();
const ROOF = (() => { const w = 1200; return layer(w, 540, (x) => { const G = x.createLinearGradient(0, 0, 0, 540); G.addColorStop(0, '#1a222b'); G.addColorStop(1, '#0D1114'); x.fillStyle = G; x.fillRect(0, 0, w, 540); // 瓦の列
  for (let i = -8; i < 40; i++) { x.strokeStyle = 'rgba(120,146,172,.20)'; x.lineWidth = 7; x.beginPath(); x.moveTo(i * 34 + 120, 0); x.quadraticCurveTo(i * 34 + 50, 260, i * 34, 540); x.stroke(); x.strokeStyle = 'rgba(0,0,0,.45)'; x.lineWidth = 3; x.beginPath(); x.moveTo(i * 34 + 128, 0); x.quadraticCurveTo(i * 34 + 58, 260, i * 34 + 8, 540); x.stroke(); }
  for (let j = 0; j < 22; j++) { x.fillStyle = 'rgba(0,0,0,.28)'; x.fillRect(0, j * 25, w, 4); } }); })();
export const occStart = (cut, d) => cut - P5 * d;
export function occlude(t, cut, d, kind) { const p = (t - occStart(cut, d)) / d; if (p <= 0 || p >= 1) return; const step = 1 / 30 / d;
  for (const [q, al] of [[p - step * 0.5, 0.35], [p - step * 0.25, 0.5], [p, 1]]) { const x = lerp(W + 60, -L2 - 60, eWipe(clamp(q))); g.save(); g.globalAlpha = al; g.translate(x, 0); g.beginPath();
    if (kind === 'roof') { g.moveTo(560, -20); g.quadraticCurveTo(420, 520, 40, 800); g.quadraticCurveTo(-10, 838, 0, 800); g.lineTo(20, 880); g.quadraticCurveTo(230, 860, 260, 900); g.lineTo(260, H + 20); g.lineTo(L2 - 260, H + 20); g.lineTo(L2 - 260, 900); g.quadraticCurveTo(L2 - 230, 860, L2 - 20, 880); g.lineTo(L2, 800); g.quadraticCurveTo(L2 - 420, 520, L2 - 560, -20); g.closePath(); }
    else { g.moveTo(200, -20); EDGE.forEach((v, i) => g.lineTo(200 + v, (i * (H + 40)) / 45 - 20)); [...EDGE].reverse().forEach((v, i) => g.lineTo(L2 - 200 - v, H + 20 - (i * (H + 40)) / 45)); g.closePath(); }
    g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = al === 1 ? 50 : 0; if (kind === 'roof') { g.fillStyle = '#0D1114'; g.fill(); g.shadowBlur = 0; g.clip(); g.imageSmoothingQuality = 'low'; for (let i = 0; i < 3; i++) g.drawImage(ROOF, i * 1600, 0, 1610, 860); rect(0, 852, L2, 26, 'rgba(120,146,172,.35)'); }
    else { g.fillStyle = '#efe9dc'; g.fill(); g.shadowBlur = 0; g.clip(); g.globalAlpha *= 0.5; for (let i = 0; i < 5; i++) g.drawImage(PAPER, i * 960, 0, 960, 1100); } g.restore(); } }

// ---- C03 SingleCanvasCamera: 1枚の大判ボードの上をカメラが動く(ハードカットなし) ----
// keys=[到着秒, x, y, 倍率, 傾き, 移動秒数]
export async function camera(t, keys, paint, kind = 'blue') { let k = keys[0], x = k[1], y = k[2], z = k[3], r = k[4]; for (const n of keys.slice(1)) { const u = eCam(clamp((t - (n[0] - n[5])) / n[5])); if (u <= 0) break; x = lerp(x, n[1], u); y = lerp(y, n[2], u); z = lerp(z, n[3], u); r = lerp(r, n[4], u); }
  const d = t - keys[0][0]; z *= 1 + 0.005 * d; x += 10 * Math.sin(d * 0.7); r += 0.006 * Math.sin(d * 0.5);
  g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.rotate(r); g.translate(-x, -y); const m = 1250 / z; ground(kind, x - m, y - m, x + m, y + m); await paint(z); g.restore(); }
// 導線(stroke-dashoffset 相当)。k=0..1 でカメラより先に伸びる
export function guide(P, k, col = C.gold, w = 9, head = true) { if (k <= 0) return; const S = []; let L = 0; for (let i = 1; i < P.length; i++) { const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); S.push(l); L += l; } let left = L * clamp(k), e = P[0], a = 0; g.save(); g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = col; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 12; g.shadowOffsetY = 5; g.beginPath(); g.moveTo(...P[0]);
  for (let i = 0; i < S.length && left > 0; i++) { const u = Math.min(1, left / S[i]); e = [lerp(P[i][0], P[i + 1][0], u), lerp(P[i][1], P[i + 1][1], u)]; a = Math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]); g.lineTo(...e); left -= S[i]; } g.stroke();
  if (head) { g.translate(...e); g.rotate(a); g.fillStyle = col; g.beginPath(); g.moveTo(w * 3.2, 0); g.lineTo(-w, -w * 2); g.lineTo(-w, w * 2); g.fill(); } g.restore(); }
// 印刷した写真(白フチ + 影)。中身は fn が描く
export async function print(x, y, w, h, r, k, fn, cap) { if (k <= 0) return; const u = out(k), m = 13, f = cap ? 58 : m; g.save(); g.translate(x, y); g.rotate(r + 0.05 * (1 - u)); g.scale(lerp(1.10, 1, u), lerp(1.10, 1, u)); g.globalAlpha = clamp(k * 3); g.shadowColor = 'rgba(4,10,18,.62)'; g.shadowBlur = 56; g.shadowOffsetY = 30; g.shadowOffsetX = 10; g.fillStyle = '#f4efe4'; g.fillRect(-w / 2 - m, -h / 2 - m, w + 2 * m, h + m + f); g.shadowColor = 'transparent';
  g.save(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip(); await fn(-w / 2, -h / 2, w, h); g.restore(); if (cap) text(cap, -w / 2 + 6, h / 2 + 40, NS(600, 28), '#23272b', { sh: 0, a: g.globalAlpha }); g.restore(); }

// ---- C04 ParallaxCutoutStage: 空(0.4x・微ぼかし) → 巨大数字 → 切り抜いた建物(1.0x) → 前景の光塵(1.5x) ----
const DOT = layer(64, 64, (x) => { const G = x.createRadialGradient(32, 32, 0, 32, 32, 32); G.addColorStop(0, 'rgba(255,236,196,.95)'); G.addColorStop(0.5, 'rgba(255,226,170,.42)'); G.addColorStop(1, 'rgba(255,220,160,0)'); x.fillStyle = G; x.fillRect(0, 0, 64, 64); });
const DU = (() => { const r = rng(404); return Array.from({ length: 26 }, () => [r() * 2300, r() * H, 8 + r() * 30, r() * 6.28]); })();
export function stage(fg, bg, k, t, o, back) { // o: a,b=[中心x,中心y,倍率](主役) / 移動は px
  const d = lerp(o.pan?.[0] ?? 60, o.pan?.[1] ?? -60, k), z = lerp(o.a[2], o.b[2], k), cx = lerp(o.a[0], o.b[0], k), cy = lerp(o.a[1], o.b[1], k), s = (W / fg.naturalWidth) * z, w = fg.naturalWidth * s, h = fg.naturalHeight * s, X = W / 2 - cx * w, Y = H / 2 - cy * h;
  const zb = 1 + (z - 1) * 0.4, bw = W * 1.16 * zb; g.imageSmoothingQuality = 'high'; g.drawImage(bg, W / 2 - bw / 2 + d * 0.4, H * 0.42 - (bw * 0.75) / 2, bw, bw * 0.75);
  g.save(); g.translate(d * 0.7, 0); back?.(); g.restore(); g.drawImage(fg, X + d, Y, w, h);
  g.save(); g.globalCompositeOperation = 'screen'; for (const [x, y, r, p] of DU) { g.globalAlpha = 0.20 + 0.16 * Math.sin(t * 1.6 + p); g.drawImage(DOT, ((x + d * 1.5 * 2.4 + 4600) % 2300) - 190 - r, ((y - t * 34 + H * 40) % (H + 80)) - 40 - r, 2 * r, 2 * r); } g.restore(); }

// ---- C05 TimelineCounterPan の数字 ----
export const count = (t, at, d, a, b) => Math.round(lerp(a, b, expo((t - at) / d)));

// ---- C06 TypewriterDocumentUI: 暗色バー + 1文字55ms + 点滅カーソル + 確定 ----
export const KEY = 0.055; export const typed = (s, t, at) => [...s].slice(0, Math.max(0, Math.floor((t - at) / KEY + 1.0001))).join('');
export function typeBar(t, o) { const k = clamp((t - o.at) / 0.3); if (k <= 0) return; const { x, y, w, h = 104, size = 56 } = o; mask(k, x - 40, y - 40, w + 80, h + 80, () => { g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 30; g.shadowOffsetY = 14; rect(x, y, w, h, '#11181f'); g.restore(); const done = o.enter && t >= o.enter; rect(x, y, 10, h, done ? C.gold : '#3f6b9c');
    let tx = x + 40; if (o.label) { g.font = NS(600, 32); const lw = g.measureText(o.label).width; text(o.label, tx, y + h / 2 + 2, NS(600, 32), '#9fc0e2', { sh: 0, bl: 'middle' }); tx += lw + 34; rect(tx - 18, y + 26, 2, h - 52, 'rgba(160,190,225,.35)'); }
    if (o.icon) { g.lineWidth = 6; g.strokeStyle = '#9fc0e2'; g.beginPath(); g.arc(tx + 16, y + h / 2 - 5, 16, 0, 7); g.moveTo(tx + 28, y + h / 2 + 8); g.lineTo(tx + 40, y + h / 2 + 21); g.stroke(); tx += 66; }
    const s = typed(o.text, t, o.type), n = [...s].length === [...o.text].length; g.font = NS(700, size); const sw = s ? text(s, tx, y + h / 2 + 3, NS(700, size), '#fff', { sh: 0, bl: 'middle' }) : 0; if (!done && (!n || (t * 1.25) % 1 < 0.5) && (n || s || (t * 1.25) % 1 < 0.6)) rect(tx + sw + 8, y + h / 2 - size * 0.45, size * 0.42, size * 0.9, '#38BDF8');
    if (o.enter) { const f = ss(t, o.enter, o.enter + 0.05) * (1 - ss(t, o.enter + 0.05, o.enter + 0.4)); if (f > 0) rect(x, y, w, h, `rgba(212,162,76,${0.5 * f})`); } }); }

// ---- C07 PrimaryDocHighlight: 原本は無改変のまま3D透視。蛍光ペン・丸囲みは別レイヤーを multiply で重ねる ----
const MK = layer(1240, 1754, () => {}), mk = MK.getContext('2d');
export function docPage(key, im, pose, marks = [], t = 0) { // marks: {k:'pen'|'ring', r:[x0,y0,x1,y1], at, d}
  g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 60; g.shadowOffsetX = 22; g.shadowOffsetY = 40; g.drawImage(plane(key, im, pose), 0, 0); g.restore(); if (!marks.length) return;
  mk.clearRect(0, 0, 1240, 1754); for (const m of marks) { const q = out((t - m.at) / m.d); if (q <= 0) continue; const [a, b, c, d] = [m.r[0] * 1240, m.r[1] * 1754, m.r[2] * 1240, m.r[3] * 1754];
    if (m.k === 'pen') { mk.fillStyle = 'rgba(253,216,53,.80)'; mk.beginPath(); mk.moveTo(a - 5, b - 2); mk.lineTo(a + (c - a + 10) * q, b - 4); mk.lineTo(a + (c - a + 7) * q, d + 4); mk.lineTo(a - 7, d + 2); mk.fill(); }
    else { mk.strokeStyle = 'rgba(200,30,26,.95)'; mk.lineWidth = 5; mk.lineCap = 'round'; mk.beginPath(); const X = (a + c) / 2, Y = (b + d) / 2, rw = (c - a) / 2 + 16, rh = (d - b) / 2 + 13; for (let i = 0; i <= 70 * q; i++) { const u = -2.5 + (i / 70) * 7.0, e = 1 + 0.035 * Math.sin(u * 2 + 1) + i * 0.0009; mk[i ? 'lineTo' : 'moveTo'](X + rw * e * Math.cos(u), Y + rh * e * Math.sin(u)); } mk.stroke(); } }
  g.save(); g.globalCompositeOperation = 'multiply'; g.drawImage(plane('marks', MK, pose, true), 0, 0); g.restore(); }

// ---- C08 IconGridMultiplier: 瓦屋根の棟が 1→2→8→26→68 と増殖 ----
export const ICON = [['#f3ead6', '#0D1114'], ['#eebc58', '#5b3a08']].map(([a, b]) => layer(240, 170, (x) => { x.fillStyle = b; x.beginPath(); x.moveTo(4, 74); x.quadraticCurveTo(60, 62, 84, 18); x.lineTo(156, 18); x.quadraticCurveTo(180, 62, 236, 74); x.lineTo(228, 86); x.lineTo(12, 86); x.fill(); x.fillStyle = a; x.beginPath(); x.moveTo(120, 30); x.lineTo(152, 62); x.lineTo(88, 62); x.fill(); x.fillStyle = b; x.beginPath(); x.moveTo(120, 40); x.lineTo(138, 58); x.lineTo(102, 58); x.fill(); x.fillStyle = a; x.fillRect(26, 86, 188, 78); x.fillStyle = b; for (let j = 0; j < 3; j++) for (let i = 0; i < 9; i++) x.fillRect(36 + i * 19.4, 94 + j * 23, 13, 13); }));
export function multiply(t, at, d, steps, cells, w) { const n = steps.length; cells.forEach((c, i) => { const s = steps.findIndex((v) => i < v), a = at + (d * s) / n, q = s ? out((t - a) / 0.16) : t >= at ? 1 : 0; if (q <= 0) return; const p = s ? cells[i % steps[s - 1]] : c; g.globalAlpha = q; g.drawImage(ICON[0], lerp(p[0], c[0], q) - w / 2, lerp(p[1], c[1], q) - w * 0.354, w, w * 0.708); g.globalAlpha = 1; }); }
export function strip(k, y, h, draw, col = C.sub) { if (k <= 0) return; const u = out(k); g.save(); g.beginPath(); g.rect(0, y, W * u, h); g.clip(); rect(0, y, W, h, col); rect(0, y, W, 5, C.gold); rect(0, y + h - 5, W, 5, C.gold); draw(); g.restore(); }

// ---- C09 CenterLockMontage: 中央の主題を固定し、背面だけを高速で切り替える ----
export async function montage(t, items, step, paint, lock) { const i = Math.min(items.length - 1, Math.floor(t / step + 1e-6)); await paint(items[i], t - i * step, i); lock(); return items[i]; }

// ---- C10 ContrastSplitStack: 同じ構図のままワイプで入れ替え / ベタ帯の3段積み ----
export async function split(k, a, b, col = C.gold) { await a(); if (k <= 0) return; const x = W * eCam(clamp(k)); g.save(); g.beginPath(); g.rect(0, 0, x, H); g.clip(); await b(); g.restore(); if (k < 1) { const G = g.createLinearGradient(x - 90, 0, x + 8, 0); G.addColorStop(0, 'rgba(212,162,76,0)'); G.addColorStop(1, 'rgba(255,226,160,.85)'); g.fillStyle = G; g.fillRect(x - 90, 0, 98, H); rect(x - 3, 0, 7, H, '#fff6dd'); } }
export async function stack(t, rows, o, fill) { for (const [i, r] of rows.entries()) { const k = (t - r.at) / 0.34; if (k <= 0) continue; const y = o.y + i * (o.h + o.gap), u = out(k), dir = i % 2 && o.alt ? 1 : -1; g.save(); g.beginPath(); g.rect(0, y, W, o.h); g.clip(); g.translate(dir * W * (1 - u), 0); await fill(r, y, o.h, i, t - r.at); g.restore(); } }
