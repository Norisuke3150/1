const { W, H, FPS } = TL;
const cv = document.getElementById('c');
const g = cv.getContext('2d', { alpha: false, willReadFrequently: true });
const MONO = 'MonoL, MonoJ', SERIF = 'SerifL, SerifJ';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = (t, a, b) => { const x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x); };
const ease = (x) => (x < 0.5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2);
const out3 = (t, a, b) => 1 - (1 - clamp((t - a) / (b - a))) ** 3;
const lerp = (a, b, x) => a + (b - a) * x;
const mix = (a, b, x) => a.map((v, i) => lerp(v, b[i], x));
const rgb = (c, a = 1) => `rgba(${c.map(Math.round).join(',')},${a})`;
const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

// ---- フィルムグレイン(固定シード。フレーム番号だけで決まる) ----
const TILE = 640;
const grains = [1, 2, 3].map((seed) => {
  const c = document.createElement('canvas'); c.width = c.height = TILE;
  const x = c.getContext('2d'), im = x.createImageData(TILE, TILE), r = rng(seed * 977);
  for (let i = 0; i < im.data.length; i += 4) {
    const n = r() + r() + r() - 1.5;
    im.data[i] = im.data[i + 1] = im.data[i + 2] = n > 0 ? 255 : 0;
    im.data[i + 3] = Math.abs(n) * 170;
  }
  x.putImageData(im, 0, 0); return c;
});
function grain(f, a) {
  const r = rng(f * 7919 + 5), ox = -Math.floor(r() * TILE), oy = -Math.floor(r() * TILE);
  g.globalAlpha = a;
  for (let y = oy; y < H; y += TILE) for (let x = ox; x < W; x += TILE) g.drawImage(grains[f % 3], x, y);
  g.globalAlpha = 1;
}
function fill(c) { g.fillStyle = c; g.fillRect(0, 0, W, H); }
function radial(cx, cy, r0, r1, stops) {
  const G = g.createRadialGradient(cx, cy, r0, cx, cy, r1);
  stops.forEach(([o, c]) => G.addColorStop(o, c)); fill(G);
}

// ---- 平行投影(2D Canvasのみ) ----
const cam = (o) => ({ ...o, cy_: Math.cos(o.yaw), sy_: Math.sin(o.yaw), sp: Math.sin(o.pitch), cp: Math.cos(o.pitch) });
const P = (c, x, y, z = 0) => {
  x -= c.fx; y -= c.fy;
  return [c.ox + c.s * (x * c.cy_ - y * c.sy_), c.oy + c.s * ((x * c.sy_ + y * c.cy_) * c.sp - z * c.cp)];
};
const poly = (pts) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.closePath(); };
const face = (pts, c) => { poly(pts); g.fillStyle = c; g.fill(); };
const line = (a, b) => { g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); };


const rr = (x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
const lin = (x0, y0, x1, y1, st) => { const G = g.createLinearGradient(x0, y0, x1, y1); st.forEach(([o, c]) => G.addColorStop(o, c)); return G; };
const layer = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), c); return c; };

// ---- 事前生成テクスチャ(固定シード): 霞とコンクリート ----
function noiseImg(w, h, seed, oct, base, paint) {
  return layer(w, h, (x) => {
    const im = x.createImageData(w, h), acc = new Float32Array(w * h); let amp = 1, tot = 0;
    for (let o = 0; o < oct; o++) {
      const n = base * 2 ** o, m = Math.ceil((n * h) / w) + 2, r = rng(seed + o * 31), gr = Float32Array.from({ length: (n + 2) * (m + 1) }, r);
      for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
        const u = (i / w) * n, v = (j / w) * n, a = u | 0, b = v | 0, fu = u - a, fv = v - b, su = fu * fu * (3 - 2 * fu), sv = fv * fv * (3 - 2 * fv), k = b * (n + 2) + a;
        acc[j * w + i] += amp * lerp(lerp(gr[k], gr[k + 1], su), lerp(gr[k + n + 2], gr[k + n + 3], su), sv);
      }
      tot += amp; amp *= 0.55;
    }
    acc.forEach((v, i) => { const p = paint(v / tot); im.data.set(p, i * 4); });
    x.putImageData(im, 0, 0);
  });
}
const HAZE = noiseImg(480, 270, 41, 5, 3, (v) => [150, 172, 184, 255 * clamp((v - 0.42) * 2.4)]);
const CONC = (() => {
  const n = noiseImg(1100, 660, 77, 7, 5, (v) => { const k = 128 + (v - 0.5) * 210; return [k, k, k, 255]; });
  return layer(2200, 1320, (x) => {
    x.imageSmoothingQuality = 'high'; x.drawImage(n, 0, 0, 2200, 1320); const r = rng(9);
    for (let i = 0; i < 2600; i++) { x.fillStyle = `rgba(20,20,20,${0.1 + 0.3 * r()})`; const s = 0.6 + 2.2 * r() ** 3; x.beginPath(); x.arc(r() * 2200, r() * 1320, s, 0, 7); x.fill(); }
    for (let i = 0; i <= 5; i++) { x.fillStyle = 'rgba(20,20,20,.55)'; x.fillRect(i * 440, 0, 3, 1320); x.fillStyle = 'rgba(235,235,235,.2)'; x.fillRect(i * 440 + 3, 0, 2, 1320); }
    for (let j = 0; j <= 3; j++) { x.fillStyle = 'rgba(20,20,20,.55)'; x.fillRect(0, j * 440, 2200, 3); x.fillStyle = 'rgba(235,235,235,.2)'; x.fillRect(0, j * 440 + 3, 2200, 2); }
    for (let i = 0; i < 10; i++) for (let j = 0; j < 6; j++) { x.fillStyle = 'rgba(15,15,15,.6)'; x.beginPath(); x.arc(110 + i * 220, 110 + j * 220, 7, 0, 7); x.fill(); }
  });
})();
const GLOW = layer(64, 64, (x) => { const G = x.createRadialGradient(32, 32, 0, 32, 32, 32); G.addColorStop(0, 'rgba(232,190,130,.75)'); G.addColorStop(0.25, 'rgba(226,184,124,.28)'); G.addColorStop(1, 'rgba(226,184,124,0)'); x.fillStyle = G; x.fillRect(0, 0, 64, 64); });
function haze(t, a, sp = 14) { g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'screen'; g.drawImage(HAZE, -290 + 260 * Math.sin((t * sp) / 260), -120, 2500, 1406); g.drawImage(HAZE, -540 - 500 * Math.sin((t * sp * 0.6) / 500 + 0.8), -300, 3000, 1688); g.restore(); }
function concrete(t, a) { g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'soft-light'; g.drawImage(CONC, -140 - 130 * Math.sin(t / 26), -120 - 110 * Math.sin(t / 55), 2200, 1320); g.restore(); }
function vignette(a = 0.85, r0 = 430) { radial(W / 2, H / 2, r0, 1200, [[0, 'rgba(3,5,7,0)'], [1, `rgba(3,5,7,${a})`]]); }
const edge = (t, a, b, inn = 0.14, out = 0.1) => { const k = Math.max(1 - ss(t, a, a + inn), ss(t, b - out, b)); if (k > 0) fill(`rgba(0,0,0,${k})`); };

// ---- 実配置(北が上): 一辺17棟、中央棟から左右に第1〜8棟 ----
const place = (side, k) => ({ E: [9, k], S: [-k, 9], W: [-9, -k], N: [k, -9] })[side];
const BUILT = TL.SITES.map(([s, k]) => ({ p: place(s, k), ns: s === 'E' || s === 'W', id: s + k }));
const PLAN = ['E', 'S', 'W', 'N'].flatMap((s) => Array.from({ length: 17 }, (_, i) => ({ p: place(s, i - 8), id: s + (i - 8) })));
const litIndex = Object.fromEntries(BUILT.map((b, i) => [b.id, i]));
if (PLAN.length !== 68 || BUILT.length !== 26 || new Set(BUILT.map((b) => b.id)).size !== 26) throw new Error('棟数が合わない');

// ---- 夜間俯瞰(透視投影)。x=東, y=南, 1単位≒46m ----
const TOWN = (() => {
  const r = rng(2024), fields = [], houses = [], lamps = [];
  for (let i = 0; i < 900; i++) { const x = Math.round((r() - 0.5) * 60) * 2.2, y = Math.round(r() * 58 - 46) * 2.2; fields.push([x, y, 2.2 * (1 + (r() * 2 | 0)), 2.2, r()]); }
  for (let i = 0; i < 3600; i++) {
    const near = r() < 0.6, x = near ? (r() + r() + r() - 1.5) * 26 : (r() - 0.5) * 130, y = near ? (r() + r() + r() - 1.5) * 26 : 26 - r() * 120;
    houses.push([Math.round(x / 0.55) * 0.55, Math.round(y / 0.55) * 0.55, 0.16 + 0.26 * r(), 0.14 + 0.2 * r(), r()]);
  }
  for (let i = 0; i < 4200; i++) {
    const near = r() < 0.55, on = r() < 0.6; let x = near ? (r() + r() + r() - 1.5) * 30 : (r() - 0.5) * 140, y = near ? (r() + r() + r() - 1.5) * 30 : 26 - r() * 125;
    if (on) { if (r() < 0.5) x = Math.round(x / 2.2) * 2.2; else y = Math.round(y / 2.2) * 2.2; }
    lamps.push([x, y, r(), r()]);
  }
  return { fields, houses, lamps };
})();
function aerial(t, o) {
  fill('#07090b');
  const { camX, camY, h, pitch, cy, f = 1400 } = o, cp = Math.cos(pitch), sp = Math.sin(pitch);
  const Q = (x, y, z = 0) => { const d = camY - y, F = d * cp + (h - z) * sp, U = d * sp - (h - z) * cp; return [W / 2 + (f * (x - camX)) / F, cy - (f * U) / F, F]; };
  const vis = (q) => q[2] > 3 && q[0] > -200 && q[0] < W + 200 && q[1] > -80 && q[1] < H + 160;
  const quad = (x, y, w, d, z = 0) => [Q(x, y, z), Q(x + w, y, z), Q(x + w, y + d, z), Q(x, y + d, z)];
  const fog = (F) => clamp(1.25 - F / 95);
  for (const [x, y, w, d, v] of TOWN.fields) { const q = Q(x, y); if (!vis(q)) continue; const k = 11 + 13 * v; face(quad(x, y, w - 0.08, d - 0.08), rgb([k, k * 1.18, k * 1.24], fog(q[2]))); }
  for (const [x, y, w, d, v] of TOWN.houses) { const q = Q(x, y); if (!vis(q)) continue; const k = 20 + 24 * v; face(quad(x, y, w, d), rgb([k, k * 1.08, k * 1.12], 0.9 * fog(q[2]))); }
  for (const [x, y, v, c] of TOWN.lamps) {
    const q = Q(x, y, 0.1); if (!vis(q)) continue; const s = clamp((95 * (0.5 + v)) / q[2], 1.2, 5.5), a = fog(q[2]) * Math.min(1, 0.42 + 0.75 * v * v) * (o.lamp ?? 1);
    g.fillStyle = c < 0.78 ? `rgba(226,186,128,${a})` : `rgba(176,204,214,${a})`; g.fillRect(q[0] - s / 2, q[1] - s / 2, s, s * 0.8);
    if (v > 0.82) { const R = s * 7; g.globalAlpha = a * 0.5; g.drawImage(GLOW, q[0] - R, q[1] - R, 2 * R, 2 * R); g.globalAlpha = 1; }
  }
  // 872m四方の線: 南東角から一周して引かれる
  const e = 9.5, C = [[e, e], [-e, e], [-e, -e], [e, -e], [e, e]], u = o.draw * 4;
  if (u > 0) for (const [lw, a] of [[13, 0.1], [2.6, 0.95]]) {
    g.lineWidth = lw; g.strokeStyle = `rgba(206,226,218,${a * (o.lineA ?? 1)})`; g.lineJoin = 'round'; g.beginPath(); g.moveTo(...Q(...C[0]));
    for (let i = 0; i < 4; i++) { const k = clamp(u - i); if (k > 0) g.lineTo(...Q(lerp(C[i][0], C[i + 1][0], k), lerp(C[i][1], C[i + 1][1], k))); }
    g.stroke();
  }
  PLAN.forEach((s, i) => {
    const a = ss(o.plots ?? 0, i / 68, i / 68 + 0.06), [x, y] = s.p; if (!a) return;
    g.lineWidth = 1.4; g.strokeStyle = `rgba(196,216,208,${0.6 * a})`; poly(quad(x - 0.36, y - 0.36, 0.72, 0.72)); g.stroke();
    g.fillStyle = `rgba(170,196,186,${0.1 * a})`; g.fill();
  });
  if (o.built) [...BUILT].sort((a, b) => a.p[1] - b.p[1]).forEach(({ p: [x, y] }) => {
    const b = 0.4, z = 0.55, lo = quad(x - b, y - b, 2 * b, 2 * b), hi = quad(x - b, y - b, 2 * b, 2 * b, z);
    face([lo[3], lo[2], hi[2], hi[3]], `rgba(58,84,74,${o.built})`); face(x > camX ? [lo[0], lo[3], hi[3], hi[0]] : [lo[1], lo[2], hi[2], hi[1]], `rgba(44,66,58,${o.built})`); face(hi, `rgba(112,150,134,${o.built})`);
  });
  haze(t, 0.16); concrete(t, 0.5);
  fill(lin(0, 0, 0, H, [[0, 'rgba(5,8,10,.78)'], [0.3, 'rgba(5,8,10,.1)'], [0.62, 'rgba(5,8,10,.05)'], [1, 'rgba(5,8,10,.62)']])); vignette(0.72, 560);
}
// "KEY > 本文" を色分けして途中まで描く。戻り値は次の文字のx
function typed(L, t, x, y, size) {
  const n = L.times.filter((v) => v <= t + 1e-6).length, str = L.text.slice(0, n);
  g.font = `400 ${size}px ${MONO}`; g.textAlign = 'left'; g.textBaseline = 'middle';
  const cut = L.text.indexOf('>') + 1;
  if (!cut) { g.fillStyle = '#9aa7a6'; g.fillText(str, x, y); return x + g.measureText(str).width; }
  const k = str.slice(0, cut), b = str.slice(cut);
  g.fillStyle = '#86b79c'; g.fillText(k, x, y); x += g.measureText(k).width;
  g.fillStyle = '#eef1ef'; g.fillText(b, x, y); return x + g.measureText(b).width;
}
function caret(t, lastKey, x, y, size) {
  if (t - lastKey > 0.35 && ((t - lastKey) % 1.0) > 0.55) return;
  g.fillStyle = 'rgba(226,234,230,.85)'; g.fillRect(x + 5, y - size * 0.5, size * 0.48, size);
}


function winFrame(x, y, w, h, title) {
  g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 50; g.shadowOffsetY = 18; rr(x, y, w, h, 14); g.fillStyle = 'rgba(8,11,13,.5)'; g.fill(); g.restore();
  rr(x, y, w, h, 14); g.fillStyle = 'rgba(8,11,13,.44)'; g.fill(); g.save(); g.clip(); g.fillStyle = 'rgba(255,255,255,.07)'; g.fillRect(x, y, w, 46); g.restore();
  g.strokeStyle = 'rgba(255,255,255,.15)'; g.lineWidth = 1; rr(x + 0.5, y + 0.5, w - 1, h - 1, 14); g.stroke();
  ['#e2605a', '#dfae45', '#58b45c'].forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.arc(x + 26 + i * 22, y + 23, 6.5, 0, 7); g.fill(); });
  g.font = `400 20px ${MONO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(214,222,224,.75)'; g.fillText(title, x + w / 2, y + 24);
}
function typeLines(t, lines, x, y, lh, size, first) {
  let cx = x, cy = y, last = first;
  lines.forEach((L, i) => { if (t < L.times[0]) return; cy = y + i * lh; cx = typed(L, t, x, cy, size); last = L.times.filter((v) => v <= t).at(-1); });
  caret(t, last, cx, cy, size);
}
function sceneA(t) {
  const A = TL.a, k = t / A.end;
  aerial(t, { camX: lerp(-2.6, 1.6, k), camY: lerp(36, 33, k), h: lerp(20.5, 18, k), pitch: 0.42, cy: 336, draw: ss(t, A.square, A.square + 3.2), plots: clamp((t - A.plots) / 3.6) });
  const a = ss(t, 0.25, 0.8), w = 1080, h = 350, x = (W - w) / 2, y = 684 + (1 - a) * 14; g.save(); g.globalAlpha = a;
  winFrame(x, y, w, h, 'archive_log — phase 1954'); typeLines(t, A.lines, x + 62, y + 112, 78, 38, 0.8); g.restore();
  const blk = 1 - ss(t, 0, 0.5); if (blk > 0) fill(`rgba(0,0,0,${blk})`);
}

// ---- 夜の建築シルエット(立面) ----
function sky(t, hx = 0.5, glow = 0.5) {
  fill(lin(0, 0, 0, H, [[0, '#0b1014'], [0.55, '#1d272d'], [0.85, '#2a343a'], [1, '#12181b']]));
  radial(W * hx, H * 0.72, 0, 900, [[0, `rgba(134,152,160,${0.34 * glow})`], [1, 'rgba(134,152,160,0)']]);
  g.fillStyle = '#10171b'; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += 24) g.lineTo(x, 690 - 70 * Math.sin(x / 330 + 1) - 38 * Math.sin(x / 141) - 10 * Math.sin(x / 47)); g.lineTo(W, H); g.fill();
  haze(t, 0.2, 20);
}
function roof(x, y, w, h, gables = 0) {
  const ov = h * 0.42, rx = Math.min(h * 0.95, w * 0.3);
  const path = () => { g.beginPath(); g.moveTo(x - ov, y - h * 0.09); g.quadraticCurveTo(x + rx * 0.45, y - h * 0.16, x + rx, y - h); g.lineTo(x + w - rx, y - h); g.quadraticCurveTo(x + w - rx * 0.45, y - h * 0.16, x + w + ov, y - h * 0.09); g.quadraticCurveTo(x + w / 2, y + h * 0.1, x - ov, y - h * 0.09); g.closePath(); };
  path(); g.fillStyle = lin(0, y - h, 0, y, [[0, '#2b363b'], [1, '#0e1316']]); g.fill();
  g.save(); path(); g.clip(); g.strokeStyle = 'rgba(4,6,8,.6)'; g.lineWidth = Math.max(1, h * 0.022); const st = Math.max(5, h * 0.085);
  for (let i = 0; i * st < w + 2 * ov; i++) { const q = (i * st) / (w + 2 * ov); line([x - ov + i * st, y + 8], [lerp(x + rx, x + w - rx, q), y - h]); }
  g.restore();
  g.lineWidth = Math.max(2, h * 0.055); g.strokeStyle = '#46555b'; line([x + rx - 6, y - h], [x + w - rx + 6, y - h]);
  for (const s of [x + rx - 4, x + w - rx + 4]) { g.fillStyle = '#46555b'; g.fillRect(s - h * 0.04, y - h * 1.12, h * 0.08, h * 0.14); }
  for (let i = 0; i < gables; i++) {
    const cx = x + (w * (i + 0.5)) / gables, gw = h * 0.95, gh = h * 0.74, by = y - h * 0.08;
    g.beginPath(); g.moveTo(cx - gw, by); g.quadraticCurveTo(cx - gw * 0.36, by - gh * 0.2, cx, by - gh); g.quadraticCurveTo(cx + gw * 0.36, by - gh * 0.2, cx + gw, by); g.closePath();
    g.fillStyle = '#141b1f'; g.fill(); g.strokeStyle = '#54656c'; g.lineWidth = Math.max(2, h * 0.045); g.stroke();
    face([[cx - gw * 0.42, by - 1], [cx, by - gh * 0.62], [cx + gw * 0.42, by - 1]], '#3b484d');
  }
}
function facade(x, base, w, floors, fh, o = {}) {
  const h = floors * fh, y = base - h, n = Math.max(2, Math.round(w / (o.bay || fh * 0.92))), bw = w / n, r = rng(o.seed || 7), lit = o.lit ?? 0.1, on = o.on ?? 1;
  g.fillStyle = lin(0, y, 0, base, [[0, '#333e43'], [1, '#182024']]); g.fillRect(x, y, w, h);
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.globalAlpha = 0.45; g.globalCompositeOperation = 'soft-light'; g.drawImage(CONC, x, y, Math.max(w, 1000), Math.max(w, 1000) * 0.6); g.restore();
  for (let f = 0; f < floors; f++) for (let i = 0; i < n; i++) {
    const L = r() < lit, b = r(), wx = x + i * bw + bw * 0.2, wy = y + f * fh + fh * 0.26, ww = bw * 0.6, wh = fh * 0.5;
    g.fillStyle = '#0b1013'; g.fillRect(wx, wy, ww, wh);
    if (L && on > 0) { g.fillStyle = `rgba(224,190,136,${on * (0.4 + 0.45 * b)})`; g.fillRect(wx, wy, ww, wh); }
    g.fillStyle = '#273136'; g.fillRect(wx + ww / 2 - 1, wy, 2, wh);
  }
  g.fillStyle = 'rgba(140,160,166,.16)'; for (let f = 1; f < floors; f++) g.fillRect(x, y + f * fh, w, 2);
  if (o.roof) roof(x, y, w, o.roof, o.gables || 0);
}
function ground(base) { g.fillStyle = lin(0, base, 0, H, [[0, '#0d1215'], [1, '#050708']]); g.fillRect(0, base, W, H - base); }
function caption(str, a, x = W / 2, y = 1000, size = 38) { if (a <= 0) return; g.save(); g.globalAlpha = a; g.font = `500 ${size}px ${SERIF}`; g.letterSpacing = '4px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#dfe4e2'; g.fillText(str, x + 2, y); g.restore(); }
const push = (z, cx = W / 2, cy = H * 0.6) => { g.translate(cx, cy); g.scale(z, z); g.translate(-cx, -cy); };

function sceneC1(t) {
  const C = TL.c1, S = [C.roof, C.school, C.hosp, C.std, C.open, C.end], i = S.filter((v) => t >= v).length - 1, a = S[i], b = S[i + 1], k = (t - a) / (b - a);
  g.save();
  if (i === 0) { sky(t, 0.7); push(1.02 + 0.05 * k); facade(-420 - 110 * k, 960, 2900, 6, 74, { roof: 210, gables: 5, lit: 0.05, seed: 3 }); ground(960); }
  if (i === 1) {
    sky(t, 0.5); push(1 + 0.04 * k);
    [[120, 470, 4, 62, '小学校'], [690, 560, 6, 62, '大学'], [1350, 450, 5, 62, '博物館']].forEach(([x, w, f, fh, name], j) => {
      const on = ss(t, C.words[j] - 0.05, C.words[j] + 0.35), xx = x + (1 - 2 * k) * 14;
      facade(xx, 830, w, f, fh, { roof: 118, gables: j === 1 ? 3 : 1, lit: 0.42, on, seed: 20 + j });
      if (j === 0) { const cx = xx + w / 2, cy = 830 - f * fh + 40; g.fillStyle = `rgba(232,226,206,${0.25 + 0.65 * on})`; g.beginPath(); g.arc(cx, cy, 30, 0, 7); g.fill(); g.strokeStyle = '#12181b'; g.lineWidth = 4; line([cx, cy], [cx, cy - 20]); line([cx, cy], [cx + 14, cy + 6]); }
      if (j === 2) for (let c = 0; c < 6; c++) { g.fillStyle = '#56656b'; g.fillRect(xx + 40 + c * 70, 830 - 150, 18, 150); }
    });
    ground(830); TL.c1.words.forEach((w, j) => caption(['小学校', '大学', '博物館'][j], ss(t, w, w + 0.3), [355, 970, 1575][j], 920));
  }
  if (i === 2) {
    sky(t, 0.4, 0.8); push(1 + 0.06 * k, W / 2, 620); facade(-40, 900, 520, 6, 66, { roof: 120, gables: 1, lit: 0.3, seed: 31 }); facade(1470, 900, 560, 6, 66, { roof: 120, gables: 1, lit: 0.3, seed: 33 });
    facade(400, 900, 1130, 9, 66, { roof: 150, gables: 3, lit: 0.5, seed: 32 }); ground(900);
    const G = g.createRadialGradient(965, 366, 0, 965, 366, 130); G.addColorStop(0, 'rgba(220,238,232,.5)'); G.addColorStop(1, 'rgba(220,238,232,0)'); g.fillStyle = G; g.fillRect(830, 230, 270, 270);
    rr(920, 321, 90, 90, 8); g.fillStyle = '#dfe9e5'; g.fill(); g.fillStyle = '#2d5f4b'; g.fillRect(956, 335, 18, 62); g.fillRect(934, 357, 62, 18);
    caption('1,000床超', ss(t, C.hosp + 0.7, C.hosp + 1.1), W / 2, 990);
  }
  if (i === 3) { // 同じ規格の反復: 壁面のクローズアップ
    fill('#20282c'); g.save(); push(lerp(1.75, 0.8, ease(clamp(k * 1.05))), W / 2, H / 2);
    const bw = 300, bh = 330; g.fillStyle = '#3a454a'; g.fillRect(-1600, -1200, 5200, 3600);
    g.save(); g.globalAlpha = 0.75; g.globalCompositeOperation = 'soft-light'; for (let x = -2; x < 2; x++) for (let y = -1; y < 2; y++) { g.save(); g.translate(x * 2200 + 700 + (x & 1 ? 2200 : 0), y * 1320 + (y & 1 ? 1320 : 0)); g.scale(x & 1 ? -1 : 1, y & 1 ? -1 : 1); g.drawImage(CONC, 0, 0); g.restore(); } g.restore();
    const r = rng(51);
    for (let y = -4; y < 5; y++) for (let x = -7; x < 8; x++) {
      const X = W / 2 - bw / 2 + x * bw, Y = H / 2 - bh / 2 + y * bh, L = r() < 0.12;
      g.fillStyle = 'rgba(8,12,14,.5)'; g.fillRect(X, Y, bw, 7); g.fillRect(X, Y, 7, bh); g.fillStyle = 'rgba(200,214,216,.1)'; g.fillRect(X + 7, Y + 7, bw - 7, 3);
      g.fillStyle = '#090d10'; g.fillRect(X + 58, Y + 78, 190, 180); g.fillStyle = L ? 'rgba(220,186,134,.55)' : 'rgba(86,108,116,.3)'; g.fillRect(X + 66, Y + 86, 84, 164); g.fillRect(X + 156, Y + 86, 84, 164);
    }
    g.restore(); fill('rgba(8,11,13,.28)');
  }
  if (i === 4) { // 途切れた回廊
    sky(t, 0.78, 0.9); push(1.05 - 0.04 * k, W * 0.6); const ex = 1120; facade(-500, 900, ex + 500, 6, 70, { roof: 170, gables: 4, lit: 0.05, seed: 61 }); ground(900);
    g.save(); g.setLineDash([16, 14]); g.lineWidth = 2.4; g.strokeStyle = `rgba(186,204,206,${0.55 * ss(k, 0.1, 0.4)})`;
    for (let j = 0; j < 3; j++) { const x = ex + 90 + j * 330; g.strokeRect(x, 480, 270, 420); g.beginPath(); g.moveTo(x - 40, 470); g.lineTo(x + 60, 340); g.lineTo(x + 210, 340); g.lineTo(x + 310, 470); g.closePath(); g.stroke(); } g.restore();
  }
  g.restore(); vignette(0.86); edge(t, a, b, 0.12, 0.06);
}

// ---- パートB ----
const GREEN = { wall: [92, 153, 118], side: [70, 126, 95], roof: [44, 98, 71], roofL: [62, 121, 89] };
function building(c, x, y, ns, a, rise, det) {
  const b = 0.4, e = 0.46, h = 0.4 * rise, rh = 0.24 * rise, rg = 0.18, M = (u, v) => (ns ? [x + v, y + u] : [x + u, y + v]);
  g.save(); g.globalAlpha = a;
  for (let i = 0; i < 4; i++) { const m = 0.42 + i * 0.03; g.fillStyle = 'rgba(40,52,56,.07)'; poly([[-m, -m], [m + 0.05, -m], [m + 0.05, m + 0.05], [-m, m + 0.05]].map((p) => P(c, x + p[0], y + p[1]))); g.fill(); }
  const wall = (p, q, col) => {
    const at = (u, v) => P(c, x + lerp(p[0], q[0], u), y + lerp(p[1], q[1], u), v * h);
    face([at(0, 0), at(1, 0), at(1, 1), at(0, 1)], rgb(col));
    if (det > 0.01) for (let r = 0; r < 5; r++) for (let k = 0; k < 9; k++) { const u = 0.06 + k * 0.1, v = 0.1 + r * 0.165; face([at(u, v), at(u + 0.066, v), at(u + 0.066, v + 0.095), at(u, v + 0.095)], `rgba(232,240,228,${0.72 * det})`); }
  };
  if (c.sy_ > 0.01) wall([b, b], [b, -b], GREEN.side);
  wall([-b, b], [b, b], GREEN.wall);
  const E = [[-e, -e], [e, -e], [e, e], [-e, e]].map((p) => P(c, ...M(...p), h)), r0 = P(c, ...M(-rg, 0), h + rh), r1 = P(c, ...M(rg, 0), h + rh);
  const f = (pts, col) => { poly(pts); g.fillStyle = g.strokeStyle = rgb(col); g.lineWidth = 0.6; g.fill(); g.stroke(); };
  const back = mix(GREEN.roof, [20, 60, 42], 0.3), left = mix(GREEN.roofL, GREEN.wall, 0.5);
  // 面: [ridge奥, ridge手前, 端0, 端1]。nsのときは軸が入れ替わる
  const F = [[[E[0], E[1], r1, r0], ns ? left : back], [[E[3], E[0], r0], ns ? back : left], [[E[1], E[2], r1], ns ? GREEN.roofL : GREEN.roof], [[E[2], E[3], r0, r1], ns ? GREEN.roof : GREEN.roofL]];
  (ns ? [F[1], F[0], F[3], F[2]] : F).forEach(([p, col]) => f(p, col));
  if (det > 0.01) {
    g.strokeStyle = `rgba(24,62,44,${0.28 * det})`; g.lineWidth = Math.max(0.6, c.s * 0.003); const L = (A, B, u) => [lerp(A[0], B[0], u), lerp(A[1], B[1], u)];
    for (let i = 1; i < 22; i++) line(L(E[3], E[2], i / 22), L(r0, r1, i / 22));
    for (let i = 1; i < 12; i++) line(L(E[2], E[1], i / 12), r1);
  }
  g.restore();
}
function sceneB(t) {
  const D = TL.b, a0 = TL.c1.end;
  radial(W / 2, H * 0.56, 0, 1180, [[0, '#eceeee'], [0.45, '#dadedf'], [0.8, '#aab2b7'], [1, '#89939a']]);
  const k = ease(clamp((t - D.zoom[0]) / (D.zoom[1] - D.zoom[0]))), s0 = 690 * (1 + 0.012 * (t - a0)), s1 = 43 * (1 + 0.0035 * Math.max(0, t - D.zoom[1]));
  const s = Math.exp(lerp(Math.log(s0), Math.log(s1), k)), f = (1 / s - 1 / s0) / (1 / s1 - 1 / s0), [bx, by] = BUILT[0].p;
  const c = cam({ yaw: lerp(0.6, 0, ss(k, 0, 1)), pitch: lerp(0.5, 1.04, ss(k, 0, 1)), s, fx: bx * (1 - f), fy: by * (1 - f), ox: W / 2, oy: lerp(690, 632, k) }), det = ss(s, 70, 230);
  const N = BUILT.length, litAt = (i) => (i === 0 ? -1 : lerp(D.light[0], D.light[1], (i - 1) / (N - 2)));
  const none = ss(t, D.none, D.none + 0.7), last = ss(t, D.last, D.last + 0.4) * (1 - ss(t, D.none - 0.5, D.none));
  g.lineWidth = clamp(s * 0.028, 1.4, 5) + 0.7 * none; g.setLineDash([Math.max(4, s * 0.1), Math.max(3.6, s * 0.085)]);
  PLAN.forEach(({ p: [x, y], id }) => {
    const i = litIndex[id], on = i === undefined ? 0 : ss(t, litAt(i), litAt(i) + 0.5), far = Math.hypot(x - bx, y - by), s_ = D.zoom[0] + 0.25 + far * 0.07;
    const a = (0.72 + 0.2 * none) * ss(t, s_, s_ + 0.5) * (1 - on) * ss(P(c, x, y)[1], 200, 262); if (a < 0.004) return;
    g.strokeStyle = `rgba(66,80,88,${a})`; poly([[-0.4, -0.4], [0.4, -0.4], [0.4, 0.4], [-0.4, 0.4]].map((q) => P(c, x + q[0], y + q[1]))); g.stroke();
  });
  g.setLineDash([]);
  BUILT.map((q, i) => ({ ...q, i, d: q.p[0] * c.sy_ + q.p[1] * c.cy_ })).sort((a, b) => a.d - b.d).forEach(({ p, i, ns }) => {
    const on = i === 0 ? 1 : ss(t, litAt(i), litAt(i) + 0.5); if (on <= 0) return;
    const isLast = i === N - 1, glow = isLast && last > 0 ? last * (0.75 + 0.25 * Math.cos((t - D.last) * 4)) : i === 0 ? 0 : on * (1 - ss(t, litAt(i) + 0.3, litAt(i) + 1.2));
    if (glow > 0.01) { const q = P(c, p[0], p[1], 0.2), r = s * (isLast && last > 0 ? 2.1 : 1.15), G = g.createRadialGradient(...q, 0, ...q, r); G.addColorStop(0, `rgba(96,200,144,${0.75 * glow})`); G.addColorStop(1, 'rgba(96,200,144,0)'); g.fillStyle = G; g.fillRect(q[0] - r, q[1] - r, 2 * r, 2 * r); }
    building(c, p[0], p[1], ns, on * (isLast ? 1 : 1 - 0.55 * last), 0.55 + 0.45 * on, det);
  });
  const say = (str, a) => { if (a <= 0) return; g.globalAlpha = a; g.font = `500 58px ${SERIF}`; g.letterSpacing = '3px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#20282d'; g.fillText(str, W / 2 + 1.5, 138); g.letterSpacing = '0px'; g.globalAlpha = 1; };
  say('計画された建物は、全部で68棟。', ss(t, a0 + 0.15, a0 + 0.6) * (1 - ss(t, D.second - 0.25, D.second)));
  say('しかし70年経った今も、建っているのは26棟。', ss(t, D.second, D.second + 0.4) * (1 - ss(t, D.last - 0.25, D.last)));
  say('最後の1棟が建ったのは、2005年10月。', ss(t, D.last, D.last + 0.4));
  edge(t, a0, D.end, 0.35, 0.3);
}

// ---- ゼロ回 ----
function sceneZero(t) {
  const Z = TL.zero, r = rng(88); fill('#050607');
  const red = (h, a = 1) => { g.fillStyle = `rgba(122,17,28,${a})`; g.fillRect(0, (H - h) / 2, 24, h); g.fillRect(W - 24, (H - h) / 2, 24, h); };
  if (t < Z.hit) {
    red(lerp(120, 420, ss(t, TL.b.end, Z.hit)), 0.75);
    caption('計画の中止宣言は、出ていない。', ss(t, Z.line, Z.line + 0.5) * (1 - ss(t, Z.scan - 0.4, Z.scan - 0.05)), W / 2, H / 2, 50);
    const a = ss(t, Z.scan, Z.scan + 0.5);
    if (a > 0) { // 市の計画書を最後まで走査する(文字は判読できない帯として描く)
      const sc = 1500 * ease(clamp((t - Z.scan) / (Z.hit - 0.4 - Z.scan))) + 60 * (t - Z.scan); g.save(); g.globalAlpha = a; g.beginPath(); g.rect(360, 0, 1200, 850); g.clip();
      for (let i = 0; i < 90; i++) {
        const y = 200 + i * 34 - sc, gap = r() < 0.14; let x = 460; const n = 3 + ((r() * 5) | 0);
        for (let j = 0; j < n; j++) { const w = 60 + r() * 190; if (!gap && x + w < 1460 && y > -30 && y < 860) { const near = 1 - clamp(Math.abs(y - 440) / 330); g.fillStyle = `rgba(190,202,204,${0.05 + 0.2 * near})`; g.fillRect(x, y, w, 13); } x += w + 14; }
      }
      g.fillStyle = lin(0, 400, 0, 480, [[0, 'rgba(134,183,156,0)'], [0.5, 'rgba(134,183,156,.17)'], [1, 'rgba(134,183,156,0)']]); g.fillRect(360, 400, 1200, 80); g.restore();
      bar(t, Z.query, ss(t, Z.query.times[0] - 0.5, Z.query.times[0] - 0.1));
    }
    if (t > Z.hit - 0.1) fill('#000'); return;
  }
  const life = 1 - ss(t, Z.hit + 0.8, Z.gone - 0.05), z = 1 + 0.07 * (1 - out3(t, Z.hit, Z.hit + 0.35)) + 0.012 * (t - Z.hit);
  radial(W / 2, H / 2, 0, 1100, [[0, rgb([26, 28, 31], life)], [1, rgb([7, 8, 10], life)]]); red(H * out3(t, Z.hit, Z.hit + 0.2), life);
  g.save(); g.globalAlpha = life; g.translate(W / 2, H / 2); g.scale(z, z); g.font = `900 420px ${SERIF}`; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = '#f3f1ec';
  const m0 = g.measureText('0'), m1 = g.measureText('回'), tw = m0.width + 24 + m1.width; g.fillText('0', -tw / 2, (m0.actualBoundingBoxAscent - m0.actualBoundingBoxDescent) / 2); g.fillText('回', -tw / 2 + m0.width + 24, (m1.actualBoundingBoxAscent - m1.actualBoundingBoxDescent) / 2); g.restore();
  const fl = 0.7 * (1 - out3(t, Z.hit, Z.hit + 0.25)); if (fl > 0) fill(`rgba(255,250,244,${fl})`);
}
function bar(t, L, a) {
  if (a <= 0) return; const h = 84, size = 36; g.font = `400 ${size}px ${MONO}`; const w = g.measureText(L.text).width + 110, x = (W - w) / 2, y = 902 + (1 - a) * 10;
  g.save(); g.globalAlpha = a; rr(x, y, w, h, 14); g.fillStyle = 'rgba(10,14,16,.78)'; g.fill(); g.strokeStyle = 'rgba(255,255,255,.15)'; g.lineWidth = 1; rr(x + 0.5, y + 0.5, w - 1, h - 1, 14); g.stroke();
  const n = L.times.filter((v) => v <= t); caret(t, n.at(-1) ?? t, typed(L, t, x + 46, y + h / 2, size), y + h / 2, size); g.restore();
}

// ---- 商店街(一点透視のアーケード) ----
function arcade(t, z0) {
  fill('#06080a'); const f = 900, vx = W / 2 + 26 * Math.sin(t * 0.11), vy = 520, Q = (x, y, z) => [vx + (f * x) / z, vy - (f * y) / z];
  const D = 2.4, HW = 3.1, FL = -1.55, SH = 1.25, TOP = 2.1, AP = 3.2, first = Math.floor((z0 + 0.9) / D), near = 0.7;
  const arch = (z) => Array.from({ length: 13 }, (_, i) => { const u = i / 12; return Q(lerp(-HW, HW, u), TOP + (AP - TOP) * Math.sin(Math.PI * u), z); });
  for (let k = first + 22; k >= first - 1; k--) { // 床を先に敷き、灯りの照り返しが欠けないようにする
    const za = Math.max(near, k * D - z0), zb = (k + 1) * D - z0; if (zb <= near) continue; const d = clamp(1.12 - zb / 44, 0.05, 1);
    face([Q(-HW, FL, za), Q(HW, FL, za), Q(HW, FL, zb), Q(-HW, FL, zb)], rgb([38 * d, 45 * d, 49 * d]));
  }
  for (let k = first + 22; k >= first - 1; k--) {
    const za = Math.max(near, k * D - z0), zb = (k + 1) * D - z0; if (zb <= near) continue; const d = clamp(1.12 - zb / 44, 0.05, 1), F = (r, gg, b, m = 1) => rgb([r * d * m, gg * d * m, b * d * m]);
    const A = arch(za), B = arch(zb); for (let i = 0; i < 12; i++) face([A[i], A[i + 1], B[i + 1], B[i]], F(40 + 16 * Math.sin((Math.PI * i) / 12), 52 + 18 * Math.sin((Math.PI * i) / 12), 60 + 20 * Math.sin((Math.PI * i) / 12)));
    for (const sd of [-1, 1]) {
      const r = rng(k * 131 + (sd > 0 ? 7 : 3)), lit = r() < 0.17, tone = 0.8 + 0.35 * r(), X = sd * HW, q = (y0, y1, z1, z2, x = X) => [Q(x, y0, z1), Q(x, y0, z2), Q(x, y1, z2), Q(x, y1, z1)];
      face(q(FL, TOP, za, zb), F(27, 33, 37)); const z1 = Math.max(near, za + 0.1), z2 = zb - 0.12; if (z2 <= z1) continue;
      face(q(FL, SH - 0.35, z1, z2), lit ? F(196, 160, 108) : F(52 * tone, 60 * tone, 64 * tone));
      if (lit) { face(q(FL, FL + 0.8, z1, z2), F(92, 74, 52)); for (const zz of [lerp(z1, z2, 0.33), lerp(z1, z2, 0.66)]) { g.strokeStyle = F(50, 42, 32); g.lineWidth = 26 / zz; line(Q(X, FL, zz), Q(X, SH - 0.35, zz)); }
        g.save(); g.globalCompositeOperation = 'screen'; const cx = Q(X * 0.72, FL, (z1 + z2) / 2), R = 1500 / ((z1 + z2) / 2), G = g.createRadialGradient(...cx, 0, ...cx, R); G.addColorStop(0, `rgba(150,112,66,${0.34 * d})`); G.addColorStop(1, 'rgba(150,112,66,0)'); g.fillStyle = G; g.fillRect(cx[0] - R, cx[1] - R, 2 * R, 2 * R); g.restore();
      } else { g.strokeStyle = `rgba(6,9,11,${0.6 * d})`; g.lineWidth = Math.max(0.7, 9 / z2); if (z2 < 26) for (let y = FL + 0.14; y < SH - 0.36; y += 0.14) line(Q(X, y, z1), Q(X, y, z2)); }
      face(q(SH - 0.3, SH + 0.25, z1, z2, X * 0.97), F(66 * tone, 74 * tone, 76 * tone)); // 無地の看板
    }
    g.strokeStyle = F(92, 108, 114); g.lineWidth = clamp(60 / zb, 1, 16); g.beginPath(); B.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.stroke(); line(Q(-HW, FL, zb), Q(-HW, TOP, zb)); line(Q(HW, FL, zb), Q(HW, TOP, zb));
  }
  radial(vx, vy, 0, 420, [[0, 'rgba(120,142,150,.3)'], [1, 'rgba(120,142,150,0)']]); haze(t, 0.13, 10); vignette(0.9, 380);
}
function sceneC2(t) {
  const C = TL.c2, S = [C.street, C.church, C.city, C.home, C.back, C.end], i = S.filter((v) => t >= v).length - 1, a = S[i], b = S[i + 1], k = (t - a) / (b - a); g.save();
  if (i === 0) { arcade(t, (t - a) * 0.62); caption('枠の中の、およそ17%', ss(t, C.pct, C.pct + 0.5), W / 2, 960, 44); }
  if (i === 1) { sky(t, 0.3, 0.7); push(1.03 + 0.05 * k); facade(-300, 930, 2520, 5, 84, { roof: 230, gables: 3, lit: 0.12, seed: 71 }); ground(930); }
  if (i === 2) {
    sky(t, 0.6, 0.7); push(1.03 + 0.05 * k); facade(330, 900, 1260, 5, 84, { lit: 0.2, seed: 73, bay: 63 }); g.fillStyle = '#3f4c52'; g.fillRect(300, 462, 1320, 24); facade(820, 480, 280, 1, 90, { lit: 0, seed: 1 }); g.fillStyle = '#3f4c52'; g.fillRect(800, 380, 320, 14);
    g.fillStyle = '#2b363b'; g.fillRect(760, 800, 400, 20); for (const x of [780, 900, 1010, 1130]) g.fillRect(x, 815, 12, 85); ground(900); g.strokeStyle = '#6a7a80'; g.lineWidth = 5; for (const x of [215, 255]) line([x, 900], [x, 420]);
  }
  if (i === 3) {
    sky(t, 0.45, 0.55); push(1.02 + 0.07 * k, 1030, 760); const r = rng(5);
    for (let j = 0; j < 8; j++) { const x = -90 + j * 262, w = 230, f = j === 4 ? 2 : 1 + ((r() * 2) | 0), y = 880 - f * 104; g.fillStyle = '#222b2f'; g.fillRect(x, y, w, f * 104);
      face([[x - 24, y + 6], [x + 34, y - 74], [x + w - 34, y - 74], [x + w + 24, y + 6]], '#11181b'); g.strokeStyle = '#4b5a60'; g.lineWidth = 4; line([x + 34, y - 74], [x + w - 34, y - 74]);
      for (let q = 0; q < f; q++) for (const wx of [34, 134]) { const L = j === 4 && q === 0; g.fillStyle = L ? '#dcb67e' : '#0c1114'; g.fillRect(x + wx, y + 30 + q * 104, 62, 48); g.fillStyle = '#29343a'; g.fillRect(x + wx + 30, y + 30 + q * 104, 3, 48); }
      if (j === 4) { const G = g.createRadialGradient(x + 115, y + 54, 0, x + 115, y + 54, 260); G.addColorStop(0, 'rgba(220,178,116,.3)'); G.addColorStop(1, 'rgba(220,178,116,0)'); g.fillStyle = G; g.fillRect(x - 150, y - 210, 530, 530); } }
    ground(880);
  }
  if (i === 4) { arcade(t, 9 + (t - a) * 0.55); bar(t, C.log, ss(t, a, a + 0.35)); }
  g.restore(); if (i > 0 && i < 4) vignette(0.86); edge(t, a, b, i ? 0.12 : 0.5, i === 4 ? 0.3 : 0.06);
}
function sceneEnd(t) {
  if (t < TL.SPEECH_END) { const a = TL.c2.end, k = (t - a) / (TL.SPEECH_END - a); aerial(t, { camX: lerp(1.2, 0, k), camY: lerp(28, 35, k), h: lerp(20, 26, k), pitch: 0.58, cy: 500, draw: 1, lineA: 0.35, plots: 1.2, built: 1, lamp: 0.7 }); edge(t, a, TL.SPEECH_END, 0.35, 1.3); return; }
  fill('#000'); const a = ss(t, ...TL.title);
  if (a > 0) { g.globalAlpha = 0.9 * a; g.font = `500 32px ${SERIF}`; g.letterSpacing = '18px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e9e7e1'; g.fillText('構造PRESS', W / 2 + 9, H / 2); g.letterSpacing = '0px'; g.globalAlpha = 1; }
}

window.renderFrame = (t) => {
  const f = Math.round(t * FPS); t = f / FPS + 1e-9; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.setLineDash([]);
  const [fn, gr] = t < TL.a.end ? [sceneA, 0.085] : t < TL.c1.end ? [sceneC1, 0.085] : t < TL.b.end ? [sceneB, 0.03] : t < TL.zero.gone ? [sceneZero, 0.05] : t < TL.c2.end ? [sceneC2, 0.085] : [sceneEnd, t < TL.SPEECH_END ? 0.085 * (1 - ss(t, TL.SPEECH_END - 1.3, TL.SPEECH_END)) : 0];
  fn(t); if (gr > 0) grain(f, gr);
};
window.framePNG = (f) => { window.renderFrame(f / FPS); return cv.toDataURL('image/png').slice(22); };
window.ready = Promise.all(FONTS.map(async ([n, weight, b]) => { const ff = new FontFace(n, Uint8Array.from(atob(b), (c) => c.charCodeAt(0)), { weight }); document.fonts.add(await ff.load()); })).then(() => { window.renderFrame(0); return true; });
