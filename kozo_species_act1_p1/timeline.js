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
  const SPEECH_END = 2752 / 30; // 最後の「だった。」が切れた直後(元97.24秒)をフレーム境界に合わせた値
  // 実配置。[辺, 中央棟からの番号(中心から外を向いて左が負)]。ほぼ竣工順。est = 並びからの推定
  const SITES = [
    ['E', 0], ['E', -1], ['E', -2], ['E', -3], ['E', -4], ['E', -5], ['S', -4], ['W', 2], ['W', 3], ['S', -3], ['S', -2], ['W', -4], ['E', 1],
    ['S', -1], ['N', -4], ['W', -3], ['E', 2, 'est'], ['E', 3, 'est'], ['E', 4], ['W', 4, 'est'], ['W', 5], ['S', 3], ['S', 0], ['W', 8], ['S', 1, 'est'], ['S', 2],
  ];
  globalThis.TL = {
    W: 1920, H: 1080, FPS: 30, TEMPO, SPEECH_END, SILENCE: 3, DUR: SPEECH_END + 3, SITES,
    a: { square: V(5.6), plots: V(16.0), end: V(22.45), lines: [
      type('LOCATION > 奈良盆地、天理市。', 1.2, 3.1, 10),
      type('SQUARE > 一辺872m。東京ドーム16個分。', 5.75, 10.9, 50),
      type('PLAN 1954 > 68棟で、街を囲む。', 12.9, 20.2, 90),
    ] },
    c1: { roof: V(22.45), school: V(24.65), words: [V(24.81), V(25.92), V(26.83)], hosp: V(27.8), std: V(31.15), open: V(35.85), end: V(39.9) },
    b: { zoom: [V(40.9), V(43.9)], second: V(44.4), light: [V(44.55), V(46.7)], last: V(48.5), none: V(53.9), end: V(56.3) },
    zero: { line: V(56.84), scan: V(59.84), query: type('SEARCH > おやさとやかた', 63.0, 65.6, 170), hit: V(67.78), gone: V(69.5) },
    c2: { street: V(69.5), pct: V(71.69), church: V(76.25), city: V(78.75), home: V(81.8), back: V(84.25),
      log: type('LOG > 悪意のある人間は、ひとりもいない。', 84.6, 87.4, 130), end: V(92.0) },
    title: [SPEECH_END + 0.8, SPEECH_END + 1.7],
  };
})();
