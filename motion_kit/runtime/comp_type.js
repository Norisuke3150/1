/* Component 1: kinetic typography   Component 2: highlighter
   Rules enforced here: one family, weights 500/700/900 only, 3–7 phrases per screen (QA warns otherwise),
   phrase-level reveals (never per character), a one-beat hold after the narration ends. */
(function () {
  const WEIGHTS = { light: 500, normal: 700, bold: 900, 500: 500, 700: 700, 900: 900 };
  const COLORS = { text: "var(--text)", gold: "var(--gold)", red: "var(--red)", muted: "var(--muted)" };

  /**
   * K.kinetic(shot, {
   *   cue: 'B001_05',                       // timing source (phrases auto-timed by where they are spoken)
   *   lines: [[{t:'その引き算は', w:700}], [{t:'できません', w:900, c:'red', size:170, hl:'red'}]],
   *   y: 330, size: 110, enter: 'rise'|'slide'|'scale', stutter: false,
   *   hold: 0.5,                            // beat after cue end before exit (null = keep until shot ends)
   *   at: optional absolute start
   * })
   */
  K.kinetic = function (shot, o) {
    const c = o.cue ? K.cue(o.cue) : null;
    const root = K.el(shot.el, "div", "kt", { top: K.px(o.y === undefined ? 300 : o.y) });
    const phs = [];
    let n = 0;
    o.lines.forEach((line) => {
      const ln = K.el(root, "div", "kt-line");
      line.forEach((p) => {
        n++;
        const size = p.size || o.size || 110;
        const ph = K.el(ln, "span", "kt-ph txt", { fontSize: size + "px", fontWeight: WEIGHTS[p.w || 700], color: COLORS[p.c || "text"] || p.c });
        let hl = null;
        if (p.hl) hl = K.el(ph, "span", "hl", { background: COLORS[p.hl] || p.hl, opacity: p.hl === "gold" ? 0.55 : 0.7 });
        const tx = K.el(ph, "span", "t", null, p.t);
        if (p.hl) tx.style.color = p.hlText ? (COLORS[p.hlText] || p.hlText) : "var(--text)";
        phs.push({ p, ph, hl });
      });
    });
    if (n > 7) K.warnings.push(`kinetic ${o.cue || ""}: ${n} phrases (> 7)`);
    if (n < 1) return root;
    const start = o.at !== undefined ? o.at : Math.max(shot.ready, c ? c.start : shot.ready);
    phs.forEach(({ p, ph, hl }, i) => {
      let t = p.at !== undefined ? p.at : c && p.word !== false ? Math.max(start + i * 0.12, K.wordT(c.id, p.key || p.t, 0.1)) : start + i * 0.22;
      t = Math.max(t, shot.ready);
      const from = { rise: { y: 46, opacity: 0, scale: 0.97 }, slide: { x: -60, opacity: 0 }, scale: { scale: 1.25, opacity: 0 }, drop: { y: -60, opacity: 0 } }[p.enter || o.enter || "rise"];
      const to = { x: 0, y: 0, scale: 1, opacity: 1, duration: 0.55, ease: "expo.out" };
      K.fromTo(ph, from, to, t, { stutter: !!(p.stutter || o.stutter), label: "type: " + p.t, sfx: o.sfx === false ? null : "type_click", gain: -2 });
      if (hl) K.highlight(hl, t + (p.hlDelay === undefined ? 0.22 : p.hlDelay), { label: p.t });
    });
    if (o.exitAt !== undefined || (c && o.hold !== null)) {
      const tEnd = (o.exitAt !== undefined ? o.exitAt : c.end + (o.hold === undefined ? 0.5 : o.hold));
      if (tEnd < shot.t1 - 0.05 || o.exitAt !== undefined)
        K.add(gsap.to(root, { opacity: 0, y: -24, duration: 0.4, ease: "power2.in" }), tEnd, { label: "type exit" });
    }
    root.phrases = phs;
    return root;
  };

  /** Highlighter: marker swept behind the glyphs (left→right, ease in-out), synced to the spoken word. */
  K.highlight = function (hlEl, t, opts) {
    opts = opts || {};
    K.fromTo(hlEl, { scaleX: 0 }, { scaleX: 1, duration: opts.dur || 0.42, ease: "power2.inOut" }, t,
      { label: "highlight " + (opts.label || ""), sfx: "marker", gain: -3, stutter: !!opts.stutter });
  };
  /** Wrap a word of an existing text element in a highlight span; returns the marker element. */
  K.markWord = function (el, word, color) {
    const html = el.innerHTML;
    const i = html.indexOf(word);
    if (i < 0) { K.warnings.push("markWord: " + word); return null; }
    el.innerHTML = html.slice(0, i) + `<span class="kt-ph" style="line-height:inherit"><span class="hl" style="background:${COLORS[color] || color};opacity:0.6"></span><span class="t">${word}</span></span>` + html.slice(i + word.length);
    return el.querySelector(".hl");
  };
})();
