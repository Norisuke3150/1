"""ep07 visuals V001–V080.  Every visual draws into a 1000×640 panel (origin top-left) at absolute part time t.
Flat vector, thick dark outlines, navy panel, white text, yellow accent (script meta.style)."""
import math
from common import *
from chars import default_pose

PW, PH = 1000, 640
ACC = hexc("#e0b13e"); GOLD = hexc("#ffd84d"); NEG = hexc("#ff7a66"); RED = hexc("#e2483a")
BLUE = hexc("#7cc4ff"); GREEN = hexc("#6fd19b"); GREY = hexc("#8a95a8")
CARD = hexc("#1c2a43"); CARD2 = hexc("#25385a"); DARKP = hexc("#0d1524")
C_SHARP = ACC
VIS = {}


def V(vid, kind, fam=None, sfx=()):
    def deco(fn):
        VIS[vid] = dict(fn=fn, kind=kind, fam=fam, sfx=list(sfx))
        return fn
    return deco


# ============================================================================ basics
def kin(t, a, d=0.45):
    return ease_out(lin(t, a, a + d))


def pop(t, a, d=0.45):
    return back_out(lin(t, a, a + d)) if t > a else 0.0


def frac(v, f, cue=None):
    """time at fraction f of the start cue (or another cue)"""
    c = v.cue if cue is None else v._cues[cue]
    return c.t0 + (c.t1 - c.t0) * f


def T(ctx, text, x, y, size, col=TEXT, w="K", a="c", al=1.0, sc=1.0, stroke=0):
    if al > 0.003:
        draw_text(ctx, text, x, y, size, col, w, anchor=a, alpha=min(1, al), scale=sc, stroke=stroke, stroke_col=hexc("#070b14"))


def box(ctx, x, y, w, h, k=1.0, fill=CARD, edge=None, r=18, lw=3, dy=14):
    if k <= 0:
        return
    yy = y + (1 - k) * dy
    rrect(ctx, x, yy, w, h, r)
    ctx.set_source_rgba(*fill[:3], fill[3] * k); ctx.fill_preserve()
    e = edge or hexc("#3a4d70")
    ctx.set_source_rgba(*e[:3], k); ctx.set_line_width(lw); ctx.stroke()


def panel_bg(ctx, kind):
    rrect(ctx, 0, 0, PW, PH, 26)
    g = cairo.LinearGradient(0, 0, 0, PH)
    g.add_color_stop_rgba(0, 0.085, 0.125, 0.20, 0.96); g.add_color_stop_rgba(1, 0.06, 0.09, 0.15, 0.96)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], 1); ctx.set_line_width(7); ctx.stroke_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.10); ctx.set_line_width(2); ctx.stroke()
    rrect(ctx, 22, 26, 9, 46, 4.5); ctx.set_source_rgba(*ACC); ctx.fill()
    tw, th = text_size(kind, 20, "B")
    rrect(ctx, PW - 30 - tw - 26, 30, tw + 26, 34, 17); ctx.set_source_rgba(1, 1, 1, 0.08); ctx.fill()
    T(ctx, kind, PW - 30 - tw / 2 - 13, 47, 20, MUTED, "B")


def title(ctx, text, al=1.0, sub=None):
    T(ctx, text, 46, 50, 36, TEXT, "K", "l", al)
    if sub:
        tw, _ = text_size(text, 36, "K")
        T(ctx, sub, 46 + tw + 18, 54, 22, MUTED, "B", "l", al)


def tag(ctx, text, x, y, k, size=26, col=ACC, txt=None, a="c"):
    if k <= 0:
        return
    tw, th = text_size(text, size, "K")
    x0 = x - tw / 2 - 20 if a == "c" else x
    rrect(ctx, x0, y - th / 2 - 8, tw + 40, th + 16, (th + 16) / 2)
    ctx.set_source_rgba(*col[:3], 0.95 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
    T(ctx, text, x0 + 20 + tw / 2, y, size, txt or hexc("#151c2a"), "K", "c", k)


def note(ctx, text, al=1.0, y=PH - 30, size=19):
    T(ctx, text, PW / 2, y, size, MUTED, "M", "c", al)


def arrow(ctx, x0, y0, x1, y1, k=1.0, col=MUTED, lw=6, head=18):
    if k <= 0:
        return
    xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    line(ctx, [(x0, y0), (xe, ye)], col, lw)
    a = math.atan2(y1 - y0, x1 - x0)
    if k > 0.6:
        ctx.move_to(xe, ye); ctx.line_to(xe - head * math.cos(a - 0.5), ye - head * math.sin(a - 0.5))
        ctx.line_to(xe - head * math.cos(a + 0.5), ye - head * math.sin(a + 0.5)); ctx.close_path()
        ctx.set_source_rgba(*col[:3], 1); ctx.fill()


def stamp(ctx, text, x, y, t, a, size=58, rot=-0.16, col=RED):
    if t < a:
        return
    k = lin(t, a, a + 0.22)
    s = 1.0 + 0.7 * (1 - ease_out(k))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    tw, th = text_size(text, size, "K")
    al = min(1, k * 1.6)
    rrect(ctx, -tw / 2 - 26, -th / 2 - 14, tw + 52, th + 28, 12)
    ctx.set_source_rgba(*col[:3], 0.16 * al); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], al); ctx.set_line_width(7); ctx.stroke()
    rrect(ctx, -tw / 2 - 16, -th / 2 - 5, tw + 32, th + 10, 8)
    ctx.set_line_width(2.5); ctx.stroke()
    T(ctx, text, 0, 0, size, col, "K", "c", al)
    ctx.restore()


def big_value(ctx, text, x, y, size, t, a, col=TEXT, unit=None, usize=None, al=1.0, anchor="c"):
    k = pop(t, a, 0.5)
    if k <= 0:
        return
    sc = 0.6 + 0.4 * k
    if unit:
        us = usize or int(size * 0.45)
        tw, _ = text_size(text, size, "K"); uw, _ = text_size(unit, us, "K")
        tot = tw + uw + 4
        x0 = x - tot / 2 if anchor == "c" else x
        T(ctx, text, x0 + tw / 2, y, size, col, "K", "c", min(1, k) * al, sc)
        T(ctx, unit, x0 + tw + 4 + uw / 2, y + size * 0.18, us, col, "K", "c", min(1, k) * al, sc)
    else:
        T(ctx, text, x, y, size, col, "K", anchor, min(1, k) * al, sc)


def stat_card(ctx, x, y, w, h, t, a, label, value, unit="", col=TEXT, sub=None, badge=None, vsize=54, edge=None):
    k = kin(t, a, 0.4)
    if k <= 0:
        return
    box(ctx, x, y, w, h, k, CARD, edge)
    yy = y + (1 - k) * 14
    T(ctx, label, x + 24, yy + 34, 22, MUTED, "B", "l", k)
    big_value(ctx, value, x + w / 2, yy + h / 2 + (12 if sub is None else 2), vsize, t, a + 0.1, col, unit)
    if sub:
        T(ctx, sub, x + w / 2, yy + h - 28, 21, MUTED, "B", "c", k)
    if badge:
        bw, _ = text_size(badge, 19, "K")
        tag(ctx, badge, x + w - bw / 2 - 36, yy + 34, kin(t, a + 0.35), 19)


# ============================================================================ icons
def factory(ctx, x, y, s, col=hexc("#3b5584"), k=1.0, label=None, lsize=24, glow=0.0):
    """bottom-centre (x, y); width 200*s"""
    if k <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (0.7 + 0.3 * k), s * (0.7 + 0.3 * k))
    ctx.push_group()
    if glow > 0:
        radial_glow(ctx, 0, -70, 170, GOLD, 0.35 * glow)
    # chimney
    rrect(ctx, 52, -150, 26, 80, 3); fill_stroke(ctx, shade(col, 0.8), INK, 5)
    # body with saw-tooth roof
    ctx.move_to(-100, 0); ctx.line_to(-100, -70)
    for i in range(4):
        x0 = -100 + i * 50
        ctx.line_to(x0 + 50, -105); ctx.line_to(x0 + 50, -70)
    ctx.line_to(100, 0); ctx.close_path(); fill_stroke(ctx, col, INK, 6)
    for i in range(4):
        x0 = -100 + i * 50
        ctx.move_to(x0 + 8, -72); ctx.line_to(x0 + 44, -98); ctx.line_to(x0 + 44, -72); ctx.close_path()
        ctx.set_source_rgba(*hexc("#bfe0ff")[:3], 0.75); ctx.fill()
    for i in range(3):
        rrect(ctx, -78 + i * 58, -48, 38, 26, 4); fill_stroke(ctx, hexc("#ffe08a"), INK, 3.5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    ctx.restore()
    if label:
        T(ctx, label, x, y + 26 * s + 10, lsize, TEXT, "K", "c", k)


def weight(ctx, x, y, s, k=1.0, label=None, lsize=26):
    """black kettle-weight, bottom-centre (x, y), width ~120*s"""
    if k <= 0 or s <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.push_group()
    ctx.arc(0, -98, 26, math.pi, 2 * math.pi); ctx.set_source_rgba(*INK); ctx.set_line_width(12); ctx.stroke()
    ctx.move_to(-48, -84); ctx.line_to(48, -84); ctx.line_to(66, 0); ctx.line_to(-66, 0); ctx.close_path()
    fill_stroke(ctx, hexc("#1a1d24"), INK, 6)
    ctx.move_to(-30, -70); ctx.line_to(-38, -14); ctx.set_source_rgba(1, 1, 1, 0.12); ctx.set_line_width(6); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    ctx.restore()
    if label:
        T(ctx, label, x, y - 42 * s, lsize, GOLD, "K", "c", k)


def tv_icon(ctx, x, y, s, k=1.0, thin=True):
    if k <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    if thin:
        rrect(ctx, -110, -80, 220, 135, 10); fill_stroke(ctx, hexc("#2b3242"), INK, 6)
        rrect(ctx, -98, -68, 196, 111, 4); ctx.set_source_rgba(*hexc("#5fa8e8")); ctx.fill()
        ctx.move_to(-98, 20); ctx.line_to(-20, -68); ctx.line_to(20, -68); ctx.line_to(-58, 43); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.fill()
        rrect(ctx, -14, 55, 28, 22, 3); fill_stroke(ctx, hexc("#2b3242"), INK, 4)
        rrect(ctx, -60, 74, 120, 12, 5); fill_stroke(ctx, hexc("#2b3242"), INK, 4)
    else:   # CRT
        rrect(ctx, -100, -85, 200, 160, 18); fill_stroke(ctx, hexc("#9a8a72"), INK, 6)
        rrect(ctx, -80, -68, 130, 110, 22); fill_stroke(ctx, hexc("#3b5f5a"), INK, 4)
        circle(ctx, 76, -40, 8); fill_stroke(ctx, hexc("#d9cbb0"), INK, 3)
        circle(ctx, 76, -12, 8); fill_stroke(ctx, hexc("#d9cbb0"), INK, 3)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


def person(ctx, x, y, s, col, al=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    circle(ctx, 0, -26, 9); ctx.set_source_rgba(*col[:3], al); ctx.fill()
    rrect(ctx, -12, -15, 24, 22, 9); ctx.fill()
    ctx.restore()


def pin(ctx, x, y, k, col=RED):
    if k <= 0:
        return
    yy = y - 40 * (1 - ease_out(k))
    ctx.save(); ctx.translate(x, yy)
    ctx.move_to(0, 0); ctx.curve_to(-22, -26, -22, -52, 0, -54); ctx.curve_to(22, -52, 22, -26, 0, 0)
    ctx.set_source_rgba(*col[:3], min(1, k * 2)); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], min(1, k * 2)); ctx.set_line_width(4); ctx.stroke()
    circle(ctx, 0, -36, 7); ctx.set_source_rgba(1, 1, 1, min(1, k * 2)); ctx.fill()
    ctx.restore()


# ============================================================================ charts
def donut(ctx, cx, cy, r, parts, t, a, hole=0.58, d=0.9, center=None, csize=44, ccol=TEXT, clab=None):
    """parts: [(fraction, colour)] drawn clockwise from 12 o'clock"""
    k = ease(lin(t, a, a + d))
    if t < a:
        return
    ang = -math.pi / 2
    tot = k * 2 * math.pi
    for f, col in parts:
        sweep = min(f * 2 * math.pi, max(0, tot - (ang + math.pi / 2)))
        if sweep > 0:
            ctx.move_to(cx, cy); ctx.arc(cx, cy, r, ang, ang + sweep); ctx.close_path()
            ctx.set_source_rgba(*col); ctx.fill()
        ang += f * 2 * math.pi
    circle(ctx, cx, cy, r); ctx.set_source_rgba(*INK); ctx.set_line_width(6); ctx.stroke()
    circle(ctx, cx, cy, r * hole); ctx.set_source_rgba(*hexc("#101a2b")); ctx.fill_preserve()
    ctx.set_source_rgba(*INK); ctx.set_line_width(5); ctx.stroke()
    if center:
        big_value(ctx, center, cx, cy - (10 if clab else 0), csize, t, a + d * 0.6, ccol)
    if clab:
        T(ctx, clab, cx, cy + csize * 0.62, 20, MUTED, "B", "c", lin(t, a + d * 0.6, a + d))


def vbars(ctx, x0, y_base, w_bar, gap, vals, vmax, h_max, t, a, step=0.25, cols=None, labels=(), vlabels=(), lsize=22,
          vsize=30, neg_room=0, hl=None):
    """vertical bars from y_base (value 0). negatives go down. returns bar centres."""
    xs = []
    for i, v in enumerate(vals):
        x = x0 + i * (w_bar + gap)
        k = ease(lin(t, a + i * step, a + i * step + 0.6))
        h = h_max * abs(v) / vmax * k
        col = (cols[i] if cols else (NEG if v < 0 else BLUE))
        if h > 0.5:
            if v >= 0:
                rrect(ctx, x, y_base - h, w_bar, h, 6)
            else:
                rrect(ctx, x, y_base, w_bar, h, 6)
            fill_stroke(ctx, col, INK, 4)
            if hl == i:
                rrect(ctx, x - 6, (y_base - h - 6) if v >= 0 else y_base - 6, w_bar + 12, h + 12, 9)
                ctx.set_source_rgba(*GOLD); ctx.set_line_width(4); ctx.stroke()
        if i < len(vlabels) and vlabels[i]:
            ka = lin(t, a + i * step + 0.45, a + i * step + 0.75)
            yy = (y_base - h - vsize * 0.75) if v >= 0 else (y_base + h + vsize * 0.75)
            T(ctx, vlabels[i], x + w_bar / 2, yy, vsize, NEG if v < 0 else TEXT, "K", "c", ka)
        if i < len(labels) and labels[i]:
            ly = y_base + 28 if v >= 0 else y_base - 26
            T(ctx, labels[i], x + w_bar / 2, ly + (neg_room if v >= 0 else 0), lsize, MUTED, "B", "c", lin(t, a + i * step, a + i * step + 0.4))
        xs.append(x + w_bar / 2)
    return xs


def hbars(ctx, x_lab, x0, y0, h_bar, gap, rows, vmax, w_max, t, a, step=0.18, lsize=26, vsize=28):
    """rows: [(label, value, colour, highlight)]"""
    for i, (lab, v, col, hl) in enumerate(rows):
        y = y0 + i * (h_bar + gap)
        k = ease(lin(t, a + i * step, a + i * step + 0.55))
        ka = lin(t, a + i * step, a + i * step + 0.3)
        T(ctx, lab, x_lab, y + h_bar / 2, lsize, GOLD if hl else TEXT, "K" if hl else "B", "r", ka)
        w = w_max * v / vmax * k
        if w > 1:
            rrect(ctx, x0, y, w, h_bar, 6); fill_stroke(ctx, col, INK, 4)
        T(ctx, f"{v:g}％", x0 + w + 14, y + h_bar / 2, vsize, GOLD if hl else TEXT, "K", "l", lin(t, a + i * step + 0.4, a + i * step + 0.7))


def line_chart(ctx, pts, t, a, d=1.4, col=BLUE, lw=7, dots=True, labels=(), lcol=TEXT, lsize=28, loff=None, area=False):
    """pts: screen points; label i appears when the line reaches point i"""
    if t < a:
        return
    k = ease(lin(t, a, a + d))
    n = len(pts) - 1
    reach = k * n
    path = [pts[0]]
    for i in range(n):
        if reach >= i + 1:
            path.append(pts[i + 1])
        elif reach > i:
            f = reach - i
            path.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
            break
    line(ctx, path, INK, lw + 6); line(ctx, path, col, lw)
    for i, p in enumerate(pts):
        if reach >= i - 0.02:
            kk = pop(t, a + d * i / max(1, n) - 0.05, 0.35)
            if dots:
                circle(ctx, p[0], p[1], 11 * min(1.2, kk)); fill_stroke(ctx, col, INK, 4)
            if i < len(labels) and labels[i]:
                ox, oy = (loff[i] if loff else (0, -40))
                T(ctx, labels[i], p[0] + ox, p[1] + oy, lsize, lcol, "K", "c", min(1, kk))


def axis(ctx, x0, y0, x1, al=1.0):
    line(ctx, [(x0, y0), (x1, y0)], hexc("#56688a", al), 3)


def meter(ctx, cx, cy, r, val, t, a, label, sub=None, from_val=0.0, d=1.2, col=ACC):
    """semicircle gauge 0..100 with needle"""
    k0 = kin(t, a - 0.2, 0.4)
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.arc(cx, cy, r, math.pi, 2 * math.pi); ctx.set_source_rgba(*hexc("#2a3a58")[:3], k0); ctx.set_line_width(46); ctx.stroke()
    kv = ease(lin(t, a, a + d))
    v = from_val + (val - from_val) * kv
    ctx.arc(cx, cy, r, math.pi, math.pi + math.pi * v / 100); ctx.set_source_rgba(*col[:3], k0); ctx.set_line_width(46); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for p in range(0, 101, 25):
        an = math.pi + math.pi * p / 100
        line(ctx, [(cx + math.cos(an) * (r + 30), cy + math.sin(an) * (r + 30)), (cx + math.cos(an) * (r + 44), cy + math.sin(an) * (r + 44))], MUTED, 3)
        T(ctx, f"{p}", cx + math.cos(an) * (r + 70), cy + math.sin(an) * (r + 66), 20, MUTED, "B", "c", k0)
    an = math.pi + math.pi * v / 100
    line(ctx, [(cx, cy), (cx + math.cos(an) * (r - 8), cy + math.sin(an) * (r - 8))], INK, 15)
    line(ctx, [(cx, cy), (cx + math.cos(an) * (r - 8), cy + math.sin(an) * (r - 8))], TEXT, 7)
    circle(ctx, cx, cy, 16); fill_stroke(ctx, TEXT, INK, 5)
    big_value(ctx, f"{v:.0f}", cx, cy + 72, 76, t, a, GOLD, "％")
    T(ctx, label, cx, cy + 140, 28, TEXT, "K", "c", k0)
    if sub:
        T(ctx, sub, cx, cy + 178, 22, MUTED, "B", "c", k0)


# ============================================================================ shared families
def price_card(ctx, t, seq, cx=500, cy=300, label_y=470, show_trail=True):
    """seq: [(time, value_text, label)] — each new value drops in, the old one falls away."""
    cur = None; prev = None
    for i, (tt, val, lab) in enumerate(seq):
        if t >= tt:
            prev, cur = cur, (tt, val, lab, i)
    if cur is None:
        return
    tt, val, lab, i = cur
    k0 = kin(t, seq[0][0], 0.9)
    # card
    rrect(ctx, cx - 300, cy - 190, 600, 330, 26)
    ctx.set_source_rgba(*hexc("#f6f1e6")[:3], k0); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], k0); ctx.set_line_width(7); ctx.stroke()
    rrect(ctx, cx - 300, cy - 190, 600, 64, 26); ctx.set_source_rgba(*hexc("#1f2d48")[:3], k0); ctx.fill()
    ctx.rectangle(cx - 300, cy - 150, 600, 24); ctx.fill()
    T(ctx, "1株あたり価格", cx, cy - 158, 28, TEXT, "K", "c", k0)
    ctx.save(); rrect(ctx, cx - 296, cy - 126, 592, 262, 22); ctx.clip()
    kd = lin(t, tt, tt + 0.55) if i > 0 else 1.0
    if prev is not None and kd < 1:
        yo = 260 * ease(kd)
        T(ctx, prev[1], cx, cy + 10 + yo, 150, hexc("#1b2638"), "K", "c", 1 - kd)
    yn = -260 * (1 - back_out(kd, 1.2)) if i > 0 else 0
    col = hexc("#1b2638") if i == 0 else hexc("#b3261e")
    T(ctx, val, cx, cy + 10 + yn, 150, col, "K", "c", k0 if i == 0 else min(1, kd * 3))
    ctx.restore()
    T(ctx, lab, cx, label_y, 30, TEXT, "K", "c", k0 if i == 0 else kin(t, tt + 0.2))
    if show_trail and i > 0:
        xs = 500 - (i * 150) / 2
        for j in range(i + 1):
            kk = kin(t, seq[j][0] + (0.3 if j else 0), 0.3)
            T(ctx, seq[j][1], xs + j * 150, 548, 30, (TEXT if j < i else GOLD), "K", "c", kk * (0.6 if j < i else 1))
            if j < i:
                T(ctx, "→", xs + j * 150 + 75, 548, 28, MUTED, "K", "c", kk)


TL_ITEMS = [(1998, "液晶化宣言"), (2004, "亀山工場 稼働"), (2009, "堺工場 稼働"), (2012, "赤字・鴻海出資発表"), (2016, "鴻海傘下"), (2025, "堺 譲渡")]
TL_X = [120, 270, 420, 570, 735, 890]


def timeline(ctx, t, opened, lit=None, y=330, appear=None, spot=None, compact=False):
    """opened: {year: time it opens}; lit: (year, time) highlight ring; spot: (year, time) light cone"""
    k0 = 1.0 if appear is None else kin(t, appear, 0.6)
    line(ctx, [(70, y), (70 + (940 - 70) * k0, y)], hexc("#5d7096"), 8)
    for i, (yr, lab) in enumerate(TL_ITEMS):
        x = TL_X[i]
        ki = 1.0 if appear is None else kin(t, appear + 0.12 * i, 0.4)
        if ki <= 0:
            continue
        if spot and spot[0] == yr:
            ks = kin(t, spot[1], 0.6)
            ctx.move_to(x - 18, y - 250); ctx.line_to(x + 18, y - 250); ctx.line_to(x + 95, y + 120); ctx.line_to(x - 95, y + 120); ctx.close_path()
            g = cairo.LinearGradient(0, y - 250, 0, y + 120)
            g.add_color_stop_rgba(0, 1, 0.92, 0.6, 0.0); g.add_color_stop_rgba(1, 1, 0.92, 0.6, 0.30 * ks)
            ctx.set_source(g); ctx.fill()
        o = opened.get(yr)
        ko = 0.0 if o is None else kin(t, o, 0.5)
        circle(ctx, x, y, 17); fill_stroke(ctx, ACC if ko > 0.5 else hexc("#33456a"), INK, 5)
        T(ctx, str(yr), x, y - 46, 30, TEXT, "K", "c", ki)
        # label slot: hidden bars (伏せ字) or text
        lw = 128
        if ko < 1:
            rrect(ctx, x - lw / 2, y + 40, lw, 34, 6); ctx.set_source_rgba(*hexc("#2a3956")[:3], ki * (1 - ko)); ctx.fill()
            for j in range(3):
                rrect(ctx, x - lw / 2 + 12 + j * 38, y + 50, 28, 14, 3); ctx.set_source_rgba(*hexc("#55678c")[:3], ki * (1 - ko)); ctx.fill()
        if ko > 0:
            words = lab.split(" ")
            for j, wd in enumerate(words):
                T(ctx, wd, x, y + 58 + j * 32, 23, GOLD, "K", "c", ko)
        if lit and lit[0] == yr:
            kl = kin(t, lit[1], 0.4)
            pulse_r = 26 + 6 * math.sin((t - lit[1]) * 5)
            circle(ctx, x, y, pulse_r); ctx.set_source_rgba(*GOLD[:3], kl); ctx.set_line_width(5); ctx.stroke()


def balance(ctx, t, st0, st1, a, d=1.0, cx=500, cy=190, beam=300, hang=170):
    """st: dict(left=[(label, scale)], right=weight_scale, tilt, lab_l, lab_r, rlabel)  (tilt>0: left side down)"""
    k = ease(lin(t, a, a + d))
    tilt = st0["tilt"] + (st1["tilt"] - st0["tilt"]) * k
    # stand
    ctx.move_to(cx - 26, cy + 10); ctx.line_to(cx + 26, cy + 10); ctx.line_to(cx + 14, 560); ctx.line_to(cx - 14, 560); ctx.close_path()
    fill_stroke(ctx, hexc("#8d6a43"), INK, 5)
    rrect(ctx, cx - 120, 556, 240, 34, 10); fill_stroke(ctx, hexc("#8d6a43"), INK, 5)
    ang = tilt
    lx, ly = cx - beam * math.cos(ang), cy + beam * math.sin(ang)
    rx, ry = cx + beam * math.cos(ang), cy - beam * math.sin(ang)
    line(ctx, [(lx, ly), (rx, ry)], INK, 22); line(ctx, [(lx, ly), (rx, ry)], hexc("#c9a466"), 12)
    circle(ctx, cx, cy, 18); fill_stroke(ctx, GOLD, INK, 5)
    for side, (px, py) in (("l", (lx, ly)), ("r", (rx, ry))):
        by = py + hang
        line(ctx, [(px, py), (px - 100, by)], hexc("#9aa7bd"), 3); line(ctx, [(px, py), (px + 100, by)], hexc("#9aa7bd"), 3)
        ctx.move_to(px - 120, by); ctx.line_to(px + 120, by); ctx.curve_to(px + 90, by + 34, px - 90, by + 34, px - 120, by)
        fill_stroke(ctx, hexc("#c9a466"), INK, 5)
        if side == "l":
            items0 = {lab: s for lab, s in st0["left"]}
            items = st1["left"]
            n = len(items)
            tot = sum(s for _, s in items) * 200 + 10 * (n - 1)
            xx = px - tot / 2
            for lab, s in items:
                ki = 1.0 if lab in items0 else ease_out(lin(t, a, a + 0.6))
                factory(ctx, xx + s * 100, by - 2, s, hexc("#3b5584") if lab != "堺" else hexc("#4a6bb0"), ki)
                xx += s * 200 + 10
            if items:
                T(ctx, "・".join(l for l, _ in items), px, by + 58, 28, TEXT, "K", "c", 1.0, stroke=0)
            la = st0.get("lab_l", 0) + (st1.get("lab_l", 0) - st0.get("lab_l", 0)) * k
            if la > 0:
                tag(ctx, "資産", px - 10, py - 62 if py > 170 else by + 108, la, 28, BLUE)
        else:
            s = st0["right"] + (st1["right"] - st0["right"]) * k
            weight(ctx, px, by - 2, s)
            ra = st0.get("lab_r", 0) + (st1.get("lab_r", 0) - st0.get("lab_r", 0)) * k
            if ra > 0:
                tag(ctx, st1.get("rlabel", "固定費"), px, py - 62 if py > 170 else by + 100, ra, 28, NEG)


SC = {
    "V009": dict(left=[], right=0.0, tilt=0.0),
    "V018": dict(left=[("亀山", 0.62)], right=0.0, tilt=0.16, lab_l=1),
    "V023": dict(left=[("亀山", 0.5), ("亀山第2", 0.5)], right=0.0, tilt=0.24, lab_l=1),
    "V029": dict(left=[("亀山", 0.5), ("亀山第2", 0.5)], right=0.38, tilt=0.20, lab_l=1),
    "V038": dict(left=[("亀山", 0.38), ("亀山第2", 0.38), ("堺", 0.62)], right=0.42, tilt=0.30, lab_l=1),
    "V046": dict(left=[("亀山", 0.38), ("亀山第2", 0.38), ("堺", 0.62)], right=1.05, tilt=0.06, lab_l=1),
    "V063": dict(left=[("亀山", 0.38), ("亀山第2", 0.38), ("堺", 0.62)], right=1.35, tilt=-0.24, lab_l=1),
    "V072": dict(left=[("亀山", 0.38), ("亀山第2", 0.38), ("堺", 0.62)], right=1.35, tilt=-0.24, lab_l=1, lab_r=1),
}


def premise_cards(ctx, t, a, cards, crack=None, y=150, step=0.35, idx0=0):
    """cards: [(head, value)];  crack: (index, time)"""
    for i, (head, val) in enumerate(cards):
        x = 60 + i * 300
        k = kin(t, a + i * step, 0.45)
        if k <= 0:
            continue
        ctx.save(); ctx.translate(x + 130, y + 170 + (1 - k) * 30); ctx.rotate((i - 1) * 0.04 * k)
        rrect(ctx, -130, -170, 260, 340, 20)
        ctx.set_source_rgba(*hexc("#f6f1e6")[:3], k); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(6); ctx.stroke()
        rrect(ctx, -130, -170, 260, 70, 20); ctx.set_source_rgba(*hexc("#1f2d48")[:3], k); ctx.fill()
        ctx.rectangle(-130, -120, 260, 20); ctx.fill()
        T(ctx, f"前提 {idx0 + i + 1}", 0, -136, 24, GOLD, "K", "c", k)
        T(ctx, head, 0, -50, 26, hexc("#33405a"), "K", "c", k)
        vl = val.split("\n") if "\n" in val else ([val[:4], val[4:]] if len(val) > 7 else [val])
        vs = (46 if len(val) <= 6 else 36) if len(vl) == 1 else 36
        for j, l in enumerate(vl):
            T(ctx, l, 0, 40 + (j - (len(vl) - 1) / 2) * (vs + 10), vs, hexc("#1b2638"), "K", "c", k)
        if crack and crack[0] == i and t >= crack[1]:
            kc = lin(t, crack[1], crack[1] + 0.35)
            pts = [(-40, -170), (-10, -110), (-34, -60), (8, -4), (-14, 50), (24, 110), (6, 170)]
            n = max(2, int(len(pts) * kc + 0.999))
            line(ctx, pts[:n], INK, 8); line(ctx, pts[:n], RED, 3)
            ctx.rectangle(-130, -170, 260, 340); ctx.set_source_rgba(0.1, 0.1, 0.12, 0.25 * kc); ctx.fill()
        ctx.restore()


def quote_card(ctx, t, a, date, text, who=None, y=110, h=300, flash=False):
    k = kin(t, a, 0.5)
    if k <= 0:
        return
    if flash:
        f = 1 - lin(t, a, a + 0.5)
        ctx.rectangle(0, 0, PW, PH); ctx.set_source_rgba(0.9, 0.15, 0.1, 0.45 * f); ctx.fill()
    box(ctx, 70, y, 860, h, k, hexc("#f4efe3"), INK, 20, 6)
    yy = y + (1 - k) * 14
    T(ctx, "“", 112, yy + 52, 90, hexc("#c0a46a"), "K", "c", k)
    tag(ctx, date, 70 + 860 - 150, yy + 40, k, 22, hexc("#1f2d48"), TEXT)
    lines = text.split("\n")
    for i, l in enumerate(lines):
        T(ctx, l, 500, yy + h / 2 - (len(lines) - 1) * 28 + i * 56 + (8 if who else 14), 40, hexc("#1b2638"), "K", "c", k)
    if who:
        T(ctx, who, 70 + 860 - 40, yy + h - 34, 22, hexc("#5b6680"), "B", "r", k)


def lesson_cards(ctx, t, flips, y=110):
    """flips: [time or None] for the three lesson cards (None = face down)"""
    data = [("1", "国内シェアの錯覚", "国内 45％\n世界 10％"), ("2", "前提の重さ", "想定為替 100円\n為替ギャップ\n最大▲39％"),
            ("3", "勝者の再投資", "自己資金で\n巨額投資")]
    for i, (n, head, body) in enumerate(data):
        x = 50 + i * 310
        f = flips[i]
        kf = 0.0 if f is None else ease(lin(t, f, f + 0.6))
        sx = abs(math.cos(kf * math.pi))
        face = kf >= 0.5
        hl = f is not None and (i == len([x for x in flips if x is not None]) - 1)
        ctx.save(); ctx.translate(x + 140, y + 220); ctx.scale(max(0.02, sx), 1)
        rrect(ctx, -140, -210, 280, 420, 22)
        if not face:
            ctx.set_source_rgba(*hexc("#2d4166")); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.set_line_width(6); ctx.stroke()
            T(ctx, "教訓", 0, -20, 40, hexc("#8ea3c8"), "K")
            T(ctx, n, 0, 50, 64, GOLD, "K")
        else:
            ctx.set_source_rgba(*hexc("#f6f1e6")); ctx.fill_preserve()
            ctx.set_source_rgba(*(GOLD if hl else INK)); ctx.set_line_width(8 if hl else 6); ctx.stroke()
            T(ctx, f"教訓 {n}", 0, -170, 26, hexc("#a07a2c"), "K")
            T(ctx, head, 0, -110, 32 if len(head) <= 7 else 28, hexc("#1b2638"), "K")
            line(ctx, [(-100, -76), (100, -76)], hexc("#d6c8a4"), 3)
            for j, l in enumerate(body.split("\n")):
                T(ctx, l, 0, -20 + j * 50, min(30, int(240 / max(1, len(l)))), hexc("#33405a"), "K")
        ctx.restore()


# ============================================================================ backgrounds
def dark_bg(ctx, t, amt):
    g = cairo.RadialGradient(960, 470, 80, 960, 470, 1150)
    g.add_color_stop_rgba(0, 0.07, 0.10, 0.17, amt); g.add_color_stop_rgba(1, 0.01, 0.015, 0.03, amt)
    ctx.set_source(g); ctx.rectangle(0, 0, W, H); ctx.fill()
    # faint archive shelves (file spines) far behind
    for row in range(3):
        y = 150 + row * 300
        for i in range(30):
            x = 20 + i * 64 + (row * 23) % 40
            h = 150 + (i * 37 + row * 11) % 60
            rrect(ctx, x, y + 170 - h, 48, h, 5)
            ctx.set_source_rgba(0.25, 0.32, 0.45, 0.07 * amt); ctx.fill()


def room_intro(ctx, t, v):
    k = min(kin(t, v.t0 + 0.4, 0.6), 1.0)
    tag(ctx, "深夜の経済アーカイブ室", 300, 70, k, 30, hexc("#1f2d48"), TEXT)
    # the file on the table: a binder label floating over the centre
    k2 = kin(t, v.K(1), 0.5)
    if k2 > 0:
        ctx.save(); ctx.translate(960, 296 + (1 - k2) * 20); ctx.scale(0.78, 0.78)
        rrect(ctx, -230, -70, 460, 140, 14); ctx.set_source_rgba(*hexc("#f4efe3")[:3], k2); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], k2); ctx.set_line_width(6); ctx.stroke()
        rrect(ctx, -230, -70, 46, 140, 10); ctx.set_source_rgba(*ACC[:3], k2); ctx.fill()
        T(ctx, "FILE No.07", 30, -34, 24, hexc("#7a6a4a"), "K", "c", k2)
        T(ctx, "液晶のシャープ", 30, 18, 50, hexc("#1b2638"), "K", "c", k2)
        ctx.restore()


def room_end(ctx, t, v):
    k = kin(t, v.t0, 0.6)
    ctx.save(); ctx.translate(960, 296); ctx.scale(0.78, 0.78)
    # the file closes: binder label slides and the cover folds over
    kc = ease(lin(t, v.C("B062_03", 1), v.C("B062_03", 1) + 0.8))
    rrect(ctx, -230, -70, 460, 140, 14); ctx.set_source_rgba(*hexc("#f4efe3")[:3], k); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(6); ctx.stroke()
    rrect(ctx, -230, -70, 46, 140, 10); ctx.set_source_rgba(*ACC[:3], k); ctx.fill()
    T(ctx, "液晶のシャープ", 30, -4, 50, hexc("#1b2638"), "K", "c", k)
    if kc > 0:
        stamp(ctx, "CLOSED", 300, 62, t, v.C("B062_03", 1) + 0.6, 40, -0.14, hexc("#8a6a2a"))
    ctx.restore()


# ============================================================================ V001–V008  hook / intro
PRICE_SEQ = lambda v_all: None


def _price_seq(v):
    P = v._cues
    out = []
    if "B001_01" in P:
        out.append((P["B001_01"].t0 + 0.2, "550円", "2012年3月27日　鴻海 出資発表"))
    if "B002_01" in P:
        c = P["B002_01"]; out.append((c.t0 + (c.t1 - c.t0) * 0.42, "181円", "2012年8月6日　終値"))
    if "B003_01" in P:
        c = P["B003_01"]; out.append((c.t0 + (c.t1 - c.t0) * 0.62, "88円", "2016年　引受価格（普通株）"))
    return out


@V("V001", "資料", "price")
def _(ctx, t, v):
    title(ctx, "鴻海 出資発表", kin(t, v.t0, 1.0))
    price_card(ctx, t, _price_seq(v))


@V("V002", "資料", "price", sfx=[(lambda v: v.cue.t0 + (v.cue.t1 - v.cue.t0) * 0.42, "drop", -10)])
def _(ctx, t, v):
    title(ctx, "株価")
    price_card(ctx, t, _price_seq(v))


@V("V003", "資料", "price", sfx=[(lambda v: v.cue.t0 + (v.cue.t1 - v.cue.t0) * 0.62, "drop", -10)])
def _(ctx, t, v):
    title(ctx, "最終的な引受価格")
    price_card(ctx, t, _price_seq(v))


def networth_card(ctx, t, a, stamp_t, extra=None):
    k = kin(t, a, 0.5)
    box(ctx, 150, 130, 700, 330, k, hexc("#f6f1e6"), INK, 26, 7)
    yy = 130 + (1 - k) * 14
    T(ctx, "2016年3月期", 500, yy + 52, 30, hexc("#5b6680"), "K", "c", k)
    T(ctx, "純資産", 500, yy + 110, 38, hexc("#1b2638"), "K", "c", k)
    big_value(ctx, "▲312", 470, yy + 210, 120, t, a + 0.2, hexc("#b3261e"), "億円", 46)
    if extra:
        T(ctx, extra, 500, yy + 300, 28, hexc("#b3261e"), "K", "c", kin(t, a + 0.4))
    stamp(ctx, "債務超過", 700, 470, t, stamp_t, 62)


@V("V004", "図解", sfx=[(lambda v: v.K(1), "stamp", -6)])
def _(ctx, t, v):
    title(ctx, "直前の決算", kin(t, v.t0))
    networth_card(ctx, t, v.t0, v.K(1))


@V("V005", "図解", sfx=[(0.05, "rewind", -12), (1.5, "pop", -12)])
def _(ctx, t, v):
    title(ctx, "9年前", kin(t, v.t0))
    # clock spinning backwards
    cx, cy, r = 250, 330, 140
    ks = kin(t, v.t0, 0.3)
    circle(ctx, cx, cy, r); ctx.set_source_rgba(*hexc("#f4efe3")[:3], ks); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], ks); ctx.set_line_width(8); ctx.stroke()
    for i in range(12):
        an = i * math.pi / 6
        line(ctx, [(cx + math.cos(an) * (r - 18), cy + math.sin(an) * (r - 18)), (cx + math.cos(an) * (r - 34), cy + math.sin(an) * (r - 34))], INK, 5)
    spin = -ease_out(lin(t, v.t0, v.t0 + 1.6)) * 9 * 2 * math.pi
    for L, wdt, sp in ((r - 40, 9, 1.0), (r - 70, 12, 1 / 12)):
        an = -math.pi / 2 + spin * sp
        line(ctx, [(cx, cy), (cx + math.cos(an) * L, cy + math.sin(an) * L)], INK, wdt)
    circle(ctx, cx, cy, 12); fill_stroke(ctx, RED, INK, 4)
    arrow_k = kin(t, v.t0, 0.4) * (1 - lin(t, v.t0 + 1.4, v.t0 + 1.8))
    if arrow_k > 0:
        ctx.arc_negative(cx, cy, r + 36, -0.4, -2.6); ctx.set_source_rgba(*GOLD[:3], arrow_k); ctx.set_line_width(8); ctx.stroke()
    T(ctx, "2016 → 2007", cx, cy + r + 56, 30, MUTED, "K", "c", ks)
    a = v.t0 + 1.4
    box(ctx, 460, 140, 480, 380, kin(t, a), CARD, GOLD, 22, 5)
    T(ctx, "2007年3月期", 700, 196, 28, MUTED, "K", "c", kin(t, a))
    T(ctx, "営業利益", 700, 256, 34, TEXT, "K", "c", kin(t, a))
    big_value(ctx, "1,865", 680, 350, 96, t, a + 0.15, GOLD, "億円", 40)
    tag(ctx, "4年連続 過去最高", 700, 460, kin(t, a + 0.5), 30)


@V("V006", "章タイトル", sfx=[(0.1, "sparkle", -14)])
def _(ctx, t, v):
    k = kin(t, v.t0, 0.7)
    T(ctx, "4つの席の思考ラボ｜経済アーカイブ", 500, 120, 26, MUTED, "K", "c", k)
    T(ctx, "シャープ", 500, 250, 120, TEXT, "K", "c", k, 0.9 + 0.1 * k)
    line(ctx, [(220, 336), (220 + 560 * kin(t, v.t0 + 0.3, 0.6), 336)], ACC, 8)
    T(ctx, "世界の亀山から鴻海買収まで", 500, 410, 52, GOLD, "K", "c", kin(t, v.t0 + 0.4, 0.6))
    # price trail under the title
    for i, (val, col) in enumerate((("550円", TEXT), ("181円", TEXT), ("88円", NEG))):
        kk = kin(t, v.t0 + 0.8 + 0.25 * i, 0.4)
        T(ctx, val, 330 + i * 170, 530, 40, col, "K", "c", kk * (0.7 if i < 2 else 1))
        if i < 2:
            T(ctx, "→", 415 + i * 170, 530, 32, MUTED, "K", "c", kk)


@V("V007", "背景")
def _(ctx, t, v):
    pass


@V("V008", "図解", "tl", sfx=[(0.2, "page", -14)])
def _(ctx, t, v):
    title(ctx, "今夜の記録　1998 → 2025", kin(t, v.t0))
    timeline(ctx, t, {}, appear=v.t0 + 0.2)
    note(ctx, "年表の伏せ字は、話の進行に合わせて開きます", kin(t, v.t0 + 1.0), PH - 60, 22)


@V("V009", "図解", "scale")
def _(ctx, t, v):
    title(ctx, "巨大な工場は「資産」なのか？", kin(t, v.t0))
    k = kin(t, v.t0, 0.6)
    ctx.push_group(); balance(ctx, t, SC["V009"], SC["V009"], v.t0); ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    T(ctx, "？", 200, 440, 60, MUTED, "K", "c", kin(t, v.K(1)))
    T(ctx, "？", 800, 440, 60, MUTED, "K", "c", kin(t, v.K(2)))


# ============================================================================ chapter 1
@V("V011", "資料", sfx=[(0.8, "paper", -14)])
def _(ctx, t, v):
    title(ctx, "1998年6月　社長就任直後の宣言", kin(t, v.t0 + 0.8))
    quote_card(ctx, t, v.t0 + 0.9, "1998年6月", "2005年までに国内で販売する\nすべてのテレビを\n液晶化する", "町田勝彦 社長（当時の報道より）", 120, 380)


@V("V012", "図解")
def _(ctx, t, v):
    title(ctx, "液晶パネル 世界生産能力シェア", kin(t, v.t0), "1998年頃")
    donut(ctx, 330, 360, 190, [(0.7, ACC), (0.3, hexc("#3a4d70"))], t, v.t0 + 0.2, center="約70％", csize=56, ccol=GOLD, clab="日本メーカー")
    for i, (c, lab) in enumerate(((ACC, "日本メーカー　約7割"), (hexc("#3a4d70"), "その他"))):
        k = kin(t, v.t0 + 1.0 + 0.2 * i)
        rrect(ctx, 600, 290 + i * 70, 34, 34, 6); fill_stroke(ctx, c, INK, 3)
        T(ctx, lab, 652, 307 + i * 70, 30, TEXT, "K", "l", k)


@V("V013", "資料")
def _(ctx, t, v):
    title(ctx, "初期の液晶テレビ", kin(t, v.t0), "1999年3月 発売")
    k = kin(t, v.t0 + 0.2)
    tv_icon(ctx, 250, 250, 1.05, k)
    T(ctx, "20型 液晶テレビ", 250, 380, 32, TEXT, "K", "c", k)
    big_value(ctx, "35", 230, 460, 84, t, v.K(1), GOLD, "万円", 40)
    T(ctx, "定価", 120, 466, 26, MUTED, "K", "c", kin(t, v.K(1)))
    # price comparison: CRT vs LCD (2–3x)
    a = v.K(2)
    T(ctx, "同じ大きさで比べると", 720, 150, 26, MUTED, "K", "c", kin(t, a))
    base = 560
    for i, (lab, h0, h1, col) in enumerate((("ブラウン管", 90, 90, hexc("#9a8a72")), ("液晶", 180, 270, BLUE))):
        x = 590 + i * 180
        kk = ease(lin(t, a + 0.2 + 0.3 * i, a + 0.9 + 0.3 * i))
        rrect(ctx, x, base - h0 * kk, 110, h0 * kk, 6); fill_stroke(ctx, col, INK, 4)
        if h1 > h0 and kk > 0:
            ctx.rectangle(x, base - h1 * kk, 110, (h1 - h0) * kk)
            ctx.set_source_rgba(*col[:3], 0.35); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.set_line_width(3)
            ctx.set_dash([8, 6]); ctx.stroke(); ctx.set_dash([])
        T(ctx, lab, x + 55, base + 28, 26, TEXT, "K", "c", kk)
        T(ctx, "1" if i == 0 else "2〜3倍", x + 55, base - (h1 if i else h0) * kk - 30, 30, GOLD if i else TEXT, "K", "c", lin(t, a + 0.7 + 0.3 * i, a + 1.0 + 0.3 * i))


@V("V014", "図解")
def _(ctx, t, v):
    title(ctx, "シャープのテレビ売上高", kin(t, v.t0), "1999年時点")
    donut(ctx, 330, 360, 190, [(0.2, BLUE), (0.8, hexc("#9a8a72"))], t, v.t0 + 0.2, center="2割", csize=60, ccol=BLUE, clab="液晶テレビ")
    for i, (c, lab) in enumerate(((BLUE, "液晶テレビ　2割"), (hexc("#9a8a72"), "ブラウン管ほか　8割"))):
        k = kin(t, v.t0 + 1.0 + 0.2 * i)
        rrect(ctx, 600, 290 + i * 70, 34, 34, 6); fill_stroke(ctx, c, INK, 3)
        T(ctx, lab, 652, 307 + i * 70, 30, TEXT, "K", "l", k)


@V("V015", "図解")
def _(ctx, t, v):
    title(ctx, "液晶テレビの立ち上がり", kin(t, v.t0))
    # mini timeline
    a = v.t0 + 0.1
    line(ctx, [(120, 170), (120 + 760 * kin(t, a, 0.6), 170)], hexc("#5d7096"), 6)
    for i, (yr, lab) in enumerate((("1999年", "初期の液晶テレビを商品化"), ("2001年", "「AQUOS」発売"))):
        x = 230 + i * 520
        kk = kin(t, a + 0.3 + 0.5 * i)
        circle(ctx, x, 170, 14); fill_stroke(ctx, ACC if i else hexc("#7f8da8"), INK, 4)
        T(ctx, yr, x, 128, 28, TEXT, "K", "c", kk)
        T(ctx, lab, x, 214, 26, GOLD if i else TEXT, "K", "c", kk)
    T(ctx, "2002年度", 500, 290, 30, MUTED, "K", "c", kin(t, v.K(1) + 0.6))
    stat_card(ctx, 60, 320, 280, 200, t, v.K(2), "全社売上高", "約2", "兆円", TEXT)
    stat_card(ctx, 360, 320, 280, 200, t, v.K(2) + 1.2, "液晶テレビ売上", "約850", "億円", BLUE)
    stat_card(ctx, 660, 320, 280, 200, t, v.K(3), "出荷台数", "約90", "万台", BLUE)


@V("V016", "図解", "meter")
def _(ctx, t, v):
    title(ctx, "液晶事業への依存率", kin(t, v.t0), "2002年度")
    meter(ctx, 500, 400, 200, 17, t, v.K(2), "液晶事業への依存率", "2002年度")


@V("V017", "資料", sfx=[(0.3, "pop", -14)])
def _(ctx, t, v):
    title(ctx, "亀山工場 稼働", kin(t, v.t0), "2004年1月")
    # stylised map card
    k = kin(t, v.t0 + 0.1)
    box(ctx, 50, 110, 420, 460, k, hexc("#1a2a3f"), None, 18)
    ctx.save(); rrect(ctx, 50, 110, 420, 460, 18); ctx.clip()
    for i in range(12):
        line(ctx, [(50 + i * 40, 110), (50 + i * 40, 570)], hexc("#22364f", k), 2)
        line(ctx, [(50, 110 + i * 40), (470, 110 + i * 40)], hexc("#22364f", k), 2)
    ctx.move_to(120, 560); ctx.curve_to(150, 420, 210, 360, 300, 330); ctx.curve_to(380, 300, 420, 230, 470, 200)
    ctx.line_to(470, 570); ctx.line_to(120, 570); ctx.close_path()
    ctx.set_source_rgba(*hexc("#2f4a3c")[:3], 0.9 * k); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    pin(ctx, 300, 330, kin(t, v.t0 + 0.4, 0.5))
    T(ctx, "三重県亀山市", 260, 410, 34, TEXT, "K", "c", kin(t, v.t0 + 0.6), stroke=3)
    factory(ctx, 720, 380, 1.15, hexc("#3b5584"), kin(t, v.t0 + 0.5), None)
    T(ctx, "亀山工場", 720, 430, 34, TEXT, "K", "c", kin(t, v.t0 + 0.6))
    stat_card(ctx, 540, 470, 360, 120, t, v.K(1), "投資額", "1,500", "億円", GOLD, vsize=50)


@V("V018", "図解", "scale", sfx=[(0.2, "thud", -12)])
def _(ctx, t, v):
    title(ctx, "帳簿の上では「資産」", kin(t, v.t0))
    balance(ctx, t, SC["V009"], SC["V018"], v.t0 + 0.2)


@V("V019", "図解", "tl", sfx=[(0.3, "page", -14)])
def _(ctx, t, v):
    title(ctx, "年表", kin(t, v.t0))
    timeline(ctx, t, {1998: v.t0 - 10, 2004: v.t0 + 0.3}, lit=(2009, v.t0 + 1.4))


# ============================================================================ chapter 2
@V("V021", "資料")
def _(ctx, t, v):
    title(ctx, "亀山第2工場", kin(t, v.t0 + 0.9), "2006年 稼働")
    a = v.t0 + 1.0
    factory(ctx, 280, 420, 1.45, hexc("#3b5584"), kin(t, a))
    T(ctx, "亀山第2工場", 280, 470, 34, TEXT, "K", "c", kin(t, a + 0.2))
    tag(ctx, "世界初　第8世代マザーガラス", 700, 190, kin(t, v.K(1)), 28)
    tag(ctx, "50型・40型クラスのパネル", 700, 270, kin(t, v.K(2)), 28, BLUE)
    stat_card(ctx, 540, 340, 340, 190, t, v.K(3), "投資額（追加投資含む）", "3,500", "億円", GOLD)


@V("V022", "図解")
def _(ctx, t, v):
    title(ctx, "投資額の比較", kin(t, v.t0))
    axis(ctx, 180, 530, 820)
    vbars(ctx, 260, 530, 160, 160, [1500, 3500], 3500, 340, t, v.t0 + 0.2, 0.6, [hexc("#5b7bb3"), ACC],
          ["亀山第1", "亀山第2（追加投資含む）"], ["1,500億円", "3,500億円"], 26, 34)
    tag(ctx, "2倍以上", 770, 250, kin(t, v.K(1)), 30, NEG, TEXT)


@V("V023", "図解", "scale", sfx=[(0.2, "thud", -12)])
def _(ctx, t, v):
    title(ctx, "左の皿がさらに重く", kin(t, v.t0))
    balance(ctx, t, SC["V018"], SC["V023"], v.t0 + 0.1)


@V("V024", "図解")
def _(ctx, t, v):
    title(ctx, "亀山工場の帳簿価額と従業員", kin(t, v.t0), "各年3月末")
    axis(ctx, 110, 470, 890)
    xs = vbars(ctx, 180, 470, 150, 110, [1617, 2689, 3581], 3581, 300, t, v.t0 + 0.2, 0.5, [hexc("#5b7bb3"), hexc("#6d8fcb"), ACC],
               ["2006年", "2007年", "2008年"], ["1,617億円", "2,689億円", "3,581億円"], 26, 30)
    for i, (x, n) in enumerate(zip(xs, ("1,816人", "2,202人", "2,782人"))):
        k = kin(t, v.K(1) + 0.4 * i)
        person(ctx, x - 52, 562, 1.0, MUTED, k)
        T(ctx, n, x + 12, 550, 26, TEXT, "K", "c", k)
    T(ctx, "従業員", 70, 550, 22, MUTED, "B", "l", kin(t, v.K(1)))


@V("V025", "図解")
def _(ctx, t, v):
    title(ctx, "2006年度の業績", kin(t, v.t0))
    stat_card(ctx, 50, 110, 900, 150, t, v.t0 + 0.2, "連結売上高", "3兆1,277", "億円", TEXT, badge="初の3兆円超", vsize=64)
    stat_card(ctx, 50, 280, 440, 200, t, v.K(1) + 0.6, "営業利益", "1,865", "億円", GOLD, sub="4年連続 過去最高")
    stat_card(ctx, 510, 280, 440, 200, t, v.C("B020_03"), "当期純利益", "1,017", "億円", TEXT, sub="前年比 +14.7％")
    note(ctx, "※営業利益は会計処理変更による増加111億円を含む", kin(t, v.K(1) + 1.0), PH - 50, 21)


@V("V026", "図解")
def _(ctx, t, v):
    title(ctx, "液晶部門と液晶テレビ", kin(t, v.t0), "2006年度")
    stat_card(ctx, 50, 105, 900, 130, t, v.t0 + 0.2, "液晶部門 売上高", "1兆423", "億円", GOLD, badge="前年比 +21.6％", vsize=58)
    a = v.K(1) + 0.5
    T(ctx, "液晶テレビ", 500, 268, 28, MUTED, "K", "c", kin(t, a))
    for r, (lab, v0, v1, s0, s1, mult) in enumerate((("売上高", 850, 6135, "約850億円", "6,135億円", "×7以上"),
                                                     ("出荷台数", 90, 603, "約90万台", "603万台", "×6以上"))):
        y = 320 + r * 140
        ka = kin(t, a + 0.3 * r)
        T(ctx, lab, 70, y + 24, 26, TEXT, "K", "l", ka)
        T(ctx, "2002", 210, y, 20, MUTED, "B", "l", ka); T(ctx, "2006", 210, y + 48, 20, MUTED, "B", "l", ka)
        k0 = ease(lin(t, a + 0.3 * r, a + 0.3 * r + 0.5)); k1 = ease(lin(t, v.K(2) + 0.3 * r, v.K(2) + 0.3 * r + 0.9))
        wmax = 560
        rrect(ctx, 280, y - 14, max(1, wmax * v0 / v1 * k0), 28, 5); fill_stroke(ctx, hexc("#5b7bb3"), INK, 3)
        rrect(ctx, 280, y + 34, max(1, wmax * k1), 28, 5); fill_stroke(ctx, BLUE, INK, 3)
        T(ctx, s0, 280 + wmax * v0 / v1 * k0 + 16, y, 22, TEXT, "K", "l", k0)
        T(ctx, s1, 280 + wmax * k1 - 12, y + 48, 22, hexc("#0d1524"), "K", "r", k1)
        tag(ctx, mult, 900, y + 24, kin(t, v.C("B022_01", 1) + 0.4 * r), 24, NEG, TEXT)


@V("V027", "図解", "meter")
def _(ctx, t, v):
    title(ctx, "液晶事業への依存率", kin(t, v.t0), "2002年度 → 2006年度")
    meter(ctx, 500, 400, 200, 43, t, v.t0 + 0.3, "液晶事業への依存率", "2002年度 17％ → 2006年度 43％", from_val=17, d=1.6)


@V("V028", "図解")
def _(ctx, t, v):
    title(ctx, "2007年度の業績", kin(t, v.t0))
    stat_card(ctx, 50, 110, 900, 200, t, v.t0 + 0.2, "連結売上高", "3兆4,177", "億円", GOLD, sub="5年連続 過去最高", vsize=72)
    tag(ctx, "売上のピーク", 800, 360, kin(t, v.K(1) + 0.8), 30, NEG, TEXT)
    stat_card(ctx, 50, 400, 900, 160, t, v.K(2), "液晶部門 売上高", "1兆2,341", "億円", BLUE, vsize=60)


@V("V029", "図解", "scale", sfx=[(lambda v: v.K(1), "thud", -10)])
def _(ctx, t, v):
    title(ctx, "同じ年の決算", kin(t, v.t0), "2007年度")
    ctx.save(); ctx.translate(-90, 30); ctx.scale(0.86, 0.86)
    balance(ctx, t, SC["V023"], SC["V029"], v.K(1))
    ctx.restore()
    stat_card(ctx, 640, 120, 320, 200, t, v.K(1), "減価償却費", "2,765", "億円", NEG, sub="前年比 +27.0％", vsize=48)


@V("V030", "図解")
def _(ctx, t, v):
    title(ctx, "国内 液晶テレビ出荷シェア", kin(t, v.t0), "2008年7〜9月期")
    rows = [("シャープ", 45, ACC, True), ("パナソニック", 15, hexc("#6b86b8"), False), ("東芝", 15, hexc("#6b86b8"), False),
            ("ソニー", 13, hexc("#6b86b8"), False), ("日立", 4, hexc("#6b86b8"), False), ("三菱", 3, hexc("#6b86b8"), False)]
    hbars(ctx, 250, 270, 120, 52, 24, rows, 45, 560, t, v.t0 + 0.3)
    tag(ctx, "1位　2位のほぼ3倍", 760, 560, kin(t, v.K(2)), 26)


@V("V031", "図解", sfx=[(0.0, "whoosh_low", -14)])
def _(ctx, t, v):
    # 照明が一段落ちる
    kd = kin(t, v.t0, 0.6)
    ctx.rectangle(0, 0, PW, PH); ctx.set_source_rgba(0, 0, 0, 0.28 * kd); ctx.fill()
    title(ctx, "世界 液晶テレビ出荷シェア", kin(t, v.t0), "2008年7〜9月期")
    rows = [("サムスン", 20, hexc("#6b86b8"), False), ("ソニー", 14, hexc("#6b86b8"), False), ("シャープ", 10, ACC, True),
            ("LG", 9, hexc("#6b86b8"), False), ("フィリップス", 7, hexc("#6b86b8"), False), ("東芝", 7, hexc("#6b86b8"), False)]
    hbars(ctx, 250, 270, 120, 52, 24, rows, 45, 560, t, v.t0 + 0.4)
    tag(ctx, "国内45％ → 世界10％（3位）", 700, 560, kin(t, v.C("B026_02")), 26, NEG, TEXT)


@V("V032", "図解")
def _(ctx, t, v):
    title(ctx, "世界の薄型テレビ市場に占める日本の比率", kin(t, v.t0))
    donut(ctx, 260, 340, 150, [(0.25, ACC), (0.75, hexc("#3a4d70"))], t, v.K(1), center="25％", csize=50, ccol=GOLD, clab="2004年1〜3月期")
    arrow(ctx, 450, 340, 560, 340, kin(t, v.K(2)), MUTED, 8, 22)
    donut(ctx, 740, 340, 150, [(0.08, ACC), (0.92, hexc("#3a4d70"))], t, v.K(2) + 0.2, center="約8％", csize=50, ccol=NEG, clab="2008年7〜9月期")


@V("V033", "図解", "tl")
def _(ctx, t, v):
    title(ctx, "年表", kin(t, v.t0))
    timeline(ctx, t, {1998: -1e9, 2004: -1e9}, lit=(2009, v.t0 + 0.6), spot=(2009, v.t0 + 0.3))


# ============================================================================ chapter 3
@V("V035", "資料", sfx=[(1.2, "pop", -14)])
def _(ctx, t, v):
    title(ctx, "新工場の計画", kin(t, v.t0 + 0.9), "2007年夏 発表")
    a = v.t0 + 1.0
    k = kin(t, a)
    box(ctx, 50, 110, 470, 470, k, hexc("#1a2a3f"), None, 18)
    ctx.save(); rrect(ctx, 50, 110, 470, 470, 18); ctx.clip()
    for i in range(13):
        line(ctx, [(50 + i * 40, 110), (50 + i * 40, 580)], hexc("#22364f", k), 2)
        line(ctx, [(50, 110 + i * 40), (520, 110 + i * 40)], hexc("#22364f", k), 2)
    ctx.move_to(50, 400); ctx.curve_to(160, 380, 250, 330, 300, 250); ctx.curve_to(330, 200, 330, 150, 340, 110)
    ctx.line_to(520, 110); ctx.line_to(520, 580); ctx.line_to(50, 580); ctx.close_path()
    ctx.set_source_rgba(*hexc("#2f4a3c")[:3], 0.9 * k); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()
    pin(ctx, 300, 260, kin(t, a + 0.3))
    T(ctx, "大阪府堺市堺区匠町", 285, 330, 30, TEXT, "K", "c", kin(t, a + 0.5), stroke=3)
    T(ctx, "大阪湾", 140, 500, 24, hexc("#7fa0c8"), "B", "c", k)
    # land area square
    a2 = v.K(2)
    k2 = kin(t, a2, 0.6)
    s = 230 * k2
    if k2 > 0:
        rrect(ctx, 740 - s / 2, 330 - s / 2, s, s, 8)
        ctx.set_source_rgba(*ACC[:3], 0.22); ctx.fill_preserve(); ctx.set_source_rgba(*ACC[:3], 1); ctx.set_line_width(5)
        ctx.set_dash([14, 8]); ctx.stroke(); ctx.set_dash([])
    T(ctx, "用地", 740, 290, 30, TEXT, "K", "c", k2)
    big_value(ctx, "1,261", 730, 350, 58, t, a2 + 0.2, GOLD, "千㎡", 28)
    T(ctx, "（約126万㎡）", 740, 500, 24, MUTED, "B", "c", kin(t, a2 + 0.4))


@V("V036", "図解")
def _(ctx, t, v):
    title(ctx, "世界初 第10世代マザーガラス", kin(t, v.t0))
    # glass sizes (m): G8 2.16 x 2.46, G10 2.88 x 3.13 (scaled)
    sc = 92
    k8 = kin(t, v.t0 + 0.3); k10 = kin(t, v.t0 + 0.9)
    x0, yb = 80, 470
    for (w, h, col, lab, k) in ((2.88, 3.13, BLUE, "第10世代", k10), (2.16, 2.46, hexc("#6d8fcb"), "第8世代", k8)):
        if k > 0:
            rrect(ctx, x0, yb - h * sc * k, w * sc, h * sc * k, 6)
            ctx.set_source_rgba(*col[:3], 0.55 if lab == "第10世代" else 0.85); ctx.fill_preserve()
            ctx.set_source_rgba(*INK); ctx.set_line_width(5); ctx.stroke()
            T(ctx, lab, x0 + w * sc / 2, yb - h * sc * k + 28, 24, TEXT, "K", "c", k)
    # tatami x5 overlay
    kt = kin(t, v.K(0) + 1.8, 0.5)
    if kt > 0:
        for i in range(5):
            tx = 380; ty = 170 + i * 62
            rrect(ctx, tx, ty, 160, 56, 4); ctx.set_source_rgba(*hexc("#c8b46a")[:3], kt); ctx.fill_preserve()
            ctx.set_source_rgba(*INK[:3], kt); ctx.set_line_width(3); ctx.stroke()
        T(ctx, "畳5枚分", 460, 500, 30, GOLD, "K", "c", kt)
    T(ctx, "2.88m × 3.13m", x0 + 2.88 * sc / 2, yb + 32, 22, MUTED, "B", "c", k10)
    tag(ctx, "独自技術「UV2A」", 780, 200, kin(t, v.K(1)), 28, BLUE)
    stat_card(ctx, 610, 290, 350, 230, t, v.K(3), "年間生産能力（40インチ換算）", "1,500", "万台分", GOLD, vsize=60)


PREMISE_A = [("総投資予定額", "3,800億円"), ("想定為替レート", "100円"), ("資金調達", "主として自己資金")]
PREMISE_B = [("需要", "伸び続ける"), ("想定為替レート", "100円"), ("資金調達", "主として自己資金")]


@V("V037", "資料", "premise", sfx=[(0.3, "card", -14), (lambda v: v.K(1) + 0.5, "card", -14), (lambda v: v.K(2), "card", -14)])
def _(ctx, t, v):
    title(ctx, "堺工場　3枚の前提", kin(t, v.t0))
    for i, a in enumerate((v.t0 + 0.2, v.K(1) + 0.5, v.K(2))):
        premise_cards(ctx, t, a, [PREMISE_A[i]] if i == 0 else [], None)
    _premise_row(ctx, t, [(v.t0 + 0.2), (v.K(1) + 0.5), (v.K(2))], PREMISE_A)
    note(ctx, "世界的な需要の伸びを見込み、数年で回収する計画", kin(t, v.K(0) + 1.5), PH - 46, 22)


def _premise_row(ctx, t, times, cards, crack=None):
    ctx.save()
    for i, (head, val) in enumerate(cards):
        ctx.save(); ctx.translate(i * 300, 0)
        premise_cards(ctx, t, times[i], [(head, val)], (0, crack[1]) if crack and crack[0] == i else None, idx0=i)
        ctx.restore()
    ctx.restore()


# premise_cards draws card i at x = 60 + i*300; _premise_row shifts single-card calls instead, so the first call in V037
# (kept for the build-up) is drawn twice only for card 0 at the same place — harmless. Simplify:
VIS["V037"]["fn"] = lambda ctx, t, v: (title(ctx, "堺工場　3枚の前提", kin(t, v.t0)),
                                       _premise_row(ctx, t, [v.t0 + 0.2, v.K(1) + 0.5, v.K(2)], PREMISE_A),
                                       note(ctx, "世界的な需要の伸びを見込み、数年で回収する計画", kin(t, v.K(1)), PH - 46, 22))


@V("V038", "図解", "scale", sfx=[(0.3, "thud", -9)])
def _(ctx, t, v):
    title(ctx, "左の皿は、工場で山盛り", kin(t, v.t0))
    balance(ctx, t, SC["V029"], SC["V038"], v.t0 + 0.2)


@V("V039", "資料", sfx=[(0.0, "whoosh", -10)])
def _(ctx, t, v):
    title(ctx, "リーマンショック", kin(t, v.t0), "2008年9月")
    quote_card(ctx, t, v.t0, "2008年9月", "リーマンショック\n世界の需要が一気に冷え込む", None, 100, 220, flash=True)
    stat_card(ctx, 60, 350, 430, 200, t, v.K(1) + 0.6, "液晶パネル価格", "年率30", "％下落", NEG)
    stat_card(ctx, 510, 350, 430, 200, t, v.K(2), "32型パネル", "1年で29", "％下落", NEG)


@V("V040", "図解")
def _(ctx, t, v):
    title(ctx, "32型液晶テレビ　世界平均販売価格", kin(t, v.t0))
    axis(ctx, 100, 520, 900)
    vmax = 4500; yb, hh = 520, 330
    pts = [(200, yb - hh * 4265 / vmax), (500, yb - hh * 1439.4 / vmax), (800, yb - hh * 623.0 / vmax)]
    for x, lab, a in ((200, "2004年1〜3月期", v.K(1)), (500, "2006年1〜3月期", v.K(1) + 1.2), (800, "2008年7〜9月期", v.K(2))):
        T(ctx, lab, x, yb + 30, 22, MUTED, "B", "c", kin(t, a))
    ts = [v.K(1), v.K(1) + 1.2, v.K(2)]
    k = 0 if t < ts[0] else (lin(t, ts[0], ts[1]) * 0.5 if t < ts[1] else 0.5 + 0.5 * lin(t, ts[1] + 0.2, ts[2]))
    _progress_line(ctx, pts, k, NEG, ["4,265ドル", "1,439.4ドル", "623.0ドル"], [(0, -42), (60, -40), (0, -44)], t, ts)
    note(ctx, "※2004年1〜3月期は30〜34型", kin(t, v.K(1)), PH - 36, 20)
    tag(ctx, "約7分の1", 820, 220, kin(t, v.C("B033_02")), 32, NEG, TEXT)


def _progress_line(ctx, pts, k, col, labels, offs, t, ts, lsize=30):
    n = len(pts) - 1
    reach = k * n
    path = [pts[0]]
    for i in range(n):
        if reach >= i + 1:
            path.append(pts[i + 1])
        elif reach > i:
            f = reach - i
            path.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); break
    if t >= ts[0]:
        line(ctx, path, INK, 13); line(ctx, path, col, 7)
    for i, p in enumerate(pts):
        if t >= ts[i] and reach >= i - 0.01:
            kk = pop(t, ts[i], 0.35)
            circle(ctx, p[0], p[1], 12 * min(1.2, kk)); fill_stroke(ctx, col, INK, 4)
            T(ctx, labels[i], p[0] + offs[i][0], p[1] + offs[i][1], lsize, TEXT, "K", "c", min(1, kk))


@V("V041", "図解")
def _(ctx, t, v):
    title(ctx, "世界の液晶テレビ市場の伸び", kin(t, v.t0), "2006年1〜3月期 → 2008年7〜9月期")
    axis(ctx, 160, 520, 840)
    vbars(ctx, 270, 520, 170, 140, [3.6, 2.4], 3.6, 330, t, v.K(1) - 0.6, 0.0, [BLUE, ACC], ["台数", "金額"], ["", ""], 30)
    big_value(ctx, "3.6", 345, 140, 64, t, v.K(1), BLUE, "倍", 30)
    big_value(ctx, "2.4", 655, 250, 64, t, v.K(1) + 0.9, GOLD, "倍", 30)
    tag(ctx, "1台あたりの取り分が薄くなる", 500, 590, kin(t, v.C("B034_03")), 26, NEG, TEXT)


@V("V042", "図解")
def _(ctx, t, v):
    title(ctx, "テレビ事業のビジネスモデル", kin(t, v.t0), "2008年12月時点")
    models = [("垂直統合型", "パネル〜テレビまで自社", [1, 1, 1], "シャープ"), ("水平分業型", "工程ごとに分業", [0, 1, 0], None),
              ("擬似垂直統合型", "系列・提携で一体運営", [0.5, 1, 0.5], None), ("ファブレス型", "工場を持たず委託", [0, 0, 1], "ビジオ")]
    steps = ("パネル", "組立", "販売")
    for i, (name, desc, own, who) in enumerate(models):
        x = 40 + (i % 2) * 470; y = 110 + (i // 2) * 200
        a = v.t0 + 0.2 + 0.25 * i
        hl = (who == "シャープ" and t >= v.C("B035_02")) or (who == "ビジオ" and t < v.C("B035_02"))
        box(ctx, x, y, 450, 180, kin(t, a), CARD, GOLD if hl else None, 16, 5 if hl else 3)
        k = kin(t, a)
        T(ctx, name, x + 24, y + 36, 28, GOLD if hl else TEXT, "K", "l", k)
        T(ctx, desc, x + 24, y + 74, 20, MUTED, "B", "l", k)
        for j, s in enumerate(steps):
            sx = x + 24 + j * 138
            rrect(ctx, sx, y + 108, 120, 46, 10)
            ctx.set_source_rgba(*(ACC if own[j] == 1 else hexc("#c0a24a") if own[j] else hexc("#2a3956"))[:3], k); ctx.fill_preserve()
            ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
            T(ctx, s, sx + 60, y + 131, 22, hexc("#121a28") if own[j] else MUTED, "K", "c", k)
        if who:
            tag(ctx, who, x + 390, y + 36, k, 20, NEG if who == "ビジオ" else ACC, TEXT if who == "ビジオ" else None)
    a = v.K(1)
    box(ctx, 250, 520, 500, 90, kin(t, a), hexc("#2a1f2a"), NEG, 16, 4)
    T(ctx, "米ビジオ　32型　約530ドル", 500, 565, 32, TEXT, "K", "c", kin(t, a))
    note(ctx, "自社工場：■ あり　■ なし", 0, PH - 20)


@V("V043", "図解")
def _(ctx, t, v):
    title(ctx, "円とウォンの為替ギャップ", kin(t, v.t0))
    axis(ctx, 90, 200, 640, 1.0)
    T(ctx, "0％", 70, 200, 20, MUTED, "B", "r", kin(t, v.t0))
    pts = [(100, 205), (180, 214), (260, 230), (330, 250), (400, 300), (450, 380), (500, 455), (560, 470), (630, 440)]
    k = ease(lin(t, v.K(1) - 0.2, v.K(1) + 1.6))
    n = len(pts) - 1; reach = k * n; path = [pts[0]]
    for i in range(n):
        if reach >= i + 1:
            path.append(pts[i + 1])
        elif reach > i:
            f = reach - i; path.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); break
    if t > v.K(1) - 0.2:
        line(ctx, path, INK, 13); line(ctx, path, NEG, 7)
    kb = kin(t, v.K(1) + 1.3)
    circle(ctx, 560, 470, 12 * kb); fill_stroke(ctx, NEG, INK, 4)
    T(ctx, "最大 ▲39％", 520, 520, 34, NEG, "K", "c", kb)
    T(ctx, "（リーマンショックの時期）", 330, 560, 22, MUTED, "B", "c", kb)
    stat_card(ctx, 680, 170, 290, 280, t, v.K(2), "日本メーカー（採算上）", "36", "％", NEG, sub="値下げしたのと同じ", vsize=76)
    note(ctx, "線の形はイメージ（最大値のみ実数）", kin(t, v.K(1)), PH - 26, 18)


@V("V044", "図解", "premise", sfx=[(0.1, "crumple", -12)])
def _(ctx, t, v):
    title(ctx, "1枚めの前提が崩れる", kin(t, v.t0))
    _premise_row(ctx, t, [-1e9] * 3, PREMISE_A, crack=(1, v.t0 + 0.1))


@V("V045", "図解")
def _(ctx, t, v):
    split = v.C("B037_02")
    k1 = 1 - kin(t, split, 0.4)
    if k1 > 0:
        ctx.push_group()
        title(ctx, "ライバルの投資規模", kin(t, v.t0))
        axis(ctx, 160, 520, 840)
        vbars(ctx, 270, 520, 170, 140, [2000, 4000], 4000, 330, t, v.K(1), 0.9 + (v.K(2) - v.K(1)) * 0.6, [hexc("#6b86b8"), NEG],
              ["海外勢（年間）", "LGディスプレイ（2005年）"], ["2,000億円超", "4,000億円以上"], 26, 32)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k1)
    k2 = kin(t, split, 0.4)
    if k2 > 0:
        ctx.push_group()
        title(ctx, "大型TFTパネル 世界シェア", 1, "2008年7〜9月期")
        donut(ctx, 320, 360, 190, [(0.8, hexc("#6b86b8")), (0.15, ACC), (0.05, hexc("#3a4d70"))], t, split + 0.1,
              center="約8割", csize=50, clab="韓国・台湾勢")
        for i, (c, lab) in enumerate(((hexc("#6b86b8"), "韓国・台湾勢　約8割"), (ACC, "シャープ　15％"))):
            kk = kin(t, split + 0.8 + 0.6 * i)
            rrect(ctx, 590, 300 + i * 70, 34, 34, 6); fill_stroke(ctx, c, INK, 3)
            T(ctx, lab, 642, 317 + i * 70, 30, GOLD if i else TEXT, "K", "l", kk)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k2)


@V("V046", "資料", sfx=[(0.2, "paper", -14), (lambda v: v.K(2), "thud", -6)])
def _(ctx, t, v):
    ph2 = v.K(2) - 0.2
    k1 = 1 - kin(t, ph2, 0.4)
    if k1 > 0:
        ctx.push_group()
        title(ctx, "工場の操業を落とす", kin(t, v.t0), "2009年1月")
        quote_card(ctx, t, v.t0 + 0.1, "2009年1月", "亀山第1工場　操業停止\n亀山第2工場　操業度5割", None, 140, 300)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k1)
    k2 = kin(t, ph2, 0.4)
    if k2 > 0:
        ctx.push_group()
        title(ctx, "右の重りが一気に大きく", 1)
        ctx.save(); ctx.translate(-90, 30); ctx.scale(0.86, 0.86)
        balance(ctx, t, SC["V038"], SC["V046"], v.K(2), 1.0)
        ctx.restore()
        stat_card(ctx, 640, 110, 320, 190, t, v.K(2), "減価償却費（2009年3月期）", "3,051", "億円", NEG, vsize=50)
        tag(ctx, "当期純損失に転落", 800, 350, kin(t, v.K(2) + (v.E() - v.K(2)) * 0.5), 26, RED, TEXT)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k2)


@V("V047", "資料")
def _(ctx, t, v):
    title(ctx, "堺工場の稼働時期", kin(t, v.t0))
    line(ctx, [(120, 320), (880, 320)], hexc("#5d7096"), 8)
    for x, yr in ((200, "2009年"), (560, "2010年")):
        T(ctx, yr, x, 380, 26, MUTED, "K", "c", kin(t, v.t0))
        line(ctx, [(x, 306), (x, 334)], hexc("#5d7096"), 5)
    # plan
    a = v.K(1) + 0.5
    k = kin(t, a)
    box(ctx, 560, 140, 300, 120, k, CARD, None, 14)
    T(ctx, "当初計画", 710, 175, 24, MUTED, "K", "c", k)
    T(ctx, "2010年春", 710, 222, 40, TEXT, "K", "c", k)
    a2 = v.K(2) + 0.3
    k2 = kin(t, a2)
    box(ctx, 140, 410, 330, 140, k2, CARD, GOLD, 14, 5)
    T(ctx, "実際の稼働", 305, 448, 24, MUTED, "K", "c", k2)
    T(ctx, "2009年10月", 305, 500, 44, GOLD, "K", "c", k2)
    # arrow from spring 2010 to Oct 2009
    if k2 > 0:
        ctx.save()
        kk = ease(lin(t, a2 - 0.2, a2 + 0.6))
        x = 640 - (640 - 430) * kk
        arrow(ctx, 640, 320, x, 320, 1.0, GOLD, 9, 24)
        circle(ctx, 430, 320, 14 * kk); fill_stroke(ctx, GOLD, INK, 4)
        ctx.restore()
    tag(ctx, "半年 前倒し", 540, 280, kin(t, a2 + 0.5), 26, NEG, TEXT)


@V("V048", "図解", "premise")
def _(ctx, t, v):
    title(ctx, "2007年の時点で並んでいた前提", kin(t, v.t0))
    _premise_row(ctx, t, [v.t0 + 0.1 + 0.25 * i for i in range(3)], PREMISE_B)
    note(ctx, "この前提の中では、止める理由がない", kin(t, v.K(2)), PH - 46, 24)


@V("V049", "図解")
def _(ctx, t, v):
    title(ctx, "2011年度　液晶パネル売上高", kin(t, v.t0))
    axis(ctx, 160, 520, 840)
    vbars(ctx, 270, 520, 170, 140, [9000, 7209], 9000, 330, t, v.K(1) - 0.3, 1.2, [hexc("#5b6d8e"), NEG],
          ["見通し", "実績"], ["9,000億円", "7,209億円"], 28, 34)
    kk = kin(t, v.K(1) + 1.4)
    if kk > 0:
        y0 = 520 - 330; y1 = 520 - 330 * 7209 / 9000
        line(ctx, [(640, y0), (760, y0)], MUTED, 3); ctx.set_dash([8, 6]); line(ctx, [(640, y0), (640, y1)], NEG, 4); ctx.set_dash([])
        T(ctx, "▲1,791億円", 770, (y0 + y1) / 2, 28, NEG, "K", "l", kk)


@V("V050", "図解", "meter")
def _(ctx, t, v):
    title(ctx, "堺工場の稼働率", kin(t, v.t0), "2012年度 第1四半期")
    meter(ctx, 330, 390, 190, 30, t, v.t0 + 0.4, "稼働率　約30％", None, from_val=0, d=1.0, col=NEG)
    stat_card(ctx, 620, 230, 340, 220, t, v.K(1) + 0.4, "稼働率が10％下がると", "100", "億円", NEG, sub="の影響（会社の説明）", vsize=64)


@V("V051", "図解", "tl")
def _(ctx, t, v):
    title(ctx, "年表", kin(t, v.t0))
    timeline(ctx, t, {1998: -1e9, 2004: -1e9, 2009: -1e9}, lit=(2012, v.K(1)), spot=(2012, v.K(1)))
    # foreshadow: a faint profit line dipping below zero
    k = kin(t, v.K(1) + 0.4, 0.8)
    if k > 0:
        ctx.save(); ctx.translate(0, 0)
        line(ctx, [(120, 520), (880, 520)], hexc("#3d4c69"), 2)
        pts = [(120, 500), (300, 470), (420, 490), (500, 512), (560, 600), (620, 612)]
        n = max(2, int(len(pts) * k + 0.999))
        line(ctx, pts[:n], hexc("#ff7a66", 0.7), 4)
        T(ctx, "0", 104, 520, 18, MUTED, "B", "r", k)
        ctx.restore()


# ============================================================================ chapter 4
@V("V053", "図解")
def _(ctx, t, v):
    title(ctx, "当期純損益", kin(t, v.t0 + 0.9))
    yb = 220
    axis(ctx, 110, yb, 890)
    T(ctx, "0", 96, yb, 20, MUTED, "B", "r", kin(t, v.t0 + 1.0))
    a = v.t0 + 1.1
    vbars(ctx, 200, yb, 150, 110, [194, -3760, -5453], 5453, 300, t, a, (v.K(2) - a) / 2.2,
          [BLUE, NEG, NEG], ["2011年3月期", "2012年3月期", "2013年3月期"], ["+194億円", "▲3,760億円", "▲5,453億円"], 22, 30)
    box(ctx, 640, 120, 320, 70, kin(t, v.K(2)), hexc("#2a1f2a"), NEG, 14, 4)
    T(ctx, "2期合計　▲9,214億円", 800, 155 + 14 * (1 - kin(t, v.K(2))), 28, NEG, "K", "c", kin(t, v.K(2)))


@V("V054", "図解")
def _(ctx, t, v):
    title(ctx, "純資産の推移", kin(t, v.t0))
    axis(ctx, 110, 520, 890)
    vmax = 10486; yb, hh = 520, 330
    pts = [(220, yb - hh), (500, yb - hh * 6451 / vmax), (780, yb - hh * 1348 / vmax)]
    for x, lab in zip((220, 500, 780), ("2011年3月期", "2012年3月期", "2013年3月期")):
        T(ctx, lab, x, yb + 30, 22, MUTED, "B", "c", kin(t, v.t0))
    ts = [v.K(1) - 0.4, v.K(1) + 0.9, v.K(3)]
    k = 0 if t < ts[0] else (0.5 * lin(t, ts[0], ts[1]) if t < ts[1] else 0.5 + 0.5 * lin(t, ts[1] + 0.3, ts[2]))
    _progress_line(ctx, pts, k, NEG, ["1兆486億円", "6,451億円", "1,348億円"], [(70, -40), (50, -40), (0, -44)], t, ts)
    tag(ctx, "2年で約8分の1", 780, 220, kin(t, v.C("B043_02")), 30, NEG, TEXT)


@V("V055", "資料", sfx=[(0.2, "paper", -14)])
def _(ctx, t, v):
    title(ctx, "人員削減の発表", kin(t, v.t0), "2012年8月2日")
    quote_card(ctx, t, v.t0 + 0.1, "2012年8月2日", "62年ぶりの希望退職を含む\n人員削減", None, 100, 200)
    a = v.K(2)
    T(ctx, "5万6,756人のうち　約5,000人を削減（2013年3月末まで）", 500, 340, 26, TEXT, "K", "c", kin(t, a))
    for i in range(100):
        r, c = divmod(i, 25)
        x = 140 + c * 30; y = 405 + r * 50
        gone = i >= 91
        kk = kin(t, a + 0.005 * i, 0.3)
        fade = kin(t, v.K(3) + 0.02 * (i - 91), 0.4) if gone else 0
        col = mix(hexc("#9fb3d6"), NEG, fade) if gone else hexc("#9fb3d6")
        person(ctx, x, y + 26, 0.95, col, kk * (1 - 0.6 * fade))
    note(ctx, "人型1つ ≒ 約570人", kin(t, a), PH - 24, 18)


@V("V056", "図解")
def _(ctx, t, v):
    title(ctx, "連結従業員数", kin(t, v.t0))
    axis(ctx, 110, 520, 890)
    vmax = 60000; yb, hh = 520, 340
    pts = [(220, yb - hh * 56756 / vmax), (500, yb - hh * 50647 / vmax), (780, yb - hh * 43511 / vmax)]
    for x, lab in zip((220, 780), ("2012年3月期", "2016年3月期")):
        T(ctx, lab, x, yb + 30, 22, MUTED, "B", "c", kin(t, v.t0))
    ts = [v.t0 + 0.3, v.K(1), v.K(1) + 0.9]
    k = 0 if t < ts[0] else (0.5 * lin(t, ts[0], ts[1]) if t < ts[1] else 0.5 + 0.5 * lin(t, ts[1], ts[2]))
    _progress_line(ctx, pts, k, BLUE, ["56,756人", "50,647人", "43,511人"], [(0, -42), (0, -42), (0, -42)], t, ts)
    tag(ctx, "希望退職 2度で 3,000人", 500, 590, kin(t, v.K(2)), 26, NEG, TEXT)


@V("V057", "図解")
def _(ctx, t, v):
    title(ctx, "単体 平均年間給与", kin(t, v.t0))
    axis(ctx, 110, 520, 890)
    vbars(ctx, 170, 520, 130, 70, [763.7, 706.5, 627.5, 600.7], 763.7, 300, t, v.K(1) - 0.2, (v.K(3) - v.K(1)) / 3.5,
          [ACC, hexc("#a8b4c8"), hexc("#a8b4c8"), NEG], ["2008年3月期", "", "", "2014年3月期"], ["763.7万円", "706.5万", "627.5万", "600.7万円"], 22, 26)
    tag(ctx, "6年で 約160万円減", 500, 170, kin(t, v.C("B045_04")), 30, NEG, TEXT)


def _deal_panel(ctx, t, a, k=1.0):
    for i, (lab, val) in enumerate((("出資比率", "9.9％"), ("総額", "約669億円"), ("払込予定", "2013年3月まで"))):
        kk = kin(t, a + 0.35 * i) * k
        box(ctx, 650, 120 + i * 140, 310, 120, kk, CARD, None, 14)
        T(ctx, lab, 805, 150 + i * 140 + 14 * (1 - kk), 22, MUTED, "B", "c", kk)
        T(ctx, val, 805, 196 + i * 140 + 14 * (1 - kk), 36 if len(val) < 8 else 30, TEXT, "K", "c", kk)


@V("V058", "資料", "price2", sfx=[(0.2, "card", -12)])
def _(ctx, t, v):
    title(ctx, "2012年3月27日　鴻海の出資発表", kin(t, v.t0))
    ctx.save(); ctx.translate(-170, 0); ctx.scale(1.0, 1.0)
    price_card(ctx, t, [(v.K(1), "550円", "出資予定価格")], show_trail=False)
    ctx.restore()
    _deal_panel(ctx, t, v.K(2))


@V("V059", "資料", "price2", sfx=[(0.6, "drop", -10)])
def _(ctx, t, v):
    title(ctx, "株価が急落", kin(t, v.t0), "業績の下方修正")
    ctx.save(); ctx.translate(-170, 0)
    price_card(ctx, t, [(-1e9, "550円", "出資予定価格"), (v.K(1), "181円", "2012年8月6日　終値")], show_trail=False)
    ctx.restore()
    _deal_panel(ctx, t, -1e9, 1 - kin(t, v.K(1), 0.4))
    k = kin(t, v.K(1) + 0.6)
    box(ctx, 650, 220, 310, 170, k, hexc("#2a1f2a"), NEG, 16, 4)
    T(ctx, "予定価格の", 805, 268, 26, MUTED, "K", "c", k)
    T(ctx, "約3分の1", 805, 330, 46, NEG, "K", "c", k)
    tag(ctx, "交渉はこう着", 805, 470, kin(t, v.C("B047_03")), 28, NEG, TEXT)


@V("V060", "図解")
def _(ctx, t, v):
    title(ctx, "堺の運営会社への出資", kin(t, v.t0))
    k1 = kin(t, v.t0 + 0.2); k2 = kin(t, v.t0 + 0.5)
    box(ctx, 70, 150, 330, 130, k1, CARD, None, 16)
    T(ctx, "シャープ本体", 235, 215, 36, TEXT, "K", "c", k1)
    box(ctx, 600, 150, 340, 130, k2, CARD, GOLD, 16, 5)
    T(ctx, "堺の運営会社", 770, 198, 32, GOLD, "K", "c", k2)
    T(ctx, "（シャープディスプレイプロダクト）", 770, 246, 18, MUTED, "B", "c", k2)
    arrow(ctx, 410, 215, 590, 215, kin(t, v.t0 + 0.6), MUTED, 6)
    # investor
    a = v.K(1) - 0.3
    k3 = kin(t, a)
    box(ctx, 600, 420, 340, 130, k3, hexc("#2b2338"), hexc("#b08ad8"), 16, 4)
    T(ctx, "郭台銘氏の投資会社", 770, 470, 30, TEXT, "K", "c", k3)
    T(ctx, "2012年7月までに 170億円（一部）", 770, 516, 20, MUTED, "B", "c", k3)
    arrow(ctx, 770, 410, 770, 292, kin(t, a + 0.3), hexc("#b08ad8"), 7)
    ke = kin(t, v.K(2) + 0.3)
    tag(ctx, "2012〜2016年　経営権が移っていく", 360, 470, ke, 24, hexc("#b08ad8"), hexc("#151c2a"))


@V("V061", "図解")
def _(ctx, t, v):
    p2, p3 = v.K(2), v.K(3)
    k1 = 1 - kin(t, p2 + 0.4, 0.4)
    if k1 > 0:
        ctx.push_group()
        title(ctx, "当期純損益（続き）", kin(t, v.t0))
        yb = 250
        axis(ctx, 180, yb, 820)
        T(ctx, "0", 166, yb, 20, MUTED, "B", "r", 1)
        vbars(ctx, 290, yb, 160, 140, [115, -2223], 2223, 230, t, v.t0 + 0.3, max(0.5, v.K(1) - v.t0 - 0.3),
              [BLUE, NEG], ["2014年3月期", "2015年3月期"], ["+115億円", "▲2,223億円"], 24, 32)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k1)
    k2 = kin(t, p2 + 0.4, 0.4)
    if k2 > 0:
        ctx.push_group()
        title(ctx, "支援と縮小", 1, "2015年")
        stat_card(ctx, 60, 110, 880, 160, t, p2 + 0.4, "2015年6月　主力銀行など", "計2,250", "億円の支援", GOLD, vsize=60)
        for i, (ic, lab) in enumerate((("✕", "欧米の液晶テレビ事業から撤退"), ("▼", "国内の工場を縮小"), ("→", "本社機能を堺事業所へ"))):
            a = p3 + 0.5 * i if i < 2 else v.K(4)
            kk = kin(t, a)
            box(ctx, 60 + i * 300, 320, 280, 230, kk, CARD, None, 16)
            circle(ctx, 200 + i * 300, 400 + 14 * (1 - kk), 44); ctx.set_source_rgba(*NEG[:3], kk); ctx.fill_preserve()
            ctx.set_source_rgba(*INK[:3], kk); ctx.set_line_width(4); ctx.stroke()
            T(ctx, ic, 200 + i * 300, 400 + 14 * (1 - kk), 44, TEXT, "K", "c", kk)
            words = lab.replace("の液晶", "の液晶\n").replace("を堺", "を\n堺").split("\n") if len(lab) > 10 else [lab]
            for j, wd in enumerate(words):
                T(ctx, wd, 200 + i * 300, 486 + j * 34 + 14 * (1 - kk), 24, TEXT, "K", "c", kk)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k2)


@V("V062", "図解", sfx=[(lambda v: v.K(1) + 0.4, "stamp", -6)])
def _(ctx, t, v):
    title(ctx, "2016年3月期", kin(t, v.t0))
    networth_card(ctx, t, v.t0 + 0.1, v.K(1) + 0.4, "自己資本比率　▲2.7％")


@V("V063", "図解", "scale", sfx=[(0.2, "thud", -6)])
def _(ctx, t, v):
    title(ctx, "天秤が右に傾く", kin(t, v.t0))
    balance(ctx, t, SC["V046"], SC["V063"], v.t0 + 0.1, 1.3)


@V("V064", "図解", sfx=[(lambda v: v.K(3) + 1.0, "drop", -8)])
def _(ctx, t, v):
    ph2 = v.K(3) - 0.2
    k1 = 1 - kin(t, ph2, 0.4)
    if k1 > 0:
        ctx.push_group()
        title(ctx, "第三者割当増資　2016年", kin(t, v.t0))
        line(ctx, [(80, 300), (920, 300)], hexc("#5d7096"), 7)
        evs = [("2/25・3/30", "取締役会決議", v.K(1) - 0.6), ("4/2", "契約", v.K(1)), ("6/23", "株主総会で承認", v.K(2)),
               ("8/12", "払込完了", v.K(2) + (v.K(3) - v.K(2)) * 0.5)]
        for i, (d, lab, a) in enumerate(evs):
            x = 150 + i * 235
            kk = kin(t, a)
            circle(ctx, x, 300, 16); fill_stroke(ctx, ACC if kk > 0.5 else hexc("#33456a"), INK, 4)
            T(ctx, d, x, 250, 28, TEXT, "K", "c", kk)
            T(ctx, lab, x, 352, 24, GOLD if i == 3 else TEXT, "K", "c", kk)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k1)
    k2 = kin(t, ph2, 0.4)
    if k2 > 0:
        ctx.push_group()
        title(ctx, "出資の内訳", 1, "総額 約3,888億円")
        ctx.save(); ctx.translate(-170, 0)
        price_card(ctx, t, [(-1e9, "181円", "2012年8月6日　終値"), (v.K(3) + 1.0, "88円", "2016年　引受価格（普通株）")], show_trail=False)
        ctx.restore()
        for i, (lab, val) in enumerate((("総額", "約3,888億円"), ("普通株", "1株 88円"), ("C種種類株", "1株 8,800円"))):
            kk = kin(t, ph2 + 0.2 + 0.3 * i)
            box(ctx, 650, 120 + i * 140, 310, 120, kk, CARD, GOLD if i == 1 else None, 14, 4 if i == 1 else 3)
            T(ctx, lab, 805, 150 + i * 140 + 14 * (1 - kk), 22, MUTED, "B", "c", kk)
            T(ctx, val, 805, 196 + i * 140 + 14 * (1 - kk), 34, GOLD if i == 1 else TEXT, "K", "c", kk)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k2)


@V("V065", "図解")
def _(ctx, t, v):
    title(ctx, "鴻海グループの議決権比率", kin(t, v.t0))
    donut(ctx, 300, 360, 190, [(0.661, hexc("#b08ad8")), (0.339, hexc("#3a4d70"))], t, v.t0 + 0.2, center="66.1％", csize=54, ccol=TEXT, clab="鴻海グループ")
    a = v.K(1)
    k = kin(t, a)
    box(ctx, 580, 170, 380, 330, k, CARD, None, 16)
    T(ctx, "資本金", 770, 215, 28, MUTED, "K", "c", k)
    T(ctx, "1,944億円", 770, 290, 46, TEXT, "K", "c", k)
    if k > 0:
        kk = kin(t, a + 0.8)
        line(ctx, [(660, 290), (660 + 220 * kk, 290)], NEG, 6)
    arrow(ctx, 770, 330, 770, 380, kin(t, a + 0.8), MUTED, 6)
    big_value(ctx, "50", 750, 440, 66, t, a + 1.1, NEG, "億円", 32)


@V("V066", "図解")
def _(ctx, t, v):
    title(ctx, "2012年と2016年", kin(t, v.t0))
    for i, (yr, price, share, col) in enumerate((("2012年（発表）", "550円", "出資比率 9.9％", TEXT), ("2016年（実行）", "88円", "議決権 66.1％", NEG))):
        x = 60 + i * 470
        k = kin(t, v.t0 + 0.2 + 0.4 * i)
        box(ctx, x, 120, 410, 380, k, CARD, GOLD if i else None, 18, 5 if i else 3)
        T(ctx, yr, x + 205, 170, 30, MUTED, "K", "c", k)
        T(ctx, price, x + 205, 290, 100, col, "K", "c", k)
        T(ctx, share, x + 205, 420, 34, TEXT, "K", "c", k)
    T(ctx, "→", 500, 310, 54, GOLD, "K", "c", kin(t, v.t0 + 0.5))
    tag(ctx, "交渉力は、最後は業績で決まる", 500, 560, kin(t, v.C("B051_03", 2)), 28)


@V("V067", "資料", "tl2")
def _(ctx, t, v):
    title(ctx, "経営体制の交代", kin(t, v.t0), "2016年")
    for i, (name, role, col) in enumerate((("高橋興三 社長", "退任", hexc("#7f8da8")), ("戴正呉 氏", "新社長（鴻海 副総裁）", ACC))):
        x = 220 + i * 560
        k = kin(t, v.t0 + 0.2 + 0.6 * i)
        circle(ctx, x, 175 + 10 * (1 - k), 50); ctx.set_source_rgba(*col[:3], k); ctx.fill()
        rrect(ctx, x - 70, 230 + 10 * (1 - k), 140, 80, 34); ctx.fill()
        T(ctx, name, x, 345, 30, TEXT, "K", "c", k)
        T(ctx, role, x, 385, 24, GOLD if i else MUTED, "K", "c", k)
    arrow(ctx, 330, 220, 640, 220, kin(t, v.t0 + 0.6), MUTED, 7)
    tag(ctx, "8月13日　買収防衛策を廃止", 500, 432, kin(t, v.K(1)), 24, hexc("#1f2d48"), TEXT)
    # mini timeline: 2016 opens
    ctx.save(); ctx.translate(0, 300); ctx.scale(1, 1)
    k = kin(t, v.K(2) - 0.3)
    if k > 0:
        ctx.push_group()
        timeline(ctx, t, {1998: -1e9, 2004: -1e9, 2009: -1e9, 2012: -1e9, 2016: v.K(2)}, lit=(2016, v.K(2)), y=230)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
    ctx.restore()


@V("V068", "図解")
def _(ctx, t, v):
    title(ctx, "鴻海傘下での回復", kin(t, v.t0))
    yb = 400
    axis(ctx, 80, yb, 520)
    T(ctx, "0", 66, yb, 20, MUTED, "B", "r", kin(t, v.t0))
    T(ctx, "純資産", 300, 120, 28, TEXT, "K", "c", kin(t, v.t0))
    vbars(ctx, 150, yb, 120, 120, [-312, 4017], 4017, 240, t, v.t0 + 0.3, max(0.6, v.K(3) - v.t0 - 0.3), [NEG, GREEN],
          ["2016年3月期", "2018年3月期"], ["▲312億円", "4,017億円"], 22, 30)
    stat_card(ctx, 580, 120, 380, 190, t, v.K(1), "営業損益（2017年3月期）", "+624", "億円", GREEN, vsize=54)
    stat_card(ctx, 580, 330, 380, 190, t, v.K(2), "当期純利益（2018年3月期）", "702", "億円", GREEN, vsize=54)


@V("V069", "図解")
def _(ctx, t, v):
    k = kin(t, v.t0, 0.8)
    ctx.rectangle(0, 0, PW, PH); ctx.set_source_rgba(0, 0, 0, 0.35 * k); ctx.fill()
    ctx.move_to(440, 0); ctx.line_to(560, 0); ctx.line_to(760, 560); ctx.line_to(240, 560); ctx.close_path()
    g = cairo.LinearGradient(0, 0, 0, 560)
    g.add_color_stop_rgba(0, 1, 0.93, 0.65, 0.05 * k); g.add_color_stop_rgba(1, 1, 0.93, 0.65, 0.32 * k)
    ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.scale(1, 1)
    ellipse(ctx, 500, 560, 270, 30); ctx.set_source_rgba(1, 0.93, 0.65, 0.25 * k); ctx.fill()
    ctx.restore()
    factory(ctx, 500, 540, 1.9, hexc("#4a6bb0"), kin(t, v.t0 + 0.3, 0.7), None, glow=0.6)
    T(ctx, "もう一つの主人公", 500, 70, 28, MUTED, "K", "c", kin(t, v.K(1)))
    T(ctx, "堺工場", 500, 120, 50, GOLD, "K", "c", kin(t, v.K(1) + 0.3))


@V("V070", "資料", sfx=[(lambda v: v.K(1), "paper", -14), (lambda v: v.K(3), "paper", -14)])
def _(ctx, t, v):
    ph2 = v.K(1) - 0.2
    k1 = 1 - kin(t, ph2, 0.4)
    if k1 > 0:
        ctx.push_group()
        title(ctx, "堺工場", kin(t, v.t0))
        factory(ctx, 250, 470, 1.4, hexc("#4a6bb0"), kin(t, v.t0 + 0.1))
        for i, (lab, val) in enumerate((("稼働", "2009年10月"), ("ガラス基板", "第10世代（世界初）"), ("総投資予定額", "3,800億円"))):
            kk = kin(t, v.t0 + 0.3 + 0.3 * i)
            box(ctx, 480, 120 + i * 140, 470, 120, kk, CARD, None, 14)
            T(ctx, lab, 505, 150 + i * 140 + 14 * (1 - kk), 22, MUTED, "B", "l", kk)
            T(ctx, val, 715, 194 + i * 140 + 14 * (1 - kk), 36, TEXT, "K", "c", kk)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k1)
    k2 = kin(t, ph2, 0.4)
    if k2 > 0:
        ctx.push_group()
        title(ctx, "堺工場のその後", 1)
        quote_card(ctx, t, ph2 + 0.1, "2024年", "5月　液晶パネルの生産停止を決定\n8月　生産停止", None, 100, 220)
        quote_card(ctx, t, v.K(3), "2025年3月", "土地・建物を\nソフトバンクへ1,000億円で譲渡", None, 350, 230)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k2)


@V("V071", "図解")
def _(ctx, t, v):
    title(ctx, "2つの数字は中身が違う", kin(t, v.t0))
    for i, (val, lab, sub, col) in enumerate((("3,800億円", "設備投資予定額", "2007年発表", ACC), ("1,000億円", "土地・建物の譲渡額", "2025年3月", BLUE))):
        x = 60 + i * 470
        a = v.K(1 + 2 * i) - 0.2 if i else v.K(1) - 0.2
        k = kin(t, a)
        box(ctx, x, 120, 410, 330, k, CARD, col, 18, 5)
        T(ctx, val, x + 205, 220, 64, col, "K", "c", k)
        T(ctx, lab, x + 205, 320, 32, TEXT, "K", "c", k)
        T(ctx, sub, x + 205, 375, 24, MUTED, "B", "c", k)
    T(ctx, "≠", 500, 285, 64, NEG, "K", "c", kin(t, v.K(4)))
    tag(ctx, "単純な引き算はできない", 500, 540, kin(t, v.K(5)), 30, NEG, TEXT)


@V("V072", "図解", "scale", sfx=[(lambda v: v.K(2), "stamp", -10)])
def _(ctx, t, v):
    title(ctx, "答え合わせ", kin(t, v.t0))
    balance(ctx, t, SC["V063"], SC["V072"], v.K(2), 0.8)


@V("V073", "図解")
def _(ctx, t, v):
    title(ctx, "大きい工場ほど、止まると重い", kin(t, v.t0))
    stat_card(ctx, 60, 140, 420, 300, t, v.t0 + 0.2, "減価償却費（2009年3月期）", "3,051", "億円", NEG, sub="工場が動いても止まっても", vsize=78)
    stat_card(ctx, 520, 140, 420, 300, t, v.K(1), "堺：稼働率10％低下で", "100", "億円", NEG, sub="の影響", vsize=90)


@V("V074", "図解")
def _(ctx, t, v):
    title(ctx, "売るものの値段も下がり続けた", kin(t, v.t0), "32型液晶テレビ")
    axis(ctx, 160, 500, 840)
    vmax = 4500; yb, hh = 500, 300
    pts = [(250, yb - hh * 4265 / vmax), (500, yb - hh * 1439.4 / vmax), (750, yb - hh * 623.0 / vmax)]
    ts = [v.t0 + 0.2, v.t0 + 0.7, v.K(1) + 0.3]
    k = 0 if t < ts[0] else (0.5 * lin(t, ts[0], ts[1]) if t < ts[1] else 0.5 + 0.5 * lin(t, ts[1], ts[2]))
    _progress_line(ctx, pts, k, NEG, ["4,265ドル", "", "623ドル"], [(0, -42), (0, -40), (0, -44)], t, ts)
    for x, lab in zip((250, 500, 750), ("2004年初め", "2006年初め", "2008年7〜9月")):
        T(ctx, lab, x, yb + 30, 22, MUTED, "B", "c", kin(t, v.t0))


@V("V075", "図解", "lessons", sfx=[(0.2, "card", -14)])
def _(ctx, t, v):
    title(ctx, "見てきた数字を3つに", kin(t, v.t0))
    ctx.save(); ctx.translate(0, 30 * (1 - kin(t, v.t0 + 0.2)))
    lesson_cards(ctx, t, [None, None, None])
    ctx.restore()


@V("V076", "図解", "lessons", sfx=[(0.1, "card", -12)])
def _(ctx, t, v):
    title(ctx, "教訓1　国内シェアの錯覚", kin(t, v.t0))
    lesson_cards(ctx, t, [v.t0 + 0.1, None, None])


@V("V077", "図解", "lessons", sfx=[(0.1, "card", -12)])
def _(ctx, t, v):
    title(ctx, "教訓2　前提の重さ", kin(t, v.t0))
    lesson_cards(ctx, t, [-1e9, v.t0 + 0.1, None])


@V("V078", "図解", "lessons", sfx=[(0.1, "card", -12)])
def _(ctx, t, v):
    title(ctx, "教訓3　勝者の再投資", kin(t, v.t0))
    lesson_cards(ctx, t, [-1e9, -1e9, v.t0 + 0.1])


@V("V079", "図解", sfx=[(0.2, "page", -14)])
def _(ctx, t, v):
    title(ctx, "年表", kin(t, v.t0))
    ctx.save(); ctx.translate(0, -90)
    timeline(ctx, t, {1998: -1e9, 2004: -1e9, 2009: -1e9, 2012: -1e9, 2016: -1e9, 2025: v.t0 + 0.4}, lit=(2025, v.K(2)))
    ctx.restore()
    for i, (val, lab, col, a) in enumerate((("550円", "出資予定", TEXT, v.t0 + 0.4), ("181円", "終値", TEXT, v.t0 + 0.9), ("88円", "引受", NEG, v.K(1) - 0.6))):
        x = 230 + i * 270
        k = kin(t, a)
        box(ctx, x - 110, 440, 220, 140, k, hexc("#f6f1e6"), INK, 16, 5)
        T(ctx, val, x, 495 + 14 * (1 - k), 52, hexc("#1b2638") if i < 2 else hexc("#b3261e"), "K", "c", k)
        T(ctx, lab, x, 548 + 14 * (1 - k), 22, hexc("#5b6680"), "K", "c", k)
        if i < 2:
            arrow(ctx, x + 118, 510, x + 150, 510, kin(t, a + 0.3), MUTED, 6, 14)


@V("V080", "背景")
def _(ctx, t, v):
    pass
