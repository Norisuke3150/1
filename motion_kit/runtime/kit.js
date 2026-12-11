/* motion_kit core: deterministic GSAP timeline + 3D camera + shots + 12fps stutter track + event log for SFX / QA.
   Everything is driven by K.seek(t); nothing depends on wall-clock time, so any frame can be rendered in any order. */
(function () {
  const W = 1920, H = 1080;
  gsap.defaults({ ease: "power2.inOut", duration: 0.6 });
  const K = (window.K = {
    W, H, fps: 24, stutterFps: 12,
    tl: gsap.timeline({ paused: true }),      // smooth track
    st: gsap.timeline({ paused: true }),      // 12fps stutter track (sampled on 1/12 s steps)
    events: [],      // {t, kind:'visual'|'transition'|'sfx', label, sfx, gain}
    blur: [],        // motion-blur windows {a, b, samples}
    shots: [],       // {id, el, t0, t1, pose, trans}
    renders: [],     // fn(t) called after every seek (procedural layers, counters …)
    warnings: [],
    TL: window.__TL, CFG: window.__CFG || {},
    $: (sel, root) => (root || document).querySelector(sel),
  });

  // ------------------------------------------------------------------ helpers
  K.el = function (parent, tag, cls, style, html) {
    const e = document.createElement(tag || "div");
    if (cls) e.className = cls;
    if (style) Object.assign(e.style, style);
    if (html !== undefined) e.innerHTML = html;
    (parent || document.body).appendChild(e);
    return e;
  };
  K.px = (v) => (typeof v === "number" ? v + "px" : v);
  K.box = function (parent, x, y, w, h, cls, style, html) {
    return K.el(parent, "div", "abs " + (cls || ""), Object.assign({ left: K.px(x), top: K.px(y), width: K.px(w), height: K.px(h) }, style || {}), html);
  };
  K.fmt = function (v, dec, comma) {
    const s = Number(v).toFixed(dec || 0);
    if (comma === false) return s;
    const [a, b] = s.split(".");
    return a.replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (b ? "." + b : "");
  };
  K.clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  K.smooth = (x) => { x = K.clamp(x, 0, 1); return x * x * (3 - 2 * x); };
  K.sine = (x) => 0.5 - 0.5 * Math.cos(Math.PI * K.clamp(x, 0, 1));

  // ------------------------------------------------------------------ cue timing
  K.cue = (id) => {
    const c = K.TL.cues.find((c) => c.id === id);
    if (!c) throw new Error("cue " + id + " not in timeline");
    return c;
  };
  /** time when `word` is (approximately) spoken inside a cue: char-ratio over the display text */
  K.wordT = function (id, word, lead) {
    const c = K.cue(id);
    const txt = c.text.replace(/[\s]/g, "");
    let i = txt.indexOf(word);
    if (i < 0) { K.warnings.push(`wordT: "${word}" not found in ${id}`); i = 0; }
    return c.start + c.dur * (i / Math.max(1, txt.length)) - (lead === undefined ? 0.08 : lead);
  };

  /** cut grammar: picture change for a cue. 'start' + jcut (audio leads, J-cut) or 'end' - lcut (audio trails, L-cut) */
  K.cutT = function (id, which, off) {
    const c = K.cue(id);
    if (which === "end") return c.end - (off === undefined ? K.TL.lcut : off);
    return c.start + (off === undefined ? K.TL.jcut : off);
  };

  // ------------------------------------------------------------------ timeline placement
  /** add a tween/timeline at absolute time t. opts.stutter → 12fps track. opts.mark → logged as a visual change. */
  K.add = function (anim, t, opts) {
    opts = opts || {};
    (opts.stutter ? K.st : K.tl).add(anim, Math.max(0, t));
    if (opts.mark !== false) K.mark(t, opts.label || "anim", opts.sfx, opts.gain);
    return anim;
  };
  K.to = (target, vars, t, opts) => K.add(gsap.to(target, vars), t, opts);
  K.fromTo = (target, from, to, t, opts) => K.add(gsap.fromTo(target, from, to), t, opts);
  K.set = (target, vars, t) => { K.tl.set(target, vars, Math.max(0, t)); };
  K.mark = function (t, label, sfx, gain) {
    K.events.push({ t: +t.toFixed(3), kind: "visual", label: label || "", sfx: sfx || null, gain: gain === undefined ? 0 : gain });
  };
  K.sfx = function (t, name, gain) { K.events.push({ t: +t.toFixed(3), kind: "sfx", label: name, sfx: name, gain: gain || 0 }); };
  K.render = (fn) => K.renders.push(fn);

  // ------------------------------------------------------------------ camera
  // camera pose {x,y,z,rx,ry,rz,s}: the point of the world that sits at the screen centre (1:1 when z of shot == cam z)
  const cam = (K.cam = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1 });
  const shk = (K.shk = { x: 0, y: 0 });   // camera shake offset (tweened absolutely, always returns to 0)
  const camEl = () => K.$("#cam");
  function applyCam(t) {
    // per-shot procedural drift (slow push-in + lateral sway) so the picture is never frozen
    let dx = 0, dy = 0, ds = 0, drz = 0;
    const sh = K.shotAt(t);
    if (sh && sh.drift !== false) {
      const d = Object.assign({ push: 0.035, sway: 18, lift: 6, roll: 0.25 }, sh.drift || {});
      const u = (t - sh.t0) / Math.max(0.5, sh.t1 - sh.t0);
      ds = d.push * K.sine(u);
      dx = d.sway * Math.sin(2 * Math.PI * (0.11 * (t - sh.t0)) + sh.seed);
      dy = d.lift * Math.sin(2 * Math.PI * (0.07 * (t - sh.t0)) + sh.seed * 1.7);
      drz = d.roll * Math.sin(2 * Math.PI * (0.05 * (t - sh.t0)) + sh.seed * 0.6);
    }
    const s = cam.s * (1 + ds);
    camEl().style.transform =
      `translate3d(${W / 2}px,${H / 2}px,0) scale(${s}) rotateX(${cam.rx}deg) rotateY(${cam.ry}deg) rotateZ(${cam.rz + drz}deg) ` +
      `translate3d(${-(cam.x + dx + shk.x)}px,${-(cam.y + dy + shk.y)}px,${-cam.z}px)`;
  }

  // ------------------------------------------------------------------ shots + 3D transitions
  let seed = 1;
  /**
   * K.shot({id, at, trans:{type:'fly'|'dive'|'rise'|'push'|'cut', dur}, drift})
   * Places a 1920x1080 shot in world space relative to the previous one, and moves the camera there.
   * Returns {el, t0, ready} — content should start at `ready` (camera has mostly arrived).
   */
  K.shot = function (o) {
    const prev = K.shots[K.shots.length - 1];
    const tr = Object.assign({ type: prev ? "fly" : "cut", dur: 0.9 }, o.trans || {});
    const p = prev ? prev.pose : { x: 0, y: 0, z: 0, ry: 0, rx: 0 };
    const D = { fly: [2300, 0, -200, -10, 0], flyL: [-2300, 0, -200, 10, 0], dive: [0, 0, -2600, 0, 0], rise: [0, 1500, -150, 0, 8],
      push: [0, 0, 0, 0, 0], cut: [3000, 3000, 0, 0, 0] }[tr.type] || [2300, 0, 0, 0, 0];
    const pose = prev ? { x: p.x + D[0], y: p.y + D[1], z: p.z + D[2], ry: 0, rx: 0 } : { x: 0, y: 0, z: 0, ry: 0, rx: 0 };   // shots face the camera; the move itself carries the 3D swing
    const el = K.el(K.$("#cam"), "div", "shot", {
      left: pose.x - W / 2 + "px", top: pose.y - H / 2 + "px",
      transform: `translateZ(${pose.z}px) rotateY(${pose.ry}deg) rotateX(${pose.rx}deg)`,
    });
    el.dataset.shot = o.id;
    const t0 = o.at;
    const sh = { id: o.id, el, t0, t1: 1e9, pose, trans: tr, drift: o.drift, seed: (seed++ * 2.39) % 6.28, ready: t0 };
    if (prev) prev.t1 = t0;
    K.shots.push(sh);
    // visibility windows (cheap: only 2 shots exist on screen at a time)
    K.set(el, { visibility: "visible" }, prev && tr.type !== "cut" ? t0 - 0.02 : t0);
    if (prev) K.set(prev.el, { visibility: "hidden" }, tr.type === "cut" ? t0 : t0 + tr.dur + 0.02);
    if (!prev) { el.style.visibility = "visible"; Object.assign(cam, { x: pose.x, y: pose.y, z: pose.z }); return sh; }

    const d = tr.dur;
    if (tr.type === "cut") {
      K.add(gsap.set(cam, { x: pose.x, y: pose.y, z: pose.z, ry: 0, rx: 0 }), t0, { label: "cut " + o.id, sfx: "tick", gain: -6 });
      K.add(gsap.fromTo(cam, { s: 1.06 }, { s: 1, duration: 0.5, ease: "power3.out" }), t0, { mark: false });
      sh.ready = t0 + 0.05;
      return sh;
    }
    const lab = "transition " + tr.type + " → " + o.id;
    // position: smooth ease-in-out; a mid-way pull-back (z) and yaw swing give the 3D arc
    K.add(gsap.to(cam, { x: pose.x, y: pose.y, z: pose.z, duration: d, ease: "power3.inOut" }), t0,
      { label: lab, sfx: tr.type === "dive" ? "whoosh_deep" : "whoosh", gain: tr.gain || 0 });
    const swing = { fly: [0, 9, 0], flyL: [0, -9, 0], rise: [-7, 0, 0], dive: [0, 0, 0], push: [0, 0, 0] }[tr.type] || [0, 0, 0];
    const tl = gsap.timeline();
    tl.to(cam, { rx: swing[0], ry: swing[1], s: tr.type === "dive" ? 1 : 0.86, duration: d * 0.5, ease: "power2.in" })
      .to(cam, { rx: 0, ry: 0, s: 1, duration: d * 0.5, ease: "power2.out" });
    K.add(tl, t0, { mark: false });
    if (tr.type === "dive") K.add(gsap.to(prev.el, { autoAlpha: 0, duration: d * 0.45, ease: "power2.in" }), t0, { mark: false });
    K.blur.push({ a: t0 + d * 0.12, b: t0 + d * 0.88, samples: tr.samples || 12, shutter: 0.5 });
    sh.ready = t0 + d * 0.62;
    return sh;
  };
  K.shotAt = function (t) {
    let s = null;
    for (const sh of K.shots) if (sh.t0 <= t + 1e-6) s = sh;
    return s;
  };
  /** small camera accent inside a shot (punch-in / pan to a region). Logged as a visual change. */
  /** camera target inside a shot: centre the screen on shot-local point (lx, ly) at magnification s */
  K.camTo = function (shot, t, lx, ly, s, opts) {
    opts = opts || {};
    K.add(gsap.to(cam, { x: shot.pose.x + lx - W / 2, y: shot.pose.y + ly - H / 2, s: s || 1, duration: opts.dur || 1.1, ease: opts.ease || "power3.inOut" }), t,
      { label: opts.label || "camera move", sfx: opts.sfx === undefined ? null : opts.sfx, gain: opts.gain || -8 });
  };
  K.camMove = function (t, vars, opts) {
    K.add(gsap.to(cam, Object.assign({ duration: 1.2, ease: "power2.inOut" }, vars)), t, Object.assign({ label: "camera" }, opts || {}));
  };

  // ------------------------------------------------------------------ background procedural light
  K.render(function (t) {
    const a = K.$("#glowA"), b = K.$("#glowB");
    a.style.transform = `translate(${-200 + 260 * Math.sin(t * 0.045)}px, ${-500 + 120 * Math.cos(t * 0.06)}px)`;
    b.style.transform = `translate(${900 + 220 * Math.cos(t * 0.038)}px, ${100 + 160 * Math.sin(t * 0.05)}px)`;
  });

  // ------------------------------------------------------------------ seek
  K.seek = function (t) {
    K.tl.seek(t, true);
    K.st.seek(Math.floor(t * K.stutterFps + 1e-6) / K.stutterFps, true);
    applyCam(t);
    for (const f of K.renders) f(t);
  };

  // ------------------------------------------------------------------ QA helpers (used by capture --qa)
  function effOpacity(e) {
    let o = 1;
    for (let n = e; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.visibility === "hidden" || cs.display === "none") return 0;
      o *= parseFloat(cs.opacity);
      if (o < 0.05) return 0;
    }
    return o;
  }
  /** characters of graphic text visible on screen (subtitles/annotations excluded) + phrase count of kinetic type */
  K.textLoad = function () {
    let chars = 0, phrases = 0; const items = [];
    document.querySelectorAll("#cam .txt").forEach((e) => {
      const r = e.getBoundingClientRect();
      if (r.right < 0 || r.left > W || r.bottom < 0 || r.top > H || r.width < 2) return;
      if (effOpacity(e) < 0.35) return;
      const s = e.textContent.replace(/\s/g, "");
      chars += s.length; items.push(s);
      if (e.classList.contains("kt-ph")) phrases++;
    });
    return { chars, phrases, items };
  };
  K.linearTweens = function () {
    const bad = [];
    for (const tl of [K.tl, K.st])
      for (const c of tl.getChildren(true, true, false)) {
        const e = c.vars && c.vars.ease;
        if (c.duration() > 0.05 && (e === "none" || e === "linear" || e === "power0")) bad.push((c.startTime() || 0).toFixed(2));
      }
    return bad;
  };
})();
