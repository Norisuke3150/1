# -*- coding: utf-8 -*-
"""Dark bedroom (one fixed layout, one fixed wide camera). Local coords 1920 x 740, floor y=640.
Panel on screen: x 0..1920, y PY0..PY1. Camera = (cx, cy, z) in local coords."""
import math
from lib import *

PY0, PY1 = 156, 896
PANEL = (0, PY0, 1920, PY1)
WIDE = (1000, 405, 1.12)
FLOOR = 640
DIM = mix(INK, PAPER, 0.50)      # furniture lines in the dark
DIM2 = mix(INK, PAPER, 0.28)
LIT = mix(INK, PAPER, 0.92)

NIGHT = (330, 500, 470)                # nightstand x0,x1,top
PHONE_STAND = (415, 437)                # phone centre on nightstand
PHONE_HELD = (790, 285)
OUT_NEAR = (288, 590)                   # bedside outlet
OUT_FAR = (1600, 600)                   # outlet on the far side of the room
SHELF = (1660, 1830, 520)               # far shelf x0,x1,top
PHONE_FAR = (1745, 487)
CLOCK_ST = (455, 446)                   # small desk clock on nightstand
SHOULDER = (748, 424)
HEAD = (690, 392)


def cam_lerp(a, b, p):
    return (lerp(a[0], b[0], p), lerp(a[1], b[1], p), lerp(a[2], b[2], p))


class Cam:
    def __init__(self, cam):
        self.cx, self.cy, self.z = cam

    def m(self, x, y):
        return ((x - self.cx) * self.z + 960, (y - self.cy) * self.z + (PY0 + PY1) / 2)

    def mp(self, pts):
        return [self.m(*p) for p in pts]

    def w(self, v):
        return v * self.z


def glow(c, k, x, y, r, g, col=PAPER, steps=16):
    """radial glow made of solid rings (darkest outside)"""
    if g <= 0:
        return
    sx, sy = k.m(x, y)
    for i in range(steps):
        rr = k.w(r) * (1 - i / steps)
        c.circle(sx, sy, rr, fill=mix(INK, col, g * 0.30 * (i + 1) / steps))


def phone(c, k, x, y, screen='off', glow_g=0.0, t=0.0, rot=0, extra=None):
    """phone centred at local (x,y), 40x66 local units. screen: off|hourglass|time|notif|feed|late"""
    w, h = 40, 66
    x0, y0 = k.m(x - w / 2, y - h / 2); x1, y1 = k.m(x + w / 2, y + h / 2)
    on = screen != 'off'
    c.rect(x0, y0, x1, y1, fill=INK, outline=LIT if on else DIM, w=max(2, k.w(3)), r=k.w(7))
    sx0, sy0, sx1, sy1 = x0 + k.w(4), y0 + k.w(8), x1 - k.w(4), y1 - k.w(8)
    scr = mix(INK, PAPER, 0.16 + 0.10 * glow_g) if on else mix(INK, PAPER, 0.04)
    c.rect(sx0, sy0, sx1, sy1, fill=scr, r=k.w(3))
    cx, cy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    sw, sh = sx1 - sx0, sy1 - sy0
    if screen == 'hourglass':
        hourglass(c, cx, cy, sh * 0.34, t)
    elif screen in ('time', 'notif', 'late'):
        txt = '1:07' if screen == 'late' else (extra or '23:12')
        col = MUST if screen == 'late' else LIT
        if k.z >= 2.2:
            c.text(cx, sy0 + sh * 0.30, txt, sh * 0.17, col, 'mm', True, bg=scr, reg=False)
        else:
            c.rect(cx - sw * 0.3, sy0 + sh * 0.25, cx + sw * 0.3, sy0 + sh * 0.35, fill=col)
        if screen == 'notif':
            c.rect(sx0 + sw * 0.08, sy0 + sh * 0.5, sx1 - sw * 0.08, sy0 + sh * 0.66, fill=MUST, r=k.w(2))
            c.rect(sx0 + sw * 0.16, sy0 + sh * 0.555, sx0 + sw * 0.6, sy0 + sh * 0.575, fill=INK)
            c.rect(sx0 + sw * 0.16, sy0 + sh * 0.6, sx0 + sw * 0.45, sy0 + sh * 0.62, fill=INK)
    elif screen == 'feed':
        off = (t * 0.9) % 1.0
        for i in range(-1, 4):
            yy = sy0 + sh * (0.08 + (i + 1 - off) * 0.27)
            if sy0 < yy and yy + sh * 0.2 < sy1:
                c.rect(sx0 + sw * 0.08, yy, sx1 - sw * 0.08, yy + sh * 0.13, fill=mix(scr, MUST if i % 2 == 0 else PAPER, 0.55), r=k.w(1.5))
                c.rect(sx0 + sw * 0.08, yy + sh * 0.155, sx0 + sw * 0.6, yy + sh * 0.175, fill=mix(scr, PAPER, 0.5))
    return (x0, y0, x1, y1)


def hourglass(c, hx, hy, s, t, frac=None):
    Lc = LIT
    c.line([(hx - s * 0.55, hy - s), (hx + s * 0.55, hy - s)], Lc, max(2, s * 0.07))
    c.line([(hx - s * 0.55, hy + s), (hx + s * 0.55, hy + s)], Lc, max(2, s * 0.07))
    c.poly([(hx - s * 0.45, hy - s * 0.92), (hx + s * 0.45, hy - s * 0.92), (hx + s * 0.06, hy - s * 0.05), (hx + s * 0.06, hy + s * 0.05),
            (hx + s * 0.45, hy + s * 0.92), (hx - s * 0.45, hy + s * 0.92), (hx - s * 0.06, hy + s * 0.05), (hx - s * 0.06, hy - s * 0.05)],
           outline=Lc, w=max(2, s * 0.05))
    p = frac if frac is not None else (0.35 + (t / 40.0)) % 1.0
    top = 0.85 * (1 - p)
    if top > 0.03:
        yy = hy - s * 0.1 - s * 0.8 * top
        wv = s * (0.08 + 0.33 * top)
        c.poly([(hx - wv, yy), (hx + wv, yy), (hx + s * 0.05, hy - s * 0.1), (hx - s * 0.05, hy - s * 0.1)], fill=MUST)
    bot = 0.85 * p
    if bot > 0.03:
        c.poly([(hx - s * 0.42, hy + s * 0.9), (hx + s * 0.42, hy + s * 0.9), (hx + s * (0.08 + 0.33 * (1 - bot)), hy + s * 0.9 - s * 0.8 * bot),
                (hx - s * (0.08 + 0.33 * (1 - bot)), hy + s * 0.9 - s * 0.8 * bot)], fill=MUST)
    c.line([(hx, hy - s * 0.05), (hx, hy + s * 0.88)], MUST, max(1, s * 0.03))


def desk_clock(c, k, x, y, hh=23, mm=40, lit=False):
    r = 24
    sx, sy = k.m(x, y)
    c.line([k.m(x - 14, y + 20), k.m(x - 20, y + 32)], DIM, k.w(4))
    c.line([k.m(x + 14, y + 20), k.m(x + 20, y + 32)], DIM, k.w(4))
    c.circle(sx, sy, k.w(r), fill=mix(INK, PAPER, 0.12), outline=mix(INK, PAPER, 0.62), w=k.w(4))
    for i in range(12):
        a = math.radians(i * 30)
        c.line([(sx + math.sin(a) * k.w(r * 0.72), sy - math.cos(a) * k.w(r * 0.72)), (sx + math.sin(a) * k.w(r * 0.85), sy - math.cos(a) * k.w(r * 0.85))],
               mix(INK, PAPER, 0.55), max(1, k.w(1.6)))
    ah = math.radians(((hh % 12) + mm / 60) * 30); am = math.radians(mm * 6)
    c.line([(sx, sy), (sx + math.sin(ah) * k.w(r * 0.45), sy - math.cos(ah) * k.w(r * 0.45))], mix(INK, PAPER, 0.75), max(2, k.w(3)))
    c.line([(sx, sy), (sx + math.sin(am) * k.w(r * 0.68), sy - math.cos(am) * k.w(r * 0.68))], mix(INK, PAPER, 0.75), max(2, k.w(2.2)))


def plug(c, k, x, y, cable_to=None):
    """charger plug whose prongs tip at local (x,y) pointing left into a wall outlet"""
    if cable_to:
        c.line(k.mp(bezier((x + 30, y), ((x + cable_to[0]) / 2, max(y, cable_to[1]) + 50), cable_to)), DIM, k.w(3))
    c.rect(*k.m(x + 6, y - 9), *k.m(x + 30, y + 9), fill=mix(INK, PAPER, 0.7), r=k.w(3))
    c.line([k.m(x, y - 4), k.m(x + 6, y - 4)], LIT, k.w(2))
    c.line([k.m(x, y + 4), k.m(x + 6, y + 4)], LIT, k.w(2))


def outlet(c, k, x, y):
    c.rect(*k.m(x - 15, y - 22), *k.m(x + 15, y + 22), fill=mix(INK, PAPER, 0.10), outline=DIM, w=k.w(3), r=k.w(4))
    for dy in (-8, 8):
        c.rect(*k.m(x - 3, y + dy - 4), *k.m(x + 3, y + dy + 4), fill=INK)


def arm(c, k, hand, col=None):
    col = col or mix(INK, PAPER, 0.80)
    sx, sy = SHOULDER
    hx, hy = hand
    if k.z > 2.0:
        d = math.dist((sx, sy), (hx, hy)) or 1
        sx, sy = hx + (sx - hx) / d * 70, hy + (sy - hy) / d * 70
        c.line(k.mp([(sx, sy), (hx, hy)]), col, k.w(5))
        c.circle(*k.m(hx, hy), k.w(7), fill=col)
        return
    ex, ey = (sx + hx) / 2, max(sy, hy) + 22
    c.line(k.mp([(sx, sy), (ex, ey), (hx, hy)]), col, k.w(7))
    c.circle(*k.m(hx, hy), k.w(9), fill=col)


def room(c, cam, st, t=0.0):
    """st keys: phone_at ('stand'|'held'|'far'|None), screen, glow (0..1 near phone), cable_near(bool),
    plug_near (offset), cable_far(bool), plug_far(offset), clock(bool), clock_at, hand(pt or None),
    eyes ('open'|'closed'), far_glow"""
    k = Cam(cam)
    c.rect(-10, -10, 1930, 1090, fill=INK)
    # window (faint)
    c.rect(*k.m(1140, 80), *k.m(1360, 300), outline=DIM2, w=k.w(4))
    c.line([k.m(1250, 80), k.m(1250, 300)], DIM2, k.w(3))
    for x, y in ((1180, 120), (1320, 200), (1210, 250)):
        c.circle(*k.m(x, y), k.w(2.5), fill=DIM)
    # glows
    pa = st.get('phone_at')
    g = st.get('glow', 0.0)
    if pa == 'stand':
        glow(c, k, *PHONE_STAND, 230, g)
    elif pa == 'held':
        glow(c, k, *PHONE_HELD, 260, g)
    elif pa == 'far':
        glow(c, k, *PHONE_FAR, 200, st.get('far_glow', 0.0))
    elif isinstance(pa, tuple):
        glow(c, k, *pa, 230, g)
    # floor
    c.line([k.m(-200, FLOOR), k.m(2200, FLOOR)], DIM, k.w(4))
    # outlets
    outlet(c, k, *OUT_NEAR)
    outlet(c, k, *OUT_FAR)
    # bed
    c.rect(*k.m(540, 330), *k.m(578, FLOOR), fill=INK, outline=DIM, w=k.w(4), r=k.w(8))
    c.rect(*k.m(570, 445), *k.m(1500, 505), fill=INK, outline=DIM, w=k.w(4), r=k.w(10))
    c.line([k.m(600, 505), k.m(600, FLOOR)], DIM, k.w(6)); c.line([k.m(1470, 505), k.m(1470, FLOOR)], DIM, k.w(6))
    c.rect(*k.m(590, 402), *k.m(770, 448), fill=mix(INK, PAPER, 0.10), outline=DIM, w=k.w(3), r=k.w(20))
    # person: head on pillow, body under blanket
    hx, hy = HEAD
    c.circle(*k.m(hx, hy), k.w(30), fill=INK, outline=mix(INK, PAPER, 0.80), w=k.w(5))
    ex, ey = k.m(hx + 12, hy - 6)
    if st.get('eyes', 'open') == 'open':
        c.circle(ex, ey, max(2, k.w(3.5)), fill=mix(INK, PAPER, 0.85))
    else:
        c.line([(ex - k.w(7), ey), (ex + k.w(6), ey + k.w(1.5))], mix(INK, PAPER, 0.85), max(2, k.w(3)))
    c.rect(*k.m(725, 405), *k.m(1475, 462), fill=mix(INK, TEAL, 0.55), outline=DIM, w=k.w(4), r=k.w(26))
    # nightstand
    c.rect(*k.m(NIGHT[0], NIGHT[2]), *k.m(NIGHT[1], FLOOR), fill=INK, outline=DIM, w=k.w(4), r=k.w(4))
    c.line([k.m(NIGHT[0] + 15, 540), k.m(NIGHT[1] - 15, 540)], DIM2, k.w(3))
    # far shelf
    c.rect(*k.m(SHELF[0], SHELF[2]), *k.m(SHELF[1], SHELF[2] + 14), fill=DIM)
    c.line([k.m(SHELF[0] + 15, SHELF[2] + 14), k.m(SHELF[0] + 15, FLOOR)], DIM, k.w(5))
    c.line([k.m(SHELF[1] - 15, SHELF[2] + 14), k.m(SHELF[1] - 15, FLOOR)], DIM, k.w(5))
    # chargers
    if st.get('cable_near'):
        dx = st.get('plug_near', 0)
        tgt = (PHONE_STAND[0], PHONE_STAND[1] + 33) if pa == 'stand' else (NIGHT[0] + 40, NIGHT[2])
        plug(c, k, OUT_NEAR[0] + 15 + dx, OUT_NEAR[1] + 8 - (dx * 0.6 if dx > 20 else 0), tgt)
    if st.get('cable_far'):
        dx = st.get('plug_far', 0)
        tgt = (PHONE_FAR[0], PHONE_FAR[1] + 33) if pa == 'far' else (SHELF[0] + 30, SHELF[2])
        plug(c, k, OUT_FAR[0] + 15 + dx, OUT_FAR[1] + 8, tgt)
    if st.get('clock'):
        cx, cy = st.get('clock_at', CLOCK_ST)
        desk_clock(c, k, cx, cy, *st.get('clock_time', (23, 40)))
    # phone
    scr = st.get('screen', 'off')
    if pa == 'stand':
        phone(c, k, *PHONE_STAND, scr, g, t)
    elif pa == 'held':
        phone(c, k, *PHONE_HELD, scr, g, t)
    elif pa == 'far':
        phone(c, k, *PHONE_FAR, scr, st.get('far_glow', 0), t)
    elif isinstance(pa, tuple):
        phone(c, k, *pa, scr, g, t)
    # arm / thumb
    if st.get('hand'):
        arm(c, k, st['hand'])
    if st.get('thumb') is not None:
        u = st['thumb']
        bx, by = PHONE_HELD
        tip = (bx + 4, by + 20 - 26 * u)
        c.line(k.mp([(bx + 30, by + 46), tip]), mix(INK, PAPER, 0.85), k.w(9))
    if st.get('hand_far'):
        hx2, hy2 = st['hand_far']
        c.line(k.mp([(hx2 + 160, hy2 + 120), (hx2, hy2)]), mix(INK, PAPER, 0.8), k.w(9))
        c.circle(*k.m(hx2, hy2), k.w(10), fill=mix(INK, PAPER, 0.8))
    return k
