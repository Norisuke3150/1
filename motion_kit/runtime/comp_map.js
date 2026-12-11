/* Component 4: animated map — camera-like zoom inside the map, border/region draw, pins, routes, callouts.
   Sources: 'jpn' (jpn-atlas, pre-projected planar Japan with prefecture / municipality codes)
            'world' (world-atlas countries-50m, Mercator).  Pins by municipality/prefecture code or [lon, lat]. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const svgEl = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };

  function geo(o) {
    if (o.source === "world") {
      const topo = K.data.world;
      const proj = d3.geoMercator().center(o.center0 || [128, 33]).scale(o.scale0 || 1500).translate([425, 340]);
      return { topo, path: d3.geoPath(proj), proj, land: topojson.feature(topo, topo.objects.countries), mesh: topojson.mesh(topo, topo.objects.countries, (a, b) => a !== b),
        find: (code) => topojson.feature(topo, { type: "GeometryCollection", geometries: topo.objects.countries.geometries.filter((g) => g.properties.name === code) }) };
    }
    const topo = K.data.jpn;
    const path = d3.geoPath(null);
    const muni = topo.objects.municipalities, pref = topo.objects.prefectures;
    return { topo, path, proj: null, land: topojson.feature(topo, topo.objects.country), mesh: topojson.mesh(topo, pref, (a, b) => a !== b),
      find: (code) => {
        const coll = code.length <= 2 ? pref : muni;
        const gs = coll.geometries.filter((g) => g.id === code);
        return { type: "Feature", geometry: topojson.merge(topo, gs) };
      } };
  }

  /**
   * K.map(shot, {source, x, y, w, h,
   *   views: [{t, at: code | [x,y] | [lon,lat], k}],      // zoom keyframes (k = magnification vs whole map)
   *   regions: [{code, t, color}],                          // fill + border draw
   *   pins: [{at, t, label, sub, dx, dy, color}],           // pin + elbow callout + label
   *   routes: [{from, to, t, color}] })
   */
  K.map = function (shot, o) {
    const G = geo(o);
    const wrap = K.box(shot.el, o.x || 0, o.y || 0, o.w || 1920, o.h || 1080, "", { overflow: "hidden", borderRadius: o.round ? "26px" : 0 });
    const svg = svgEl("svg", { width: o.w || 1920, height: o.h || 1080 }, wrap);
    const g = svgEl("g", {}, svg);
    const W = o.w || 1920, H = o.h || 1080;
    svgEl("path", { d: G.path(G.land), fill: "#2b3b55", stroke: "none" }, g);
    const mesh = svgEl("path", { d: G.path(G.mesh), fill: "none", stroke: "rgba(203,213,225,0.35)" }, g);
    const coast = svgEl("path", { d: G.path(G.land), fill: "none", stroke: "rgba(248,250,252,0.55)" }, g);
    const overlay = K.box(wrap, 0, 0, W, H, "");
    const osvg = svgEl("svg", { width: W, height: H, style: "position:absolute;left:0;top:0" }, overlay);

    const pt = (at) => {
      if (typeof at === "string") return G.path.centroid(G.find(at));
      if (G.proj && Math.abs(at[0]) <= 180 && at.length === 2 && o.source === "world") return G.proj(at);
      return at;
    };
    // view proxy (tweened), applied on every seek
    const vpt = (v) => { const p = pt(v.at).slice(); if (v.off) { p[0] += v.off[0]; p[1] += v.off[1]; } return p; };
    const v0 = o.views[0];
    const view = { cx: vpt(v0)[0], cy: vpt(v0)[1], k: v0.k };
    for (let i = 1; i < o.views.length; i++) {
      const vi = o.views[i], p = vpt(vi);
      K.add(gsap.to(view, { cx: p[0], cy: p[1], k: vi.k, duration: vi.dur || 2.2, ease: vi.ease || "power2.inOut" }), vi.t, { label: "map zoom", sfx: vi.sfx === undefined ? "zoom" : vi.sfx, gain: -6 });
    }
    const base = Math.min(W / 850, H / 680);
    const toScreen = (p) => [W / 2 + (p[0] - view.cx) * base * view.k, H / 2 + (p[1] - view.cy) * base * view.k];
    const scaled = [];   // [element, px width]
    scaled.push([mesh, 1.6], [coast, 2.2]);

    (o.regions || []).forEach((r) => {
      const f = G.find(r.code);
      const fill = svgEl("path", { d: G.path(f), fill: r.fill || "rgba(224,177,62,0.22)", stroke: "none", opacity: 0 }, g);
      const edge = svgEl("path", { d: G.path(f), fill: "none", stroke: r.color || "#e0b13e", "stroke-linejoin": "round" }, g);
      const L = edge.getTotalLength();
      edge.style.strokeDasharray = L; edge.style.strokeDashoffset = L;
      K.add(gsap.to(edge.style, { strokeDashoffset: 0, duration: r.dur || 1.4, ease: "power2.inOut" }), r.t, { label: "border draw " + r.code, sfx: "draw", gain: -8 });
      K.add(gsap.to(fill, { attr: { opacity: 1 }, duration: 0.8, ease: "power2.out" }), r.t + 0.6, { mark: false });
      scaled.push([edge, r.width || 4]);
    });

    const pins = (o.pins || []).map((p) => {
      const P = pt(p.at), c = p.color || "#e0b13e";
      const dot = K.box(overlay, 0, 0, 26, 26, "", { borderRadius: "50%", background: c, boxShadow: "0 0 0 6px rgba(20,29,44,.8)", marginLeft: "-13px", marginTop: "-13px" });
      const ring = K.box(overlay, 0, 0, 26, 26, "", { borderRadius: "50%", border: `4px solid ${c}`, marginLeft: "-13px", marginTop: "-13px" });
      const line = svgEl("polyline", { fill: "none", stroke: c, "stroke-width": 3 }, osvg);
      const lab = K.el(overlay, "div", "abs txt", { whiteSpace: "nowrap", padding: "14px 26px", background: "rgba(20,29,44,0.92)", border: `2px solid ${c}`, borderRadius: "14px" });
      K.el(lab, "div", "w9", { fontSize: (p.size || 44) + "px", color: "var(--text)" }, p.label);
      if (p.sub) K.el(lab, "div", "w7", { fontSize: "28px", color: c, marginTop: "4px" }, p.sub);
      K.fromTo(dot, { scale: 0 }, { scale: 1, duration: 0.45, ease: "back.out(2.5)" }, p.t, { label: "pin " + p.label, sfx: "pop", gain: -3 });
      K.add(gsap.fromTo(ring, { scale: 1, opacity: 0.9 }, { scale: 3.2, opacity: 0, duration: 1.4, ease: "power2.out", repeat: 3, repeatDelay: 0.3 }), p.t + 0.2, { mark: false });
      const dx = p.dx === undefined ? 160 : p.dx, dy = p.dy === undefined ? -120 : p.dy;
      const st = { draw: 0 };
      K.add(gsap.to(st, { draw: 1, duration: 0.6, ease: "power2.inOut" }), p.t + 0.3, { label: "callout", sfx: null });
      K.fromTo(lab, { opacity: 0, x: dx > 0 ? -20 : 20 }, { opacity: 1, x: 0, duration: 0.5, ease: "power3.out" }, p.t + 0.75, { label: "callout label", sfx: "type_click", gain: -6 });
      return { P, dot, ring, line, lab, dx, dy, st };
    });

    const routes = (o.routes || []).map((r) => {
      const path = svgEl("path", { fill: "none", stroke: r.color || "#d9603b", "stroke-width": 5, "stroke-linecap": "round", "stroke-dasharray": "0 1" }, osvg);
      const head = K.box(overlay, 0, 0, 18, 18, "", { borderRadius: "50%", background: r.color || "#d9603b", marginLeft: "-9px", marginTop: "-9px", opacity: 0 });
      const st = { u: 0 };
      K.add(gsap.to(st, { u: 1, duration: r.dur || 1.4, ease: "power2.inOut" }), r.t, { label: "route", sfx: "draw", gain: -8 });
      return { A: pt(r.from), B: pt(r.to), path, head, st, bend: r.bend || 0.25 };
    });

    K.render(function () {
      const s = base * view.k;
      g.setAttribute("transform", `translate(${W / 2},${H / 2}) scale(${s}) translate(${-view.cx},${-view.cy})`);
      for (const [e, px] of scaled) e.setAttribute("stroke-width", px / s);
      for (const p of pins) {
        const [x, y] = toScreen(p.P);
        for (const e of [p.dot, p.ring]) { e.style.left = x + "px"; e.style.top = y + "px"; }
        const ex = x + p.dx, ey = y + p.dy, mx = x + p.dx * 0.35, u = p.st.draw;
        const pts = [[x, y], [mx, ey], [ex, ey]];
        const segs = [Math.hypot(mx - x, ey - y), Math.abs(ex - mx)], tot = segs[0] + segs[1];
        let rem = u * tot; const out = [pts[0]];
        for (let i = 0; i < 2; i++) {
          const f = Math.min(1, rem / segs[i]); if (f <= 0) break;
          out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f]); rem -= segs[i];
        }
        p.line.setAttribute("points", out.map((q) => q.join(",")).join(" "));
        const lw = p.lab.offsetWidth, lh = p.lab.offsetHeight;
        p.lab.style.left = (p.dx >= 0 ? ex + 8 : ex - lw - 8) + "px"; p.lab.style.top = ey - lh / 2 + "px";
      }
      for (const r of routes) {
        const [ax, ay] = toScreen(r.A), [bx, by] = toScreen(r.B);
        const mx = (ax + bx) / 2 - (by - ay) * r.bend, my = (ay + by) / 2 + (bx - ax) * r.bend;
        r.path.setAttribute("d", `M${ax},${ay} Q${mx},${my} ${bx},${by}`);
        const L = r.path.getTotalLength();
        r.path.setAttribute("stroke-dasharray", `${L * r.st.u} ${L}`);
        const q = r.path.getPointAtLength(L * r.st.u);
        r.head.style.left = q.x + "px"; r.head.style.top = q.y + "px"; r.head.style.opacity = r.st.u > 0.01 && r.st.u < 0.995 ? 1 : 0;
      }
    });
    return { wrap, view, toScreen };
  };
})();
