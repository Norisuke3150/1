// 効果音トラック(クリック・ウィンドウ切替・インパクト)を決定論的にWAV化する
import fs from 'node:fs';
import './timeline.js';
const SR = 48000, N = SR * TL.DUR;
export function writeSfx(path) {
  const buf = new Float32Array(N);
  let seed = 12345; const noise = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x3fffffff) - 1;
  const add = (t0, dur, fn) => { const s = Math.round(t0 * SR); for (let i = 0; i < dur * SR && s + i < N; i++) buf[s + i] += fn(i / SR); };
  const click = (t, amp, k) => {
    const f = 1900 + 260 * ((k * 7) % 5), v = amp * (0.75 + 0.05 * ((k * 3) % 7)); let lp = 0;
    add(t, 0.035, (x) => { lp += 0.35 * (noise() - lp); return v * (lp * Math.exp(-x * 420) + 0.35 * Math.sin(6.2832 * f * x) * Math.exp(-x * 300) + 0.3 * Math.sin(6.2832 * 210 * x) * Math.exp(-x * 130)); });
  };
  let k = 0;
  for (const L of [...TL.console.lines, TL.log]) L.times.forEach((t, i) => { if (L.text[i] !== ' ') click(t, 0.075, k++); });
  for (const p of TL.phases.slice(1)) add(p.t, 0.5, (x) => 0.1 * Math.sin(6.2832 * (120 * x)) * Math.exp(-x * 14) * Math.min(1, x * 400));
  // 位相を積分した下降サイン + 倍音 + ごく短いノイズ
  let lp = 0;
  add(TL.flash.hit, 2.6, (x) => {
    const ph = 6.2832 * (46 * x + (50 / 9) * (1 - Math.exp(-9 * x))); lp += 0.03 * (noise() - lp);
    return Math.min(1, x * 500) * (0.34 * Math.sin(ph) * Math.exp(-x * 2.3) + 0.1 * Math.sin(2 * ph) * Math.exp(-x * 4) + 0.7 * lp * Math.exp(-x * 11));
  });
  const out = Buffer.alloc(44 + N * 2);
  out.write('RIFF', 0); out.writeUInt32LE(36 + N * 2, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(1, 22);
  out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 2, 28); out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(N * 2, 40);
  for (let i = 0; i < N; i++) out.writeInt16LE(Math.round(Math.max(-1, Math.min(1, buf[i])) * 32767), 44 + i * 2);
  fs.writeFileSync(path, out);
}
