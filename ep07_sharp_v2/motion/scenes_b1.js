/* シャープ回 v2 — Beat 1 (B001_01–B001_12 + title) on motion_kit.
   Every visual is anchored to the narration (cue starts / spoken words), never to fixed seconds. */
window.buildScenes = function (K) {
  const C = (id) => K.cue(id);
  const W = (id, w, lead) => K.wordT(id, w, lead);

  // ---------------------------------------------------------------- S1 map: Japan → Kansai → Sakai (moving from frame 1)
  const s1 = K.shot({ id: "map", at: 0, drift: { push: 0.02, sway: 10 } });
  K.map(s1, {
    source: "jpn",
    views: [
      { at: "27", k: 0.95, off: [-60, 40] },
      { t: 0.0, at: "27140", k: 6.2, off: [26, 4], dur: 3.6, ease: "power2.inOut", sfx: "zoom" },
    ],
    regions: [{ code: "27", t: 2.0, dur: 1.3 }],
    pins: [{ at: "27140", t: 3.0, label: "大阪・堺", sub: "堺工場", dx: -230, dy: -150 }],
  });
  const doc = K.docCard(s1, { x: 1010, y: 200, w: 780, h: 370, tag: "報道", date: "2025年3月", head: "土地・建物を売却", size: 66,
    sub: "ソフトバンクへ", subSize: 48, subColor: "var(--text)" }, C("B001_01").cards[1].a - 0.3);
  const m1 = K.markWord(doc.sub, "ソフトバンク", "gold");
  K.highlight(m1, W("B001_01", "ソフトバンク"), { label: "ソフトバンク" });

  // ---------------------------------------------------------------- S2 1,000億円 count-up (J-cut: audio leads the dive)
  const s2 = K.shot({ id: "price", at: K.cutT("B001_02"), trans: { type: "dive", dur: 0.85 } });
  K.kinetic(s2, { cue: "B001_02", y: 250, lines: [[{ t: "価格は", w: 700, c: "muted", size: 70 }]], hold: null });
  const big = K.box(s2.el, 0, 380, 1920, 260, "center txt w9", { fontSize: "220px", color: "var(--gold)", letterSpacing: "-0.01em" });
  K.count(big, { to: 1000, suffix: "億円" }, W("B001_02", "1,000", 0.15), 1.0);
  K.fromTo(big, { scale: 0.86, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: "expo.out" }, W("B001_02", "1,000", 0.15), { mark: false });
  const ul = K.box(s2.el, 560, 640, 800, 14, "", { background: "var(--gold)", borderRadius: "7px", transformOrigin: "0 50%" });
  K.fromTo(ul, { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: "power3.inOut" }, C("B001_02").end - 0.35, { label: "underline", sfx: "marker", gain: -4 });

  // ---------------------------------------------------------------- S3 glass vs tatami (tatami land on 12fps stutter)
  const s3 = K.shot({ id: "glass", at: K.cutT("B001_03"), trans: { type: "fly", dur: 0.9 } });
  const gw = 2880 * 0.13, gh = 3130 * 0.13;     // gen-10 mother glass 2,880 × 3,130 mm
  const glass = K.box(s3.el, 520 - gw / 2, 470 - gh / 2, gw, gh, "", { background: "linear-gradient(135deg, rgba(150,190,230,.55), rgba(70,110,150,.55))",
    border: "4px solid var(--text)", borderRadius: "8px", boxShadow: "0 30px 60px rgba(0,0,0,.4)" });
  const gl = K.el(glass, "div", "abs txt w9 center", { inset: 0, fontSize: "54px" }, "ガラス 1枚");
  K.fromTo(glass, { y: 80, opacity: 0, rotationX: 25 }, { y: 0, opacity: 1, rotationX: 0, duration: 0.8, ease: "power3.out" }, s3.ready, { label: "glass", sfx: "card" });
  const glab = K.box(s3.el, 520 - 300, 470 + gh / 2 + 26, 600, 60, "center txt w7", { fontSize: "36px", color: "var(--muted)" }, "第10世代ガラス基板");
  K.fromTo(glab, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, s3.ready + 0.4, { mark: false });
  const eq = K.box(s3.el, 800, 400, 160, 140, "center txt w9", { fontSize: "110px", color: "var(--gold)" }, "＝");
  K.fromTo(eq, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2)" }, W("B001_03", "畳5枚分", 0.25), { label: "equals", sfx: "pop" });
  const tw = 910 * 0.13, th = 1820 * 0.13, tx0 = 1330, ty0 = 470;
  [[-1, -0.5], [0, -0.5], [1, -0.5], [-0.5, 0.5], [0.5, 0.5]].forEach(([px, py], i) => {
    const m = K.box(s3.el, tx0 + px * (tw + 10) - tw / 2, ty0 + py * (th + 10) - th / 2, tw, th, "", {
      background: "linear-gradient(180deg,#8a9a52,#6f7f3e)", border: "3px solid #3f4a22", borderRadius: "4px" });
    K.box(m, 6, th / 2 - 2, tw - 18, 3, "", { background: "rgba(40,50,20,.6)" });
    K.fromTo(m, { y: -90, opacity: 0, rotation: -8 }, { y: 0, opacity: 1, rotation: 0, duration: 0.5, ease: "back.out(1.6)" },
      W("B001_03", "畳5枚分", 0.1) + i * 0.16, { stutter: true, label: "tatami " + (i + 1), sfx: "pop", gain: -6 });
  });
  const tl5 = K.box(s3.el, tx0 - 200, ty0 + th + 40, 400, 70, "center txt w9", { fontSize: "50px", color: "var(--gold)" }, "畳 5枚分");
  K.fromTo(tl5, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, W("B001_03", "畳5枚分") + 0.9, { mark: false });
  const first = K.box(s3.el, 760, 120, 400, 70, "center", {});
  K.el(first, "span", "tag txt", { fontSize: "36px", padding: "10px 28px" }, "世界初 第10世代");
  K.fromTo(first, { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: "back.out(2)" }, W("B001_03", "世界初"), { label: "世界初", sfx: "pop" });

  // ---------------------------------------------------------------- S4–S6 two numbers that cannot be subtracted
  const s4 = K.shot({ id: "cards", at: K.cutT("B001_04"), trans: { type: "rise", dur: 0.9 } });
  const fl = K.flipCard(s4.el, { x: 330, y: 200, w: 560, h: 330,
    front: { value: "？", label: "2007年", color: "muted", size: 110, border: "#47597c" },
    back: { value: "3,800億円", label: "2007年", color: "text", size: 92 } }, W("B001_04", "3,800", 0.25));
  K.fromTo(fl.el, { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, s4.ready, { label: "card left", sfx: "card" });
  const right = K.valueCard(s4.el, { x: 1030, y: 200, w: 560, h: 330, value: "1,000億円", label: "2025年", color: "gold", size: 92, border: "gold" }, s4.ready + 0.25);
  const minus = K.box(s4.el, 890, 300, 140, 130, "center txt w9", { fontSize: "100px", color: "var(--muted2)" }, "−");
  K.fromTo(minus, { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }, W("B001_04", "差し引き"), { label: "minus", sfx: "tick" });
  const q = K.kinetic(s4, { cue: "B001_04", y: 590, lines: [[{ t: "いくら損した？", w: 900, size: 64, c: "text", key: "いくら損した" }]], hold: null, exitAt: C("B001_05").start });
  // S5: ≠ stamp replaces the minus (sub-bass + small shake + camera punch-in)
  const tNe = W("B001_05", "できません", 0.05);
  K.to(minus, { opacity: 0, duration: 0.15, ease: "power2.in" }, tNe - 0.15, { mark: false });
  K.stamp(s4.el, { x: 885, y: 290, w: 150, h: 150, text: "≠", size: 112, round: true }, tNe);
  K.sfx(tNe, "subbass", 0);
  K.camTo(s4, tNe + 0.05, 960, 400, 1.1, { dur: 0.9, label: "punch in" });
  // S6: scopes attach to each card, highlighter on the difference
  K.camTo(s4, C("B001_06").start + 0.2, 960, 470, 1.0, { dur: 1.2, label: "pull back" });
  const lab = (x, txt, col, t) => {
    const e = K.box(s4.el, x, 560, 560, 90, "center", {});
    const sp = K.el(e, "span", "kt-ph txt w9", { fontSize: "52px" });
    const h = K.el(sp, "span", "hl", { background: col, opacity: 0.6 });
    K.el(sp, "span", "t", null, txt);
    K.fromTo(e, { y: -30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, t, { label: "scope " + txt, sfx: "type_click" });
    K.highlight(h, t + 0.3, { label: txt });
  };
  K.to([fl.back.lastChild, right.label], { opacity: 0, duration: 0.3, ease: "power2.in" }, W("B001_06", "工場全体") - 0.3, { mark: false });
  lab(330, "工場全体", "var(--line)", W("B001_06", "工場全体"));
  lab(1030, "土地・建物のみ", "var(--gold)", W("B001_06", "土地と建物"));
  K.kinetic(s4, { cue: "B001_06", y: 700, lines: [[{ t: "中身が違う", w: 900, size: 64, hl: "red", key: "中身が違" }]], hold: null });

  // ---------------------------------------------------------------- S7–S10 what can be counted (L-cut: picture leaves before B001_06 ends)
  const s7 = K.shot({ id: "count", at: K.cutT("B001_06", "end"), trans: { type: "dive", dur: 0.9 } });
  K.kinetic(s7, { cue: "B001_07", y: 70, lines: [[{ t: "数えられるもの", w: 900, size: 60, c: "text", key: "数えられる" }]], hold: null, exitAt: K.wordT("B001_08", "2期合計", 0.2) - 0.6 });
  const FX = [400, 960, 1520], FY = 200, FW = 500, FH = 560;
  const frames = FX.map((cx, i) => {
    const f = K.box(s7.el, cx - FW / 2, FY, FW, FH, "", { border: "3px dashed rgba(203,213,225,.35)", borderRadius: "26px", background: "rgba(20,29,44,.35)" });
    K.fromTo(f, { y: 50, opacity: 0, scale: 0.94 }, { y: 0, opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.5)" }, s7.t0 + 0.1 + i * 0.18,
      { stutter: true, label: "frame " + (i + 1), sfx: "pop", gain: -8 });
    f.inner = K.box(f, 0, 0, FW, FH, "", { opacity: 0 });
    return f;
  });
  const light = (i, t) => {
    K.to(frames[i].inner, { opacity: 1, duration: 0.35, ease: "power2.out" }, t, { mark: false });
    K.to(frames[i], { borderColor: "#d9603b", borderStyle: "solid", backgroundColor: "rgba(60,28,26,0.55)", boxShadow: "0 0 60px rgba(217,96,59,.35)", duration: 0.5, ease: "power2.out" }, t,
      { label: "light " + (i + 1), sfx: "card", gain: -6 });
  };
  // frame 1: 9,214億円 = two years of losses (bars)
  const t8 = W("B001_08", "2期合計", 0.2);
  K.camTo(s7, t8 - 0.5, FX[0], FY + FH / 2 + 60, 1.42, { dur: 1.1, label: "to frame 1" });
  light(0, t8);
  const v1 = K.box(frames[0].inner, 0, 34, FW, 90, "center txt w9", { fontSize: "72px", color: "var(--red)" });
  K.count(v1, { to: 9214, suffix: "億円" }, W("B001_08", "9,214", 0.15), 1.2);
  K.fromTo(v1, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, W("B001_08", "9,214", 0.15), { mark: false });
  K.box(frames[0].inner, 0, 130, FW, 44, "center txt w7", { fontSize: "30px", color: "var(--muted)" }, "純損失（2期）");
  K.bars(frames[0].inner, { x: 50, y: 210, w: 400, h: 250, barW: 110, vsize: 34, lsize: 24, max: 5453,
    items: [{ label: "12年3月期", value: 3760, disp: "▲3,760", color: "red" }, { label: "13年3月期", value: 5453, disp: "▲5,453", color: "red" }] }, t8 + 0.4, 0.45);
  // frame 2: 約5,000人 (dot matrix: 1 dot = 100人)
  const t9 = C("B001_09").start;
  K.camTo(s7, t9 - 0.35, FX[1], FY + FH / 2 + 60, 1.42, { dur: 1.0, label: "to frame 2" });
  K.to(frames[0].inner.lastChild, { opacity: 0, y: 20, duration: 0.45, ease: "power2.inOut" }, t9 - 0.45, { mark: false });   // bars leave, the total stays
  light(1, t9 + 0.2);
  const v2 = K.box(frames[1].inner, 0, 34, FW, 90, "center txt w9", { fontSize: "72px", color: "var(--red)" });
  K.count(v2, { to: 5000, prefix: "約", suffix: "人" }, t9 + 0.25, 1.0);
  K.box(frames[1].inner, 0, 130, FW, 44, "center txt w7", { fontSize: "30px", color: "var(--muted)" }, "削減計画");
  for (let r = 0; r < 5; r++) for (let c = 0; c < 10; c++) {
    const d = K.box(frames[1].inner, 70 + c * 38, 220 + r * 46, 24, 24, "", { borderRadius: "50%", background: "var(--red)" });
    K.fromTo(d, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2)" }, t9 + 0.35 + r * 0.12 + c * 0.02, { stutter: true, mark: c === 0 && r === 0, label: "dots" });
  }
  K.box(frames[1].inner, 0, 470, FW, 40, "center txt w5", { fontSize: "24px", color: "var(--muted2)" }, "● 1つ = 100人");
  const legend = frames[1].inner.lastChild;
  // frame 3: 66.1% voting rights (ring)
  const t10 = C("B001_10").start;
  K.camTo(s7, t10 - 0.35, FX[2], FY + FH / 2 + 60, 1.42, { dur: 1.0, label: "to frame 3" });
  K.to(legend, { opacity: 0, duration: 0.4, ease: "power2.inOut" }, t10 - 0.45, { mark: false });
  light(2, t10 + 0.2);
  K.ring(frames[2].inner, { x: FW / 2, y: 300, r: 120, sw: 28, pct: 66.1, color: "red" }, t10 + 0.3);
  const v3 = K.box(frames[2].inner, 0, 255, FW, 90, "center txt w9", { fontSize: "62px", color: "var(--text)" });
  K.count(v3, { to: 66.1, dec: 1, suffix: "％" }, t10 + 0.3, 1.3);
  K.box(frames[2].inner, 0, 34, FW, 90, "center txt w9", { fontSize: "60px", color: "var(--red)" }, "議決権");
  K.camTo(s7, C("B001_10").end - 0.9, 960, 480, 1.0, { dur: 1.0, label: "pull back all" });

  // ---------------------------------------------------------------- S11–S12 factory + three keys (premises)
  const s11 = K.shot({ id: "factory", at: K.cutT("B001_11"), trans: { type: "fly", dur: 0.9 } });
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(NS, "svg");
  Object.assign(svg.style, { position: "absolute", left: "560px", top: "330px", width: "800px", height: "420px" });
  s11.el.appendChild(svg);
  const fp = document.createElementNS(NS, "path");
  fp.setAttribute("d", "M20 400 V190 L150 110 V190 L280 110 V190 L410 110 V190 L540 110 V40 H620 V190 H780 V400 Z");
  fp.setAttribute("fill", "rgba(44,61,90,0.0)"); fp.setAttribute("stroke", "#F8FAFC"); fp.setAttribute("stroke-width", "6"); fp.setAttribute("stroke-linejoin", "round");
  svg.appendChild(fp);
  const FL = fp.getTotalLength();
  fp.style.strokeDasharray = FL; fp.style.strokeDashoffset = FL;
  K.add(gsap.to(fp.style, { strokeDashoffset: 0, duration: 1.4, ease: "power2.inOut" }), s11.ready - 0.1, { label: "factory draw", sfx: "draw", gain: -6 });
  K.add(gsap.to(fp, { attr: { fill: "rgba(44,61,90,0.95)" }, duration: 0.6, ease: "power2.out" }), s11.ready + 1.1, { mark: false });
  const top = K.box(s11.el, 760, 760, 400, 60, "center", {});
  K.el(top, "span", "tag txt", { fontSize: "32px" }, "国内トップ");
  K.fromTo(top, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, W("B001_11", "国内トップ"), { label: "国内トップ", sfx: "pop" });
  const keys = ["価格", "為替", "規模"].map((name, i) => {
    const k = K.box(s11.el, 700 + i * 210, 470, 110, 230, "", { transformOrigin: "50% 100%" });
    const ks = document.createElementNS(NS, "svg");
    Object.assign(ks.style, { position: "absolute", left: 0, top: 0, width: "110px", height: "230px" });
    ks.innerHTML = `<circle cx="55" cy="40" r="32" fill="none" stroke="#CBD5E1" stroke-width="12"/><rect x="49" y="70" width="12" height="150" fill="#CBD5E1"/>` +
      `<rect x="61" y="170" width="26" height="12" fill="#CBD5E1"/><rect x="61" y="198" width="18" height="12" fill="#CBD5E1"/>`;
    k.appendChild(ks);
    const chip = K.box(s11.el, 700 + i * 210 - 20, 272, 150, 56, "center", {});
    const c = K.el(chip, "span", "tag ghost txt", { fontSize: "30px", color: "var(--text)", borderColor: "#CBD5E1" }, name);
    const t = W("B001_11", "なぜ", 0.0) + i * 0.32;
    K.fromTo(k, { y: -520, rotation: -25, opacity: 0 }, { y: -120, rotation: 0, opacity: 1, duration: 0.55, ease: "power3.in" }, t, { stutter: true, label: "key " + name, sfx: "stamp", gain: -10 });
    K.fromTo(chip, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, t + 0.5, { mark: false });
    return { k, ks, c, chip };
  });
  // S12: the answer — the three keys light up gold; kinetic line on top
  K.camTo(s11, C("B001_12").start + 0.1, 960, 560, 1.04, { dur: 2.2, ease: "power2.inOut", label: "slow push" });
  K.kinetic(s11, { cue: "B001_12", y: 70, lines: [[{ t: "工場に埋め込まれた", w: 700, size: 62, key: "工場に埋め込まれた" }, { t: "3つの前提", w: 900, size: 92, c: "gold", key: "3つの前提", hl: "rgba(224,177,62,0.28)" }]], hold: null });
  const tg = W("B001_12", "3つの前提", 0.0);
  keys.forEach(({ ks, c }, i) => {
    K.add(gsap.to(ks.querySelectorAll("circle,rect"), { attr: { stroke: "#e0b13e", fill: (j, e) => (e.tagName === "circle" ? "none" : "#e0b13e") }, duration: 0.4, ease: "power2.out" }), tg + 0.15 + i * 0.18,
      { label: "key glow " + (i + 1), sfx: i === 0 ? "sting" : null, gain: -8 });
    K.to(c, { color: "#141d2c", backgroundColor: "#e0b13e", borderColor: "#e0b13e", duration: 0.3, ease: "power2.out" }, tg + 0.15 + i * 0.18, { mark: false });
  });
  K.to(fp, { attr: { stroke: "#94A3B8" }, duration: 0.6, ease: "power2.inOut" }, W("B001_12", "そのものじゃない"), { label: "factory dims" });

  // ---------------------------------------------------------------- title card
  const st = K.shot({ id: "title", at: C("B001_12").end + 0.45, trans: { type: "dive", dur: 1.0 } });
  K.sfx(st.t0 - 1.6, "riser", -4);
  K.kinetic(st, { y: 330, at: st.ready, hold: null, sfx: false, lines: [
    [{ t: "世界初の工場が、", w: 700, size: 92 }],
    [{ t: "会社を売らせた", w: 900, size: 150, c: "gold", at: st.ready + 0.45 }],
  ] });
  K.sfx(st.ready + 0.45, "stamp", -6);
  const subt = K.box(st.el, 0, 720, 1920, 60, "center txt w5", { fontSize: "40px", color: "var(--muted)" }, "シャープ「堺」");
  K.fromTo(subt, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }, st.ready + 1.1, { label: "title sub" });
  const line = K.box(st.el, 660, 700, 600, 4, "", { background: "var(--gold)", transformOrigin: "50% 50%" });
  K.fromTo(line, { scaleX: 0 }, { scaleX: 1, duration: 0.9, ease: "power3.inOut" }, st.ready + 0.9, { label: "title rule", sfx: "marker", gain: -8 });
  K.camTo(st, st.ready + 0.5, 960, 520, 1.05, { dur: 3.2, ease: "sine.inOut", label: "title drift" });
};
