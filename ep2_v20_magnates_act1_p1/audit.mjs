// audit.mjs  構造PRESS 憲法v4.1 の定量監査ゲート。render.mjs が描画前に必ず呼び、1件でも違反すれば例外で停止する
import fs from 'node:fs'; import { SHOTS, JOINS, DIPS, CUES, PAUSES, END, DUR } from './timeline.js';
const NAME = { C01: 'SpatialFrameWarp', C02: 'ForegroundOccluderWipe', C03: 'SingleCanvasCamera', C04: 'ParallaxCutoutStage', C05: 'TimelineCounterPan', C06: 'TypewriterDocumentUI', C07: 'PrimaryDocHighlight', C08: 'IconGridMultiplier', C09: 'CenterLockMontage', C10: 'ContrastSplitStack', C11: 'BgmDropReveal', C12: 'CutOnSfxOrSilent' };
export function audit(stop = false) {
  const M = JSON.parse(fs.readFileSync('assets_manifest.json', 'utf8')), body = SHOTS.filter((s) => s.type !== 'black' && s.type !== 'logo'), bad = [], ng = (c, m) => c && bad.push(m);
  const use = Object.fromEntries(Object.keys(NAME).map((k) => [k, []])); for (const s of SHOTS) for (const c of s.comp) use[c].push(s.t); for (const j of JOINS) use[j.k].push(+(j.t - j.d / 2).toFixed(2)); for (const [a, b, db] of DIPS) if (a < END) use.C11.push(a);
  for (const c of CUES) if (c[3] === 'C12') use.C12.push(c[0]); for (const k in use) use[k] = [...new Set(use[k].map((x) => +x.toFixed(2)))].sort((a, b) => a - b);
  const cuts = body.flatMap((s) => (s.type === 'montage' ? s.use.map((u) => ({ ...s, use: [u] })) : [s])), zoom = body.filter((s) => s.zoom), sec = (a) => a.reduce((x, s) => x + s.end - s.t, 0);
  let run = 0, maxRun = 0; for (const s of body) { run = s.zoom ? run + 1 : 0; maxRun = Math.max(maxRun, run); }
  for (const k in use) ng(!use[k].length, `${k} が未使用`);
  ng(zoom.length / cuts.length > 0.25 || sec(zoom) / sec(body) > 0.25, '単純写真ズームが25%超'); ng(maxRun > 1, '単純写真ズームが2連続');
  const ids = new Set(M.photos.map((p) => p.id)), seen = {}; for (const s of body) for (const u of s.use) if (ids.has(u)) seen[u] = (seen[u] || 0) + 1; for (const u in seen) ng(seen[u] > 1, `写真の使い回し: ${u}`);
  for (const s of body) for (const u of s.use) ng(!ids.has(u) && u !== 'map' && !/^p\d{3}$/.test(u), `台帳にない素材: ${u}`);
  ng(M.videos, '動画ストックが台帳に残っている'); for (const p of M.photos) ng(/pexels|pixabay|shutterstock|istock/i.test(JSON.stringify(p)), `汎用ストック: ${p.id}`); const vd = fs.existsSync('assets/video') ? fs.readdirSync('assets/video') : []; ng(vd.length, 'assets/video に動画素材が残っている');
  const gap = (a) => { const p = [0, ...a.sort((x, y) => x - y), END]; return Math.max(...p.slice(1).map((v, i) => v - p[i])); }, inB = (k) => ['C01', 'C02', 'C03', 'C04'].includes(k), inA = (k) => ['C05', 'C06', 'C07', 'C08', 'C09', 'C10'].includes(k);
  const gB = gap(Object.keys(use).filter(inB).flatMap((k) => use[k])), gA = gap(Object.keys(use).filter(inA).flatMap((k) => use[k])); ng(gB > 45, `空間つなぎの間隔 ${gB.toFixed(1)}秒`); ng(gA > 30, `モーション図解の間隔 ${gA.toFixed(1)}秒`);
  for (const j of JOINS) ng(j.k === 'C01' ? j.d < 0.6 || j.d > 0.9 : j.d < 0.45 || j.d > 0.65, `${j.k} の秒数 ${j.d}`); ng(!DIPS.some(([a, b]) => a < END && b - a > 0.9 && b - a <= 2), '問い直前のBGMディップがない');
  ng(SHOTS.at(-1).t - END < 1.5 || SHOTS.at(-1).t - END > 4, '黒カードの長さ');
  const r = { 全カット数: cuts.length, 場面数: body.length, 単純写真ズーム_カット数: zoom.length, 単純写真ズーム_カット比率: +(100 * zoom.length / cuts.length).toFixed(1), 単純写真ズーム_時間比率: +(100 * sec(zoom) / sec(body)).toFixed(1), 連続ズーム数: Math.max(0, maxRun - 1), 使用回数: Object.fromEntries(Object.keys(use).map((k) => [k, use[k].length])), 時刻: use, 空間つなぎ最大間隔: +gB.toFixed(1), 図解最大間隔: +gA.toFixed(1), 使用写真: Object.keys(seen), 使い回し: Object.values(seen).filter((n) => n > 1).length, 違反: bad };
  if (stop && bad.length) throw new Error('監査ゲートNG\n- ' + bad.join('\n- ')); return r; }
export { NAME, PAUSES, DUR };
if (process.argv[1]?.endsWith('audit.mjs')) console.log(JSON.stringify(audit(), null, 1));
