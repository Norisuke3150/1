/* Component 3: moving data — count-up, bars that grow, line that draws, 2-card flip, ring gauge, stamp, document card. */
(function () {
  const COL = { gold: "#e0b13e", red: "#d9603b", text: "#F8FAFC", muted: "#CBD5E1", muted2: "#94A3B8", panel: "#2c3d5a", line: "#47597c" };
  const col = (c) => COL[c] || c || COL.gold;

  /** count-up on a text element: K.count(el, {to:9214, from:0, dec:0, prefix:'', suffix:'億円'}, t, dur) */
  K.count = function (el, o, t, dur) {
    const p = { v: o.from || 0 };
    const draw = () => { el.textContent = (o.prefix || "") + K.fmt(p.v, o.dec || 0, o.comma) + (o.suffix || ""); };
    draw();
    K.add(gsap.to(p, { v: o.to, duration: dur || 1.1, ease: o.ease || "power3.out", onUpdate: draw }), t,
      { label: "count " + o.to, sfx: o.sfx === undefined ? "count" : o.sfx, gain: o.gain || -4, stutter: !!o.stutter });
    K.render(draw);  // seek-safe (callbacks are suppressed while seeking)
    return p;
  };

  /** document / news card (tag + date + headline + sub) that swings in on a 3D hinge */
  K.docCard = function (shot, o, t) {
    const w = o.w || 1100, h = o.h || 460;
    const x = o.x === undefined ? (1920 - w) / 2 : o.x, y = o.y === undefined ? 190 : o.y;
    const card = K.box(shot.el, x, y, w, h, "panel " + (o.red ? "red" : ""), { padding: "44px 60px", transformStyle: "preserve-3d" });
    K.box(card, 0, 0, 12, h - 6, "", { background: col(o.red ? "red" : "gold"), borderRadius: "26px 0 0 26px", left: "-3px", top: "-3px", height: h + "px" });
    const head = K.el(card, "div", "", { display: "flex", justifyContent: "space-between", alignItems: "center" });
    K.el(head, "span", "tag ghost txt", null, o.tag || "資料");
    K.el(head, "span", "txt w9", { fontSize: "34px", color: col(o.red ? "red" : "gold") }, o.date || "");
    K.el(card, "div", "", { height: "2px", background: "rgba(248,250,252,0.12)", margin: "22px 0 34px" });
    const hl = K.el(card, "div", "txt w9", { fontSize: (o.size || 64) + "px", lineHeight: 1.25, textAlign: "center" }, o.head);
    let sub = null;
    if (o.sub) sub = K.el(card, "div", "txt w7", { fontSize: (o.subSize || 38) + "px", marginTop: "22px", textAlign: "center", color: o.subColor || "var(--muted)" }, o.sub);
    K.fromTo(card, { rotationY: -38, rotationX: 6, z: -400, opacity: 0, transformOrigin: "0% 50%" },
      { rotationY: 0, rotationX: 0, z: 0, opacity: 1, duration: 0.9, ease: "power3.out" }, t, { label: "doc card", sfx: "card", gain: -2 });
    return { card, head: hl, sub };
  };

  /** value card (big number + label), optional count-up */
  K.valueCard = function (parent, o, t) {
    const c = K.box(parent, o.x, o.y, o.w || 520, o.h || 300, "panel", { borderColor: col(o.border || "rgba(224,177,62,0.55)") });
    const v = K.el(c, "div", "abs txt w9", { left: 0, right: 0, top: (o.vy || 70) + "px", textAlign: "center", fontSize: (o.size || 96) + "px", color: col(o.color || "text") }, o.value);
    let l = null;
    if (o.label) l = K.el(c, "div", "abs txt w7", { left: "20px", right: "20px", top: (o.ly || 200) + "px", textAlign: "center", fontSize: (o.lsize || 34) + "px", color: "var(--muted)", lineHeight: 1.3 }, o.label);
    if (t !== undefined && t !== null)
      K.fromTo(c, { y: 60, opacity: 0, scale: 0.94 }, { y: 0, opacity: 1, scale: 1, duration: 0.7, ease: "back.out(1.4)" }, t, { label: "card " + o.value, sfx: "pop", gain: -4, stutter: !!o.stutter });
    return { card: c, value: v, label: l };
  };

  /** 2-card flip: front → back with a 3D Y rotation (e.g. "予定額" card turning to reveal the real number) */
  K.flipCard = function (parent, o, t) {
    const w = o.w || 520, h = o.h || 300;
    const f = K.box(parent, o.x, o.y, w, h, "flip");
    const mk = (cls, d) => {
      const face = K.el(f, "div", "face " + cls, { background: "var(--panel)", border: `3px solid ${col(d.border || "gold")}`, boxShadow: "0 30px 60px rgba(0,0,0,.35)" });
      K.el(face, "div", "abs txt w9", { left: 0, right: 0, top: (d.vy || 70) + "px", textAlign: "center", fontSize: (d.size || 96) + "px", color: col(d.color || "text") }, d.value);
      K.el(face, "div", "abs txt w7", { left: "20px", right: "20px", top: (d.ly || 200) + "px", textAlign: "center", fontSize: "34px", color: "var(--muted)", lineHeight: 1.3 }, d.label || "");
      return face;
    };
    const front = mk("front", o.front), back = mk("back", o.back);
    K.fromTo(f, { rotationY: 0 }, { rotationY: 180, duration: 0.9, ease: "power3.inOut" }, t, { label: "flip", sfx: "card", gain: -3 });
    // swap faces at the half-way point as well (keeps QA text counts and non-3D captures honest)
    K.tl.set(front, { opacity: 0 }, t + 0.45); K.tl.set(back, { opacity: 0 }, 0); K.tl.set(back, { opacity: 1 }, t + 0.45);
    return { el: f, front, back };
  };

  /** bars: K.bars(parent, {x,y,w,h, items:[{label, value, disp, color, at}], max, base}, t, stagger) */
  K.bars = function (parent, o, t, stagger) {
    const g = K.box(parent, o.x, o.y, o.w, o.h, "");
    const n = o.items.length, gap = o.w / n, bw = o.barW || Math.min(150, gap * 0.48);
    const max = o.max || Math.max(...o.items.map((i) => Math.abs(i.value)));
    K.box(g, -20, o.h, o.w + 40, 3, "", { background: "var(--line)" });
    o.items.forEach((it, i) => {
      const cx = gap * (i + 0.5), bh = (o.h - 70) * Math.abs(it.value) / max;
      const ti = it.at !== undefined ? it.at : t + i * (stagger === undefined ? 0.35 : stagger);
      const b = K.box(g, cx - bw / 2, o.h - bh, bw, bh, "bar", { background: col(it.color || "gold"), top: "auto", bottom: 0 });
      b.style.top = ""; b.style.bottom = "0px";
      const v = K.el(g, "div", "val txt", { left: cx + "px", bottom: bh + 14 + "px", transform: "translateX(-50%)", fontSize: (o.vsize || 50) + "px", color: col(it.color || "gold") });
      if (it.label) K.el(g, "div", "val txt w7", { left: cx + "px", top: o.h + 18 + "px", transform: "translateX(-50%)", fontSize: (o.lsize || 32) + "px", color: "var(--muted)" }, it.label);
      K.fromTo(b, { scaleY: 0 }, { scaleY: 1, duration: 1.0, ease: "power3.out" }, ti, { label: "bar " + (it.label || i), sfx: "rise", gain: -6, stutter: !!o.stutter });
      K.fromTo(v, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, ti + 0.2, { mark: false });
      if (typeof it.value === "number" && it.count !== false) {
        const m = String(it.disp || "").match(/^([^\d]*)([\d,\.]+)(.*)$/);
        if (m) K.count(v, { to: parseFloat(m[2].replace(/,/g, "")), dec: (m[2].split(".")[1] || "").length, prefix: m[1], suffix: m[3], sfx: null }, ti, 1.0);
        else v.textContent = it.disp || it.value;
      } else v.textContent = it.disp || it.value;
    });
    return g;
  };

  /** line chart that draws itself: points [{x:label, v:value, disp}] */
  K.lineChart = function (parent, o, t, dur) {
    dur = dur || 1.8;
    const NS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(NS, "svg");
    Object.assign(svg.style, { position: "absolute", left: o.x + "px", top: o.y + "px", width: o.w + "px", height: o.h + "px" });
    parent.appendChild(svg);
    const vs = o.points.map((p) => p.v), mn = o.min !== undefined ? o.min : Math.min(...vs), mx = o.max !== undefined ? o.max : Math.max(...vs);
    const X = (i) => 40 + (o.w - 80) * i / (o.points.length - 1), Y = (v) => o.h - 40 - (o.h - 110) * (v - mn) / Math.max(1e-9, mx - mn);
    const ax = document.createElementNS(NS, "path");
    ax.setAttribute("d", `M20 ${o.h - 40} H${o.w - 20}`); ax.setAttribute("stroke", COL.line); ax.setAttribute("stroke-width", 3);
    svg.appendChild(ax);
    const d = o.points.map((p, i) => (i ? "L" : "M") + X(i).toFixed(1) + " " + Y(p.v).toFixed(1)).join(" ");
    const path = document.createElementNS(NS, "path");
    path.setAttribute("d", d); path.setAttribute("fill", "none"); path.setAttribute("stroke", col(o.color || "red"));
    path.setAttribute("stroke-width", 7); path.setAttribute("stroke-linecap", "round"); path.setAttribute("stroke-linejoin", "round");
    svg.appendChild(path);
    const L = path.getTotalLength();
    path.style.strokeDasharray = L; path.style.strokeDashoffset = L;
    K.add(gsap.to(path.style, { strokeDashoffset: 0, duration: dur, ease: "power2.inOut" }), t, { label: "line draw", sfx: "draw", gain: -8 });
    o.points.forEach((p, i) => {
      const ti = t + dur * i / Math.max(1, o.points.length - 1);
      const dot = K.box(parent, o.x + X(i) - 11, o.y + Y(p.v) - 11, 22, 22, "", { borderRadius: "50%", background: col(o.color || "red"), boxShadow: "0 0 0 6px rgba(217,96,59,.25)" });
      K.fromTo(dot, { scale: 0 }, { scale: 1, duration: 0.4, ease: "back.out(2)" }, ti, { mark: i === 0 || i === o.points.length - 1, label: "dot", sfx: "pop", gain: -10 });
      if (p.disp) {
        const lab = K.el(parent, "div", "val txt", { left: o.x + X(i) + "px", top: o.y + Y(p.v) - 66 + "px", transform: "translateX(-50%)", fontSize: "38px", color: col(o.color || "red") }, p.disp);
        K.fromTo(lab, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, ti + 0.1, { mark: false });
      }
      if (p.x) K.el(parent, "div", "val txt w7", { left: o.x + X(i) + "px", top: o.y + o.h - 26 + "px", transform: "translateX(-50%)", fontSize: "28px", color: "var(--muted2)" }, p.x);
    });
    return svg;
  };

  /** ring gauge (e.g. 議決権 66.1%) */
  K.ring = function (parent, o, t) {
    const NS = "http://www.w3.org/2000/svg", r = o.r || 120, sw = o.sw || 26;
    const svg = document.createElementNS(NS, "svg");
    Object.assign(svg.style, { position: "absolute", left: o.x - r - sw + "px", top: o.y - r - sw + "px", width: 2 * (r + sw) + "px", height: 2 * (r + sw) + "px" });
    parent.appendChild(svg);
    const mk = (stroke) => { const c = document.createElementNS(NS, "circle"); c.setAttribute("cx", r + sw); c.setAttribute("cy", r + sw); c.setAttribute("r", r);
      c.setAttribute("fill", "none"); c.setAttribute("stroke", stroke); c.setAttribute("stroke-width", sw); svg.appendChild(c); return c; };
    mk("rgba(248,250,252,0.10)");
    const arc = mk(col(o.color || "red"));
    const C = 2 * Math.PI * r;
    arc.setAttribute("transform", `rotate(-90 ${r + sw} ${r + sw})`); arc.setAttribute("stroke-linecap", "round");
    arc.style.strokeDasharray = C; arc.style.strokeDashoffset = C;
    K.add(gsap.to(arc.style, { strokeDashoffset: C * (1 - o.pct / 100), duration: 1.3, ease: "power3.out" }), t, { label: "ring", sfx: o.sfx || null });
    return svg;
  };

  /** stamp (≠, 債務超過 …): drops in with overshoot + a little camera shake */
  K.stamp = function (parent, o, t) {
    const s = K.box(parent, o.x, o.y, o.w || 150, o.h || 150, "center txt w9", {
      fontSize: (o.size || 110) + "px", color: col(o.color || "red"), border: `8px solid ${col(o.color || "red")}`, borderRadius: o.round ? "50%" : "22px",
      background: "rgba(40,22,20,0.92)", lineHeight: 1 }, o.text);
    K.fromTo(s, { scale: 2.4, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: o.rot || -4, duration: 0.42, ease: "back.out(2.2)" }, t,
      { label: "stamp " + o.text, sfx: "stamp", gain: 0, stutter: !!o.stutter });
    if (o.shake !== false) {
      const sh = gsap.timeline();
      [[-12, 7], [9, -5], [-5, 3], [0, 0]].forEach(([x, y]) => sh.to(K.shk, { x, y, duration: 0.05, ease: "power1.inOut" }));
      K.add(sh, t + 0.36, { mark: false });
    }
    return s;
  };
})();
