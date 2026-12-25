// 音声: ナレ1.06倍速 → 低音ドローン(ナレ-13LU) + 微細な効果音 → リミッター → 末尾に3.0秒の完全無音
import fs from 'node:fs'; import path from 'node:path';
import './timeline.js';
const SR = 48000;
function writeSfx(file) {
  const N = Math.round(SR * TL.SPEECH_END), buf = new Float32Array(N);
  let seed = 12345; const noise = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x3fffffff) - 1;
  const add = (t0, dur, fn) => { const s = Math.round(t0 * SR); for (let i = 0; i < dur * SR && s + i < N; i++) buf[s + i] += fn(i / SR); };
  let k = 0;
  for (const L of [...TL.a.lines, TL.zero.query, TL.c2.log]) L.times.forEach((t, i) => {
    if (L.text[i] === ' ') return; const f = 1900 + 260 * ((k * 7) % 5), v = 0.03 * (0.75 + 0.05 * ((k * 3) % 7)); let lp = 0; k++;
    add(t, 0.035, (x) => { lp += 0.35 * (noise() - lp); return v * (lp * Math.exp(-x * 420) + 0.35 * Math.sin(6.2832 * f * x) * Math.exp(-x * 300) + 0.3 * Math.sin(6.2832 * 210 * x) * Math.exp(-x * 130)); });
  });
  let lp = 0;
  add(TL.zero.hit, 2.4, (x) => { const ph = 6.2832 * (46 * x + (50 / 9) * (1 - Math.exp(-9 * x))); lp += 0.03 * (noise() - lp);
    return Math.min(1, x * 300) * (0.2 * Math.sin(ph) * Math.exp(-x * 2.3) + 0.06 * Math.sin(2 * ph) * Math.exp(-x * 4) + 0.35 * lp * Math.exp(-x * 11)); });
  const out = Buffer.alloc(44 + N * 2);
  out.write('RIFF', 0); out.writeUInt32LE(36 + N * 2, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(1, 22);
  out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 2, 28); out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(N * 2, 40);
  for (let i = 0; i < N; i++) out.writeInt16LE(Math.round(Math.max(-1, Math.min(1, buf[i])) * 32767), 44 + i * 2);
  fs.writeFileSync(file, out);
}
export function buildAudio(ff, dir, src) {
  const E = TL.SPEECH_END, n = Math.round(E * SR);
  const lufs = (f) => +ff(['-i', f, '-map', '0:a', '-af', 'ebur128', '-f', 'null', '-']).match(/I:\s+-?[\d.]+ LUFS/g).at(-1).match(/-?[\d.]+/)[0];
  const peak = (f) => +ff(['-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-']).match(/Peak:\s+(-?[\d.]+) dBFS/)[1];
  // 「…理由だった。」の終わりを無音検出し、タイムラインの定数と照合する
  const cut = +ff(['-i', src, '-af', 'silencedetect=n=-38dB:d=0.18', '-f', 'null', '-']).match(/silence_start: [\d.]+/g).at(-1).split(' ')[1];
  console.log(`発話終わり(元) ${cut.toFixed(2)}s → ${(cut / TL.TEMPO).toFixed(3)}s / 無音開始 ${E.toFixed(3)}s`);
  if (E < cut / TL.TEMPO || E - cut / TL.TEMPO > 0.2) throw new Error('音声とタイムラインの終わりが合いません');
  ff(['-i', src, '-af', `atempo=${TL.TEMPO},aresample=48000,highpass=f=55,atrim=end_sample=${n},afade=t=out:st=${E - 0.04}:d=0.04,aformat=sample_fmts=flt:channel_layouts=mono`, '-c:a', 'pcm_f32le', 'work/nar48.wav']);
  ff(['-f', 'lavfi', '-i', `aevalsrc='0.25*sin(2*PI*62*t)+0.2*sin(2*PI*93*t+0.7)*(0.75+0.25*sin(2*PI*0.09*t))+0.13*sin(2*PI*124.4*t+1.9)*(0.7+0.3*sin(2*PI*0.06*t+1))+0.05*sin(2*PI*186.5*t)*(0.6+0.4*sin(2*PI*0.043*t))':s=48000:d=${E}`, '-c:a', 'pcm_f32le', 'work/drone.wav']);
  writeSfx(path.join(dir, 'work/sfx.wav'));
  const nar = lufs('work/nar48.wav'), dro = lufs('work/drone.wav'), dg = nar - 13 - dro;
  console.log(`ナレ ${nar} LUFS / ドローン ${(dro + dg).toFixed(1)} LUFS (差 13.0)`);
  let gain = -14 - nar;
  for (let i = 0; i < 6; i++) {
    ff(['-i', 'work/nar48.wav', '-i', 'work/drone.wav', '-i', 'work/sfx.wav', '-f', 'lavfi', '-t', String(TL.SILENCE), '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex',
      `[1]volume=${dg.toFixed(2)}dB,afade=t=in:d=1.5,afade=t=out:st=${E - 0.6}:d=0.6[d];[0][d][2]amix=inputs=3:normalize=0:duration=first,volume=${(gain - 3.01).toFixed(2)}dB,aresample=192000,alimiter=limit=0.75:level=0:attack=4:release=70:latency=1,aresample=48000,apad,atrim=end_sample=${n},afade=t=out:st=${E - 0.01}:d=0.01,pan=stereo|c0=c0|c1=c0[m];[m][3]concat=n=2:v=0:a=1[a]`,
      '-map', '[a]', '-c:a', 'pcm_s16le', 'work/mix.wav']);
    ff(['-i', 'work/mix.wav', '-c:a', 'aac', '-b:a', '256k', 'work/mix.m4a']);
    const I = lufs('work/mix.m4a'), pk = peak('work/mix.m4a'); console.log(`mix ${I} LUFS / ${pk} dBTP (gain ${gain.toFixed(2)})`);
    if (Math.abs(I + 14) <= 0.15) { if (pk > -1.5) throw new Error('TruePeak超過'); return; }
    gain += -14 - I;
  }
  throw new Error('ラウドネスが収束しません');
}
