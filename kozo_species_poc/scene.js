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
const line = (a, b) => { g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); };

// ---- 回廊: 一辺17・周長68。1棟 = 1単位 ----
const R = 8.5;
function ringPt(u, off = 0) {
  u = ((u % 68) + 68) % 68; const r = R + off, k = Math.floor(u / 17); let v = ((u % 17) / 17) * 2 - 1;
  if (Math.abs(v) < 0.999) v *= R / r; // 角だけ留め継ぎ、途中の区切りは直角
  return [[-v * r, r], [-r, -v * r], [v * r, -r], [r, v * r]][k];
}

function blueprint(t, { s, built, stop, dim }) {
  radial(W / 2, H / 2, 0, 1150, [[0, '#161c20'], [0.6, '#0e1316'], [1, '#07090b']]);
  const c = cam({ yaw: Math.PI / 4, pitch: 0.545, s, fx: 0, fy: 0, ox: W / 2, oy: H / 2 });
  g.lineWidth = 1;
  for (let i = -32; i <= 32; i++) {
    g.strokeStyle = `rgba(150,176,184,${i % 4 ? 0.12 : 0.26})`;
    line(P(c, i, -32), P(c, i, 32)); line(P(c, -32, i), P(c, 32, i));
  }
  // 計画線(点線)
  g.setLineDash([7, 8]); g.strokeStyle = 'rgba(170,192,198,.34)'; g.lineWidth = 1.3;
  for (const o of [-0.4, 0.4]) { poly([0, 17, 34, 51].map((u) => P(c, ...ringPt(u, o)))); g.stroke(); }
  g.setLineDash([]);
  // 実際に建った分
  const cells = [];
  for (let k = 0; k < built; k++) cells.push([k, Math.min(k + 1, built)]);
  const Z = 0.62;
  cells.reverse().forEach(([a, b]) => {
    // 角のセルは終端が次の辺に移るので直前で止める
    const e = b % 17 === 0 ? b - 1e-6 : b;
    const q = (z) => [ringPt(a, 0.4), ringPt(e, 0.4), ringPt(e, -0.4), ringPt(a, -0.4)].map((p) => P(c, p[0], p[1], z));
    const lo = q(0), hi = q(Z);
    g.lineWidth = 1.4; g.strokeStyle = 'rgba(196,216,210,.62)';
    // 手前に見える面だけ: 下辺側は外壁、奥側の辺は内壁
    const side = a < 17 ? [0, 1] : [3, 2];
    g.fillStyle = 'rgba(70,96,90,.62)'; poly([lo[side[0]], lo[side[1]], hi[side[1]], hi[side[0]]]); g.fill(); g.stroke();
    g.fillStyle = 'rgba(122,156,146,.5)'; poly(hi); g.fill(); g.stroke();
  });
  // 止まった先端
  if (stop > 0) {
    const p = P(c, ...ringPt(built), Z / 2), pulse = 0.55 + 0.45 * Math.cos((t - 13.4) * 3.2);
    const G = g.createRadialGradient(...p, 0, ...p, 34);
    G.addColorStop(0, `rgba(178,44,52,${0.6 * stop * pulse})`); G.addColorStop(1, 'rgba(178,44,52,0)');
    g.fillStyle = G; g.fillRect(p[0] - 34, p[1] - 34, 68, 68);
    g.fillStyle = `rgba(206,62,68,${stop})`; g.beginPath(); g.arc(...p, 4.5, 0, 7); g.fill();
  }
  radial(W / 2, H / 2, 420, 1180, [[0, 'rgba(4,6,8,0)'], [1, 'rgba(4,6,8,.86)']]);
  if (dim) fill(`rgba(6,8,10,${dim})`);
}

function rr(x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function winFrame(x, y, w, h, year, a, shadow) {
  g.save(); g.globalAlpha *= a;
  if (shadow) { g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 60; g.shadowOffsetY = 22; rr(x, y, w, h, 14); g.fillStyle = 'rgba(8,11,13,.5)'; g.fill(); g.restore(); }
  rr(x, y, w, h, 14); g.fillStyle = 'rgba(8,11,13,.56)'; g.fill();
  g.save(); g.clip(); g.fillStyle = 'rgba(255,255,255,.065)'; g.fillRect(x, y, w, 46); g.restore();
  g.strokeStyle = 'rgba(255,255,255,.13)'; g.lineWidth = 1; rr(x + 0.5, y + 0.5, w - 1, h - 1, 14); g.stroke();
  ['#e2605a', '#dfae45', '#58b45c'].forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.arc(x + 26 + i * 22, y + 23, 6.5, 0, 7); g.fill(); });
  g.font = `400 20px ${MONO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(214,222,224,.72)';
  g.fillText(`archive_log — phase ${year}`, x + w / 2, y + 24);
  g.restore();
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

function part1(t) {
  const ph = TL.phases, built = 1.5 + 0.8 * ss(t, 1, 9.5) + 8.7 * ss(t, ph[1].t, 11.7) + 15 * out3(t, ph[2].t, 13.4);
  blueprint(t, { s: lerp(61, 69, t / 14), built, stop: ss(t, 13.2, 13.6), dim: 0 });
  const w = 1080, h = 388, x = (W - w) / 2, y = (H - h) / 2 + 6, a = ss(t, TL.console.in, 1.0);
  const cur = ph.filter((p) => t >= p.t).length - 1, k = cur ? out3(t, ph[cur].t, ph[cur].t + 0.35) : 1;
  g.save(); g.globalAlpha = a; g.translate(0, (1 - a) * 12);
  for (let i = 0; i < cur; i++) { // 背後へ送られた過去のウィンドウ
    const d = cur - i - 1 + k;
    winFrame(x + 22 * d, y - 48 * d, w - 44 * d, h, ph[i].y, 0.62 ** d, false);
  }
  g.translate(0, (1 - k) * 20); g.globalAlpha = a * (cur ? 0.25 + 0.75 * k : 1);
  winFrame(x, y, w, h, ph[cur].y, 1, true);
  const Ls = TL.console.lines, base = g.globalAlpha; let cx = x + 66, cy = y + 130, last = 0;
  Ls.forEach((L, i) => {
    if (t < L.times[0]) return;
    const yy = y + 130 + i * 82;
    if (i === 2) g.globalAlpha = base * (1 - 0.72 * (ss(t, ph[1].t, ph[1].t + 0.2) - ss(t, ph[2].t, ph[2].t + 0.3)));
    cx = typed(L, t, x + 66, yy, 38); cy = yy; last = L.times.filter((v) => v <= t).at(-1);
  });
  g.globalAlpha = base; caret(t, last, cx, cy, 38);
  g.restore();
}

function part2(t) {
  const F = TL.flash; fill('#000'); if (t < F.hit) return;
  const life = 1 - ss(t, F.holdEnd, F.gone), late = 1 - ss(t, 16.2, 17.6);
  radial(W / 2, H / 2, 0, 1100, [[0, rgb([26, 28, 31], late)], [1, rgb([7, 8, 10], late)]]);
  const bh = H * out3(t, F.hit, F.hit + 0.25);
  g.fillStyle = `rgba(122,17,28,${late})`; g.fillRect(0, (H - bh) / 2, 24, bh); g.fillRect(W - 24, (H - bh) / 2, 24, bh);
  const z = 1 + 0.07 * (1 - out3(t, F.hit, F.hit + 0.35)) + 0.012 * (t - F.hit);
  g.save(); g.globalAlpha = life; g.translate(W / 2, H / 2); g.scale(z, z);
  g.font = `900 420px ${SERIF}`; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = '#f3f1ec';
  for (const [ch, x] of [['未', -235], ['完', 235]]) {
    const m = g.measureText(ch); g.fillText(ch, x, (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
  }
  g.restore();
  const fl = 0.75 * (1 - out3(t, F.hit, F.hit + 0.3)); if (fl > 0) fill(`rgba(255,250,244,${fl})`);
}

// ---- パート3: 建築ブロック ----
const GREEN = { wall: [92, 153, 118], side: [70, 126, 95], roof: [44, 98, 71], roofL: [62, 121, 89] };
function building(c, x, y, a, rise, det) {
  const b = 0.37, e = 0.43, h = 0.4 * rise, rh = 0.24 * rise, rg = 0.17;
  g.save(); g.globalAlpha = a;
  for (let i = 0; i < 4; i++) { const m = 0.4 + i * 0.035; g.fillStyle = 'rgba(40,52,56,.075)'; poly([[-m, -m], [m + 0.05, -m], [m + 0.05, m + 0.05], [-m, m + 0.05]].map((p) => P(c, x + p[0], y + p[1]))); g.fill(); }
  const wall = (p, q, col) => {
    const at = (u, v) => P(c, x + lerp(p[0], q[0], u), y + lerp(p[1], q[1], u), v * h);
    poly([at(0, 0), at(1, 0), at(1, 1), at(0, 1)]); g.fillStyle = rgb(col); g.fill();
    if (det > 0.01) {
      for (let r = 0; r < 5; r++) for (let k = 0; k < 9; k++) {
        const u = 0.06 + k * 0.1, v = 0.1 + r * 0.165;
        poly([at(u, v), at(u + 0.066, v), at(u + 0.066, v + 0.095), at(u, v + 0.095)]);
        g.fillStyle = `rgba(232,240,228,${0.72 * det})`; g.fill();
      }
    }
  };
  if (c.sy_ > 0.01) wall([b, b], [b, -b], GREEN.side);
  wall([-b, b], [b, b], GREEN.wall);
  // 寄棟屋根。棟はx方向
  const E = [[-e, -e], [e, -e], [e, e], [-e, e]].map((p) => P(c, x + p[0], y + p[1], h));
  const r0 = P(c, x - rg, y, h + rh), r1 = P(c, x + rg, y, h + rh);
  const face = (pts, col) => { poly(pts); g.fillStyle = g.strokeStyle = rgb(col); g.lineWidth = 0.6; g.fill(); g.stroke(); };
  face([E[0], E[1], r1, r0], mix(GREEN.roof, [20, 60, 42], 0.3)); face([E[3], E[0], r0], mix(GREEN.roofL, GREEN.wall, 0.5));
  face([E[1], E[2], r1], GREEN.roof); face([E[2], E[3], r0, r1], GREEN.roofL);
  if (det > 0.01) {
    g.strokeStyle = `rgba(24,62,44,${0.28 * det})`; g.lineWidth = Math.max(0.6, c.s * 0.003);
    const L = (A, B, u) => [lerp(A[0], B[0], u), lerp(A[1], B[1], u)];
    for (let i = 1; i < 22; i++) line(L(E[3], E[2], i / 22), L(r0, r1, i / 22));
    for (let i = 1; i < 12; i++) line(L(E[2], E[1], i / 12), r1);
  }
  g.restore();
}
// 棟の並び順: 手前中央(9,17)から左へ、時計回り
const CELLS = Array.from({ length: 68 }, (_, i) => { const p = ringPt(8 + i); return p.map((v) => Math.round((v + 8.5)) - 8.5); });
function part3(t) {
  const D = TL.data;
  radial(W / 2, H * 0.56, 0, 1180, [[0, '#eceeee'], [0.45, '#dadedf'], [0.8, '#aab2b7'], [1, '#89939a']]);
  const k = ease(clamp((t - D.zoom[0]) / (D.zoom[1] - D.zoom[0]))), s0 = 690 * (1 + 0.012 * (t - 18)), s1 = 48 * (1 - 0.0022 * Math.max(0, t - 21.3));
  const s = Math.exp(lerp(Math.log(s0), Math.log(s1), k)), f = (1 / s - 1 / s0) / (1 / s1 - 1 / s0);
  const [bx, by] = CELLS[0], c = cam({ yaw: lerp(0.6, 0, ss(k, 0, 1)), pitch: lerp(0.5, 1.02, ss(k, 0, 1)), s, fx: bx * (1 - f), fy: by * (1 - f), ox: W / 2, oy: lerp(690, 632, k) });
  const det = ss(s, 70, 230), N = TL.BUILT;
  const litAt = (i) => (i === 0 ? -1 : lerp(D.light[0], D.light[1], (i - 1) / (N - 2)));
  // 未完の計画: 薄い点線
  const settle = ss(t, D.light[0], D.light[1]);
  g.lineWidth = clamp(s * 0.028, 1.4, 5); g.setLineDash([Math.max(4, s * 0.1), Math.max(3.6, s * 0.085)]); g.lineCap = 'butt';
  CELLS.forEach(([x, y], i) => {
    const on = i < N ? ss(t, litAt(i), litAt(i) + 0.6) : 0, show = ss(t, 19.5 + Math.min(i, 68 - i) * 0.07, 20.2 + Math.min(i, 68 - i) * 0.07);
    // 見出しの帯に入る間は点線を消して文字と重ねない
    const a = 0.72 * show * (1 - on) * (1 - 0.18 * settle) * ss(P(c, x, y)[1], 200, 262); if (a < 0.004) return;
    g.strokeStyle = `rgba(66,80,88,${a})`;
    poly([[-0.37, -0.37], [0.37, -0.37], [0.37, 0.37], [-0.37, 0.37]].map((p) => P(c, x + p[0], y + p[1]))); g.stroke();
  });
  g.setLineDash([]);
  CELLS.slice(0, N).map((p, i) => ({ p, i, d: p[0] * c.sy_ + p[1] * c.cy_ })).sort((a, b) => a.d - b.d).forEach(({ p, i }) => {
    const on = i === 0 ? 1 : ss(t, litAt(i), litAt(i) + 0.6); if (on <= 0) return;
    const glow = i === 0 ? 0 : on * (1 - ss(t, litAt(i) + 0.4, litAt(i) + 1.6));
    if (glow > 0.01) { const q = P(c, p[0], p[1], 0.2), r = s * 1.15, G = g.createRadialGradient(...q, 0, ...q, r); G.addColorStop(0, `rgba(120,206,156,${0.6 * glow})`); G.addColorStop(1, 'rgba(120,206,156,0)'); g.fillStyle = G; g.fillRect(q[0] - r, q[1] - r, 2 * r, 2 * r); }
    building(c, p[0], p[1], on, 0.55 + 0.45 * on, det);
  });
  // 見出し1行
  const say = (str, a) => { if (a <= 0) return; g.globalAlpha = a; g.font = `500 58px ${SERIF}`; g.letterSpacing = '3px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#20282d'; g.fillText(str, W / 2 + 1.5, 138); g.letterSpacing = '0px'; g.globalAlpha = 1; };
  say('計画された建物は、全部で68棟。', ss(t, 18.3, 19.0) * (1 - ss(t, 23.7, 24.0)));
  say('しかし70年経った今も、建っているのは26棟。', ss(t, 24.0, 24.6));
  const blk = Math.max(1 - ss(t, 18.0, 18.6), ss(t, 33.6, 34.0)); if (blk > 0) fill(`rgba(0,0,0,${blk})`);
}

function part4(t) {
  if (t < TL.logOut[1]) {
    blueprint(t, { s: lerp(66, 62, (t - 34) / 6), built: TL.BUILT, stop: 1, dim: 0.42 });
    const a = ss(t, TL.logIn, TL.logIn + 0.45), h = 84, size = 36;
    g.font = `400 ${size}px ${MONO}`; const tw = g.measureText(TL.log.text).width, w = tw + 110, x = (W - w) / 2, y = 902 + (1 - a) * 10;
    g.globalAlpha = a; rr(x, y, w, h, 14); g.fillStyle = 'rgba(12,16,18,.74)'; g.fill();
    g.strokeStyle = 'rgba(255,255,255,.14)'; g.lineWidth = 1; rr(x + 0.5, y + 0.5, w - 1, h - 1, 14); g.stroke();
    const cx = typed(TL.log, t, x + 46, y + h / 2, size);
    caret(t, TL.log.times.filter((v) => v <= t).at(-1) ?? 35, cx, y + h / 2, size); g.globalAlpha = 1;
    const blk = Math.max(1 - ss(t, 34, 34.8), ss(t, ...TL.logOut)); if (blk > 0) fill(`rgba(0,0,0,${blk})`);
    return;
  }
  fill('#000');
  const a = ss(t, ...TL.title);
  if (a > 0) { g.globalAlpha = 0.88 * a; g.font = `500 30px ${SERIF}`; g.letterSpacing = '17px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e9e7e1'; g.fillText('構造PRESS', W / 2 + 8.5, H / 2); g.letterSpacing = '0px'; g.globalAlpha = 1; }
}

window.renderFrame = (t) => {
  const f = Math.round(t * FPS); t = f / FPS;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.setLineDash([]);
  if (t < 14) part1(t); else if (t < 18) part2(t); else if (t < 34) part3(t); else part4(t);
  if (t < 14) fill(`rgba(0,0,0,${1 - ss(t, 0, 0.7)})`);
  grain(f, t < 14 ? 0.1 : t < 18 ? (t < TL.flash.hit ? 0 : 0.09 * (1 - ss(t, 16.2, 17.6))) : t < 34 ? 0.035 : t < 40 ? 0.1 * (1 - ss(t, ...TL.logOut)) : 0);
};
window.framePNG = (f) => { window.renderFrame(f / FPS); return cv.toDataURL('image/png').slice(22); };
window.ready = Promise.all(FONTS.map(async ([n, weight, b]) => {
  const ff = new FontFace(n, Uint8Array.from(atob(b), (c) => c.charCodeAt(0)), { weight }); document.fonts.add(await ff.load());
})).then(() => { window.renderFrame(0); return true; });
