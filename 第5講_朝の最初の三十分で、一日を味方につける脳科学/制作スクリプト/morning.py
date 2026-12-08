# -*- coding: utf-8 -*-
"""Morning bedroom: ONE fixed layout used from Part 1 to Part 10.
Left -> right: nightstand, bed, shelf (far from bed), window + curtain, table + mug.
Local coords 1920 x 740, floor y=640. Panel on screen y PY0..PY1."""
import math
from lib import *

PY0, PY1 = 156, 896
PANEL = (0, PY0, 1920, PY1)
WIDE = (960, 370, 1.0)
FLOOR = 640

NIGHT = (40, 190, 470)          # nightstand x0,x1,top
PHONE_NIGHT = (115, 437)
BED = (220, 920)                # headboard x .. foot x
HEAD = (370, 392)
SHOULDER = (430, 424)
PHONE_HELD = (470, 300)
SHELF = (990, 1080, 500)        # small shelf far from the bed
PHONE_SHELF = (1035, 467)
WIN = (1140, 90, 1420, 450)     # window frame
ROD_Y = 78
CUR_X0, CUR_X1 = 1110, 1450     # curtain covers this span when closed
CUR_OPEN_W = 46                 # bunched width at the right end when fully open
TABLE = (1540, 1800, 470)
MUG = (1660, 442)               # mug centre (on table)
FIG_K = 1.5

STAND_BED = 760                 # where the figure stands after getting out of bed
STAND_SHELF = 960
STAND_WIN = 1230
STAND_TABLE = 1560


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


def room_bg(light):
    return mix(INK, mix(INK, TEAL, 0.75), light)


def lines(light):
    return mix(INK, PAPER, 0.48 + 0.22 * light)


def glow(c, k, x, y, r, g, bg, col=PAPER, steps=14):
    if g <= 0:
        return
    sx, sy = k.m(x, y)
    for i in range(steps):
        rr = k.w(r) * (1 - i / steps)
        c.circle(sx, sy, rr, fill=mix(bg, col, g * 0.28 * (i + 1) / steps))


def phone(c, k, x, y, screen='off', bg=INK, t=0.0, ring=0.0):
    """phone centred at (x,y), 40x66. screen: off | alarm | feed | stopped"""
    w, h = 40, 66
    x0, y0 = k.m(x - w / 2, y - h / 2); x1, y1 = k.m(x + w / 2, y + h / 2)
    on = screen != 'off'
    edge = mix(INK, PAPER, 0.85 if on else 0.5)
    c.rect(x0, y0, x1, y1, fill=INK, outline=edge, w=max(2, k.w(3)), r=k.w(7))
    sx0, sy0, sx1, sy1 = x0 + k.w(4), y0 + k.w(8), x1 - k.w(4), y1 - k.w(8)
    scr = mix(INK, PAPER, 0.22) if on else mix(INK, PAPER, 0.05)
    c.rect(sx0, sy0, sx1, sy1, fill=scr, r=k.w(3))
    cx = (sx0 + sx1) / 2; sh = sy1 - sy0; sw = sx1 - sx0
    if screen in ('alarm', 'stopped'):
        col = MUST if screen == 'alarm' else mix(INK, PAPER, 0.8)
        if k.z >= 2.2:
            c.text(cx, sy0 + sh * 0.32, '6:30', sh * 0.2, col, 'mm', True, bg=scr, reg=False)
            c.rect(cx - sw * 0.32, sy0 + sh * 0.62, cx + sw * 0.32, sy0 + sh * 0.8,
                   fill=MUST if screen == 'alarm' else mix(scr, PAPER, 0.3), r=k.w(3))
        else:
            c.rect(cx - sw * 0.3, sy0 + sh * 0.25, cx + sw * 0.3, sy0 + sh * 0.37, fill=col)
    elif screen == 'feed':
        off = (t * 0.9) % 1.0
        for i in range(-1, 4):
            yy = sy0 + sh * (0.08 + (i + 1 - off) * 0.27)
            if sy0 < yy and yy + sh * 0.2 < sy1:
                c.rect(sx0 + sw * 0.08, yy, sx1 - sw * 0.08, yy + sh * 0.13, fill=mix(scr, MUST if i % 2 == 0 else PAPER, 0.55), r=k.w(1.5))
                c.rect(sx0 + sw * 0.08, yy + sh * 0.155, sx0 + sw * 0.6, yy + sh * 0.175, fill=mix(scr, PAPER, 0.5))
    if ring > 0:
        cxx, cyy = k.m(x, y)
        ph = (t * 2.2) % 1.0
        REC.append(round(ph, 2))
        for j in range(2):
            rr = k.w(48 + 22 * ((ph + j * 0.5) % 1.0))
            a = ring * (1 - ((ph + j * 0.5) % 1.0))
            c.arc(cxx, cyy, rr, 200, 340, mix(bg, MUST, a), max(2, k.w(3)))
            c.arc(cxx, cyy, rr, 20, 160, mix(bg, MUST, a), max(2, k.w(3)))


def mug(c, k, x, y, water=0.0, steam=0.0, t=0.0, bg=INK, col=None, empty_mark=False):
    """mug centred at (x,y): body 50 x 56"""
    col = col or mix(INK, PAPER, 0.85)
    x0, y0 = k.m(x - 25, y - 28); x1, y1 = k.m(x + 25, y + 28)
    c.rect(x0, y0, x1, y1, fill=bg, outline=col, w=max(2, k.w(4)), r=k.w(6))
    if water > 0:
        wy = lerp(y + 22, y - 16, water)
        c.rect(*k.m(x - 19, wy), *k.m(x + 19, y + 22), fill=mix(bg, TEAL, 0.95), r=k.w(3))
        c.line([k.m(x - 19, wy), k.m(x + 19, wy)], mix(TEAL, PAPER, 0.6), max(1, k.w(2)))
    hx, hy = k.m(x + 25, y - 2)
    c.arc(hx, hy, k.w(13), 270, 90, col, max(2, k.w(4)))
    if steam > 0:
        for i, dx in enumerate((-12, 2, 16)):
            ph = (t * 0.35 + i * 0.33) % 1.0
            REC.append(round(ph, 2))
            yb = y - 36 - 70 * ph
            a = math.sin(math.pi * ph) * steam
            pts = [(x + dx + 5 * math.sin((yb - j * 5) / 10.0 + i), yb - j * 5) for j in range(8)]
            c.line(k.mp(pts), mix(bg, PAPER, 0.9 * a), max(2, k.w(3)))


def curtain(c, k, op, bg):
    """op: 0 closed .. 1 fully open (bunched at the right end)"""
    x1 = CUR_X1
    x0 = lerp(CUR_X0, CUR_X1 - CUR_OPEN_W, op)
    col = mix(INK, TEAL, 0.85)
    edge = mix(INK, PAPER, 0.55)
    c.rect(*k.m(x0, ROD_Y + 6), *k.m(x1, 470), fill=col, outline=edge, w=max(2, k.w(3)), r=k.w(4))
    n = max(3, int((x1 - x0) / 34))
    for i in range(1, n):
        xx = lerp(x0, x1, i / n)
        c.line([k.m(xx, ROD_Y + 14), k.m(xx, 462)], mix(col, INK, 0.5), max(1, k.w(2)))
    c.rect(*k.m(x0 + 4, ROD_Y + 2), *k.m(x0 + 14, ROD_Y + 14), fill=edge, r=k.w(2))


def person_bed(c, k, eyes='open', lc=None, bg=INK):
    lc = lc or mix(INK, PAPER, 0.8)
    hx, hy = HEAD
    c.circle(*k.m(hx, hy), k.w(30), fill=bg, outline=lc, w=max(2, k.w(5)))
    ex, ey = k.m(hx + 12, hy - 6)
    if eyes == 'open':
        c.circle(ex, ey, max(2, k.w(3.5)), fill=lc)
    else:
        c.line([(ex - k.w(7), ey), (ex + k.w(6), ey + k.w(1.5))], lc, max(2, k.w(3)))


def arm(c, k, hand, col, sh=SHOULDER):
    sx, sy = sh
    hx, hy = hand
    if k.z > 2.0:
        d = math.dist((sx, sy), (hx, hy)) or 1
        sx, sy = hx + (sx - hx) / d * 80, hy + (sy - hy) / d * 80
        c.line(k.mp([(sx, sy), (hx, hy)]), col, k.w(5))
        c.circle(*k.m(hx, hy), k.w(7), fill=col)
        return
    ex, ey = (sx + hx) / 2, max(sy, hy) + 22
    c.line(k.mp([(sx, sy), (ex, ey), (hx, hy)]), col, k.w(7))
    c.circle(*k.m(hx, hy), k.w(9), fill=col)


def fig(c, k, x, pose=None, bg=INK, col=None, hand=None, walk=None):
    col = col or mix(INK, PAPER, 0.85)
    if walk is not None:
        p = pose_walk(x, FLOOR, FIG_K, walk)
    else:
        p = pose_stand(x, FLOOR, FIG_K)
    if hand:
        p['rh'] = hand
    q = {kk: k.m(*v) for kk, v in p.items()}
    draw_fig(c, q, FIG_K * k.z, col, max(2, k.w(6)), bg)
    return p


def room(c, cam, st, t=0.0):
    """st keys:
      light (0..1 room light from window), dawn (0..1 outdoor brightness), cur (0..1 curtain open)
      phone_at: 'night'|'held'|'shelf'|tuple|None, screen, ring (0..1)
      in_bed (bool), eyes, hand (pt) for bed arm, fig_x (standing figure x), fig_hand, fig_walk
      mug_at (pt or None), water (0..1), steam (0..1), mug_hand (bool: draw a hand on the mug)
      ceiling (0..1 ceiling lamp on)"""
    k = Cam(cam)
    light = st.get('light', 0.0)
    bg = room_bg(light)
    L = lines(light)
    L2 = mix(bg, L, 0.55)
    c.rect(-10, -10, 1930, 1090, fill=bg)
    cur = st.get('cur', 0.0)
    dawn = st.get('dawn', 0.25)
    # ceiling lamp
    cl = st.get('ceiling', 0.0)
    lx, ly = 700, 40
    c.line([k.m(lx, 0), k.m(lx, ly)], L2, k.w(3))
    c.arc(*k.m(lx, ly + 24), k.w(34), 180, 360, mix(L2, MUST, cl), max(2, k.w(4)))
    if cl > 0:
        glow(c, k, lx, ly + 30, 360, cl * 0.8, bg, MUST)
        for i in range(5):
            a = math.radians(200 + i * 35)
            c.line([k.m(lx + math.cos(a) * 46, ly + 24 - math.sin(a) * 46), k.m(lx + math.cos(a) * 70, ly + 24 - math.sin(a) * 70)],
                   mix(bg, MUST, cl), max(2, k.w(3)))
    # window
    sky = mix(INK, PAPER, 0.10 + 0.72 * dawn)
    c.rect(*k.m(WIN[0], WIN[1]), *k.m(WIN[2], WIN[3]), fill=sky, outline=L, w=max(2, k.w(5)))
    if dawn > 0.4:
        c.circle(*k.m(1350, 400), k.w(34), fill=mix(sky, MUST, (dawn - 0.4) / 0.6))
    c.line([k.m((WIN[0] + WIN[2]) / 2, WIN[1]), k.m((WIN[0] + WIN[2]) / 2, WIN[3])], L, max(2, k.w(4)))
    c.line([k.m(WIN[0], 270), k.m(WIN[2], 270)], L, max(2, k.w(3)))
    # light beam on the floor (only where the curtain is open)
    beam = cur * dawn
    if beam > 0.02:
        x0 = lerp(CUR_X0, CUR_X1 - CUR_OPEN_W, cur)
        xa, xb = max(WIN[0], CUR_X0), min(WIN[2], x0)
        if xb > xa:
            c.poly(k.mp([(xa, WIN[3]), (xb, WIN[3]), (xb - 260, FLOOR + 60), (xa - 420, FLOOR + 60)]),
                   fill=mix(bg, MUST, 0.22 * beam))
    elif dawn > 0.15 and cur < 0.02:
        c.line([k.m(CUR_X0 - 2, ROD_Y + 20), k.m(CUR_X0 - 2, 465)], mix(bg, MUST, 0.6 * dawn), max(2, k.w(3)))
    # curtain rod + curtain
    c.line([k.m(CUR_X0 - 20, ROD_Y), k.m(CUR_X1 + 20, ROD_Y)], L, max(2, k.w(5)))
    curtain(c, k, cur, bg)
    # floor
    c.line([k.m(-200, FLOOR), k.m(2200, FLOOR)], L, max(2, k.w(4)))
    # nightstand
    c.rect(*k.m(NIGHT[0], NIGHT[2]), *k.m(NIGHT[1], FLOOR), fill=bg, outline=L, w=max(2, k.w(4)), r=k.w(4))
    c.line([k.m(NIGHT[0] + 15, 545), k.m(NIGHT[1] - 15, 545)], L2, max(1, k.w(3)))
    # bed
    b0, b1 = BED
    c.rect(*k.m(b0, 330), *k.m(b0 + 38, FLOOR), fill=bg, outline=L, w=max(2, k.w(4)), r=k.w(8))
    c.rect(*k.m(b0 + 30, 445), *k.m(b1, 505), fill=bg, outline=L, w=max(2, k.w(4)), r=k.w(10))
    c.line([k.m(b0 + 60, 505), k.m(b0 + 60, FLOOR)], L, k.w(6)); c.line([k.m(b1 - 30, 505), k.m(b1 - 30, FLOOR)], L, k.w(6))
    c.rect(*k.m(b0 + 50, 402), *k.m(b0 + 230, 448), fill=mix(bg, PAPER, 0.1), outline=L, w=max(2, k.w(3)), r=k.w(20))
    blanket = mix(bg, TEAL, 0.6)
    if st.get('in_bed', True):
        person_bed(c, k, st.get('eyes', 'open'), bg=bg)
        c.rect(*k.m(b0 + 185, 405), *k.m(b1 + 5, 462), fill=blanket, outline=L, w=max(2, k.w(4)), r=k.w(26))
    else:
        c.rect(*k.m(b0 + 420, 425), *k.m(b1 + 5, 462), fill=blanket, outline=L, w=max(2, k.w(4)), r=k.w(18))
    # shelf (far from the bed)
    c.rect(*k.m(SHELF[0], SHELF[2]), *k.m(SHELF[1], SHELF[2] + 12), fill=L)
    c.line([k.m(SHELF[0] + 12, SHELF[2] + 12), k.m(SHELF[0] + 12, FLOOR)], L, k.w(5))
    c.line([k.m(SHELF[1] - 12, SHELF[2] + 12), k.m(SHELF[1] - 12, FLOOR)], L, k.w(5))
    # table
    c.rect(*k.m(TABLE[0], TABLE[2]), *k.m(TABLE[1], TABLE[2] + 14), fill=L)
    c.line([k.m(TABLE[0] + 20, TABLE[2] + 14), k.m(TABLE[0] + 20, FLOOR)], L, k.w(6))
    c.line([k.m(TABLE[1] - 20, TABLE[2] + 14), k.m(TABLE[1] - 20, FLOOR)], L, k.w(6))
    # phone (single instance)
    pa = st.get('phone_at')
    pos = {'night': PHONE_NIGHT, 'held': PHONE_HELD, 'shelf': PHONE_SHELF}.get(pa, pa if isinstance(pa, tuple) else None)
    scr = st.get('screen', 'off')
    if pos:
        if scr != 'off':
            glow(c, k, *pos, 200 if pa != 'held' else 240, 0.7, bg)
        phone(c, k, *pos, scr, bg, t, st.get('ring', 0.0))
    # mug (single instance)
    if st.get('mug_at', MUG):
        mx, my = st.get('mug_at', MUG)
        mug(c, k, mx, my, st.get('water', 0.0), st.get('steam', 0.0), t, bg)
    # bed arm (a phone held in bed always has a hand)
    if pa == 'held' and st.get('in_bed', True) and not st.get('hand'):
        st = dict(st, hand=(PHONE_HELD[0] + 22, PHONE_HELD[1] + 30))
    if st.get('hand') and st.get('in_bed', True):
        arm(c, k, st['hand'], mix(INK, PAPER, 0.8))
    # standing figure
    if st.get('fig_x') is not None and not st.get('in_bed', True):
        fig(c, k, st['fig_x'], bg=bg, hand=st.get('fig_hand'), walk=st.get('fig_walk'))
    # close-up hand (enters from the lower right)
    if st.get('cu_hand'):
        hx, hy = st['cu_hand']
        col = mix(INK, PAPER, 0.82)
        d = st.get('cu_from', (140, 150))
        c.line(k.mp([(hx + d[0], hy + d[1]), (hx, hy)]), col, k.w(8))
        c.circle(*k.m(hx, hy), k.w(9), fill=col)
    return k
