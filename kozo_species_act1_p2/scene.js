// ---- Part 2 専用の部品 ----
const header = (str, a, y = 138, size = 58) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.font = `500 ${size}px ${SERIF}`; g.letterSpacing = '3px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#20282d'; g.fillText(str, W / 2 + 1.5, y); g.restore(); };
const gray = () => radial(W / 2, H * 0.56, 0, 1180, [[0, '#eceeee'], [0.45, '#dadedf'], [0.8, '#aab2b7'], [1, '#89939a']]);
const show = (t, a, b, f = 0.4) => ss(t, a, a + f) * (1 - ss(t, b - 0.25, b));
// 古い記録フィルム風: 褪せた暖色・ゲートの揺れ・縦傷・明滅
function archival(t, a = 1) {
  const n = Math.floor(t * 12), r = rng(n * 313 + 7);
  g.save(); g.globalCompositeOperation = 'color'; g.globalAlpha = 0.4 * a; fill('#7d6c52'); g.restore();
  fill(`rgba(255,236,200,${0.018 * a * r()})`);
  for (let i = 0; i < 2; i++) if (r() < 0.45) { g.fillStyle = `rgba(230,214,184,${0.09 * a})`; g.fillRect(r() * W, 0, 1.5, H); }
  for (let i = 0; i < 4; i++) { g.fillStyle = `rgba(12,10,8,${0.4 * a})`; g.beginPath(); g.arc(r() * W, r() * H, 1 + 2.5 * r(), 0, 7); g.fill(); }
}
const weave = (t) => { const r = rng(Math.floor(t * 12) * 97 + 3); g.translate((r() - 0.5) * 2.4, (r() - 0.5) * 2.4); };
// 人影。h=身長, ph=歩行位相, dir=向き, lean=前傾
function person(x, y, h, ph, dir = 1, o = {}) {
  const c = o.c || '#0b0f11', L = (a, b, w) => { g.lineWidth = w * h; g.beginPath(); g.moveTo(x + a[0] * h * dir, y - a[1] * h); g.lineTo(x + b[0] * h * dir, y - b[1] * h); g.stroke(); };
  g.strokeStyle = g.fillStyle = c; g.lineCap = 'round'; const s = Math.sin(ph) * (o.still ? 0 : 0.17), ln = o.lean ?? 0.06, hip = [0, 0.47], sh = [ln, 0.8];
  L(hip, [s * 0.55 + 0.02, 0.25], 0.1); L([s * 0.55 + 0.02, 0.25], [s, 0.02], 0.08); L(hip, [-s * 0.55 + 0.02, 0.25], 0.1); L([-s * 0.55 + 0.02, 0.25], [-s, 0.02], 0.08);
  L(hip, sh, 0.19); if (o.arm !== false) { const e = o.arm || [ln + 0.1 - s * 0.5, 0.52]; L([ln, 0.78], e, 0.065); }
  g.beginPath(); g.arc(x + (ln + 0.02) * h * dir, y - 0.915 * h, 0.075 * h, 0, 7); g.fill();
  if (o.hat) { const hx = x + (ln + 0.02) * h * dir, hy = y - 0.95 * h; face([[hx - 0.14 * h, hy + 0.01 * h], [hx, hy - 0.09 * h], [hx + 0.14 * h, hy + 0.01 * h]], c); }
  g.lineCap = 'butt';
}
function carriers(x, y, h, ph, dir, o) { // もっこを担ぐ二人
  const d = 0.62 * h; person(x - d, y, h, ph, dir, { ...o, arm: [0.12, 0.84] }); person(x + d, y, h, ph + 2.2, dir, { ...o, arm: [0.12, 0.84] });
  g.strokeStyle = o.c || '#0b0f11'; g.lineWidth = 0.035 * h; const b = Math.sin(ph * 2) * 0.012 * h; line([x - d * 1.35, y - 0.84 * h + b], [x + d * 1.5, y - 0.84 * h - b]); g.lineWidth = 0.018 * h; line([x + 4, y - 0.84 * h], [x - 0.2 * h, y - 0.4 * h]); line([x + 4, y - 0.84 * h], [x + 0.24 * h, y - 0.4 * h]);
  g.beginPath(); g.ellipse(x + 0.02 * h, y - 0.38 * h, 0.27 * h, 0.13 * h, 0, 0, 7); g.fillStyle = o.c || '#0b0f11'; g.fill();
}
function dawn(t) {
  fill(lin(0, 0, 0, H, [[0, '#141a1d'], [0.45, '#343c3e'], [0.72, '#5d6160'], [1, '#23282a']])); radial(W * 0.66, H * 0.6, 0, 800, [[0, 'rgba(206,196,172,.42)'], [1, 'rgba(206,196,172,0)']]); haze(t, 0.24, 18);
  g.fillStyle = '#343b3d'; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += 24) g.lineTo(x, 640 - 60 * Math.sin(x / 300 + 2) - 34 * Math.sin(x / 127)); g.lineTo(W, H); g.fill();
}
function site(x, base, w, floors, fh, prog) { // 建設中の躯体と丸太足場
  const n = Math.round(w / 92), bw = w / n, up = floors * prog;
  g.fillStyle = '#1a2022'; for (let f = 0; f < Math.ceil(up); f++) { const k = clamp(up - f), y = base - f * fh; for (let i = 0; i <= n; i++) g.fillRect(x + i * bw - 7, y - fh * k, 14, fh * k); if (k >= 1) g.fillRect(x - 12, y - fh - 6, w + 24, 13); if (f < up - 1.6) { g.fillStyle = '#22292b'; g.fillRect(x, y - fh, w, fh); g.fillStyle = '#111618'; for (let i = 0; i < n; i++) g.fillRect(x + i * bw + 24, y - fh + 20, bw - 48, fh - 38); g.fillStyle = '#1a2022'; } }
  const top = base - Math.min(floors, Math.ceil(up) + 1) * fh; g.strokeStyle = '#0f1416'; g.lineWidth = 4; for (let i = 0; i <= n * 1.4; i++) { const px = x - 30 + (i * (w + 60)) / (n * 1.4); line([px, base], [px + 3, top - 18 - 12 * Math.sin(i * 5)]); }
  for (let y = base - fh * 0.6; y > top; y -= fh * 0.72) line([x - 44, y], [x + w + 44, y + 4]); g.lineWidth = 2.4; for (let i = 0; i < 5; i++) line([x + (i * w) / 5, base], [x + ((i + 1) * w) / 5, top]);
}
function crane(x, base, h, a) { g.strokeStyle = '#111618'; g.lineWidth = 9; line([x, base], [x, base - h]); const e = [x + Math.cos(a) * h * 0.95, base - h * 0.35 - Math.sin(a) * h * 0.95]; g.lineWidth = 7; line([x, base - h * 0.35], e); g.lineWidth = 2; line([x, base - h], e); line(e, [e[0], e[1] + h * 0.42]); g.fillStyle = '#111618'; g.fillRect(e[0] - 24, e[1] + h * 0.42, 48, 20); }

// 1) 2026 → 1953: Part 1 のタイトルを引き継いで巻き戻す
const countAt = (y) => { let n = 0; for (const b of BUILT) n += clamp(y - b.year + 1); return n; };
function sRewind(t) {
  const R = TL.rewind, k = clamp((t - R.run[0]) / (R.run[1] - R.run[0])), yr = 2026 - 73 * (k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2), e = t / R.end;
  aerial(t, { camX: lerp(0.4, -0.6, e), camY: lerp(35, 31, e), h: lerp(26, 23, e), pitch: 0.58, cy: 520, draw: 1, lineA: 0.45 * ss(yr, 1953.2, 1956), plots: 0, built: 1, count: countAt(yr), lamp: lerp(0.32, 0.8, clamp((yr - 1953) / 60)) });
  radial(W / 2, 500, 0, 620, [[0, 'rgba(4,6,8,.62)'], [1, 'rgba(4,6,8,0)']]);
  const a = ss(t, 0.7, 1.2), y0 = Math.round(yr); g.save(); g.globalAlpha = a; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#f0efea'; g.font = `500 210px ${SERIF}`; g.letterSpacing = '6px'; g.fillText(String(y0), W / 2 + 3, 500); g.restore(); caption('4月、奈良。', ss(t, R.april, R.april + 0.3), W / 2, 665, 46);
  const b = 1 - ss(t, 0.35, 1.3); if (b > 0) fill(`rgba(0,0,0,${b})`);
  const ti = 1 - ss(t, ...R.fade); if (ti > 0) { g.globalAlpha = 0.9 * ti; g.font = `500 32px ${SERIF}`; g.letterSpacing = '18px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e9e7e1'; g.fillText('構造PRESS', W / 2 + 9, H / 2); g.letterSpacing = '0px'; g.globalAlpha = 1; }
  edge(t, -1, R.end, 0.01, 0.15);
}

// 2) 設計図: 線が引かれ、寸法が入り、68棟すべてが立ち上がる
const INK = { wall: [104, 132, 130], side: [74, 98, 98], roof: [58, 80, 82], roofL: [86, 112, 112] };
function onPlan(c, str, x, y, size, a, along = 0) { // 図面の上に寝かせた文字
  if (a <= 0) return; const o = P(c, x, y), u = P(c, x + (along ? 0 : 1), y - (along ? 1 : 0)), v = P(c, x + (along ? 1 : 0), y + (along ? 0 : 1)), s = c.s;
  g.save(); g.globalAlpha = a; g.transform((u[0] - o[0]) / s, (u[1] - o[1]) / s, (v[0] - o[0]) / s, (v[1] - o[1]) / s, o[0], o[1]); g.font = `400 ${size * s}px ${MONO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e4ece8'; g.fillText(str, 0, 0); g.restore();
}
function sPlan(t) {
  const D = TL.plan, k = ss(t, D.start, D.side + 1), m = (t - D.start) / (D.end - D.start);
  radial(W / 2, H / 2, 0, 1150, [[0, '#1b272d'], [0.6, '#111a1f'], [1, '#080c0f']]);
  const c = cam({ yaw: lerp(0.98, 0.62, m), pitch: lerp(0.95, 0.66, ss(t, D.side, D.rise[1])), s: lerp(94, 46, k) * (1 - 0.06 * m), fx: lerp(6, 0, k), fy: lerp(6, 0, k), ox: W / 2, oy: lerp(520, 555, k) });
  // 紙と方眼
  face([[-17, -14], [17, -14], [17, 14], [-17, 14]].map((p) => P(c, ...p)), 'rgba(46,70,80,.36)'); g.lineWidth = 1;
  for (let i = -17; i <= 17; i++) { g.strokeStyle = `rgba(160,190,200,${i % 5 ? 0.07 : 0.17})`; line(P(c, i, -14), P(c, i, 14)); if (Math.abs(i) <= 14) line(P(c, -17, i), P(c, 17, i)); }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); concrete(t, 0.4); g.restore();
  const C = [[9.5, 9.5], [-9.5, 9.5], [-9.5, -9.5], [9.5, -9.5], [9.5, 9.5]], trace = (u, lw, col) => { g.lineWidth = lw; g.strokeStyle = col; g.beginPath(); g.moveTo(...P(c, ...C[0])); for (let i = 0; i < 4; i++) { const q = clamp(u * 4 - i); if (q > 0) g.lineTo(...P(c, lerp(C[i][0], C[i + 1][0], q), lerp(C[i][1], C[i + 1][1], q))); } g.stroke(); };
  const sq = ss(t, ...D.square); if (sq > 0) { trace(sq, 9, 'rgba(206,226,218,.1)'); trace(sq, 2.4, 'rgba(214,230,224,.9)'); }
  const sd = ss(t, D.side, D.side + 0.9); if (sd > 0) { g.strokeStyle = `rgba(214,230,224,${0.6 * sd})`; g.lineWidth = 1.6; line(P(c, -9.5 * sd, 11), P(c, 9.5 * sd, 11)); for (const e of [-9.5, 9.5]) line(P(c, e * sd, 10.6), P(c, e * sd, 11.4)); onPlan(c, '一辺 872m', 0, 12.4, 1.25, ss(t, D.side + 0.4, D.side + 1)); }
  const pe = clamp((t - D.perim[0]) / (D.perim[1] - D.perim[0])), pf = 1 - ss(t, D.rise[0] + 1, D.rise[0] + 2.4); if (pe > 0 && pf > 0) { trace(pe, 16, `rgba(150,214,182,${0.16 * pf})`); trace(pe, 5, `rgba(170,226,196,${0.95 * pf})`); onPlan(c, '外周 3.5km', 0, 0, 2.1, ss(t, D.perim[0] + 0.5, D.perim[0] + 1.1) * pf); }
  const keep = GREEN; GREEN = INK; const ro = clamp((t - D.rise[0]) / (D.rise[1] - D.rise[0]));
  g.lineWidth = 1.2; const plots = ss(t, D.rise[0] - 1.4, D.rise[0] - 0.2);
  if (plots > 0) PLAN.forEach(({ p: [x, y] }) => { g.strokeStyle = `rgba(196,216,208,${0.5 * plots})`; poly([[-0.4, -0.4], [0.4, -0.4], [0.4, 0.4], [-0.4, 0.4]].map((q) => P(c, x + q[0], y + q[1]))); g.stroke(); });
  if (ro > 0) PLAN.map((b, i) => ({ ...b, u: clamp(ro * 1.25 - (i / 68) * 1.0, 0, 0.25) * 4, d: b.p[0] * c.sy_ + b.p[1] * c.cy_ })).filter((b) => b.u > 0).sort((a, b) => a.d - b.d).forEach((b) => building(c, b.p[0], b.p[1], b.ns, Math.min(1, b.u * 2), 0.15 + 1.35 * ss(b.u, 0, 1), 0));
  GREEN = keep; vignette(0.86, 480);
  caption('天理教の最高指導者が発表した、', show(t, D.start + 0.45, D.log.times[0] - 0.1), W / 2, H / 2, 56);
  bar(t, D.log, show(t, D.log.times[0] - 0.4, D.side + 0.5)); header2('「おやさとやかた」構想', ss(t, D.name, D.name + 0.4));
  edge(t, D.start, D.end, 0.3, 0.15);
}
const header2 = (str, a) => { if (a <= 0) return; radial(W / 2, 555, 0, 560, [[0, `rgba(5,8,10,${0.66 * a})`], [1, 'rgba(5,8,10,0)']]); caption(str, a, W / 2, 555, 66); };

// 3) 着工とひのきしん(記録映像風)
function sWork(t) {
  const D = TL.work, k = (t - D.start) / (D.end - D.start); g.save(); weave(t); push(1.03 + 0.05 * k, W * 0.55, 560); dawn(t);
  site(980, 640, 760, 6, 74, 0.32 + 0.6 * k); crane(850, 640, 430, 0.75 + 0.18 * Math.sin(t * 0.35)); site(150, 640, 420, 4, 62, 0.3 + 0.5 * k);
  g.fillStyle = '#0f1315'; g.beginPath(); g.moveTo(-60, H); for (let x = -60; x <= W + 60; x += 30) g.lineTo(x, 636 + 8 * Math.sin(x / 90)); g.lineTo(W + 60, H); g.fill();
  const crowd = ss(t, D.lines[2].times[0] - 0.3, D.lines[2].times[0] + 1.2);
  for (let i = 0; i < 26; i++) { const r = rng(i * 71 + 5), sp = 34 + 8 * r(), x = ((i * 173 + (t - D.start) * sp + 400) % (W + 400)) - 200, late = i % 3 !== 0; if (late && crowd <= 0) continue; g.globalAlpha = late ? crowd : 1; const h = 88 + 18 * r(), y = 652 + 26 * r(), o = { c: '#07090a', hat: r() < 0.5 }; (i % 4 === 1 ? carriers : person)(x, y, h, t * 5.2 + i * 1.7, 1, o); g.globalAlpha = 1; }
  g.restore(); archival(t); vignette(0.82, 470);
  const a = ss(t, D.start + 0.05, D.start + 0.45), w = 1080, h = 330; g.save(); g.globalAlpha = a; winFrame((W - w) / 2, 706, w, h, 'field_record — hinokishin'); typeLines(t, D.lines, (W - w) / 2 + 62, 706 + 108, 74, 37, D.start + 0.4); g.restore();
  edge(t, D.start, D.end, 0.25, 0.1);
}
function sDay(t) {
  const a = TL.day, b = TL.night, k = (t - a) / (b - a); g.save(); weave(t); push(1.04 + 0.04 * k, W / 2, 800); dawn(t); site(300, 830, 1400, 7, 92, 0.62 + 0.05 * k); g.fillStyle = '#0d1113'; g.fillRect(-60, 826, W + 120, 400);
  for (let i = 0; i < 7; i++) person(420 + i * 200, 830 - 92 * [1, 2, 3, 2, 4, 1, 3][i], 78, 0, i % 2 ? 1 : -1, { still: 1, lean: 0.1, arm: [0.26, 0.62 + 0.14 * Math.sin(t * 5 + i * 2)], hat: i % 3 === 0 });
  for (let i = 0; i < 5; i++) (i % 2 ? person : carriers)(((i * 470 + (t - a) * 70) % 2400) - 200, 905 + (i % 3) * 16, 225, t * 5 + i * 2, 1, { c: '#06080a', hat: i % 2 === 0 });
  g.restore(); archival(t); vignette(0.84); caption('昼は、建築と修繕。', ss(t, a + 0.2, a + 0.6), W / 2, 1010, 44); edge(t, a, b, 0.12, 0.08);
}
function sNight(t) {
  const a = TL.night, b = TL.nightEnd, k = (t - a) / (b - a); g.save(); weave(t); push(1.02 + 0.04 * k, W / 2, 560); fill('#0d1012');
  const F = (z) => { const s = 1 / z; return [W / 2 - 1150 * s, 470 - 560 * s, W / 2 + 1150 * s, 470 + 620 * s]; }, n = F(1), f = F(2.6);
  face([[f[0], f[3]], [f[2], f[3]], [n[2], n[3]], [n[0], n[3]]], '#2a2620'); face([[f[0], f[1]], [f[2], f[1]], [n[2], n[1]], [n[0], n[1]]], '#15171a'); face([[n[0], n[1]], [f[0], f[1]], [f[0], f[3]], [n[0], n[3]]], '#1c1e1f'); face([[n[2], n[1]], [f[2], f[1]], [f[2], f[3]], [n[2], n[3]]], '#1c1e1f'); g.fillStyle = '#33302a'; g.fillRect(f[0], f[1], f[2] - f[0], f[3] - f[1]);
  g.strokeStyle = '#1a1916'; g.lineWidth = 6; for (let i = 0; i <= 8; i++) { const x = lerp(f[0], f[2], i / 8); line([x, f[1]], [x, f[3]]); }
  for (const x of [560, 960, 1360]) { const G = g.createRadialGradient(x, 330, 0, x, 330, 330); G.addColorStop(0, 'rgba(238,200,140,.75)'); G.addColorStop(0.1, 'rgba(230,190,130,.34)'); G.addColorStop(1, 'rgba(230,190,130,0)'); g.fillStyle = G; g.fillRect(x - 330, 0, 660, 660); }
  for (let r = 0; r < 4; r++) for (let i = 0; i < 7 + (r % 2); i++) { const s = 0.62 + r * 0.24, x = W / 2 + (i - (6 + (r % 2)) / 2) * 245 * s, y = 690 + r * 95; g.fillStyle = `rgb(${10 - r * 2},${12 - r * 2},${13 - r * 2})`; g.beginPath(); g.ellipse(x, y, 82 * s, 50 * s, 0, Math.PI, 0); g.fill(); g.beginPath(); g.ellipse(x, y - 48 * s, 48 * s, 74 * s, 0, 0, 7); g.fill(); g.beginPath(); g.arc(x, y - 140 * s, 29 * s, 0, 7); g.fill(); }
  g.restore(); archival(t); vignette(0.86); caption('夜は、修練。', ss(t, a + 0.1, a + 0.4), W / 2, 1010, 44); edge(t, a, b, 0.12, 0.08);
}

// 4) 50名 → 延べ10万人。1マス = 50人、2,000マス = 100,000人
const CELLP = (() => { const r = rng(4), a = []; for (let y = 0; y < 40; y++) for (let x = 0; x < 50; x++) a.push({ x: x - 24, y: y - 19, d: Math.hypot((x - 24) * 1.7, y - 19) + r() * 3 }); return a.sort((p, q) => p.d - q.d); })();
function sPeople(t) {
  const D = TL.people; gray(); const k = ease(clamp((t - D.zoom[0]) / (D.zoom[1] - D.zoom[0]))), s = Math.exp(lerp(Math.log(118 * (1 + 0.01 * (t - D.start))), Math.log(2.75), k)), ox = W / 2 - 5.5 * s * k, oy = lerp(610, 600, k) - 3 * s * k;
  const n = Math.max(1, Math.round(2000 * ss(t, ...D.fill) ** 1.4)), near = ss(s, 9, 26);
  for (let j = 0; j < n; j++) {
    const c = CELLP[j], cx = ox + c.x * 11 * s, cy = oy + c.y * 6.4 * s; if (cx < -7 * s || cx > W + 7 * s || cy < -5 * s || cy > H + 5 * s) continue; const fresh = ss(n - j, 0, 160), top = ss(cy, 195, 235);
    if (near < 1) { g.globalAlpha = (1 - near) * (0.35 + 0.65 * fresh) * (j ? top : 1); g.fillStyle = j ? '#5b9a77' : '#2c6247'; rr(cx - 4.7 * s, cy - 2.5 * s, 9.4 * s, 5 * s, s * 0.9); g.fill(); }
    if (near > 0) { g.globalAlpha = near * top; g.fillStyle = '#3f7d5e'; for (let i = 0; i < 50; i++) { const x = cx + ((i % 10) - 4.5) * s, y = cy + ((i / 10 | 0) - 2) * 1.12 * s, a = j ? 1 : ss(t, D.start + 0.75 + i * 0.022, D.start + 0.95 + i * 0.022); if (a <= 0) continue; g.globalAlpha = near * a * top; g.beginPath(); g.arc(x, y - 0.24 * s, 0.17 * s, 0, 7); g.fill(); g.beginPath(); g.moveTo(x - 0.3 * s, y + 0.4 * s); g.quadraticCurveTo(x - 0.3 * s, y, x, y); g.quadraticCurveTo(x + 0.3 * s, y, x + 0.3 * s, y + 0.4 * s); g.fill(); } }
  }
  g.globalAlpha = 1; header('はじまりは、50名。', show(t, V_(46.2), D.second)); header('70年間、一度も途絶えず。延べ10万人。', ss(t, D.second, D.second + 0.4)); edge(t, D.start, D.end, 0.3, 0.12);
}
const V_ = (x) => x / TL.TEMPO;
// 5) 半世紀で26棟
function sRow(t) {
  const D = TL.row; gray(); const c = cam({ yaw: 0, pitch: 0.5, s: 63, fx: 0, fy: 0, ox: W / 2, oy: 640 });
  for (let i = 0; i < 26; i++) { const x = i - 12.5, q = lerp(D.pop[0], D.pop[1], i / 25), a = ss(t, q, q + 0.3); g.strokeStyle = `rgba(66,80,88,${0.6 * (1 - a)})`; g.lineWidth = 1.8; g.setLineDash([6, 5]); poly([[-0.4, -0.4], [0.4, -0.4], [0.4, 0.4], [-0.4, 0.4]].map((p) => P(c, x + p[0], p[1]))); g.stroke(); g.setLineDash([]); if (a > 0) building(c, x, 0, false, a, 0.6 + 0.9 * a, 0); }
  header('半世紀で、26棟。', ss(t, D.start + 0.2, D.start + 0.6)); const lab = (s, x, a) => { g.globalAlpha = a; g.font = `500 40px ${SERIF}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#4a565c'; g.fillText(s, x, 745); g.globalAlpha = 1; };
  lab('1955', W / 2 - 12.5 * 63, ss(t, D.pop[0], D.pop[0] + 0.3)); lab('2005', W / 2 + 12.5 * 63, ss(t, D.pop[1], D.pop[1] + 0.3)); edge(t, D.start, D.end, 0.25, 0.1);
}
// 6) 回廊の中身を横移動で見せる
function sPan(t) {
  const D = TL.pan, names = ['礼拝の場', '小学校', '大学', '博物館', '教団の行政中枢'], pos = D.words.map((w, i) => ss(t, w - 0.32, w + 0.28) * (i ? 1 : 0)), sc = pos.reduce((a, b) => a + b, 0); sky(t, 0.6, 0.8);
  const X = -sc * 1180 - (t - D.start) * 14; g.save(); push(1.03, W / 2, 700);
  for (let i = 0; i < 5; i++) {
    const x = X + 420 + i * 1180, w = 1080, on = ss(t, D.words[i] - 0.05, D.words[i] + 0.35), fl = [4, 5, 7, 6, 7][i]; if (x > W + 300 || x + w < -300) continue;
    facade(x - 60, 880, 1220, 4, 74, { roof: 110, lit: 0.04, seed: 80 + i }); facade(x, 880, w, fl, 74, { roof: 165, gables: i === 0 ? 1 : 3, lit: 0.5, on, seed: 90 + i }); const y = 880 - fl * 74, cx = x + w / 2;
    if (i === 0) { g.fillStyle = `rgba(228,192,132,${0.2 + 0.6 * on})`; g.fillRect(cx - 190, 690, 380, 190); g.fillStyle = '#161c1f'; for (let q = 0; q <= 8; q++) g.fillRect(cx - 194 + q * 47.5, 690, 7, 190); roof(cx - 240, 690, 480, 92, 1); }
    if (i === 1) { g.fillStyle = `rgba(232,226,206,${0.25 + 0.65 * on})`; g.beginPath(); g.arc(cx, y + 62, 42, 0, 7); g.fill(); g.strokeStyle = '#12181b'; g.lineWidth = 5; line([cx, y + 62], [cx, y + 34]); line([cx, y + 62], [cx + 20, y + 70]); }
    if (i === 3) for (let q = 0; q < 8; q++) { g.fillStyle = '#5a6a70'; g.fillRect(cx - 370 + q * 100, 680, 26, 200); }
    if (i === 4) { g.fillStyle = '#2b363b'; g.fillRect(cx - 210, 770, 420, 22); for (let q = 0; q < 4; q++) g.fillRect(cx - 190 + q * 122, 790, 16, 90); }
  }
  g.restore(); ground(885); vignette(0.86); names.forEach((n, i) => caption(n, ss(t, D.words[i], D.words[i] + 0.25) * (i < 4 ? 1 - ss(t, D.words[i + 1] - 0.22, D.words[i + 1] - 0.02) : 1), W / 2, 985, 50)); edge(t, D.start, D.end, 0.12, 0.1);
}
// 7) 1,001の窓(77列×13段=1,001)がすべて灯る
const WIN = (() => { const r = rng(1001), a = []; for (let i = 0; i < 1001; i++) a.push({ x: i % 77, y: (i / 77) | 0, o: r(), b: 0.55 + 0.45 * r() }); return a; })();
function sHosp(t) {
  const D = TL.hosp, k = (t - D.start) / (D.end - D.start); sky(t, 0.5, 0.9); g.save(); push(lerp(1.12, 1.0, ss(k, 0, 0.7)), W / 2, 560);
  const pw = 21, ph = 34, x0 = W / 2 - (77 * pw) / 2, y0 = 372, w = 77 * pw, h = 13 * ph; g.fillStyle = lin(0, y0, 0, y0 + h, [[0, '#38444a'], [1, '#1a2226']]); g.fillRect(x0 - 26, y0 - 12, w + 52, h + 24); g.save(); g.globalAlpha = 0.5; g.globalCompositeOperation = 'soft-light'; g.drawImage(CONC, x0 - 26, y0 - 12, w + 52, h + 24); g.restore(); roof(x0 - 26, y0 - 10, w + 52, 150, 5);
  const p = ss(t, ...D.lit); for (const q of WIN) { const on = ss(p, q.o * 0.92, q.o * 0.92 + 0.08); g.fillStyle = '#0b1013'; g.fillRect(x0 + q.x * pw + 4, y0 + q.y * ph + 8, pw - 8, ph - 15); if (on > 0) { g.fillStyle = `rgba(232,196,138,${on * q.b})`; g.fillRect(x0 + q.x * pw + 4, y0 + q.y * ph + 8, pw - 8, ph - 15); } }
  ground(y0 + h + 12); g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = 0.34 * p; radial(W / 2, y0 + h, 0, 900, [[0, 'rgba(160,122,72,.6)'], [1, 'rgba(160,122,72,0)']]); g.restore(); g.restore(); vignette(0.8, 560);
  caption('1976年、1,001床。', show(t, D.beds, D.name + 0.1), W / 2, 965, 54); caption('天理よろづ相談所病院', ss(t, D.name + 0.1, D.name + 0.5), W / 2, 945, 50); caption('通称「憩の家」', ss(t, D.nick, D.nick + 0.35), W / 2, 1012, 36); edge(t, D.start, D.end, 0.12, 0.2);
}
// 8) 比喩: 型枠の中で固まるコンクリートに、正方形が刻まれて動かなくなる
function sSlab(t) {
  const D = TL.slab, k = (t - D.start) / (D.end - D.start), z = 1.5 - 0.42 * ease(clamp(k)), set = ss(k, 0.1, 0.75); fill('#3c4549'); g.save(); push(z, W / 2, H / 2);
  g.save(); g.globalAlpha = 0.95; g.globalCompositeOperation = 'hard-light'; g.drawImage(CONC, -140, -120, 2200, 1320); g.restore();
  const c = cam({ yaw: 0, pitch: Math.PI / 2, s: 43, fx: 0, fy: 0, ox: W / 2, oy: H / 2 });
  PLAN.forEach(({ p: [x, y] }, i) => { const a = ss(set, i / 90, i / 90 + 0.2); if (!a) return; const [X, Y] = P(c, x, y), q = 17, d = 7 * a; g.globalAlpha = a; g.fillStyle = 'rgba(10,14,16,.85)'; g.fillRect(X - q, Y - q, 2 * q, 2 * q); g.fillStyle = 'rgba(30,37,40,1)'; g.fillRect(X - q + d, Y - q + d, 2 * q - d, 2 * q - d); g.fillStyle = 'rgba(214,224,226,.5)'; g.fillRect(X - q, Y + q, 2 * q + 2, 2); g.fillRect(X + q, Y - q, 2, 2 * q + 2); g.globalAlpha = 1; });
  g.restore(); // 濡れた光沢が左から乾いていく
  const wet = 1 - ss(k, 0.15, 0.95); g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = lin(0, 0, W, H, [[0, 'rgba(150,176,190,0)'], [clamp(0.15 + k * 0.75, 0.01, 0.98), `rgba(170,194,206,${0.26 * wet})`], [1, 'rgba(120,144,156,.05)']]); g.fillRect(0, 0, W, H); g.restore(); fill('rgba(8,11,13,.2)'); vignette(0.86, 460); edge(t, D.start, D.end, 0.15, 0.12);
}
// 9) 完成するはずだった姿
function sUtopia(t) { const D = TL.utopia, k = (t - D.start) / (D.end - D.start); aerial(t, { camX: lerp(-3.5, 1.5, k), camY: lerp(28, 32, k), h: lerp(18, 23, k), pitch: 0.52, cy: 500, draw: 1, lineA: 0.8, all: 0.25 + 1.1 * ss(k, 0, 0.55), lamp: 1 }); edge(t, D.start, D.end, 0.25, 0.08); }

// 10) 2005年10月で止まる(Part 1 と同じ正方形)
function ring(t, o) {
  const c = cam({ yaw: 0, pitch: 1.04, s: o.s, fx: 0, fy: 0, ox: W / 2, oy: 632 }), s = o.s; if (o.under) o.under(c);
  g.lineWidth = 1.5 + 0.6 * (o.em || 0); g.setLineDash([4.4, 3.7]); PLAN.forEach(({ p: [x, y], id }) => { const i = litIndex[id], on = i === undefined ? 0 : clamp(o.count - i); if (on >= 1) return; g.strokeStyle = `rgba(66,80,88,${(0.72 + 0.2 * (o.em || 0)) * (1 - on) * (o.a ?? 1)})`; poly([[-0.4, -0.4], [0.4, -0.4], [0.4, 0.4], [-0.4, 0.4]].map((q) => P(c, x + q[0], y + q[1]))); g.stroke(); }); g.setLineDash([]);
  BUILT.map((q, i) => ({ ...q, i })).sort((a, b) => a.p[1] - b.p[1]).forEach(({ p, i, ns }) => { const on = clamp(o.count - i); if (on <= 0) return; if (i === 25 && o.glow > 0) { const q = P(c, p[0], p[1], 0.2), r = s * 2.1, G = g.createRadialGradient(...q, 0, ...q, r); G.addColorStop(0, `rgba(96,200,144,${0.75 * o.glow})`); G.addColorStop(1, 'rgba(96,200,144,0)'); g.fillStyle = G; g.fillRect(q[0] - r, q[1] - r, 2 * r, 2 * r); } building(c, p[0], p[1], ns, on * (o.a ?? 1), 0.55 + 0.45 * on, 0); });
}
function sStop(t) {
  const D = TL.stop; gray(); const yr = t < D.halt ? lerp(2003, 2005.99, out3(t, D.start - 0.6, D.last - 0.6)) : 2005 + 21 * ss(t, ...D.run), hit = ss(t, D.halt, D.halt + 0.12);
  ring(t, { s: 43 * (1 + 0.0035 * (Math.min(t, D.halt) - D.start)), count: 25 + ss(t, D.last, D.last + 0.5), glow: ss(t, D.last, D.last + 0.5) * (t < D.halt ? 0.75 + 0.25 * Math.cos((t - D.last) * 4) : 1 - 0.6 * hit), em: ss(t, D.none, D.none + 0.5) });
  g.save(); g.globalAlpha = ss(t, D.start + 0.1, D.start + 0.5); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `500 190px ${SERIF}`; g.letterSpacing = '4px'; g.fillStyle = '#39454b'; g.fillText(String(Math.floor(yr + 1e-6)), W / 2 + 2, 632); g.restore();
  header('2005年10月、最後の1棟。', show(t, D.start + 0.9, D.halt)); header('50年続いた建設が、止まった。', show(t, D.halt, D.freeze, 0.15)); header('公式の凍結宣言は、ない。', show(t, D.freeze, D.none)); header('それでも21年間、1棟も増えていない。', ss(t, D.none, D.none + 0.4)); edge(t, D.start, D.end, 0.2, 0.2);
}
// 11) 枠の内側へ降りていく
function sInside(t) { const D = TL.inside, k = ss(t, D.start, D.end + 0.8); aerial(t, { camX: lerp(0.5, -2, k), camY: lerp(33, 17, k), h: lerp(20, 10, k), pitch: lerp(0.45, 0.5, k), cy: 470, draw: 1, lineA: 0.7, built: 1, lamp: 1.1 }); caption('枠の内側にある、もうひとつの現実', ss(t, D.word, D.word + 0.4), W / 2, 970, 50); edge(t, D.start, D.end, 0.25, 0.15); }
// 12) 枠内の17%。20×20=400マスのうち68マス
const TILES = (() => { const r = rng(17), a = []; for (let y = 0; y < 20; y++) for (let x = 0; x < 20; x++) a.push({ x: -7.6 + x * 0.8, y: -7.6 + y * 0.8, r: r() }); a.forEach((q) => { const band = Math.abs(q.y + 0.4 + 0.12 * q.x) * 1.5 + Math.max(0, q.x - 1) * 3, blob = Math.min(Math.hypot(q.x + 5.2, q.y - 4.8), Math.hypot(q.x - 4.4, q.y + 5.4) + 0.5); q.v = Math.min(band, blob * 1.15) + q.r * 1.7; }); a.sort((p, q) => p.v - q.v).forEach((q, i) => { q.red = i < 68 ? i / 68 : -1; }); return a; })();
function sMap(t) {
  const D = TL.map; gray(); ring(t, { s: 43 * (1 + 0.003 * (t - D.start)), count: 26, a: 0.55, under: (c) => { for (const q of TILES) { const a = ss(t, D.start + 0.2 + 0.02 * (q.x + 8) + 0.02 * (q.y + 8), D.start + 0.7 + 0.02 * (q.x + 8) + 0.02 * (q.y + 8)), red = q.red < 0 ? 0 : ss(t, lerp(D.red[0], D.red[1], q.red), lerp(D.red[0], D.red[1], q.red) + 0.35), m = 0.355; face([[-m, -m], [m, -m], [m, m], [-m, m]].map((p) => P(c, q.x + p[0], q.y + p[1])), rgb(mix([190, 199, 201], [216, 146, 141], red), a * (0.75 + 0.25 * red))); } } });
  header('872mの枠の中。', show(t, D.start + 0.2, D.red[0])); header('およそ17%は、民間地と商店街。', ss(t, D.red[0], D.red[0] + 0.4));
  const a = ss(t, D.red[1], D.red[1] + 0.5) * 0.75; if (a > 0) { g.save(); g.globalAlpha = a; g.font = `500 24px ${SERIF}`; g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillStyle = '#4a565c'; g.fillText('（赤い区画の位置は模式図）', W - 70, H - 48); g.restore(); } edge(t, D.start, D.end, 0.2, 0.15);
}
// 13) アーケード街の現地調査
function shopIcon(x, y, w, open, a) { g.globalAlpha = a; g.fillStyle = open ? '#e0b87e' : '#5b686d'; g.fillRect(x, y + w * 0.32, w, w * 0.62); g.fillStyle = open ? '#7fae95' : '#7d8a8f'; g.fillRect(x - w * 0.06, y, w * 1.12, w * 0.26); if (open) { g.fillStyle = '#5b4527'; g.fillRect(x + w * 0.58, y + w * 0.46, w * 0.26, w * 0.48); } else { g.strokeStyle = '#1a2226'; g.lineWidth = 1.5; for (let i = 1; i < 5; i++) line([x, y + w * (0.32 + i * 0.125)], [x + w, y + w * (0.32 + i * 0.125)]); } g.globalAlpha = 1; }
function sStreet(t) {
  const D = TL.street, e = TL.DUR; arcade(t, 21 + (t - D.start) * 0.6); const a = ss(t, D.lines[0].times[0] - 0.5, D.lines[0].times[0] - 0.05); if (a <= 0) caption('駅前から続くアーケード街', show(t, D.start + 0.3, D.lines[0].times[0] - 0.45), W / 2, 970, 46);
  if (a > 0) { const w = 1240, h = 440, x = (W - w) / 2, y = 590 + (1 - a) * 12; g.save(); g.globalAlpha = a; winFrame(x, y, w, h, 'field_survey — arcade'); typeLines(t, D.lines, x + 62, y + 104, 70, 37, D.lines[0].times[0] - 0.1); g.restore();
    for (let i = 0; i < 80; i++) { const v = i >= 68, [p, q] = v ? D.vacant : D.shops, j = v ? (i - 68) / 12 : i / 68, k = ss(t, lerp(p, q, j), lerp(p, q, j) + 0.2); if (k > 0) shopIcon(x + 62 + (i % 20) * 56.5, y + 214 + ((i / 20) | 0) * 52, 36, !v, k); } }
  edge(t, D.start, e, 0.25, 0.45);
}

const SCENES = [[TL.rewind.end, sRewind], [TL.plan.end, sPlan], [TL.work.end, sWork], [TL.night, sDay], [TL.nightEnd, sNight], [TL.people.end, sPeople, 0.03], [TL.row.end, sRow, 0.03], [TL.pan.end, sPan], [TL.hosp.end, sHosp], [TL.slab.end, sSlab], [TL.utopia.end, sUtopia], [TL.stop.end, sStop, 0.03], [TL.inside.end, sInside], [TL.map.end, sMap, 0.03], [1e9, sStreet]];
window.renderFrame = (t) => {
  const f = Math.round(t * FPS); t = f / FPS + 1e-9; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.setLineDash([]); g.lineCap = 'butt';
  const [, fn, gr = 0.085] = SCENES.find((s) => t < s[0]); fn(t); g.globalAlpha = 1; const k = f === 0 ? 0 : gr * ss(t, 0.3, 1.2); if (k > 0) grain(f, k);
};
window.framePNG = (f) => { window.renderFrame(f / FPS); return cv.toDataURL('image/png').slice(22); };
window.ready = Promise.all(FONTS.map(async ([n, weight, b]) => { const ff = new FontFace(n, Uint8Array.from(atob(b), (c) => c.charCodeAt(0)), { weight }); document.fonts.add(await ff.load()); })).then(() => { window.renderFrame(0); return true; });
