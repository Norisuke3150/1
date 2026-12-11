"""Modern-MBA dark visual templates (no characters). Every template draws one visual state onto an RGBA 1920x1080 layer.
st = dict(t=secs since visual start, ph=current phase, pt=secs since phase began, T=secs, total content time)."""
import functools
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

from common import FONTS, W, H

BG1, BG2 = (27, 38, 56), (44, 61, 90)
PANEL = (44, 61, 90)
PANEL2 = (35, 50, 75)
TEXT = (248, 250, 252)
GOLD = (224, 177, 62)
RED = (217, 96, 59)
MUTED = (203, 213, 225)
MUTED2 = (148, 163, 184)
LINE = (71, 90, 124)
CY = 455  # vertical centre of the content area (header 0-100, subtitles from 840)


@functools.lru_cache(None)
def F(size, w=700):
    name = {500: "NotoSansJP_500Medium.ttf", 700: "NotoSansJP_700Bold.ttf", 900: "NotoSansJP_900Black.ttf"}[w]
    return ImageFont.truetype(os.path.join(FONTS, name), int(size))


def mix(a, b, k):
    return tuple(int(round(a[i] * (1 - k) + b[i] * k)) for i in range(3))


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def back(x):
    x = max(0.0, min(1.0, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def tw(text, size, w=700):
    return F(size, w).getlength(text)


def fit(text, size, maxw, w=700, minsize=20):
    s = size
    while s > minsize and tw(text, s, w) > maxw:
        s -= 2
    return s


def T(d, xy, text, size, fill=TEXT, anchor="mm", w=700, maxw=None):
    if "\n" in text:
        return TL_(d, xy, text.split("\n"), size * 0.8, fill=fill, w=w, maxw=maxw, anchor=anchor)
    if maxw:
        size = fit(text, size, maxw, w)
    d.text(xy, text, font=F(size, w), fill=fill, anchor=anchor)
    return size


def TL_(d, xy, lines, size, fill=TEXT, gap=1.32, w=700, maxw=None, anchor="mm"):
    """Multi-line, centred block around xy."""
    if maxw:
        size = min(fit(l, size, maxw, w) for l in lines)
    lh = size * gap
    y0 = xy[1] - lh * (len(lines) - 1) / 2
    for k, l in enumerate(lines):
        d.text((xy[0], y0 + k * lh), l, font=F(size, w), fill=fill, anchor=anchor)
    return size


def rr(d, box, fill=None, outline=None, width=3, r=20):
    d.rounded_rectangle([int(v) for v in box], radius=r, fill=fill, outline=outline, width=width)


def chip(d, xy, text, fg, bg=None, outline=None, size=26, anchor="lm"):
    x, y = xy
    wdt = tw(text, size) + size * 1.1
    if anchor == "mm":
        x -= wdt / 2
    elif anchor == "rm":
        x -= wdt
    rr(d, (x, y - size * 0.85, x + wdt, y + size * 0.85), fill=bg, outline=outline, width=2, r=int(size * 0.85))
    d.text((x + wdt / 2, y), text, font=F(size), fill=fg, anchor="mm")
    return wdt


# ------------------------------------------------------------------ number count-up
NUM = re.compile(r"^([^\d]*?)(\d[\d,]*(?:\.\d+)?)([^\d]*)$")


def count(s, k):
    """Count a single-number string up to its value with eased progress k (keeps commas/decimals)."""
    m = NUM.match(s)
    if not m or k >= 1:
        return s
    pre, num, suf = m.groups()
    dec = len(num.split(".")[1]) if "." in num else 0
    v = float(num.replace(",", "")) * ease(k)
    body = f"{v:,.{dec}f}" if "," in num else f"{v:.{dec}f}"
    return pre + body + suf


# ------------------------------------------------------------------ phase helpers
def item_col(base, k, st, hi=GOLD):
    """Colour for an item of phase k: future = dimmed, current (once steps started) = accent, past = base."""
    ph = st["ph"]
    if k > ph:
        return mix(base, PANEL, 0.72)
    return base


def is_now(k, st):
    return st.get("steps") and k == st["ph"] and k > 0


def appear(k, st, dur=0.5):
    """0..1 entry progress for an item of phase k."""
    if k > st["ph"]:
        return 0.0
    if k == st["ph"] and k > 0:
        return ease(st["pt"] / dur)
    return ease((st["t"] - 0.15 * k) / dur) if not st.get("steps") else ease(st["t"] / dur) if k == 0 else 1.0


def acc(spec):
    return RED if spec.get("red") else GOLD


# ------------------------------------------------------------------ templates
def t_doc(d, s, st):
    """資料カード: date + headline + lines (each line may carry a phase)."""
    a = acc(s)
    x0, y0, x1, y1 = 330, 170, 1590, 760
    rr(d, (x0, y0, x1, y1), fill=PANEL, outline=a, width=3, r=26)
    d.rectangle((x0 + 3, y0 + 40, x0 + 15, y1 - 40), fill=a)
    cx = (x0 + x1) / 2
    chip(d, (x0 + 60, y0 + 62), s.get("chip", "資料"), MUTED, outline=MUTED2, size=26)
    T(d, (x1 - 60, y0 + 62), s["date"], 40, fill=a, anchor="rm", w=900)
    d.line((x0 + 60, y0 + 118, x1 - 60, y0 + 118), fill=LINE, width=2)
    lines = s.get("lines", [])
    title_y = y0 + 255 if lines else (y0 + y1) / 2 + 40
    tl = s["title"].split("\n")
    TL_(d, (cx, title_y), tl, 76, fill=TEXT, w=900, maxw=x1 - x0 - 160)
    y = title_y + 60 * len(tl) + 70
    for ln in lines:
        txt, k, big = (ln, 0, False) if isinstance(ln, str) else (ln[0], ln[1], len(ln) > 2 and ln[2])
        col = item_col(GOLD if big else MUTED, k, st)
        if is_now(k, st):
            col = a
        T(d, (cx, y), txt, 60 if big else 44, fill=col, w=900 if big else 700, maxw=x1 - x0 - 160)
        y += 84 if big else 72


def t_big(d, s, st):
    a = acc(s)
    v = count(s["value"], st["t"] / 0.9) if s.get("count", True) else s["value"]
    if s.get("label"):
        T(d, (W / 2, CY - 175), s["label"], 46, fill=MUTED, maxw=1500)
    z = 1.0 + (0.06 * ease(st["t"] / 1.5) if s.get("zoom") else 0)
    size = fit(s["value"], int(190 * z), 1600, 900)
    T(d, (W / 2, CY + 15), v, size, fill=a, w=900)
    wv = tw(s["value"], size, 900)
    g = ease((st["t"] - 0.2) / 0.6)
    d.rectangle((W / 2 - wv / 2 * g, CY + 140, W / 2 + wv / 2 * g, CY + 148), fill=a)
    if s.get("sub"):
        T(d, (W / 2, CY + 215), s["sub"], 42, fill=item_col(TEXT, s.get("sub_ph", 0), st), maxw=1500)
    if s.get("mark"):
        on = (int(st["t"] * 2) % 2 == 0) if s.get("blink") else True
        if on:
            mx, my = W / 2 + wv / 2 + 60, CY - 90
            d.ellipse((mx - 50, my - 50, mx + 50, my + 50), fill=a)
            T(d, (mx, my - 4), s["mark"], 62, fill=BG1, w=900)


def card(d, box, value, label, col=GOLD, fill=PANEL, outline=None, vsize=104, tag=None, tagcol=GOLD, lsize=36):
    x0, y0, x1, y1 = box
    rr(d, box, fill=fill, outline=outline or col, width=3, r=24)
    cx = (x0 + x1) / 2
    if tag:
        chip(d, (cx, y0 + 58), tag, BG1, bg=tagcol, size=28, anchor="mm")
    vy = (y0 + y1) / 2 + (10 if tag else -20)
    T(d, (cx, vy), value, vsize, fill=col, w=900, maxw=x1 - x0 - 60)
    if label:
        TL_(d, (cx, y1 - 70 if "\n" not in label else y1 - 90), label.split("\n"), lsize, fill=MUTED, maxw=x1 - x0 - 50)


def t_pair(d, s, st):
    (av, al), (bv, bl) = s["a"], s["b"]
    e = ease(st["t"] / 0.5)
    ca, cb = s.get("ca", TEXT), s.get("cb", GOLD)
    if s.get("dim") == "a":
        ca = mix(ca, PANEL, 0.6)
    tags = s.get("tags", (None, None))
    top = 210 if s.get("top") else 190
    A = (260, top + (1 - e) * 30, 880, 720)
    B = (1040, top + (1 - e) * 30, 1660, 720)
    card(d, A, av, al, col=ca, tag=tags[0], tagcol=MUTED)
    kb = s.get("b_ph", 0)
    if kb <= st["ph"]:
        card(d, B, bv, bl, col=cb, outline=GOLD if s.get("hi") == "b" else None, tag=tags[1], tagcol=GOLD)
    if s.get("top"):
        T(d, (W / 2, 150), s["top"], 44, fill=GOLD, w=900)
    m = s.get("mid")
    if m:
        mc = RED if m in ("≠", "こう着") else GOLD
        k = back((st["t"] - 0.25) / 0.45) if s.get("stamp", True) else 1
        if k > 0:
            r = 74 * k if len(m) == 1 else 0
            cx, cy = 960, 455
            if len(m) == 1:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BG1, outline=mc, width=5)
                T(d, (cx, cy - 6), m, int(110 * k) + 1, fill=mc, w=900)
            else:
                ww = tw(m, 56, 900) + 70
                rr(d, (cx - ww / 2 * k, cy - 52 * k, cx + ww / 2 * k, cy + 52 * k), fill=BG1, outline=mc, width=5, r=14)
                if k > 0.3:
                    T(d, (cx, cy), m, int(56 * k), fill=mc, w=900)


def t_blank3(d, s, st):
    items = s["items"]
    lit = s.get("lit", 0)
    for k in range(3):
        cx = 360 + k * 600
        box = (cx - 260, 250, cx + 260, 660)
        lab = items[k] if k < len(items) else None
        on = k < lit
        red_k = s.get("red_idx") == k
        col = RED if (on or red_k) else LINE
        fill = PANEL if on else PANEL2
        if red_k and s.get("blink") and int(st["t"] * 2.2) % 2:
            col, fill = LINE, PANEL2
        newest = on and k == lit - 1
        w = 5 if newest else 3
        if s.get("steps_all") and st["ph"] >= 1:
            col = GOLD
        rr(d, box, fill=fill, outline=col, width=w, r=22)
        if lab and isinstance(lab, tuple) and on:
            v = count(lab[0], st["t"] / 0.8) if newest else lab[0]
            T(d, (cx, 430), v, 88, fill=RED, w=900, maxw=470)
            T(d, (cx, 560), lab[1], 36, fill=MUTED, maxw=470)
        elif isinstance(lab, str):
            T(d, (cx, 455), lab, 52, fill=GOLD if (s.get("steps_all") and st["ph"] >= 1) else (RED if red_k else TEXT), w=900)
        else:
            T(d, (cx, 455), "？", 90, fill=LINE, w=900)


def factory_shape(d, cx, by, sc=1.0, fill=PANEL, outline=GOLD, width=4):
    """Saw-tooth factory silhouette standing on baseline by."""
    w, h = 620 * sc, 300 * sc
    x0 = cx - w / 2
    pts = [(x0, by), (x0, by - h * 0.55)]
    n = 4
    for i in range(n):
        xa = x0 + w * 0.62 * i / n
        xb = x0 + w * 0.62 * (i + 1) / n
        pts += [(xb, by - h * 0.85), (xb, by - h * 0.55)]
    cxh = x0 + w * 0.70
    pts += [(cxh, by - h * 0.55), (cxh, by - h * 1.15), (cxh + w * 0.09, by - h * 1.15), (cxh + w * 0.09, by - h * 0.55),
            (x0 + w, by - h * 0.55), (x0 + w, by)]
    d.polygon(pts, fill=fill, outline=outline)
    d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")
    return (x0, by - h * 0.55, x0 + w, by)


def t_factory(d, s, st):
    grey = s.get("grey")
    outline = MUTED2 if grey else GOLD
    fill = (58, 66, 80) if grey else PANEL
    sc = 1.0 + (0.12 * ease(st["t"] / 1.6) if s.get("zoom") else 0)
    if s.get("dark"):
        d.rectangle((0, 100, W, 840), fill=(12, 18, 28, 200))
    body = factory_shape(d, 960, 700, sc, fill=fill, outline=outline)
    if s.get("engrave"):
        k = ease(st["t"] / 0.6)
        fade = s.get("fade_engrave")
        col = mix(BG1, GOLD, k * (1 - (fade or 0)))
        T(d, ((body[0] + body[2]) / 2, (body[1] + body[3]) / 2 + 8), s["engrave"], int(110 * sc), fill=col, w=900)
    keys = s.get("keys")
    if keys:
        for i, kname in enumerate(keys):
            x = 960 + (i - 1) * 230
            yk = 205 + (1 - ease((st["t"] - 0.15 * i) / 0.5)) * -40
            col = GOLD if s.get("glow") else MUTED
            d.ellipse((x - 34, yk - 34, x + 34, yk + 34), outline=col, width=7)
            d.line((x, yk + 34, x, yk + 150), fill=col, width=9)
            d.line((x, yk + 110, x + 26, yk + 110), fill=col, width=8)
            d.line((x, yk + 135, x + 20, yk + 135), fill=col, width=8)
            if s.get("glow"):
                d.ellipse((x - 48, yk - 48, x + 48, yk + 48), outline=mix(GOLD, BG1, 0.55), width=3)
            T(d, (x, yk - 70), kname, 40, fill=col, w=900)
    if s.get("cards"):
        for i in range(3):
            x = 760 + i * 200
            c = RED if s.get("cards") == "red" else GOLD
            rr(d, (x - 70, 600, x + 70, 690), fill=PANEL2, outline=c, width=3, r=10)
            T(d, (x, 645), ["価格", "為替", "規模"][i], 30, fill=c, w=900)
    if s.get("cal"):
        cx, cy = 1390, 300
        rr(d, (cx - 120, cy - 110, cx + 120, cy + 120), fill=TEXT, r=16)
        d.rectangle((cx - 120, cy - 110, cx + 120, cy - 50), fill=RED)
        T(d, (cx, cy + 35), s["cal"], 84, fill=BG1, w=900)
    if s.get("label"):
        T(d, (960, 780), s["label"], 44, fill=MUTED if grey else TEXT, w=900)


def t_title(d, s, st):
    k = ease(st["t"] / 0.8)
    T(d, (W / 2, CY - 160), s.get("kicker", ""), 36, fill=MUTED2)
    T(d, (W / 2, CY - 30 + (1 - k) * 30), s["main"], 96, fill=mix(BG1, TEXT, k), w=900, maxw=1700)
    g = ease((st["t"] - 0.3) / 0.7)
    d.rectangle((W / 2 - 420 * g, CY + 60, W / 2 + 420 * g, CY + 66), fill=GOLD)
    T(d, (W / 2, CY + 140), s["sub"], 52, fill=mix(BG1, GOLD, ease((st["t"] - 0.6) / 0.6)), w=900, maxw=1600)


def t_quote(d, s, st):
    rr(d, (220, 190, 1700, 720), fill=PANEL, outline=GOLD, width=3, r=26)
    T(d, (300, 260), "“", 200, fill=GOLD, w=900, anchor="lm")
    lines = s["lines"]
    total = sum(len(l) for l in lines)
    shown = st["t"] / max(0.5, s.get("dur", 4.0)) * total
    y = 400
    for l in lines:
        x = 960 - tw(l, 64, 900) / 2
        for ch in l:
            col = GOLD if shown > 0 else MUTED2
            d.text((x, y), ch, font=F(64, 900), fill=col, anchor="lm")
            x += tw(ch, 64, 900)
            shown -= 1
        y += 100
    T(d, (1620, 650), s["src"], 34, fill=MUTED, anchor="rm")


def t_crt(d, s, st):
    cx, cy = 960, 420
    rr(d, (cx - 300, cy - 230, cx + 300, cy + 200), fill=PANEL2, outline=MUTED, width=5, r=40)
    rr(d, (cx - 250, cy - 185, cx + 150, cy + 155), fill=(20, 28, 40), outline=MUTED2, width=3, r=60)
    for i in range(3):
        d.ellipse((cx + 195, cy - 140 + i * 70, cx + 245, cy - 90 + i * 70), outline=MUTED2, width=3)
    d.polygon([(cx - 120, cy + 200), (cx + 120, cy + 200), (cx + 170, cy + 260), (cx - 170, cy + 260)], fill=PANEL2, outline=MUTED)
    T(d, (cx, 780), s["label"], 44, fill=MUTED, w=900)


def ring(d, cx, cy, r, frac, col, width=60, start=-90):
    d.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, fill=PANEL2, width=width)
    if frac > 0:
        d.arc((cx - r, cy - r, cx + r, cy + r), start, start + 360 * frac, fill=col, width=width)


def t_pie(d, s, st):
    frm = s.get("frm", 0)
    k = ease(st["t"] / 1.0)
    p = frm + (s["pct"] - frm) * k
    small = s.get("small")
    cx, cy, r = (560, CY, 230) if not small else (1500, CY - 20, 150)
    ring(d, cx, cy, r, p / 100, acc(s), width=70 if not small else 48)
    T(d, (cx, cy), s.get("center", f"{p:.0f}％") if k >= 1 or "center" in s else f"{p:.0f}％", 88 if not small else 60, fill=TEXT, w=900, maxw=r * 1.5)
    tx = 900 if not small else 260
    anchor = "lm"
    T(d, (tx, CY - 100), s["title"], 46, fill=MUTED, anchor=anchor, maxw=900)
    T(d, (tx, CY + 10), s["big"], 110, fill=acc(s), anchor=anchor, w=900, maxw=900)
    if s.get("sub"):
        T(d, (tx, CY + 120), s["sub"], 42, fill=item_col(TEXT, s.get("sub_ph", 0), st), anchor=anchor, maxw=900)


def t_bars(d, s, st):
    items = s["items"]
    n = len(items)
    T(d, (W / 2, 150), s["title"], 46, fill=MUTED, w=700, maxw=1600)
    vals = [it[1] for it in items]
    neg = any(v < 0 for v in vals)
    pos = any(v > 0 for v in vals)
    maxv = s.get("maxv") or max(abs(v) for v in vals) or 1
    top, bot = 250, 700
    base = (top + bot) / 2 if (neg and pos) else (top if neg and not pos else bot)
    span = (bot - top) / (2 if (neg and pos) else 1) - 50
    bw = min(190, 1100 / max(n, 1) * 0.55)
    gap = min(1300 / max(n, 1), 360)
    x0 = W / 2 - gap * (n - 1) / 2
    d.line((x0 - gap / 2 - 20, base, x0 + gap * (n - 0.5) + 20, base), fill=MUTED2, width=3)
    for i, it in enumerate(items):
        lab, v, disp = it[0], it[1], it[2]
        col = it[3] if len(it) > 3 and it[3] else (RED if v < 0 else GOLD)
        k = it[4] if len(it) > 4 else i if s.get("stagger") else 0
        g = appear(k, st, 0.8)
        if not st.get("steps") and s.get("stagger"):
            g = ease((st["t"] - 0.45 * i) / 0.8)
        dimmed = k > st["ph"]
        cx = x0 + gap * i
        h = span * abs(v) / maxv * g
        c = mix(col, PANEL, 0.75) if dimmed else col
        if dimmed:
            h = span * abs(v) / maxv * 0.0
        if v >= 0:
            box = (cx - bw / 2, base - h, cx + bw / 2, base)
            ty = base - h - 40
        else:
            box = (cx - bw / 2, base, cx + bw / 2, base + h)
            ty = base + h + 40
        if h > 1:
            d.rectangle(box, fill=c)
        if is_now(k, st):
            d.rectangle(box, outline=TEXT, width=3)
        if g > 0.2 and disp and not dimmed:
            T(d, (cx, ty), count(disp, g) if s.get("count", True) else disp, 50, fill=col, w=900, maxw=gap - 10)
        if lab:
            ly = bot + 45 if v >= 0 or not neg else top - 45
            if neg and not pos:
                ly = top - 45
            if neg and pos:
                ly = bot + 45
            T(d, (cx, ly), lab, 32, fill=MUTED if not dimmed else LINE, maxw=gap - 10)
    if s.get("badge"):
        b, bk = s["badge"] if isinstance(s["badge"], tuple) else (s["badge"], 0)
        if bk <= st["ph"]:
            chip(d, (120, 230), b, BG1, bg=s.get("badge_col", GOLD), size=34, anchor="lm")


def t_hbars(d, s, st):
    items = s["items"]
    T(d, (W / 2, 150), s["title"], 44, fill=MUTED, maxw=1600)
    n = len(items)
    rowh = min(90, 500 / max(n, 1))
    y0 = CY - rowh * (n - 1) / 2 + 20
    maxv = s.get("maxv", 50)
    for i, it in enumerate(items):
        name, v = it[0], it[1]
        k = it[2] if len(it) > 2 else 0
        y = y0 + i * rowh
        hi = s.get("hi") == name
        col = GOLD if hi else MUTED
        g = appear(k, st, 0.8) if st.get("steps") else ease((st["t"] - 0.25 * i) / 0.8)
        dim = k > st["ph"]
        T(d, (560, y), name, 38, fill=LINE if dim else (GOLD if hi else TEXT), anchor="rm", w=900 if hi else 700)
        d.rectangle((590, y - rowh * 0.32, 1520, y + rowh * 0.32), fill=PANEL2)
        if v and not dim:
            L = 930 * v / maxv * g
            d.rectangle((590, y - rowh * 0.32, 590 + L, y + rowh * 0.32), fill=col if hi else mix(MUTED2, PANEL, 0.2))
            if hi:
                d.rectangle((586, y - rowh * 0.38, 594 + L, y + rowh * 0.38), outline=GOLD, width=4)
            T(d, (610 + L, y), f"{v:g}％", 38, fill=GOLD if hi else TEXT, anchor="lm", w=900)
    if s.get("badge"):
        chip(d, (1660, 230), s["badge"], BG1, bg=GOLD, size=34, anchor="rm")


def t_kpis(d, s, st):
    items = s["items"]
    n = len(items)
    if s.get("title"):
        T(d, (W / 2, 160), s["title"], 48, fill=MUTED, w=700, maxw=1600)
    cols = 2 if n == 4 else n
    rows = 2 if n == 4 else 1
    tw_, th = (700, 210) if n == 4 else (min(560, 1500 / n - 40), 340)
    gx = tw_ + 40
    gy = th + 30
    oy = CY + 10 - (gy * (rows - 1)) / 2 + (0 if not s.get("foot") else -30)
    a = acc(s)
    for i, it in enumerate(items):
        lab, val = it[0], it[1]
        k = it[2] if len(it) > 2 else 0
        col = it[3] if len(it) > 3 and it[3] else a
        r_, c_ = divmod(i, cols)
        cx = W / 2 + (c_ - (cols - 1) / 2) * gx
        cy = oy + r_ * gy
        g = appear(k, st, 0.5) if st.get("steps") else ease((st["t"] - 0.2 * i) / 0.5)
        dim = k > st["ph"]
        box = (cx - tw_ / 2, cy - th / 2 + (1 - g) * 20, cx + tw_ / 2, cy + th / 2 + (1 - g) * 20)
        rr(d, box, fill=PANEL2 if dim else PANEL, outline=(col if is_now(k, st) else (LINE if dim else mix(col, PANEL, 0.4))), width=4 if is_now(k, st) else 2, r=20)
        if dim:
            continue
        ly = box[1] + (50 if n == 4 else 70)
        if lab:
            T(d, (cx, ly), lab, 34, fill=MUTED, maxw=tw_ - 40)
        vy = (box[1] + box[3]) / 2 + (20 if lab else 0)
        T(d, (cx, vy), count(val, g * 1.0 if st["t"] < 1.2 else 1), 88 if n < 4 else 70, fill=col, w=900, maxw=tw_ - 50)
    if s.get("foot"):
        ft, fk = s["foot"]
        if fk <= st["ph"]:
            T(d, (W / 2, 735), ft, 42, fill=GOLD if is_now(fk, st) else TEXT, w=900, maxw=1600)
    if s.get("stamp"):
        sx, sk = s["stamp"]
        if sk <= st["ph"]:
            k = back((st["pt"] if sk > 0 else st["t"] - 0.6) / 0.4)
            if k > 0:
                ww = tw(sx, 80, 900) + 80
                cx, cy = W / 2, CY + 10 + th / 2 + 120
                rr(d, (cx - ww / 2 * k, cy - 70 * k, cx + ww / 2 * k, cy + 70 * k), fill=(40, 22, 20), outline=RED, width=8, r=16)
                if k > 0.4:
                    T(d, (cx, cy), sx, int(80 * k), fill=RED, w=900)
    if s.get("grey_factory"):
        factory_shape(d, 1600, 800, 0.38, fill=(58, 66, 80), outline=MUTED2, width=3)
        T(d, (1600, 820), "堺", 28, fill=MUTED2)


def t_folder(d, s, st):
    state = s["state"]
    if state != "open":
        rr(d, (260, 300, 780, 620), fill=PANEL, outline=MUTED2, width=2, r=20)
        T(d, (520, 360), "国内 出荷シェア", 34, fill=MUTED)
        T(d, (520, 470), "45％", 100, fill=GOLD, w=900)
        T(d, (520, 565), "1位", 40, fill=TEXT, w=900)
    cx, cy = (1250, 470) if state != "open" else (960, 470)
    sc = 1.0 if state != "open" else 1.25
    fw, fh = 420 * sc, 320 * sc
    if state == "shadow":
        rr(d, (cx - fw / 2 + 24, cy - fh / 2 + 24, cx + fw / 2 + 24, cy + fh / 2 + 24), fill=(90, 40, 30), r=18)
    d.polygon([(cx - fw / 2, cy - fh / 2), (cx - fw / 2 + fw * 0.38, cy - fh / 2), (cx - fw / 2 + fw * 0.45, cy - fh / 2 + 40),
               (cx + fw / 2, cy - fh / 2 + 40), (cx + fw / 2, cy + fh / 2), (cx - fw / 2, cy + fh / 2)], fill=PANEL2, outline=GOLD)
    lift = {"closed": 0, "shadow": 0, "ajar": 50, "open": 0}[state]
    if state == "open":
        rr(d, (cx - fw / 2 + 30, cy - fh / 2 + 70, cx + fw / 2 - 30, cy + fh / 2 - 30), fill=TEXT, r=8)
        for i in range(4):
            d.rectangle((cx - fw / 2 + 70, cy - fh / 2 + 130 + i * 55, cx + fw / 2 - 70 - (i % 2) * 120, cy - fh / 2 + 150 + i * 55), fill=MUTED2)
    d.polygon([(cx - fw / 2, cy - fh / 2 + 70 - lift), (cx + fw / 2, cy - fh / 2 + 70 - lift * 0.3), (cx + fw / 2, cy + fh / 2), (cx - fw / 2, cy + fh / 2)],
              fill=PANEL if state != "open" else None, outline=GOLD if state != "shadow" else RED)
    if state != "open":
        T(d, (cx, cy + 50), "世界", 80, fill=RED if state == "shadow" else GOLD, w=900)
    if state == "ajar":
        T(d, (cx + fw / 2 + 60, cy - fh / 2), "？", 90, fill=GOLD, w=900)
    if state == "open":
        T(d, (cx, cy + fh / 2 + 70), "世界の表", 48, fill=GOLD, w=900)


def t_cal(d, s, st):
    cx, cy = 960, 430
    k = back(st["t"] / 0.5)
    rr(d, (cx - 230 * k, cy - 220 * k, cx + 230 * k, cy + 240 * k), fill=TEXT, r=24)
    if k > 0.3:
        d.rectangle((cx - 230 * k, cy - 220 * k, cx + 230 * k, cy - 100 * k), fill=RED)
        for i in (-1, 1):
            d.rectangle((cx + i * 120 - 12, cy - 250 * k, cx + i * 120 + 12, cy - 190 * k), fill=MUTED2)
        T(d, (cx, cy + 70 * k), s["year"], int(170 * k), fill=BG1, w=900)
    if s.get("sub"):
        T(d, (cx, 760), s["sub"], 42, fill=MUTED)
    if s.get("aside"):
        rr(d, (200, 330, 560, 560), fill=PANEL2, outline=MUTED2, width=2, r=18)
        T(d, (380, 445), s["aside"], 40, fill=MUTED2, w=900)


PREM_FRONT = [("総投資予定額", "3,800億円"), ("想定為替", "1ドル100円"), ("資金調達", "主として\n自己資金")]
PREM_BACK = [("価格", "売れるほど儲かる"), ("為替", "1ドル100円"), ("規模", "世界初・最大なら\n勝てる")]


def t_cards3(d, s, st):
    face = s.get("face", "back")
    states = s.get("states", ["n", "n", "n"])
    n = s.get("n", 3)
    subs = s.get("subs") or {}
    for i in range(3):
        cx = 560 + i * 400
        cy = CY + 10
        stt = states[i]
        w2, h2 = 165, 215
        if stt in ("hi", "big", "shake"):
            w2, h2 = 180, 232
        if stt == "big":
            w2, h2 = 205, 262
        if stt == "shake":
            cx += 10 * math.sin(st["t"] * 40) * max(0, 1 - st["t"] / 1.2)
        if i >= n:
            rr(d, (cx - w2, cy - h2, cx + w2, cy + h2), fill=None, outline=LINE, width=2, r=18)
            continue
        g = ease((st["t"] - (0 if i < n - 1 or not s.get("new") else 0)) / 0.45) if (s.get("new") and i == n - 1) else 1.0
        cy += (1 - g) * -60
        red = stt in ("red", "x")
        dim = stt == "dim"
        border = RED if red else (GOLD if stt in ("hi", "big", "shake", "gold") else MUTED2)
        fill = (74, 38, 34) if stt == "red" else PANEL
        if dim:
            border, fill = LINE, PANEL2
        if stt in ("hi", "big", "gold"):
            rr(d, (cx - w2 - 10, cy - h2 - 10, cx + w2 + 10, cy + h2 + 10), outline=mix(GOLD, BG1, 0.5), width=4, r=26)
        rr(d, (cx - w2, cy - h2, cx + w2, cy + h2), fill=fill, outline=border, width=5 if border != MUTED2 else 3, r=20)
        T(d, (cx, cy - h2 + 45), f"前提 {i + 1}", 28, fill=MUTED2 if not red else RED)
        if face == "front":
            lab, val = PREM_FRONT[i]
            T(d, (cx, cy - 70), lab, 36, fill=MUTED if not dim else LINE)
            TL_(d, (cx, cy + 50), val.split("\n"), 64, fill=(GOLD if not dim else LINE), w=900, maxw=2 * w2 - 40)
        else:
            lab, val = PREM_BACK[i]
            T(d, (cx, cy - 50), lab, 104, fill=(RED if red else GOLD) if not dim else LINE, w=900)
            sub = subs.get(i, val)
            TL_(d, (cx, cy + 110), sub.split("\n"), 32, fill=MUTED if not dim else LINE, maxw=2 * w2 - 30)
        if stt == "crack" or (stt == "x" and False):
            c = RED
            pts = [(cx - 40, cy - h2), (cx - 5, cy - 90), (cx - 45, cy - 20), (cx + 15, cy + 40), (cx - 20, cy + 120)]
            k = ease(st["t"] / 0.6) * (1.0 if not s.get("crack_more") else 1.0)
            m = max(2, int(len(pts) * k + 0.999))
            d.line(pts[:m], fill=c, width=7, joint="curve")
            if s.get("crack_more"):
                d.line([(cx - 5, cy - 90), (cx + 60, cy - 60), (cx + 110, cy - 110)], fill=c, width=6)
                d.line([(cx + 15, cy + 40), (cx + 90, cy + 80)], fill=c, width=6)
        if stt == "x":
            k = ease(st["t"] / 0.35) if s.get("x_new") == i else 1.0
            L = 150 * k
            d.line((cx - L, cy - L, cx + L, cy + L), fill=RED, width=16)
            if k > 0.5:
                L2 = 150 * ease((st["t"] - 0.2) / 0.35) if s.get("x_new") == i else 150
                d.line((cx + L2, cy - L2, cx - L2, cy + L2), fill=RED, width=16)
    if s.get("top"):
        T(d, (W / 2, 150), s["top"], 44, fill=GOLD, w=900)


def t_flow(d, s, st):
    items = s["items"]
    n = len(items)
    if s.get("title"):
        T(d, (W / 2, 170), s["title"], 46, fill=MUTED, maxw=1600)
    bw = min(440, 1500 / n - 120)
    gap = (1600 - bw) / max(n - 1, 1) if n > 1 else 0
    x0 = W / 2 - gap * (n - 1) / 2
    for i, it in enumerate(items):
        txt, k = (it, 0) if isinstance(it, str) else it
        cx = x0 + gap * i
        g = appear(k, st) if st.get("steps") else ease((st["t"] - 0.35 * i) / 0.5)
        dim = k > st["ph"]
        col = GOLD if (i == n - 1 and s.get("last_gold", True)) else MUTED
        if s.get("glow"):
            col = GOLD
        box = (cx - bw / 2, CY - 120, cx + bw / 2, CY + 120)
        rr(d, box, fill=PANEL2 if dim else PANEL, outline=LINE if dim else (col if (g > 0 and not is_now(k, st)) else TEXT), width=4, r=22)
        if not dim:
            TL_(d, (cx, CY), txt.split("\n"), 50, fill=mix(PANEL, TEXT if col != GOLD else GOLD, g), w=900, maxw=bw - 40)
        if i < n - 1:
            ax0, ax1 = cx + bw / 2 + 18, cx + gap - bw / 2 - 18
            ga = ease((st["t"] - 0.35 * i - 0.3) / 0.5) if not st.get("steps") else (0 if items_ph(items, i + 1) > st["ph"] else 1)
            ax = ax0 + (ax1 - ax0) * ga
            acol = GOLD if s.get("glow") or s.get("label") else MUTED2
            if ga > 0:
                d.line((ax0, CY, ax, CY), fill=acol, width=8)
                d.polygon([(ax + 4, CY), (ax - 26, CY - 22), (ax - 26, CY + 22)], fill=acol)
            if s.get("label") and i == 0:
                T(d, ((ax0 + ax1) / 2, CY - 70), s["label"], 44 if not s.get("glow") else 52, fill=GOLD, w=900)


def items_ph(items, i):
    it = items[i]
    return 0 if isinstance(it, str) else it[1]


def t_line(d, s, st):
    pts = s["pts"]
    T(d, (W / 2, 150), s["title"], 44, fill=MUTED, maxw=1600)
    x0, x1, y0, y1 = 360, 1560, 250, 680
    d.line((x0, y1, x1, y1), fill=MUTED2, width=3)
    d.line((x0, y0, x0, y1), fill=MUTED2, width=3)
    maxv = s.get("maxv", 4500)
    n = len(pts)
    xs = [x0 + 80 + (x1 - x0 - 160) * i / max(1, n - 1) for i in range(n)]
    ys = [y1 - (y1 - y0 - 30) * p[1] / maxv for p in pts]
    upto = s.get("upto", n)
    if st.get("steps"):
        upto = s.get("upto_ph", [n])[min(st["ph"], len(s.get("upto_ph", [n])) - 1)]
    for i in range(n):
        T(d, (xs[i], y1 + 40), pts[i][0], 30, fill=MUTED)
    for i in range(1, upto):
        k = ease((st["pt"] if (st.get("steps") and i == upto - 1 and st["ph"] > 0) else st["t"] - 0.5 * (i - 1)) / 0.7)
        if k <= 0:
            continue
        xa, ya = xs[i - 1], ys[i - 1]
        xb, yb = xa + (xs[i] - xa) * k, ya + (ys[i] - ya) * k
        col = RED if s.get("red") else GOLD
        d.line((xa, ya, xb, yb), fill=col, width=9 if s.get("emph") else 7)
    for i in range(upto):
        col = RED if (s.get("red") and i > 0) else GOLD
        d.ellipse((xs[i] - 14, ys[i] - 14, xs[i] + 14, ys[i] + 14), fill=col)
        T(d, (xs[i] + (0 if i < n - 1 else 0), ys[i] - 50), pts[i][2], 46, fill=col, w=900)
    if s.get("emph") and n >= 2:
        d.line((xs[0], ys[0], xs[-1], ys[-1]), fill=mix(RED, BG1, 0.2), width=4)
    if s.get("anno"):
        pass


def t_gauge(d, s, st):
    cx, cy, r = 960, 580, 320
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=PANEL2, width=60)
    pct = 100 + (s["pct"] - 100) * ease(st["t"] / 1.4)
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 180 + 180 * pct / 100, fill=GOLD, width=60)
    a = math.radians(180 + 180 * pct / 100)
    d.line((cx, cy, cx + (r - 70) * math.cos(a), cy + (r - 70) * math.sin(a)), fill=TEXT, width=10)
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=TEXT)
    T(d, (cx, cy + 90), f"約{pct:.0f}％", 100, fill=GOLD, w=900)
    T(d, (cx, 160), s["title"], 46, fill=MUTED)
    T(d, (cx, cy + 175), s["sub"], 38, fill=MUTED2)


def t_trio(d, s, st):
    items = s["items"]
    groups = s.get("groups")
    for i, it in enumerate(items):
        val, lab, sub, col, k = (list(it) + [None, None, 0])[:5]
        cx = 480 + i * 480
        top = 260 if not groups else 300
        dim = (k or 0) > st["ph"]
        box = (cx - 200, top, cx + 200, top + 330)
        rr(d, box, fill=PANEL, outline=col or GOLD, width=3, r=22)
        T(d, (cx, top + 120), val, 104, fill=col or GOLD, w=900)
        if lab:
            chip(d, (cx, top + 235), lab, BG1, bg=col or GOLD, size=30, anchor="mm")
        if sub and not dim:
            T(d, (cx, top + 295), sub, 30, fill=MUTED, maxw=380)
    if groups:
        for (a, b, text, col, k) in groups:
            if k > st["ph"]:
                continue
            xa, xb = 480 + a * 480 - 225, 480 + b * 480 + 225
            rr(d, (xa, 250, xb, 665), outline=col, width=5, r=28)
            T(d, ((xa + xb) / 2, 215), text, 40, fill=col, w=900)
    if s.get("arrow"):
        d.line((680, 200, 1240, 200), fill=GOLD, width=6)


def t_lesson(d, s, st):
    rr(d, (240, 180, 1680, 740), fill=PANEL, outline=GOLD, width=3, r=26)
    chip(d, (300, 250), f"教訓 {s['n']}", BG1, bg=GOLD, size=36)
    TL_(d, (960, 400), s["head"].split("\n"), 76, fill=TEXT, w=900, maxw=1300)
    if s.get("body"):
        b, k = s["body"]
        if k <= st["ph"]:
            T(d, (960, 560), b, 56, fill=GOLD if is_now(k, st) or True else TEXT, w=900, maxw=1300)
    if s.get("q"):
        q, k = s["q"]
        if k <= st["ph"]:
            g = ease((st["t"] - 0.3) / 0.5)
            T(d, (960, 650), q, 52, fill=mix(PANEL, GOLD, g), w=900)


def t_none(d, s, st):
    pass


TEMPLATES = {k[2:]: v for k, v in globals().items() if k.startswith("t_")}


def draw_visual(spec, st):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    globals()["t_" + spec["k"]](d, spec, st)
    return layer


def t_glass(d, s, st):
    """Glass substrate size: gen10 vs 5 tatami, or gen8 vs gen10 (relative sizes)."""
    sc = 0.115
    if s["mode"] == "tatami":
        gw, gh = 2880 * sc, 3130 * sc
        gx, gy = 620, CY + 20
        rr(d, (gx - gw / 2, gy - gh / 2, gx + gw / 2, gy + gh / 2), fill=(70, 110, 150), outline=TEXT, width=4, r=6)
        T(d, (gx, gy), "ガラス 1枚", 52, fill=TEXT, w=900)
        T(d, (gx, gy + gh / 2 + 50), "第10世代ガラス基板", 38, fill=GOLD, w=900)
        T(d, (960, gy - 40), "＝", 110, fill=GOLD, w=900)
        T(d, (960, gy + 50), "ほぼ", 40, fill=GOLD, w=900)
        tw_, th = 910 * sc, 1820 * sc
        k = st["t"]
        pos = [(-1, -0.5), (0, -0.5), (1, -0.5), (-0.5, 0.5), (0.5, 0.5)]
        for i, (px, py) in enumerate(pos):
            g = ease((k - 0.15 * i) / 0.35)
            if g <= 0:
                continue
            x, y = 1320 + px * (tw_ + 12), gy + py * (th + 12)
            box = (x - tw_ / 2, y - th / 2 + (1 - g) * -30, x + tw_ / 2, y + th / 2 + (1 - g) * -30)
            rr(d, box, fill=(122, 140, 70), outline=(60, 72, 34), width=4, r=4)
            d.line((box[0] + 8, (box[1] + box[3]) / 2, box[2] - 8, (box[1] + box[3]) / 2), fill=(96, 112, 52), width=2)
        T(d, (1320, gy + th + 50), "畳 5枚分", 44, fill=GOLD, w=900)
    else:
        hi = 1 <= st["ph"] if st.get("steps") else True
        for (x, gw, gh, lab, gen, on) in ((560, 2160, 2460, "亀山第2", "第8世代", True), (1300, 2880, 3130, "堺", "第10世代", hi)):
            w2, h2 = gw * sc / 2, gh * sc / 2
            col = GOLD if (gen == "第10世代" and on) else MUTED
            rr(d, (x - w2, CY + 30 - h2, x + w2, CY + 30 + h2), fill=(60, 90, 125), outline=col, width=5 if col == GOLD else 3, r=6)
            T(d, (x, CY + 30), gen, 56, fill=col, w=900)
            T(d, (x, CY + 30 + h2 + 50), lab + "（世界初）", 40, fill=col, w=900)
