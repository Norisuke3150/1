/* Component 5: speaker badge + 2-line subtitle (HUD, never camera-bound) + separate annotation + chapter chip.
   Built from the timeline: cards [{a, b, lines}] per cue, speaker 'host'|'ask', annotations [{a, b, text}].
   State is computed procedurally from t on every seek (fully seek-safe). */
(function () {
  const ease = (x) => { x = Math.max(0, Math.min(1, x)); return 1 - Math.pow(1 - x, 3); };
  const win = (t, a, b, fi, fo) => Math.min(ease((t - a) / fi), ease((b - t) / fo));

  K.subtitles = function (opts) {
    opts = opts || {};
    const sub = K.$("#sub"), lines = sub.querySelector(".lines"), badge = sub.querySelector(".badge");
    const anno = K.$("#anno"), ch = K.$("#chapter");
    const LABEL = Object.assign({ host: "解説", ask: "聞き手" }, opts.labels || {});
    const cues = K.TL.cues;
    const cards = [];
    cues.forEach((c) => c.cards.forEach((cd) => {
      const e = K.el(lines, "div", "card", null, cd.lines.join("<br>"));
      if (cd.lines.length > 2) K.warnings.push(`subtitle ${c.id}: ${cd.lines.length} lines`);
      cd.lines.forEach((l) => { if (l.length > 18) K.warnings.push(`subtitle ${c.id}: line over 18 chars (${l})`); });
      cards.push({ e, a: cd.a, b: cd.b, n: cd.lines.length, cue: c });
    }));
    // box visibility spans: merge cards whose gap ≤ 1.2 s
    const spans = [];
    cards.forEach((cd) => {
      const s = spans[spans.length - 1];
      if (s && cd.a - s.b <= 1.2) s.b = cd.b; else spans.push({ a: cd.a, b: cd.b });
    });
    const annos = [];
    cues.forEach((c) => (c.annotations || []).forEach((an) => annos.push(an)));
    const chapters = [];
    cues.forEach((c) => { if (!chapters.length || chapters[chapters.length - 1].section !== c.section) chapters.push({ section: c.section, t: c.start - 0.4 }); });
    let lastBadge = "", lastAnno = "", lastCh = "";

    K.render(function (t) {
      let vis = 0;
      for (const s of spans) vis = Math.max(vis, win(t, s.a - 0.05, s.b, 0.3, 0.3));
      sub.style.opacity = vis;
      sub.style.transform = `translateY(${(1 - vis) * 20}px)`;
      let cur = null;
      for (const cd of cards) {
        const o = t >= cd.a - 0.001 && t < cd.b ? win(t, cd.a, cd.b, 0.16, 0.12) : 0;
        cd.e.style.opacity = o;
        cd.e.style.transform = `translateY(calc(-50% + ${(1 - Math.min(1, (t - cd.a) / 0.16)) * 8}px))`;
        if (t >= cd.a - 0.001 && t < cd.b) cur = cd;
      }
      if (!cur) for (const cd of cards) if (cd.a <= t) cur = cd;   // keep box size/badge of the last card while fading
      if (cur) {
        sub.style.height = (cur.n > 1 ? 176 : 112) + "px";
        const key = cur.cue.speaker;
        if (key !== lastBadge) { badge.className = "badge " + key; badge.textContent = LABEL[key] || key; lastBadge = key; }
      }
      let ao = 0, at = "";
      for (const an of annos) { const o = win(t, an.a, an.b, 0.3, 0.3); if (o > ao) { ao = o; at = an.text; } }
      anno.style.opacity = ao;
      if (at && at !== lastAnno) { anno.textContent = "※ " + at; lastAnno = at; }
      let cc = null;
      for (const c of chapters) if (c.t <= t) cc = c;
      if (cc) {
        if (cc.section !== lastCh) {
          const [beat, name] = cc.section.split("｜");
          ch.querySelector(".chip").textContent = (beat || "").replace("Beat", "BEAT");
          ch.querySelector(".name").textContent = name || ""; lastCh = cc.section;
        }
        const u = ease((t - cc.t) / 0.6);
        ch.style.opacity = u; ch.style.transform = `translateX(${(1 - u) * -30}px)`;
      } else ch.style.opacity = 0;
    });
  };
})();
