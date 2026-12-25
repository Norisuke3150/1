// 映像と音声が共有する唯一のタイムライン(秒)。
(() => {
  // 決定論的なタイピング時刻: 文字ごとに小さな揺らぎ、読点・句点の後に間
  const rnd = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
  const type = (text, start, end, seed) => {
    const ch = [...text];
    const w = ch.map((c, i) => 0.65 + 0.7 * rnd(seed + i) + (i && '、。>'.includes(ch[i - 1]) ? 1.6 : 0));
    w[0] = 0;
    const sum = w.reduce((a, b) => a + b, 0);
    let acc = 0;
    return { text, times: w.map((x) => start + ((end - start) * (acc += x)) / sum) };
  };
  globalThis.TL = {
    W: 1920, H: 1080, FPS: 30, DUR: 45,
    console: { in: 0.4, lines: [
      type('# 1954年、ひとつの設計図が引かれた。', 1.2, 3.7, 10),
      type('PLAN > 全68棟の巨大回廊で、街を囲む。', 4.4, 6.9, 50),
      type('STATUS > 着工から70年。', 7.6, 9.3, 90),
    ] },
    phases: [ { t: 0, y: 1954 }, { t: 10.3, y: 1970 }, { t: 12.0, y: 2026 } ],
    flash: { cut: 14.0, hit: 14.3, holdEnd: 15.1, gone: 16.9 },
    data: { start: 18, zoom: [19.2, 23.4], second: 24, light: [25.0, 30.6], end: 34 },
    log: type('LOG > なぜ、誰も止めないのか。', 35.6, 37.7, 130),
    logIn: 35.0, logOut: [39.5, 40.0],
    title: [43.0, 44.3],
    PLANNED: 68, BUILT: 26,
  };
})();
