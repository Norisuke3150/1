// 映像と音声が共有する唯一のタイムライン。V(x) = 元WAVの秒 → 完成動画の秒(atempo 1.06)
(() => {
  const TEMPO = 1.06, V = (x) => x / TEMPO;
  const rnd = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
  const type = (text, a, b, seed) => {
    const ch = [...text], start = V(a), end = V(b);
    const w = ch.map((c, i) => 0.65 + 0.7 * rnd(seed + i) + (i && '、。>'.includes(ch[i - 1]) ? 1.6 : 0)); w[0] = 0;
    const sum = w.reduce((p, q) => p + q, 0); let acc = 0;
    return { text, times: w.map((x) => start + ((end - start) * (acc += x)) / sum) };
  };
  const SPEECH_END = 3738 / 30; // 「…並んでいた。」(元131.42秒)のあと約0.6秒
  // Part 1 と同じ実配置。[辺, 番号, 竣工年]。est = 位置と年が推定(年は巻き戻し演出の順番にだけ使い、画面には出さない)
  const SITES = [
    ['E', 0, 1955], ['E', -1, 1955], ['E', -2, 1955], ['E', -3, 1955], ['E', -4, 1955], ['E', -5, 1962], ['S', -4, 1965], ['W', 2, 1965], ['W', 3, 1965], ['S', -3, 1967], ['S', -2, 1969], ['W', -4, 1970], ['E', 1, 1972],
    ['S', -1, 1975], ['N', -4, 1975], ['W', -3, 1975], ['E', 2, 1977, 'est'], ['E', 3, 1978, 'est'], ['E', 4, 1979], ['W', 4, 1980, 'est'], ['W', 5, 1981], ['S', 3, 1985], ['S', 0, 1992], ['W', 8, 1993], ['S', 1, 2000, 'est'], ['S', 2, 2005],
  ];
  globalThis.TL = {
    W: 1920, H: 1080, FPS: 30, TEMPO, SPEECH_END, SILENCE: 0, DUR: SPEECH_END, SITES,
    rewind: { fade: [0.1, 0.8], run: [V(0.9), V(4.6)], april: V(4.9), end: V(6.1) },
    plan: { start: V(6.1), square: [V(9.4), V(12.0)], side: V(12.6), perim: [V(15.4), V(18.9)], rise: [V(20.6), V(24.3)], name: V(24.6), end: V(27.2),
      log: type('1953.04 > ひとつの設計図を発表。', 9.3, 11.6, 210) },
    work: { start: V(27.2), end: V(40.2), lines: [
      type('1954 > 着工。', 27.4, 29.4, 10),
      type('BUILDER > ゼネコンの資本力、だけではない。', 32.0, 34.65, 50),
      type('HINOKISHIN > 信者による、無償の奉仕。', 35.55, 38.9, 90),
    ] },
    day: V(40.2), night: V(43.4), nightEnd: V(44.95),
    people: { start: V(44.95), zoom: [V(48.4), V(51.6)], fill: [V(49.6), V(54.0)], second: V(49.3), end: V(55.4) },
    row: { start: V(55.4), pop: [V(55.95), V(57.9)], end: V(58.65) },
    pan: { start: V(58.65), words: [V(58.8), V(60.2), V(61.54), V(62.3), V(63.4)], end: V(65.95) },
    hosp: { start: V(65.95), lit: [V(66.3), V(70.6)], beds: V(68.1), name: V(71.5), nick: V(74.4), end: V(77.2) },
    slab: { start: V(77.2), end: V(82.1) }, utopia: { start: V(82.1), end: V(86.15) },
    stop: { start: V(86.15), last: V(89.3), halt: V(95.0), freeze: V(96.8), none: V(100.3), run: [V(100.45), V(102.9)], end: V(106.15) },
    inside: { start: V(106.15), word: V(109.0), end: V(112.1) },
    map: { start: V(112.1), red: [V(115.9), V(118.3)], end: V(121.25) },
    street: { start: V(121.25), lines: [type('SHOPS > 小売店舗 68件', 124.7, 126.6, 130), type('VACANT > 空き店舗 12件。教団が取得済み。', 127.4, 130.9, 170)], shops: [V(124.9), V(126.7)], vacant: [V(129.0), V(130.4)] },
  };
  TL.keys = [...TL.work.lines, TL.plan.log, ...TL.street.lines]; TL.hits = [TL.stop.halt];
})();
