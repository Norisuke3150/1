"""Series chrome and instrument-style graphics for 脳科学の習慣チャンネル.
- top-right 「05 / 100」 on a thin dial arc
- 明朝 heading with a fine tick rule
- bottom key-point subtitle (one per part, never the same sentence as the heading or the centre card)
- paper cards, 3-stage research cards (①条件 → ②結果 → ③当てはまる範囲), dial gauges, 模式図 tags"""
import math

import cairo

from common5 import (W, H, TEAL, PAPER, BRASS, INK, INK2, TEAL_D, TEAL_L, BRASS_D, MUTE, WARN, hexc, mix, with_a,
                     clamp, lin, ease, ease_out, fade, lerp, rrect, circle, set_col, fill, stroke, poly, glow, text,
                     text_size)

LECTURE = "05 / 100"


# ---------------------------------------------------------------- chrome
def chrome(ctx, a=1.0):
    """top-right lecture number on a small dial arc (always on in the programme)."""
    if a <= 0:
        return
    cx, cy = 1800, 62
    text(ctx, LECTURE, cx, cy + 2, 40, PAPER, "serif", alpha=a, track=2)
    # dial arc under the number
    for i in range(21):
        u = i / 20
        ang = math.pi * (1.15 + 0.7 * u)
        r0, r1 = 118, 118 + (12 if i % 5 == 0 else 6)
        ctx.move_to(cx + r0 * math.cos(ang), cy + 96 + r0 * math.sin(ang))
        ctx.line_to(cx + r1 * math.cos(ang), cy + 96 + r1 * math.sin(ang))
        stroke(ctx, BRASS, 1.6 if i % 5 else 2.2, a * 0.9)
    # the needle sits at 5 of 100
    u = 0.05
    ang = math.pi * (1.15 + 0.7 * u)
    ctx.move_to(cx + 96 * math.cos(ang), cy + 96 + 96 * math.sin(ang))
    ctx.line_to(cx + 134 * math.cos(ang), cy + 96 + 134 * math.sin(ang))
    stroke(ctx, BRASS, 3.2, a)


def top_scrim(ctx, a):
    if a <= 0:
        return
    g = cairo.LinearGradient(0, 0, 0, 210)
    g.add_color_stop_rgba(0, 0.02, 0.07, 0.07, 0.62 * a)
    g.add_color_stop_rgba(1, 0.02, 0.07, 0.07, 0.0)
    ctx.rectangle(0, 0, W, 210); ctx.set_source(g); ctx.fill()


def tick_rule(ctx, x0, x1, y, a, k=1.0, col=BRASS):
    """fine instrument tick rule; k reveals it left to right."""
    xe = lerp(x0, x1, ease_out(k))
    ctx.move_to(x0, y); ctx.line_to(xe, y); stroke(ctx, col, 1.6, a)
    n = int((x1 - x0) / 16)
    for i in range(n + 1):
        x = x0 + i * 16
        if x > xe:
            break
        h = 12 if i % 10 == 0 else 7 if i % 5 == 0 else 4
        ctx.move_to(x, y); ctx.line_to(x, y - h); stroke(ctx, col, 1.4, a)


def heading(ctx, s, t, t0, t1, x=72, y=58):
    """明朝 heading, top-left. Fades in at t0 and out at t1."""
    a = fade(t, t0, t1, 0.45)
    if a <= 0:
        return
    k = lin(t, t0, t0 + 0.8)
    w, h = text_size(s, 54, "serif")
    text(ctx, s, x, y + 10 * (1 - ease(k)), 54, PAPER, "serif", "tl", a)
    tick_rule(ctx, x, x + max(w, 520) + 30, y + h + 16, a, k)


def keyline(ctx, s, t, t0, t1):
    """bottom key-point subtitle. A half-width/full-width space in the brief marks the line break."""
    a = fade(t, t0, t1, 0.35)
    if a <= 0 or not s:
        return
    lines = s.replace("　", " ").split(" ", 1)
    txt = "\n".join(lines)
    size = 46
    tw, th = text_size(txt, size, "B", spacing=10)
    pw, ph = tw + 90, th + 34
    cy = H - 42 - ph / 2
    rrect(ctx, W / 2 - pw / 2, cy - ph / 2, pw, ph, 22); fill(ctx, hexc("#08201D"), 0.80 * a)
    ctx.move_to(W / 2 - pw / 2 + 26, cy - ph / 2); ctx.line_to(W / 2 + pw / 2 - 26, cy - ph / 2)
    stroke(ctx, BRASS, 1.5, 0.8 * a)
    text(ctx, txt, W / 2, cy, size, PAPER, "B", alpha=a, spacing=10)


KEY_TOP = H - 42 - (46 * 2 + 10 + 40 + 34)        # ≈ top edge of a 2-line key-point subtitle (layout guard)


# ---------------------------------------------------------------- panels
def panel_bg(ctx, a=1.0):
    """instrument panel background used for diagrams (no room props on screen)."""
    if a <= 0:
        return
    g = cairo.RadialGradient(W * 0.45, H * 0.45, 100, W * 0.5, H * 0.5, 1200)
    g.add_color_stop_rgba(0, *with_a(hexc("#1E4540"), a))
    g.add_color_stop_rgba(1, *with_a(INK2, a))
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    # faint graticule
    for x in range(0, W, 120):
        ctx.move_to(x, 0); ctx.line_to(x, H); stroke(ctx, TEAL_L, 1, 0.06 * a)
    for y in range(0, H, 120):
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, TEAL_L, 1, 0.06 * a)


def card(ctx, x, y, w, h, a=1.0, col=PAPER, edge=BRASS, r=18):
    if a <= 0:
        return
    rrect(ctx, x + 6, y + 10, w, h, r); fill(ctx, hexc("#000000"), 0.25 * a)
    rrect(ctx, x, y, w, h, r); fill(ctx, col, a)
    rrect(ctx, x + 8, y + 8, w - 16, h - 16, r - 6); stroke(ctx, edge, 1.4, 0.8 * a)
    for (cx, cy, dx, dy) in ((x + 8, y + 8, 1, 1), (x + w - 8, y + 8, -1, 1), (x + 8, y + h - 8, 1, -1), (x + w - 8, y + h - 8, -1, -1)):
        ctx.move_to(cx + 22 * dx, cy); ctx.line_to(cx, cy); ctx.line_to(cx, cy + 22 * dy); stroke(ctx, edge, 3, a)


def tag(ctx, s, x, y, a=1.0, col=BRASS, fg=INK, size=28, anchor="l"):
    """small rounded tag such as 模式図 / 出典."""
    if a <= 0:
        return 0
    tw, th = text_size(s, size, "B")
    pw, phh = tw + 30, th + 10
    x0 = x if anchor == "l" else x - pw if anchor == "r" else x - pw / 2
    rrect(ctx, x0, y - phh / 2, pw, phh, phh / 2); fill(ctx, col, a)
    text(ctx, s, x0 + pw / 2, y, size, fg, "B", alpha=a)
    return pw


def schematic_tag(ctx, x, y, a=1.0, anchor="l"):
    return tag(ctx, "模式図（数値なし）", x, y, a, hexc("#E9E1CF"), INK, 26, anchor)


def research_card(ctx, x, y, w, title, rows, k, a=1.0, src=None, row_h=None, size=38):
    """3-stage research card. rows = [(label, body), (…), (…)], revealed by k[i] in 0..1.
    Labels: ①条件 ②結果 ③当てはまる範囲."""
    if a <= 0:
        return
    rh = row_h or [150, 150, 170]
    h = 118 + sum(rh) + (64 if src else 30)
    card(ctx, x, y, w, h, a)
    text(ctx, title, x + 44, y + 64, 40, INK, "serif", "l", a)
    yy = y + 112
    cols = [TEAL, TEAL_D, BRASS_D]
    for i, (lab, body) in enumerate(rows):
        ki = ease(clamp(k[i] if i < len(k) else 0))
        if ki <= 0:
            yy += rh[i]; continue
        al = a * ki
        rrect(ctx, x + 36, yy + 8, 208, rh[i] - 22, 14); fill(ctx, cols[i], al)
        text(ctx, lab, x + 140, yy + rh[i] / 2 - 4, 32, PAPER, "B", alpha=al)
        text(ctx, body, x + 272 + 14 * (1 - ki), yy + rh[i] / 2 - 4, size, INK, "M", "l", al, spacing=8)
        if i < 2:
            ctx.move_to(x + 140, yy + rh[i] - 12); ctx.line_to(x + 140, yy + rh[i] + 6)
            stroke(ctx, cols[i], 3, al)
        yy += rh[i]
    if src:
        text(ctx, src, x + 44, y + h - 40, 28, mix(INK, MUTE, 0.5), "M", "l", a)


# ---------------------------------------------------------------- instruments
def dial_ring(ctx, cx, cy, r, frac, a=1.0, k=1.0, col=BRASS, track=hexc("#2C5650"), lw=26, ticks=True):
    """ring gauge: frac of a full circle, revealed by k. Start at 12 o'clock, clockwise."""
    if a <= 0:
        return
    ctx.arc(cx, cy, r, 0, 2 * math.pi); stroke(ctx, track, lw, a)
    if ticks:
        for i in range(100):
            ang = -math.pi / 2 + i * 2 * math.pi / 100
            r0 = r + lw / 2 + 6
            r1 = r0 + (16 if i % 10 == 0 else 9 if i % 5 == 0 else 5)
            ctx.move_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)); ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
            stroke(ctx, PAPER, 1.4 if i % 5 else 2.0, a * 0.7)
    e = frac * ease_out(k)
    if e > 0:
        ctx.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * e); set_col(ctx, col, a)
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.stroke()


def clock24(ctx, cx, cy, r, hours, a=1.0, k=1.0):
    """24-hour dial with an arc of `hours` (the denominator is the day)."""
    dial_ring(ctx, cx, cy, r, hours / 24, a, k, BRASS, hexc("#2C5650"), 30, ticks=False)
    for hh in range(24):
        ang = -math.pi / 2 + hh * 2 * math.pi / 24
        r0 = r + 22; r1 = r0 + (18 if hh % 6 == 0 else 9)
        ctx.move_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)); ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
        stroke(ctx, PAPER, 2.2 if hh % 6 == 0 else 1.4, 0.8 * a)
        if hh % 6 == 0:
            text(ctx, f"{hh}", cx + (r + 66) * math.cos(ang), cy + (r + 66) * math.sin(ang), 26, PAPER, "M", alpha=0.8 * a)


def meter(ctx, cx, cy, r, v, a=1.0, label_lo="", label_hi="", col=BRASS):
    """semi-circular needle meter (schematic). v in 0..1."""
    if a <= 0:
        return
    for i in range(41):
        u = i / 40
        ang = math.pi + u * math.pi
        r0 = r; r1 = r - (22 if i % 10 == 0 else 12 if i % 5 == 0 else 7)
        ctx.move_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)); ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
        stroke(ctx, PAPER, 2.2 if i % 10 == 0 else 1.3, 0.85 * a)
    ctx.arc(cx, cy, r + 10, math.pi, 2 * math.pi); stroke(ctx, BRASS, 2, 0.8 * a)
    ang = math.pi + clamp(v) * math.pi
    ctx.move_to(cx, cy); ctx.line_to(cx + (r - 30) * math.cos(ang), cy + (r - 30) * math.sin(ang)); stroke(ctx, col, 7, a)
    circle(ctx, cx, cy, 14); fill(ctx, col, a)
    if label_lo:
        text(ctx, label_lo, cx - r, cy + 40, 28, PAPER, "M", alpha=0.85 * a)
    if label_hi:
        text(ctx, label_hi, cx + r, cy + 40, 28, PAPER, "M", alpha=0.85 * a)


def check_mark(ctx, x, y, s, k, col=BRASS, a=1.0):
    if k <= 0:
        return
    pts = [(x - 0.5 * s, y), (x - 0.15 * s, y + 0.35 * s), (x + 0.55 * s, y - 0.45 * s)]
    L1 = math.dist(pts[0], pts[1]); L2 = math.dist(pts[1], pts[2]); tot = (L1 + L2) * ease(k)
    ctx.move_to(*pts[0])
    if tot <= L1:
        u = tot / L1
        ctx.line_to(lerp(pts[0][0], pts[1][0], u), lerp(pts[0][1], pts[1][1], u))
    else:
        ctx.line_to(*pts[1]); u = (tot - L1) / L2
        ctx.line_to(lerp(pts[1][0], pts[2][0], u), lerp(pts[1][1], pts[2][1], u))
    stroke(ctx, col, max(4, s * 0.14), a)


def ring_mark(ctx, x, y, r, k, col=BRASS, a=1.0, lw=5):
    if k <= 0:
        return
    ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * ease(k)); stroke(ctx, col, lw, a)
    ctx.new_path()


def arrow(ctx, x0, y0, x1, y1, col=BRASS, lw=4, a=1.0, head=16, k=1.0):
    if a <= 0 or k <= 0:
        return
    xe, ye = lerp(x0, x1, ease(k)), lerp(y0, y1, ease(k))
    ctx.move_to(x0, y0); ctx.line_to(xe, ye); stroke(ctx, col, lw, a)
    ang = math.atan2(ye - y0, xe - x0)
    poly(ctx, [(xe - head * math.cos(ang - 0.45), ye - head * math.sin(ang - 0.45)), (xe, ye),
               (xe - head * math.cos(ang + 0.45), ye - head * math.sin(ang + 0.45))])
    stroke(ctx, col, lw, a)


# ---------------------------------------------------------------- fine-line icons (instrument style)
def icon_frame(ctx, cx, cy, r, a, lit=0.0):
    ctx.arc(cx, cy, r, 0, 2 * math.pi); fill(ctx, mix(hexc("#123A35"), hexc("#1F5A52"), lit), a)
    ctx.arc(cx, cy, r, 0, 2 * math.pi); stroke(ctx, BRASS, 2.4, a)
    for i in range(60):
        ang = i * math.pi / 30
        r1 = r - (10 if i % 5 == 0 else 5)
        ctx.move_to(cx + r * math.cos(ang), cy + r * math.sin(ang)); ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
        stroke(ctx, BRASS, 1.0, 0.7 * a)


def icon_curtain(ctx, cx, cy, s, a, open_k=1.0):
    """window with one curtain gathering to the right; sunlight lines appear as it opens."""
    w, h = 150 * s, 160 * s
    x0, y0 = cx - w / 2, cy - h / 2
    ctx.rectangle(x0, y0, w, h); stroke(ctx, PAPER, 3 * s, a)
    ctx.move_to(cx, y0); ctx.line_to(cx, y0 + h); stroke(ctx, PAPER, 2 * s, 0.6 * a)
    for i in range(3):   # light rays
        yy = y0 + 30 * s + i * 40 * s
        ctx.move_to(x0 + 16 * s, yy); ctx.line_to(x0 + 16 * s + 70 * s * open_k, yy + 30 * s)
        stroke(ctx, BRASS, 3 * s, a * open_k)
    xl = lerp(x0, x0 + w - 30 * s, ease(open_k))
    ctx.move_to(x0 - 14 * s, y0 - 12 * s); ctx.line_to(x0 + w + 14 * s, y0 - 12 * s); stroke(ctx, BRASS, 3 * s, a)
    for i in range(4):
        xx = lerp(xl, x0 + w + 6 * s, i / 3)
        ctx.move_to(xx, y0 - 10 * s); ctx.curve_to(xx - 8 * s, y0 + h * 0.4, xx + 8 * s, y0 + h * 0.7, xx, y0 + h + 6 * s)
        stroke(ctx, TEAL_L, 5 * s, a)


def icon_mug(ctx, cx, cy, s, a, level=1.0, warm=False, steam=0.0, t=0.0):
    w, h = 96 * s, 104 * s
    x0, y0 = cx - w / 2 - 12 * s, cy - h / 2
    ctx.arc(x0 + w + 2 * s, cy, 24 * s, -math.pi / 2, math.pi / 2); stroke(ctx, PAPER, 4 * s, a)
    rrect(ctx, x0, y0, w, h, 14 * s); stroke(ctx, PAPER, 4 * s, a)
    if level > 0:
        yl = y0 + h - (h - 18 * s) * level
        ctx.save(); rrect(ctx, x0 + 6 * s, y0, w - 12 * s, h - 6 * s, 10 * s); ctx.clip()
        ctx.rectangle(x0, yl, w, y0 + h - yl); fill(ctx, hexc("#8A5A35") if warm else hexc("#7FC1DA"), 0.85 * a)
        ctx.restore()
    ctx.move_to(x0 + 8 * s, y0 + 26 * s); ctx.line_to(x0 + w - 8 * s, y0 + 26 * s); stroke(ctx, BRASS, 3 * s, a)
    if steam > 0:
        for i, dx in enumerate((-22, 0, 22)):
            xx = x0 + w / 2 + dx * s
            ctx.move_to(xx, y0 - 10 * s)
            for kk in range(1, 7):
                ctx.line_to(xx + 8 * s * math.sin(t * 3 + kk * 0.9 + i), y0 - 10 * s - kk * 13 * s)
            stroke(ctx, PAPER, 3 * s, a * steam * 0.8)


def icon_phone(ctx, cx, cy, s, a, lit=1.0, cross=0.0):
    rrect(ctx, cx - 34 * s, cy - 60 * s, 68 * s, 120 * s, 12 * s); stroke(ctx, PAPER, 4 * s, a)
    for i in range(3):
        rrect(ctx, cx - 22 * s, cy - 40 * s + i * 24 * s, 44 * s, 12 * s, 4 * s); fill(ctx, hexc("#7FB6E0"), a * lit)
    circle(ctx, cx + 30 * s, cy - 56 * s, 12 * s); fill(ctx, WARN, a * lit)
    if cross > 0:
        arrow_ = ease(cross)
        ctx.move_to(cx - 60 * s, cy - 70 * s); ctx.line_to(lerp(cx - 60 * s, cx + 60 * s, arrow_), lerp(cy - 70 * s, cy + 70 * s, arrow_))
        stroke(ctx, BRASS, 6 * s, a)


def icon_clock(ctx, cx, cy, s, a):
    circle(ctx, cx, cy, 54 * s); stroke(ctx, PAPER, 4 * s, a)
    for i in range(12):
        ang = i * math.pi / 6
        ctx.move_to(cx + 44 * s * math.cos(ang), cy + 44 * s * math.sin(ang)); ctx.line_to(cx + 52 * s * math.cos(ang), cy + 52 * s * math.sin(ang))
        stroke(ctx, PAPER, 2 * s, a)
    ctx.move_to(cx, cy); ctx.line_to(cx, cy - 34 * s); stroke(ctx, BRASS, 4 * s, a)
    ctx.move_to(cx, cy); ctx.line_to(cx + 22 * s, cy + 8 * s); stroke(ctx, BRASS, 4 * s, a)
    for dx in (-36, 36):
        circle(ctx, cx + dx * s, cy - 58 * s, 11 * s); stroke(ctx, PAPER, 3 * s, a)


def icon_person_move(ctx, cx, cy, s, a, t=0.0, kind="squat"):
    """stick figure in fine line: squat or stretch."""
    ph = 0.5 + 0.5 * math.sin(t * 3)
    if kind == "squat":
        hip_y = cy + 10 * s + 30 * s * ph
        head = (cx, hip_y - 96 * s)
        circle(ctx, *head, 18 * s); stroke(ctx, PAPER, 4 * s, a)
        poly(ctx, [(cx, head[1] + 18 * s), (cx, hip_y)]); stroke(ctx, PAPER, 4 * s, a)
        for sd in (-1, 1):
            poly(ctx, [(cx, hip_y), (cx + sd * 30 * s, hip_y + 34 * s * (1 - ph * 0.5)), (cx + sd * 22 * s, cy + 80 * s)])
            stroke(ctx, PAPER, 4 * s, a)
            poly(ctx, [(cx, head[1] + 36 * s), (cx + sd * 44 * s, head[1] + 40 * s)]); stroke(ctx, PAPER, 4 * s, a)
    else:
        head = (cx, cy - 70 * s)
        circle(ctx, *head, 18 * s); stroke(ctx, PAPER, 4 * s, a)
        poly(ctx, [(cx, head[1] + 18 * s), (cx, cy + 20 * s)]); stroke(ctx, PAPER, 4 * s, a)
        up = 40 * s + 20 * s * ph
        for sd in (-1, 1):
            poly(ctx, [(cx, head[1] + 30 * s), (cx + sd * 26 * s, head[1] - up)]); stroke(ctx, PAPER, 4 * s, a)
            poly(ctx, [(cx, cy + 20 * s), (cx + sd * 20 * s, cy + 80 * s)]); stroke(ctx, PAPER, 4 * s, a)


def icon_eye_brain(ctx, a, k_eye, k_path, k_scn, k_sync, t):
    """schematic: light -> retina -> SCN (視交叉上核) -> internal clock syncs with the outside morning."""
    # head profile
    ctx.save()
    ctx.move_to(620, 820); ctx.curve_to(600, 700, 560, 640, 560, 560); ctx.curve_to(560, 360, 720, 250, 900, 250)
    ctx.curve_to(1110, 250, 1250, 390, 1250, 560); ctx.curve_to(1250, 660, 1200, 720, 1180, 820)
    stroke(ctx, PAPER, 3, 0.7 * a)
    ctx.restore()
    # eye at the front (left)
    ex, ey = 640, 520
    ctx.save(); ctx.translate(ex, ey); ctx.scale(1, 0.62); circle(ctx, 0, 0, 52); ctx.restore()
    fill(ctx, PAPER, 0.18 * a)
    ctx.save(); ctx.translate(ex, ey); ctx.scale(1, 0.62); circle(ctx, 0, 0, 52); ctx.restore()
    stroke(ctx, PAPER, 3, a)
    circle(ctx, ex - 14, ey, 16); fill(ctx, TEAL_L, a)
    # light coming in
    for i in range(3):
        yy = ey - 40 + i * 40
        arrow(ctx, 330, yy - 30 + i * 10, ex - 60, yy, BRASS, 4, a * k_eye, 14, k_eye)
    text(ctx, "朝の光", 330, ey - 110, 34, BRASS, "B", "l", a * ease(k_eye))
    # retina label
    text(ctx, "網膜", ex + 20, ey + 82, 30, PAPER, "B", alpha=a * ease(k_eye))
    # path to SCN
    sx, sy = 900, 560
    if k_path > 0:
        e = ease(k_path)
        ctx.move_to(ex + 40, ey); ctx.curve_to(ex + 120, ey + 10, sx - 120, sy + 10, lerp(ex + 40, sx - 26, e), lerp(ey, sy, e))
        stroke(ctx, BRASS, 5, a, )
        ctx.new_path()
        # travelling pulse
        u = (t * 0.8) % 1
        px = lerp(ex + 40, sx - 26, u * e); py = lerp(ey, sy, u * e)
        glow(ctx, px, py, 26, hexc("#FFE2A6"), 0.8 * a * e)
    if k_scn > 0:
        circle(ctx, sx, sy, 26); fill(ctx, BRASS, a * ease(k_scn))
        glow(ctx, sx, sy, 80, hexc("#FFE2A6"), 0.35 * a * ease(k_scn))
        text(ctx, "視交叉上核", sx, sy + 66, 34, PAPER, "B", alpha=a * ease(k_scn))
        text(ctx, "（脳の時計）", sx, sy + 108, 26, MUTE, "M", alpha=a * ease(k_scn))
    # two clocks synchronising: inner (brain) and outer (sunrise)
    if k_sync > 0:
        e = ease(k_sync)
        for (cx, cy, lab, off) in ((1460, 420, "体内時計", 1.0 - e), (1460, 700, "外の朝", 0.0)):
            circle(ctx, cx, cy, 78); stroke(ctx, PAPER, 3, a * e)
            for i in range(12):
                ang = i * math.pi / 6
                ctx.move_to(cx + 66 * math.cos(ang), cy + 66 * math.sin(ang)); ctx.line_to(cx + 76 * math.cos(ang), cy + 76 * math.sin(ang))
                stroke(ctx, PAPER, 1.6, a * e)
            hand = -math.pi / 2 + 1.05 + off * 1.6
            ctx.move_to(cx, cy); ctx.line_to(cx + 58 * math.cos(hand), cy + 58 * math.sin(hand)); stroke(ctx, BRASS, 5, a * e)
            text(ctx, lab, cx + 120, cy, 32, PAPER, "B", "l", a * e)
        arrow(ctx, 960, 540, 1360, 440, BRASS, 3, a * e, 14, e)
        if k_sync > 0.95:
            text(ctx, "同期", 1460, 560, 30, BRASS, "B", alpha=a * lin(k_sync, 0.95, 1.0))
