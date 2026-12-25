import { FPS, W, H, END, LOGO, DUR, SHOTS, TRANS, SUBS, SITES } from './timeline.js';
import { cv, g, C, clamp, lerp, ss, out, rng, layer, NS, NF, img, parallax, flat, grade, finish, text, credit, subtitle, TR, tear } from './engine.js';
import { HALF, STEP, place, GEO, ROOFS } from './geo.js';
const MAN = await (await fetch('assets_manifest.json')).json(), LAB = Object.fromEntries([...MAN.photos, ...MAN.pdfs].map((p) => [p.id, p.label]));
const json = async (u) => { const r = await fetch(u); return r.ok ? r.json() : null; };
const MAPL = await json('work/map/labels.json'), HL = await json('highlight.json');
const PLAN = ['E', 'S', 'W', 'N'].flatMap((s) => Array.from({ length: 17 }, (_, i) => ({ id: s + (i - 8), p: place(s, i - 8) })));
const ORDER = Object.fromEntries(SITES.map(([s, k], i) => [s + k, i])); if (PLAN.length !== 68 || SITES.length !== 26) throw new Error('棟数');
const PER = SITES.reduce((o, [s]) => ((o[s] = (o[s] || 0) + 1), o), {}); if (PER.E !== 10 || PER.S !== 8 || PER.W !== 7 || PER.N !== 1) throw new Error('配置');
const rect = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
const shade = (side = 'l', a = 0.72, w = 1000) => { const G = side === 'l' ? g.createLinearGradient(0, 0, w, 0) : g.createLinearGradient(W, 0, W - w, 0); G.addColorStop(0, `rgba(13,17,20,${a})`); G.addColorStop(1, 'rgba(13,17,20,0)'); g.fillStyle = G; g.fillRect(0, 0, W, H); };
// 大きな数字(明朝) + 単位
function big(t, [n, at, unit], x = 150, y = 560, size = 250) { const k = out((t - at) / 0.35); if (k <= 0) return; g.save(); g.translate(x, y); const z = lerp(1.18, 1, k) + 0.012 * (t - at); g.scale(z, z);
  const w = text(n, 0, 0, NF(800, size), '#fff', { a: k, sb: 34, sh: 0.7 }); if (unit) text(unit, w + 14, 0, NF(800, size * 0.36), '#ffd487', { a: k, sb: 22, sh: 0.95 }); rect(4, 40, 220 * k, 6, C.gold); g.restore(); }
function tag(t, [s, at], x = 110, y = 176) { const k = out((t - at) / 0.22); if (k <= 0) return; g.font = NS(700, 54); const w = s.length * 58 + 74; g.save(); g.globalAlpha = k; rect(x, y - 54, w * k, 84, C.sub); rect(x, y - 54, 9, 84, C.gold); g.restore(); text(s, x + 40, y + 8, NS(700, 54), '#fff', { a: k, sh: 0, ls: 3 }); }
function note(t, [s, at], x = 110, y = 150) { const k = ss(t, at, at + 0.3); if (k > 0) { rect(x, y - 30, 5, 40, C.gold); text(s, x + 22, y + 2, NS(600, 34), '#fff', { a: k, sh: 0.9 }); } }

// ---- 国土地理院 空中写真(実写) + 重ね描き ----
const AIR = {}; // 色を整えた写真。最新写真は端をぼかし、外側は2008年の写真でつなぐ
async function air(id) { if (AIR[id]) return AIR[id]; const im = await img(`assets/photos/${id}.jpg`), w = im.naturalWidth, h = im.naturalHeight; return (AIR[id] = layer(w, h, (x) => { x.filter = id === 'gsi' ? 'contrast(1.16) saturate(1.2)' : 'brightness(1.22) contrast(.94) saturate(.85)'; x.drawImage(im, 0, 0); x.filter = 'none';
  if (id === 'gsi') { x.globalCompositeOperation = 'destination-in'; for (const v of [0, 1]) { const G = x.createLinearGradient(0, 0, v ? 0 : w, v ? h : 0); G.addColorStop(0, 'transparent'); G.addColorStop(0.045, '#000'); G.addColorStop(0.955, '#000'); G.addColorStop(1, 'transparent'); x.fillStyle = G; x.fillRect(0, 0, w, h); } } })); }
async function aerial(id, cx, cy, span, rot = 0, over) { // 画面中心[m], 画面横幅[m]
  const L = []; for (const n of id === 'gsi' && span > 700 ? ['gsi2008', 'gsi'] : [id]) L.push([await air(n), GEO[n]]); const s = W / span; g.save(); g.translate(W / 2, H / 2); g.rotate(rot); g.scale(s, s); g.translate(-cx, -cy);
  for (const [im, G] of L) { g.save(); g.rotate(G.rot); g.scale(1 / G.ppm, 1 / G.ppm); g.imageSmoothingQuality = 'high'; g.drawImage(im, -G.cx, -G.cy); g.restore(); } over?.(1 / s); g.restore(); }
function sqLine(px, k, a = 1) { const c = [[1, 1], [-1, 1], [-1, -1], [1, -1], [1, 1]].map((p) => p.map((v) => v * HALF)); for (const [w, st] of [[16, `rgba(13,17,20,${0.45 * a})`], [7, `rgba(240,190,90,${a})`]]) { g.lineWidth = w * px; g.strokeStyle = st; g.lineJoin = 'miter'; g.beginPath(); g.moveTo(...c[0]);
  for (let i = 0; i < 4; i++) { const u = clamp(k * 4 - i); if (u > 0) g.lineTo(lerp(c[i][0], c[i + 1][0], u), lerp(c[i][1], c[i + 1][1], u)); } g.stroke(); } }
const bw = STEP * 0.8, bd = STEP * 0.62;
function plots(px, prog, lit = 0, glow = 1) { PLAN.forEach((b, i) => { const a = ss(prog * 68, i, i + 5); if (!a) return; const v = b.id[0] === 'E' || b.id[0] === 'W', w = v ? bd : bw, h = v ? bw : bd, [x, y] = b.p, on = lit > (ORDER[b.id] ?? 99);
  g.globalAlpha = a; if (on) { g.shadowColor = `rgba(255,205,110,${glow})`; g.shadowBlur = 16; g.fillStyle = '#eebc58'; g.fillRect(x - w / 2, y - h / 2, w, h); g.shadowBlur = 0; g.lineWidth = 2 * px; g.strokeStyle = '#fff6dd'; g.strokeRect(x - w / 2, y - h / 2, w, h); }
  else { g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(x - w / 2, y - h / 2, w, h); g.lineWidth = 2.6 * px; g.setLineDash([8 * px, 6 * px]); g.strokeStyle = '#fff'; g.strokeRect(x - w / 2, y - h / 2, w, h); g.setLineDash([]); } g.globalAlpha = 1; }); }
function roofs(px, t, at) { ROOFS.forEach(([a, b, c, d], i) => { const q = out((t - at - i * 0.075) / 0.35); if (q <= 0) return; g.save(); g.globalAlpha = q; g.shadowColor = 'rgba(255,205,110,1)'; g.shadowBlur = 26; g.fillStyle = 'rgba(238,184,80,.78)'; g.fillRect(a, b, c - a, d - b); g.restore(); }); }
const onAir = (px, s, x, y, size, col = '#fff', al = 'center') => { g.save(); g.translate(x, y); g.scale(px, px); text(s, 0, 0, NF(800, size), col, { al, bl: 'middle', sb: 24, sh: 0.95 }); g.restore(); };
const GSI = {
  close: (t, k) => aerial('gsi', 0, 40, lerp(560, 470, k), 0.12),
  square: async (t, k, s) => { const span = lerp(2120, 2300, ss(k, 0, 1)); await aerial('gsi', 0, 122, span, lerp(-0.035, 0.012, k), (px) => {
      rect(-4000, -4000, 8000, 8000, `rgba(13,17,20,${0.16 * ss(t, 7.9, 8.4)})`); sqLine(px, ss(t, 5.35, 6.7));
      const a = ss(t, 6.1, 6.45) * (1 - ss(t, 7.8, 8.05)); if (a > 0) { g.globalAlpha = a; onAir(px, '872m', 0, -HALF + 74 * px, 96, '#ffd98c'); g.save(); g.translate(HALF + 62 * px, 0); g.rotate(Math.PI / 2); onAir(px, '872m', 0, 0, 96, '#ffd98c'); g.restore(); g.globalAlpha = 1; }
      for (let i = 0; i < 16; i++) { const q = out((t - 8.12 - i * 0.065) / 0.22); if (q <= 0) continue; const c = 218, x = -HALF + (i % 4) * c, y = -HALF + (i >> 2) * c, m = 8 + 30 * (1 - q); g.globalAlpha = q; rect(x + m, y + m, c - 2 * m, c - 2 * m, (i + (i >> 2)) % 2 ? 'rgba(29,62,99,.42)' : 'rgba(212,162,76,.40)'); g.lineWidth = 2.5 * px; g.strokeStyle = 'rgba(255,255,255,.9)'; g.strokeRect(x + m, y + m, c - 2 * m, c - 2 * m); g.globalAlpha = 1; } });
    if (t > 8.9) { shade('l', 0.8 * ss(t, 8.9, 9.3), 900); note(t, ['1マス＝東京ドーム1個分', 9.1], 110, 452); big(t, ['16', 9.0, '個分'], 105, 360, 210); } },
  ring: async (t, k) => { await aerial('gsi', 0, 122, lerp(2320, 2200, k), lerp(0.03, -0.012, k), (px) => { rect(-4000, -4000, 8000, 8000, 'rgba(13,17,20,.22)'); plots(px, ss(t, 17.5, 19.4)); const a = ss(t, 17.7, 18.1); g.globalAlpha = a; onAir(px, '68棟', 0, -30, 190, '#fff'); g.globalAlpha = 1; }); note(t, ['計画の配置（模式的に重ねたもの）', 17.8], 110, 130); },
  school: async (t, k) => { const [x, y] = place('S', -2); await aerial('gsi', x, y - 20, lerp(430, 360, k), 0.03, (px) => { g.lineWidth = 8 * px; g.strokeStyle = '#ffd98c'; g.strokeRect(x - 26, y - 27, 52, 40); }); tag(t, ['小学校', 23.45]); },
  y2008: async (t, k) => { await aerial('gsi2008', 40, 40, lerp(2100, 1500, ss(k, 0, 1)), lerp(0.03, -0.03, k), (px) => rect(-4000, -4000, 8000, 8000, 'rgba(13,17,20,.14)')); shade('l', 0.74, 1400);
    if (t < 48.15) { big(t, ['2005', 45.9, '年10月'], 120, 560, 250); note(t, ['最後の棟が完成', 46.4], 126, 660); } else { const n = Math.round(21 * ss(t, 48.2, 49.7)); big(t, [String(n), 48.15, '年間'], 120, 560, 290); note(t, [`2005年 → ${2005 + n}年`, 48.2], 126, 670); } },
  final: async (t, k) => { await aerial('gsi', 0, lerp(20, 146, k), lerp(900, 2420, ss(k, 0, 1)), lerp(0.08, -0.012, k), (px) => { rect(-4000, -4000, 8000, 8000, `rgba(13,17,20,${lerp(0.05, 0.34, k)})`); plots(px, ss(t, 86.8, 88.6)); roofs(px, t, 88.0); }); },
};
// ---- 2D模式図(20%以内) ----
async function diagram(kind, t, k, s) {
  const G = g.createRadialGradient(W / 2, H / 2, 100, W / 2, H / 2, 1150); G.addColorStop(0, '#f3efe5'); G.addColorStop(1, '#cfc8b8'); g.fillStyle = G; g.fillRect(0, 0, W, H);
  const lit = kind === 'plan' ? 0 : kind === 'built' ? clamp((t - 42.05) / 1.95) * 26 : 26, z = (lerp(0.80, 0.84, k) + (kind === 'none' ? 0.02 * k : 0)), X = 1290, Y = 448;
  g.save(); g.translate(X, Y); g.scale(z, z); g.rotate(lerp(-0.012, 0.012, k)); g.strokeStyle = 'rgba(29,62,99,.18)'; g.lineWidth = 2; g.strokeRect(-HALF, -HALF, 2 * HALF, 2 * HALF);
  PLAN.forEach((b, i) => { const a = kind === 'plan' ? ss(t, s.t + 0.1 + i * 0.016, s.t + 0.35 + i * 0.016) : 1, v = b.id[0] === 'E' || b.id[0] === 'W', w = v ? bd : bw, h = v ? bw : bd, [x, y] = b.p, o = ORDER[b.id], p = clamp(lit - (o ?? 99)); g.globalAlpha = a;
    g.lineWidth = 2.6; g.strokeStyle = kind === 'none' && o === undefined ? `rgba(29,62,99,${0.55 + 0.35 * Math.sin(t * 5)})` : C.sub; g.setLineDash(kind === 'plan' ? [] : [6, 5]); g.strokeRect(x - w / 2, y - h / 2, w, h); g.setLineDash([]);
    if (kind === 'plan') { g.fillStyle = 'rgba(29,62,99,.16)'; g.fillRect(x - w / 2, y - h / 2, w, h); }
    if (p > 0) { const q = 1 + 0.5 * (1 - out(p)); g.fillStyle = '#c98e2c'; g.fillRect(x - (w * q) / 2, y - (h * q) / 2, w * q, h * q); g.strokeStyle = '#7d5210'; g.strokeRect(x - (w * q) / 2, y - (h * q) / 2, w * q, h * q); } g.globalAlpha = 1; });
  if (kind !== 'plan') { const cnt = { E: 0, S: 0, W: 0, N: 0 }; SITES.forEach(([d], i) => { if (lit >= i + 0.5) cnt[d]++; }); for (const [d, n, x, y] of [['E', '東', HALF - 100, 0], ['S', '南', 0, HALF - 86], ['W', '西', -HALF + 100, 0], ['N', '北', 0, -HALF + 86]]) text(`${n} ${cnt[d]}`, x, y, NS(700, 46), C.sub, { al: 'center', bl: 'middle', sh: 0 }); } g.restore();
  const D = (n, u, y, col, a, sz = 250) => { const w = text(n, 150, y, NF(800, sz), col, { a, sh: 0 }); text(u, 150 + w + 16, y, NF(700, 92), col, { a, sh: 0 }); };
  if (kind === 'plan') { text('計画', 156, 330, NS(700, 54), C.sub, { sh: 0, a: ss(t, 38.0, 38.3) }); D('68', '棟', 570, C.bg, ss(t, 38.5, 38.85)); }
  else if (kind === 'built') { text('50年で建ったのは', 156, 330, NS(700, 50), C.sub, { sh: 0, a: ss(t, 41.95, 42.2) }); D(String(Math.round(lit)), '棟', 570, '#a86f14', 1); text('計画 68棟', 160, 660, NS(600, 42), C.sub, { sh: 0 }); }
  else { text('21年間に建った棟', 156, 330, NS(700, 50), C.sub, { sh: 0 }); D('0', '棟', 570, '#a86f14', out((t - 50.95) / 0.3)); }
  text('模式図', 1824, 92, NS(600, 26), C.sub, { al: 'right', sh: 0 });
}
// ---- 一次資料(原画像は無改変。黄色は別レイヤー) ----
const page = async (n) => img(`assets/docs/masterplan_p${String(n).padStart(3, '0')}.png`), HLC = layer(W, H, () => {}), hx = HLC.getContext('2d');
async function sheet(n, x, y, w, rot = 0, marks = [], k = 0, blur = 0) { let im; try { im = await page(n); } catch { im = layer(1240, 1754, (c) => { c.fillStyle = '#fff'; c.fillRect(0, 0, 1240, 1754); }); } const iw = im.naturalWidth || im.width, h = (w * (im.naturalHeight || im.height)) / iw;
  g.save(); g.translate(x, y); g.rotate(rot); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 46; g.shadowOffsetY = 20; g.fillStyle = '#fff'; g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent'; g.imageSmoothingQuality = 'high'; g.drawImage(im, -w / 2, -h / 2, w, h);
  g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(255,221,51,.72)'; let tot = marks.reduce((a, m) => a + m[2] - m[0], 0), left = k * tot; for (const m of marks) { const q = clamp(left / (m[2] - m[0])); left -= m[2] - m[0]; if (q > 0) g.fillRect(-w / 2 + m[0] * w - 4, -h / 2 + m[1] * h - 3, (m[2] - m[0]) * w * q + 8 * q, (m[3] - m[1]) * h + 6); } g.restore(); }
async function desk(t) { const im = await img(`work/vf/8449431/0000.jpg`); g.save(); g.filter = 'blur(26px) brightness(.62) saturate(.6)'; g.drawImage(im, -60, -60, W + 120, H + 120); g.restore(); }
const DOC = {
  cover: async (t, k) => { await desk(t); const P = HL?.pages ?? [1, 2, 3]; const f = [58.55, 59.2]; const z = lerp(900, 960, k);
    const n = t < f[0] ? 0 : t < f[1] ? 1 : 2; await sheet(P[(n + 1) % P.length], 990, 610, z, 0.035); const u = n < 2 ? ss(t, f[n], f[n] + 0.34) : 0, q = n < 2 && t > f[n] ? u : 0;
    await sheet(P[n], 960 - 40 * q, 600 + lerp(24, -24, k), z, -0.02); if (n > 0) { const v = ss(t, f[n - 1], f[n - 1] + 0.3); if (v < 1) await sheet(P[n - 1], 960 - 1500 * v, 600 - 120 * v, z, -0.02 - 0.35 * v); }
    if (t < 58.6) tag(t, ['天理市の公式計画書', 57.55], 110, 176); },
  mark: async (t, k) => { await desk(t); const h = HL?.mark ?? { page: 1, rects: [[.2, .2, .6, .22]], cx: .4, cy: .2 }, w = lerp(2050, 2240, k), r = h.ratio ?? 1.414;
    await sheet(h.page, W / 2 - (h.cx - 0.5) * w, H / 2 - 110 - (h.cy - 0.5) * w * r, w, lerp(-0.03, -0.015, k), h.rects, clamp((t - 61.2) / 0.9));
    g.save(); const a = ss(t, 60.7, 61.0); g.globalAlpha = a; rect(110, 92, 940, 112, 'rgba(13,17,20,.86)'); rect(110, 92, 8, 112, C.gold); g.restore(); text('おやさとやかた', 146, 142, NS(700, 38), '#ffd98c', { a, sh: 0 }); text('＝ 68棟で街を囲む この建物群の名前', 146, 186, NS(500, 29), '#fff', { a, sh: 0 }); },
  zero: async (t, k) => { await desk(t); const P = HL?.pages ?? [1, 2, 3]; for (let i = 0; i < 3; i++) await sheet(P[i], 420 + i * 540, 560 + 20 * Math.sin(i * 2 + k), 560 + 20 * k, (i - 1) * 0.05); rect(0, 0, W, H, 'rgba(13,17,20,.55)');
    const q = out((t - 63.9) / 0.25), z = lerp(1.5, 1, q) + 0.03 * k; g.save(); g.translate(W / 2, 560); g.scale(z, z); const n = text('0', -60, 0, NF(900, 460), '#fff', { al: 'center', a: q, sb: 50 }); text('回', 90, 0, NF(800, 170), C.gold, { a: q, sb: 30 }); g.restore(); text('計画書の全文を検索した結果', W / 2, 690, NS(600, 34), '#fff', { al: 'center', a: ss(t, 64.2, 64.5) }); },
};
async function mapShot(id, t, k, s) { const n = Math.min(Math.round((t - s.t) * FPS), Math.round(s.end * FPS) - Math.round(s.t * FPS) - 1); let im; try { im = await img(`work/map/${id}/${String(n).padStart(4, '0')}.jpg`, false); } catch { rect(0, 0, W, H, '#cfc8b4'); return; } g.drawImage(im, 0, 0);
  const L = MAPL?.[id]?.[n]; if (id === 'fly' && L) { const pin = (p, s, a) => { if (a <= 0 || p[0] < 60 || p[0] > W - 60 || p[1] < 60) return; g.save(); g.globalAlpha = a; g.fillStyle = '#b3261e'; g.beginPath(); g.arc(...p, 10, 0, 7); g.fill(); g.lineWidth = 4; g.strokeStyle = '#fff'; g.stroke(); text(s, p[0] + 24, p[1] + 15, NS(700, 44), '#fff', { sh: 0.95, sb: 12 }); g.restore(); }; pin(L.nara, '奈良市', 1 - ss(t, 3.2, 3.7)); pin(L.tenri, '天理市', 1 - ss(t, 3.7, 4.2)); }
  if (id === 'inside') { shade('l', 0.72, 1100); big(t, ['約17', 66.6, '%'], 110, 520, 240); note(t, ['枠の中に残る 民間地と商店街', 66.9], 116, 620); } }
async function panel(t, k) { const P = [['hq', 79.45, '教団'], ['cityhall', 79.75, '市役所'], ['bookstore', 80.05, '住民']], w = W / 3; rect(0, 0, W, H, C.bg);
  for (const [i, [id, at, s]] of P.entries()) { const u = out((t - at) / 0.35); if (u <= 0) continue; const y = (i % 2 ? 1 : -1) * H * (1 - u); g.save(); g.beginPath(); g.rect(i * w + 4, y, w - 8, H); g.clip(); flat(await img(`assets/photos/${id}.jpg`), k, [[0.29, 0.47, 0.62][i], [0.36, 0.42, 0.42][i], i ? 1.05 : 1.3], [[0.30, 0.47, 0.60][i], [0.34, 0.40, 0.40][i], i ? 1.13 : 1.4], i * w, y, w, H); g.restore(); tag(t, [s, at + 0.2], i * w + 60, 176); } }
const SMOKE = layer(480, 270, (x) => { const r = rng(5); for (let i = 0; i < 60; i++) { const X = r() * 480, Y = r() * 270, R = 40 + r() * 90, G = x.createRadialGradient(X, Y, 0, X, Y, R); G.addColorStop(0, 'rgba(60,92,130,.10)'); G.addColorStop(1, 'rgba(60,92,130,0)'); x.fillStyle = G; x.fillRect(0, 0, 480, 270); } });
function black(t) { rect(0, 0, W, H, C.bg); const u = t - END; g.save(); g.globalAlpha = 0.5 * ss(t, END + 0.2, LOGO); g.drawImage(SMOKE, -200 + 40 * u, -120, W + 400, H + 240); g.restore(); }
// 発光ロゴ: 未完の正方形 + 構造PRESS
function logo(t) { black(t); const u = t - LOGO, a = ss(u, 0.05, 0.75), z = 1 + 0.012 * u; g.save(); g.translate(W / 2, 470); g.scale(z, z); const G = g.createRadialGradient(0, 0, 0, 0, 0, 900); G.addColorStop(0, `rgba(212,162,76,${0.42 * a})`); G.addColorStop(0.45, `rgba(29,62,99,${0.5 * a})`); G.addColorStop(1, 'rgba(29,62,99,0)'); g.fillStyle = G; g.fillRect(-W, -H, 2 * W, 2 * H);
  g.globalAlpha = a; for (const [b, al] of [[70, 0.9], [26, 1], [0, 1]]) text('構造PRESS', 14, 0, NF(800, 196), '#fff8e6', { al: 'center', bl: 'middle', ls: 28 - 10 * (1 - a), sb: b, sh: 0, a: al * a });
  g.shadowColor = '#ffca6a'; g.shadowBlur = 60 * a; g.font = NF(800, 196); g.letterSpacing = 28 - 10 * (1 - a) + 'px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff8e6'; g.fillText('構造PRESS', 14, 0); g.shadowBlur = 0; g.letterSpacing = '0px';
  const w = 520 * ss(u, 0.35, 1.1); g.shadowColor = '#ffca6a'; g.shadowBlur = 22; g.fillStyle = C.gold; g.fillRect(-w / 2, 142, w, 4); g.restore(); text('第2話  おやさとやかた', W / 2, 690, NS(600, 46), '#e9e2d2', { al: 'center', a: ss(u, 0.7, 1.2), ls: 10 }); }

const MONO = new Set(['air1954', 'stone', 'hondori56']);
async function draw(s, t) {
  const k = clamp((t - s.t) / (s.end - s.t)), o = s.o; let cr = LAB[s.src];
  if (s.type === 'photo') { if (MAN.photos.find((p) => p.id === s.src).depth) await parallax(s.src, k, o.a, o.b, o.par); else flat(await img(`assets/photos/${s.src}.jpg`), k, o.a, o.b); grade(MONO.has(s.src)); if (o.big) { shade('l'); big(t, o.big); } if (o.tag) tag(t, o.tag); if (o.note) note(t, o.note); }
  else if (s.type === 'video') { const z = lerp(1.02, 1.08, k), n = Math.round((t - s.t) * FPS); g.save(); g.translate(W / 2, H / 2); g.scale(z, z); if (o.gain) g.filter = `brightness(${o.gain})`; g.drawImage(await img(`work/vf/${s.src}/${String(Math.max(0, n)).padStart(4, '0')}.jpg`, false), -W / 2, -H / 2, W, H); g.restore(); grade(); cr = 'イメージ（Pexels）'; }
  else if (s.type === 'gsi') { await GSI[s.src](t, k, s); cr = LAB[s.src === 'y2008' ? 'gsi2008' : 'gsi']; }
  else if (s.type === 'map') { await mapShot(s.src, t, k, s); cr = '© OpenStreetMap contributors / OpenMapTiles / OpenFreeMap'; }
  else if (s.type === 'diagram') { await diagram(s.src, t, k, s); cr = '各棟の竣工状況をもとに作成'; }
  else if (s.type === 'doc') { await DOC[s.src](t, k); cr = LAB.masterplan; }
  else if (s.type === 'panel') { await panel(t, k); grade(); cr = 'Kalagard（CC0）／Tokumeigakarinoaoshima（CC0）／Kuroshiononeko（CC0）'; }
  else if (s.type === 'black') { black(t); cr = ''; } else { logo(t); cr = ''; }
  return cr;
}
const hold = layer(W, H, () => {});
window.frame = async (f) => {
  const t = f / FPS, s = SHOTS.findLast((x) => Math.round(x.t * FPS) <= f), tr = TRANS.find((x) => { const u = t - x.t; return x.k === 'zoom' ? Math.abs(u) < x.d / 2 : u > -0.02 && u < x.d; });
  let old = null; if (tr?.k === 'tear') { await draw(SHOTS[s.i - 1], s.t - 0.001); hold.getContext('2d').drawImage(cv, 0, 0); old = hold; }
  g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; const cr = await draw(s, t), body = s.type !== 'black' && s.type !== 'logo';
  if (old) tear(old, clamp((t - tr.t) / tr.d)); else if (tr) TR[tr.k](tr.k === 'zoom' ? (t - tr.t) / (tr.d / 2) : clamp((t - tr.t) / tr.d), tr, f);
  finish(f, s.type === 'diagram' || s.type === 'doc' ? 0.35 : 0.75); credit(cr, s.type === 'diagram', s.type === 'diagram' ? 0 : s.type === 'doc' ? 0.82 : 0.5);
  if (body) { const c = SUBS.find(([a, b]) => t >= a - 0.001 && t < b); if (c) subtitle(c.slice(2), 1, s.type === 'doc' ? 0.9 : 0.6); }
  return cv.toDataURL('image/jpeg', 0.96);
};
window.ready = Promise.all([document.fonts.load(NS(700, 50), '構造'), document.fonts.load(NF(800, 50), '構造')]);
