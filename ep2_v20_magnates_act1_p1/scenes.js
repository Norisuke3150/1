import { FPS, W, H, END, LOGO, DUR, SHOTS, TRANS, SUBS, SITES, BOARD } from './timeline.js';
import { cv, g, C, clamp, lerp, ss, out, rng, layer, NS, NF, img, parallax, flat, grade, finish, text, credit, subtitle, TR, tear, spot, blurBg } from './engine.js';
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
  square: async (t, k, s) => { const span = lerp(2120, 2300, ss(k, 0, 1)); await aerial('gsi', 0, 122, span, lerp(-0.035, 0.012, k), (px) => {
      rect(-4000, -4000, 8000, 8000, `rgba(13,17,20,${0.16 * ss(t, 7.9, 8.4)})`); sqLine(px, ss(t, 5.35, 6.7));
      const a = ss(t, 6.1, 6.45) * (1 - ss(t, 7.8, 8.05)); if (a > 0) { g.globalAlpha = a; onAir(px, '872m', 0, -HALF + 74 * px, 96, '#ffd98c'); g.save(); g.translate(HALF + 62 * px, 0); g.rotate(Math.PI / 2); onAir(px, '872m', 0, 0, 96, '#ffd98c'); g.restore(); g.globalAlpha = 1; }
      for (let i = 0; i < 16; i++) { const q = out((t - 8.12 - i * 0.065) / 0.22); if (q <= 0) continue; const c = 218, x = -HALF + (i % 4) * c, y = -HALF + (i >> 2) * c, m = 8 + 30 * (1 - q); g.globalAlpha = q; rect(x + m, y + m, c - 2 * m, c - 2 * m, (i + (i >> 2)) % 2 ? 'rgba(29,62,99,.42)' : 'rgba(212,162,76,.40)'); g.lineWidth = 2.5 * px; g.strokeStyle = 'rgba(255,255,255,.9)'; g.strokeRect(x + m, y + m, c - 2 * m, c - 2 * m); g.globalAlpha = 1; } });
    if (t > 8.9) { shade('l', 0.8 * ss(t, 8.9, 9.3), 900); note(t, ['1マス＝東京ドーム1個分', 9.1], 110, 452); big(t, ['16', 9.0, '個分'], 105, 360, 210); } },
  final: async (t, k) => { await aerial('gsi', 0, lerp(20, 146, k), lerp(900, 2420, ss(k, 0, 1)), lerp(0.08, -0.012, k), (px) => { rect(-4000, -4000, 8000, 8000, `rgba(13,17,20,${lerp(0.05, 0.34, k)})`); plots(px, ss(t, 86.8, 88.6)); roofs(px, t, 88.0); }); },
};
// ---- 実地図(OpenStreetMap) + 計画の枠・区画 ----
const MAPS = { top: [0, 122, 1920 / 2360], school: [92, 431, 2 ** 17.6 / 64427] }; // 中心m, 1mあたりpx
async function mapAt(id, cx, cy, span, rot = 0, over) { const im = await img(`work/map/${id}.jpg`), [mx, my, p] = MAPS[id], z = W / span; g.save(); g.translate(W / 2, H / 2); g.rotate(rot); g.scale(z, z); g.translate(-cx, -cy); g.imageSmoothingQuality = 'high';
  g.drawImage(im, mx - W / 2 / p, my - H / 2 / p, W / p, H / p); over?.(1 / z); g.restore(); }
const cover = (c) => rect(-4000, -4000, 8000, 8000, c);
const PLANS = {
  ring: async (t, k) => { await mapAt('top', 0, 122, lerp(2300, 2140, k), lerp(0.018, -0.008, k), (px) => { cover('rgba(13,24,38,.62)'); sqLine(px, 1, 0.8); plots(px, ss(t, 17.55, 19.4)); const a = ss(t, 17.7, 18.1); g.globalAlpha = a; onAir(px, '68棟', 0, 0, 230, '#fff'); g.globalAlpha = 1; });
    const u = (t - 17.5) * 1.5; spot(960 + 560 * Math.cos(u), 430 + 330 * Math.sin(u), 620, 0.42, 0.2); note(t, ['計画の配置（模式的に重ねたもの）', 17.8], 110, 130); },
  last: async (t, k) => { const [x, y] = place('S', 2), e = ss(k, 0, 0.7); await mapAt('school', lerp(70, -35, e), 431, lerp(500, 345, e), lerp(0.02, -0.01, k), (px) => { cover('rgba(13,24,38,.28)'); const q = 1 + 0.10 * Math.sin(t * 6), w = bw * 1.3 * q, h = bd * 1.9 * q; g.fillStyle = 'rgba(238,184,80,.42)'; g.fillRect(x - w / 2, y - h / 2, w, h); g.lineWidth = 7 * px; g.strokeStyle = '#ffd98c'; g.shadowColor = '#ffca6a'; g.shadowBlur = 30; g.strokeRect(x - w / 2, y - h / 2, w, h); });
    spot(lerp(1500, 640, ss(t, 45.1, 46.2)), 560, 520, 0.66, 0.22); big(t, ['2005', 45.9, '年10月'], 960, 460, 230); note(t, ['最後の棟が完成（位置は模式的に表示）', 46.4], 966, 560); },
  gap: async (t, k) => { await mapAt('top', 0, lerp(40, 90, k), lerp(1560, 1900, ss(k, 0, 1)), lerp(-0.03, 0.015, k), (px) => { cover('rgba(13,24,38,.55)'); plots(px, 1, 26, 0.5); }); spot(lerp(300, 1720, ss(k, 0, 1)), lerp(760, 260, k), 560, 0.62, 0.25);
    const n = Math.round(21 * ss(t, 48.2, 49.7)); shade('l', 0.8, 1150); big(t, [String(n), 48.15, '年間'], 120, 500, 330); note(t, [`2005年 → ${2005 + n}年`, 48.2], 126, 610); },
};
// ---- Layer 2: 影付きの傾いた写真カード ----
const INNER = { // 写真以外のカードの中身(実地図)
  '@plan': (t, w, h) => mapIn('top', w, h, 0, 0, 1700, (px) => { cover('rgba(13,24,38,.35)'); sqLine(px, ss(t, 15.9, 16.9)); plots(px, ss(t, 16.3, 17.5)); }),
  '@school': (t, w, h) => mapIn('school', w, h, 92, 431, 420, (px) => { const [x, y] = place('S', -2); g.lineWidth = 9 * px; g.strokeStyle = '#c3211d'; g.strokeRect(x - 70, y - 34, 140, 68); }) };
async function mapIn(id, w, h, cx, cy, span, over) { const im = await img(`work/map/${id}.jpg`), [mx, my, p] = MAPS[id], z = w / span; g.save(); g.scale(z, z); g.translate(-cx, -cy); g.drawImage(im, mx - W / 2 / p, my - H / 2 / p, W / p, H / p); over?.(1 / z); g.restore(); }
// 中央を原点に、印刷した写真(白フチ+影+光沢)を1枚描く
async function print(c, t, k, w, ar, soft = 0, sh = 1) { const h = w / ar, m = w * 0.013, foot = c.cap ? w * 0.05 : m;
  g.shadowColor = 'rgba(0,0,0,.72)'; g.shadowBlur = 70 * sh; g.shadowOffsetX = 14 * sh; g.shadowOffsetY = 38 * sh; g.fillStyle = '#f4efe4'; g.fillRect(-w / 2 - m, -h / 2 - m, w + 2 * m, h + m + foot); g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetX = g.shadowOffsetY = 0;
  g.save(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip(); if (soft > 0.05) g.filter = `blur(${(7 * soft).toFixed(1)}px)`;
  if (c.id[0] === '@') await INNER[c.id](t, w, h); else if (c.par) await parallax(c.id, k, c.z[0], c.z[1], c.par, -w / 2, -h / 2, w, h); else flat(await img(`assets/photos/${c.id}.jpg`, false), k, c.z[0], c.z[1], -w / 2, -h / 2, w, h);
  g.filter = 'none'; if (soft > 0) rect(-w / 2, -h / 2, w, h, `rgba(13,17,20,${0.42 * soft})`);
  const s = ((t - c.at) * 0.55 - 0.15) * 2 * w - w * 0.7, G = g.createLinearGradient(s, 0, s + w * 0.4, w * 0.15); G.addColorStop(0, 'rgba(255,255,255,0)'); G.addColorStop(0.5, 'rgba(255,255,255,.17)'); G.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = G; g.fillRect(-w / 2, -h / 2, w, h); g.restore();
  if (c.cap) text(c.cap, -w / 2 + 6, h / 2 + foot * 0.68, NS(600, w * 0.026), '#2a2d30', { sh: 0 }); return h; }
async function cardsOn(cards, t, end) {
  for (const [i, c] of cards.entries()) { const e = t - c.at; if (e < -0.001) continue; const nx = cards[i + 1], soft = nx && !c.slam ? ss(t, nx.at, nx.at + 0.4) : 0, k = clamp(e / (end - c.at)), u = c.slam ? 1 : out((e + 0.034) / 0.46);
    let x = c.x + (c.fx || 0) * (1 - u) + (i % 2 ? -1 : 1) * (12 + 8 * i) * e, y = c.y + (c.fy || 0) * (1 - u) - 4 * e, z = c.slam ? lerp(1.35, 1, out((e + 0.034) / 0.14)) + 0.08 * e : 1 + 0.02 * e, r = c.r * (1 + 0.12 * e) + (c.fx || c.fy ? 0.24 * Math.sign(c.fx || 1) * (1 - u) : 0);
    if (c.to) { const q = ss(t, c.to[4], c.to[4] + 0.5); x = lerp(x, c.to[0], q); y = lerp(y, c.to[1], q); z = lerp(z, c.to[2], q); r = lerp(r, c.to[3], q); }
    g.save(); g.translate(x, y); g.rotate(r); g.scale(z, z); const h = await print(c, t, k, c.w, c.ar || 1.6, soft); g.restore();
    if (c.tag) { const a = out((e - 0.12) / 0.2); if (a > 0 && !soft) tag(t, [c.tag, c.at + 0.12], Math.max(110, x - c.w / 2 - 10), Math.max(170, y - h / 2 + 30)); } }
}
// ---- 証拠ボード: 暗いコルク板に3枚を順にピン留めし、赤い糸で結ぶ ----
const CORK = layer(1500, 860, (x) => { x.fillStyle = '#4b3523'; x.fillRect(0, 0, 1500, 860); const r = rng(818); for (let i = 0; i < 26000; i++) { const v = r(); x.fillStyle = v < 0.45 ? `rgba(28,18,10,${0.15 + r() * 0.35})` : v < 0.9 ? `rgba(150,108,68,${0.10 + r() * 0.28})` : `rgba(214,170,116,${0.12 + r() * 0.25})`; x.save(); x.translate(r() * 1500, r() * 860); x.rotate(r() * 3); x.fillRect(0, 0, 1 + r() * 5, 1 + r() * 2.4); x.restore(); } });
const BP = BOARD.pins, BM = BOARD.map, PW = 560, PA = 1.42, pinY = (p) => p.y - PW / PA / 2 + 16;
const ROPE = (a, b, k) => { if (k <= 0) return; const sag = 26, n = 30, P = Array.from({ length: Math.max(2, Math.ceil(n * k) + 1) }, (_, i) => { const u = Math.min(k, i / n); return [lerp(a[0], b[0], u), lerp(a[1], b[1], u) + sag * 4 * u * (1 - u)]; }); g.lineCap = g.lineJoin = 'round';
  for (const [dx, dy, w, c] of [[7, 13, 9, 'rgba(0,0,0,.45)'], [0, 0, 8, '#8f1512'], [-0.8, -1.4, 3.6, '#e8423a']]) { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); P.forEach(([x, y], i) => (i ? g.lineTo(x + dx, y + dy) : g.moveTo(x + dx, y + dy))); g.stroke(); } };
function pinHead(x, y, q) { if (q <= 0) return; g.save(); g.translate(x, y - 60 * (1 - q)); g.globalAlpha = Math.min(1, q * 2); g.fillStyle = 'rgba(0,0,0,.45)'; g.beginPath(); g.ellipse(9, 15, 17, 11, 0.4, 0, 7); g.fill(); const G = g.createRadialGradient(-5, -6, 1, 0, 0, 17); G.addColorStop(0, '#ffe6b0'); G.addColorStop(0.35, '#e0a93f'); G.addColorStop(1, '#7d5210'); g.fillStyle = G; g.beginPath(); g.arc(0, 0, 16, 0, 7); g.fill(); g.restore(); }
async function board(t) {
  const K = [[71.8, -300, -40, 1.06], [72.35, -640, -48, 1.52], [74.15, -690, -56, 1.62], [74.75, 0, -165, 1.52], [76.95, 40, -172, 1.62], [77.6, 640, -36, 1.52], [79.25, 690, -44, 1.62], [80.0, 0, 40, 0.93], [82.8, 0, 26, 1.0]], j = Math.max(0, K.findLastIndex((a) => t >= a[0])), A = K[j], B = K[j + 1] ?? A, u = B === A ? 0 : ss(t, A[0], B[0]), hit = BP.reduce((a, p) => a + (t >= p.at + 0.1 ? Math.exp(-(t - p.at - 0.1) * 16) : 0), 0);
  const cx = lerp(A[1], B[1], u), cy = lerp(A[2], B[2], u) + 9 * hit * Math.sin(t * 120), z = lerp(A[3], B[3], u);
  g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.rotate(0.012 * Math.sin((t - 71.8) * 0.5)); g.translate(-cx, -cy); g.imageSmoothingQuality = 'high'; g.drawImage(CORK, -1700, -975, 3400, 1950);
  for (const [n, x, y, r] of [[1, -1130, 330, -0.13], [41, 1150, 300, 0.11], [73, -1190, -470, 0.09]]) await sheet(n, x, y, 330, r); rect(-1700, -975, 3400, 1950, 'rgba(20,12,6,.18)');
  g.save(); g.translate(BM.x, BM.y); g.rotate(BM.r); await print({ id: '@board', at: 71.8 }, t, 0, BM.w, 1.42, 0, 0.5); g.restore();
  for (const p of BP) { const e = t - p.at; if (e < -0.001) continue; const q = out((e + 0.034) / 0.18); g.save(); g.translate(p.x, p.y - 40 * (1 - q)); g.rotate(p.r + 0.10 * (1 - q)); g.scale(lerp(1.45, 1, q), lerp(1.45, 1, q)); await print({ id: p.id, at: p.at, z: [p.z, [p.z[0], p.z[1], p.z[2] * 1.08]] }, t, clamp(e / 9), PW, PA, 0, lerp(1.6, 0.6, q));
    const a = out((e - 0.28) / 0.22); if (a > 0) { g.save(); g.translate(0, PW / PA / 2 + 4); g.rotate(-p.r * 0.6); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 18; g.shadowOffsetY = 8; rect(-262, -40, 524 * a, 82, '#0b0d10'); g.shadowColor = 'transparent'; rect(-262, -40, 9, 82, '#c3211d'); if (a > 0.7) { const w = text(p.l[0], -232, 18, NS(800, 50), '#fff', { sh: 0 }); text(p.l[1], -232 + w + 24, 15, NS(700, 34), '#ffd98c', { sh: 0 }); } g.restore(); } g.restore(); }
  const at = (n) => (n === 'm' ? [BM.x, BM.y - BM.w / 1.42 / 2 + 8] : [BP[n].x, pinY(BP[n])]);
  for (const [a, b, s] of BOARD.lines) ROPE(a === 1 && b === 'm' ? [BP[1].x, BP[1].y + PW / PA / 2 + 44] : at(a), at(b), ss(t, s, s + 0.4)); if (t > 71.8) pinHead(...at('m'), 1); for (const [i, p] of BP.entries()) pinHead(...at(i), out((t - p.at - 0.06) / 0.1));
  const L = t < 74.4 ? 0 : t < 77.26 ? 1 : 2, wide = ss(t, 79.3, 80.0), from = BP[Math.max(0, L - 1)], m = L ? ss(t, BP[L].at - 0.3, BP[L].at + 0.2) : 1, lx = lerp(lerp(from.x, BP[L].x, m), 160 * Math.sin((t - 79) * 1.1), wide), ly = lerp(lerp(from.y, BP[L].y, m), 0, wide); spot(lx, ly, lerp(560, 1250, wide), lerp(0.62, 0.38, wide), 0.24); g.restore();
}
INNER['@board'] = (t, w, h) => mapIn('top', w, h, 0, 0, 1400, (px) => sqLine(px, 1));
// 冒頭: 盆地の実写を下に敷いたまま、写真を叩きつけ、白フラッシュで遠景へピントを送る
async function opening(s, t) { const k = clamp((t - s.t) / (s.end - s.t)), q = ss(t, 1.67, 2.25), on = t >= 0.43 - 0.001 && t < 1.67 - 0.001; await parallax('ryuo', k, [.46, .52, 1.16], [.54, .45, 1.34], 2.0, 0, 0, W, H, on ? 0.95 : lerp(t < 0.43 ? 0.1 : 0.95, 0.1, q)); grade();
  if (on) { rect(0, 0, W, H, 'rgba(13,17,20,.35)'); const L = s.o.cards.filter((c) => t >= c.at - 0.001); await cardsOn(L, t, 1.67); } }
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
  if (kind === 'none') spot(lerp(500, 1500, ss(k, 0, 1)), lerp(700, 300, k), 620, 0.5, 0);
  text('模式図', 1824, 92, NS(600, 26), C.sub, { al: 'right', sh: 0 });
}
// ---- 一次資料(原画像は無改変。黄色は別レイヤー) ----
const page = async (n) => img(`assets/docs/masterplan_p${String(n).padStart(3, '0')}.png`), HLC = layer(W, H, () => {}), hx = HLC.getContext('2d');
async function sheet(n, x, y, w, rot = 0, marks = [], k = 0, blur = 0) { let im; try { im = await page(n); } catch { im = layer(1240, 1754, (c) => { c.fillStyle = '#fff'; c.fillRect(0, 0, 1240, 1754); }); } const iw = im.naturalWidth || im.width, h = (w * (im.naturalHeight || im.height)) / iw;
  g.save(); g.translate(x, y); g.rotate(rot); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 46; g.shadowOffsetY = 20; g.fillStyle = '#fff'; g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent'; g.imageSmoothingQuality = 'high'; g.drawImage(im, -w / 2, -h / 2, w, h);
  g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(255,221,51,.72)'; let tot = marks.reduce((a, m) => a + m[2] - m[0], 0), left = k * tot; for (const m of marks) { const q = clamp(left / (m[2] - m[0])); left -= m[2] - m[0]; if (q > 0) g.fillRect(-w / 2 + m[0] * w - 4, -h / 2 + m[1] * h - 3, (m[2] - m[0]) * w * q + 8 * q, (m[3] - m[1]) * h + 6); } g.restore(); }
async function desk(t) { await blurBg('assets/photos/kobun.jpg', t, clamp((t - 56.3) / 9.5), 0.5); }
const DOC = {
  cover: async (t, k) => { await desk(t); const P = HL?.pages ?? [1, 2, 3]; const f = [58.55, 59.2]; const z = lerp(900, 960, k);
    const n = t < f[0] ? 0 : t < f[1] ? 1 : 2; await sheet(P[(n + 1) % P.length], 990, 610, z, 0.035); const u = n < 2 ? ss(t, f[n], f[n] + 0.34) : 0, q = n < 2 && t > f[n] ? u : 0;
    await sheet(P[n], 960 - 40 * q, 600 + lerp(24, -24, k), z, -0.02); if (n > 0) { const v = ss(t, f[n - 1], f[n - 1] + 0.3); if (v < 1) await sheet(P[n - 1], 960 - 1500 * v, 600 - 120 * v, z, -0.02 - 0.35 * v); }
    if (t < 58.6) tag(t, ['天理市の公式計画書', 57.55], 110, 112); },
  mark: async (t, k) => { await desk(t); const h = HL?.mark ?? { page: 1, rects: [[.2, .2, .6, .22]], cx: .4, cy: .2 }, w = lerp(2050, 2240, k), r = h.ratio ?? 1.414;
    await sheet(h.page, W / 2 - (h.cx - 0.5) * w, H / 2 - 110 - (h.cy - 0.5) * w * r, w, lerp(-0.03, -0.015, k), h.rects, clamp((t - 61.2) / 0.9));
    spot(lerp(300, 1180, ss(t, 60.9, 62.4)), 440, 560, 0.6, 0.08);
    g.save(); const a = ss(t, 60.7, 61.0); g.globalAlpha = a; rect(110, 92, 940, 112, 'rgba(13,17,20,.86)'); rect(110, 92, 8, 112, C.gold); g.restore(); text('おやさとやかた', 146, 142, NS(700, 38), '#ffd98c', { a, sh: 0 }); text('＝ 68棟で街を囲む この建物群の名前', 146, 186, NS(500, 29), '#fff', { a, sh: 0 }); },
  zero: async (t, k) => { await desk(t); const P = HL?.pages ?? [1, 2, 3]; for (let i = 0; i < 3; i++) await sheet(P[i], 420 + i * 540, 560 + 20 * Math.sin(i * 2 + k), 560 + 20 * k, (i - 1) * 0.05); rect(0, 0, W, H, 'rgba(13,17,20,.55)');
    const q = out((t - 63.9) / 0.25), z = lerp(1.5, 1, q) + 0.03 * k; g.save(); g.translate(W / 2, 560); g.scale(z, z); const n = text('0', -60, 0, NF(900, 460), '#fff', { al: 'center', a: q, sb: 50 }); text('回', 90, 0, NF(800, 170), C.gold, { a: q, sb: 30 }); g.restore(); text('計画書の全文を検索した結果', W / 2, 690, NS(600, 34), '#fff', { al: 'center', a: ss(t, 64.2, 64.5) }); },
};
async function mapShot(id, t, k, s) { const n = Math.min(Math.round(t * FPS), Math.round(s.end * FPS) - 1) - Math.round((s.o.t0 ?? s.t) * FPS); let im; try { im = await img(`work/map/${id}/${String(n).padStart(4, '0')}.jpg`, false); } catch { rect(0, 0, W, H, '#cfc8b4'); return; } g.drawImage(im, 0, 0);
  const L = MAPL?.[id]?.[n]; if (id === 'fly' && L) { const pin = (p, s, a) => { if (a <= 0 || p[0] < 60 || p[0] > W - 60 || p[1] < 60) return; g.save(); g.globalAlpha = a; g.fillStyle = '#b3261e'; g.beginPath(); g.arc(...p, 10, 0, 7); g.fill(); g.lineWidth = 4; g.strokeStyle = '#fff'; g.stroke(); text(s, p[0] + 24, p[1] + 15, NS(700, 44), '#fff', { sh: 0.95, sb: 12 }); g.restore(); }; pin(L.nara, '奈良市', 1 - ss(t, 3.2, 3.7)); pin(L.tenri, '天理市', 1 - ss(t, 3.7, 4.2)); }
  if (id === 'inside') { shade('l', 0.72, 1100); big(t, ['約17', 66.6, '%'], 110, 520, 240); note(t, ['枠の中に残る 民間地と商店街', 66.9], 116, 620); } }
const SMOKE = layer(480, 270, (x) => { const r = rng(5); for (let i = 0; i < 60; i++) { const X = r() * 480, Y = r() * 270, R = 40 + r() * 90, G = x.createRadialGradient(X, Y, 0, X, Y, R); G.addColorStop(0, 'rgba(60,92,130,.10)'); G.addColorStop(1, 'rgba(60,92,130,0)'); x.fillStyle = G; x.fillRect(0, 0, 480, 270); } });
function black(t) { rect(0, 0, W, H, C.bg); const u = t - END; g.save(); g.globalAlpha = 0.5 * ss(t, END + 0.2, LOGO); g.drawImage(SMOKE, -200 + 40 * u, -120, W + 400, H + 240); g.restore(); }
// 発光ロゴ: 未完の正方形 + 構造PRESS
function logo(t) { black(t); const u = t - LOGO, a = ss(u, 0.05, 0.75), z = 1 + 0.012 * u; g.save(); g.translate(W / 2, 470); g.scale(z, z); const G = g.createRadialGradient(0, 0, 0, 0, 0, 900); G.addColorStop(0, `rgba(212,162,76,${0.42 * a})`); G.addColorStop(0.45, `rgba(29,62,99,${0.5 * a})`); G.addColorStop(1, 'rgba(29,62,99,0)'); g.fillStyle = G; g.fillRect(-W, -H, 2 * W, 2 * H);
  g.globalAlpha = a; for (const [b, al] of [[70, 0.9], [26, 1], [0, 1]]) text('構造PRESS', 14, 0, NF(800, 196), '#fff8e6', { al: 'center', bl: 'middle', ls: 28 - 10 * (1 - a), sb: b, sh: 0, a: al * a });
  g.shadowColor = '#ffca6a'; g.shadowBlur = 60 * a; g.font = NF(800, 196); g.letterSpacing = 28 - 10 * (1 - a) + 'px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff8e6'; g.fillText('構造PRESS', 14, 0); g.shadowBlur = 0; g.letterSpacing = '0px';
  const w = 520 * ss(u, 0.35, 1.1); g.shadowColor = '#ffca6a'; g.shadowBlur = 22; g.fillStyle = C.gold; g.fillRect(-w / 2, 142, w, 4); g.restore(); text('第2話  おやさとやかた', W / 2, 690, NS(600, 46), '#e9e2d2', { al: 'center', a: ss(u, 0.7, 1.2), ls: 10 }); }

const MONO = new Set(['hondori56']), OSM = '© OpenStreetMap contributors / OpenMapTiles / OpenFreeMap', src = (id) => (id[0] === '@' ? OSM : LAB[id]);
async function draw(s, t) {
  const k = clamp((t - s.t) / (s.end - s.t)), o = s.o; let cr = LAB[s.src];
  if (s.type === 'open') { await opening(s, t); cr = LAB[s.o.cards.findLast((c) => t >= c.at - 0.001 && t < 1.67 - 0.001)?.id ?? 'ryuo']; }
  else if (s.type === 'photo') { await parallax(s.src, k, o.a, o.b, o.par, 0, 0, W, H, o.dof ? lerp(o.dof[0], o.dof[1], ss(t, o.dof[2], o.dof[3])) : null); grade(MONO.has(s.src)); if (o.note) note(t, o.note); }
  else if (s.type === 'cards') { await blurBg(`assets/photos/${o.bg}.jpg`, t, k); await cardsOn(o.cards, t, s.end); grade(); if (o.big) { const [n, at, un, x, y, z] = o.big; if (s.src === '') shade('l', 0.6 * ss(t, at, at + 0.3) * (o.cards[0].to ? 1 - ss(t, 13.9, 14.2) : 1), 1000); if (!o.cards[0].to || t < 14.0) big(t, [n, at, un], x, y, z); } cr = [...new Set(o.cards.filter((c) => t >= c.at - 0.001).map((c) => src(c.id)))].join('／'); }
  else if (s.type === 'video') { const n = Math.max(0, Math.round((t - s.t) * FPS)), im = await img(`work/vf/${s.src}/${String(n).padStart(4, '0')}.jpg`, false), z = lerp(1.02, 1.1, k); cr = 'イメージ（Pexels）';
    if (o.card) { await blurBg(im, t, k, 0.75); const c = o.card, e = t - c.at, u = out((e + 0.034) / 0.46), w = c.w, h = w / 1.6; g.save(); g.translate(c.x - 14 * e, c.y + c.fy * (1 - u)); g.rotate(c.r - 0.2 * (1 - u)); g.scale(1 + 0.02 * e, 1 + 0.02 * e); g.shadowColor = 'rgba(0,0,0,.72)'; g.shadowBlur = 70; g.shadowOffsetY = 38; rect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28, '#f4efe4'); g.shadowColor = 'transparent'; g.filter = `brightness(${o.gain})`; flat(im, k, [.5, .5, 1], [.5, .5, 1.12], -w / 2, -h / 2, w, h); g.restore();
      spot(lerp(1500, 900, k), 460, 700, 0.5, 0.12); grade(); const q = out((t - o.word[1]) / 0.3); if (q > 0) { shade('l', 0.6 * q, 1000); text('完成の期限', 120, 330, NS(700, 52), '#ffd98c', { a: q, sh: 0.9 }); g.save(); g.translate(114, 490); const y = lerp(1.2, 1, q) + 0.01 * (t - o.word[1]); g.scale(y, y); text(o.word[0], 0, 0, NF(800, 150), '#fff', { a: q, sb: 30, sh: 0.9 }); g.restore(); } }
    else { g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.drawImage(im, -W / 2, -H / 2, W, H); g.restore(); grade(); spot(lerp(500, 1450, k), 520, 780, 0.45, 0.1); } }
  else if (s.type === 'plan') { await PLANS[s.src](t, k); cr = OSM; }
  else if (s.type === 'gsi') { await GSI[s.src](t, k, s); cr = LAB.gsi; }
  else if (s.type === 'map') { await mapShot(s.src, t, k, s); cr = OSM; }
  else if (s.type === 'diagram') { await diagram(s.src, t, k, s); cr = '各棟の竣工状況をもとに作成'; }
  else if (s.type === 'doc') { await DOC[s.src](t, k); cr = LAB.masterplan; }
  else if (s.type === 'board') { await board(t); grade(); cr = [...BP.filter((p) => t >= p.at - 0.001).map((p) => LAB[p.id]), '天理市', '© OpenStreetMap contributors'].join('／'); }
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
