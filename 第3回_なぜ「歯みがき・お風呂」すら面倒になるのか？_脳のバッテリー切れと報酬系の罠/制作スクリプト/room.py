# -*- coding: utf-8 -*-
"""Fixed floor plan (玄関・カバン置き場・照明スイッチ・洗面台・浴室・リビング). Local coords 1700 x 610, floor y=560.
Furniture coordinates are constants and never change between parts."""
import math
from lib import *

FL = 560
K = 1.2  # figure scale in local units
BENCH = (240, 370, 470)          # x0,x1,top
BAG_ON_BENCH = (305, 420)        # handle point on bench
SWITCH = (475, 300, 505, 346)    # plate
SWITCH_PT = (490, 323)
SINK_X = (570, 730)
BATH = (800, 970, 170)           # door x0,x1,top
LAMP = (885, 128)
WINDOW = (1070, 150, 1255, 360)
CLOCK = (1430, 190, 52)
SOFA = (1280, 1600)
TABLE = (1615, 1685, 470)
PHONE = (1638, 434, 1660, 470)
SIT_X = 1515
STAND_BENCH_X = 345
STAND_SWITCH_X = 432
DOOR_X = 125


class Room:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def m(self, x, y):
        return (self.ox + x * self.s, self.oy + y * self.s)

    def mp(self, pts):
        return [self.m(*p) for p in pts]

    def mpose(self, p):
        return {k: self.m(*v) for k, v in p.items()}

    def L(self, c, pts, col=INK, w=4):
        c.line(self.mp(pts), col, w * max(self.s, 0.6))

    def R(self, c, x0, y0, x1, y1, fill=None, outline=INK, w=4, r=0):
        a, b = self.m(x0, y0), self.m(x1, y1)
        c.rect(a[0], a[1], b[0], b[1], fill=fill, outline=outline, w=w * max(self.s, 0.6), r=r * self.s)

    def draw(self, c, lamp=0.0, clock_min=23 * 60, phone_glow=0.0, labels='full', clock_hl=0.0):
        s = self.s
        lw = 4
        # shell
        self.L(c, [(0, 0), (1700, 0)], INK, 3)
        self.L(c, [(0, 0), (0, FL)], INK, 4)
        self.L(c, [(1700, 0), (1700, FL)], INK, 4)
        self.L(c, [(0, FL), (1700, FL)], INK, 5)
        for x in (420, 1020):
            self.L(c, [(x, 0), (x, 60)], INK, 4)
        if labels == 'full':
            for x, s_ in ((210, '玄関'), (720, '洗面所・浴室'), (1360, 'リビング')):
                p = self.m(x, 30)
                c.text(p[0], p[1], s_, 24, TEAL, 'mm', True)
        # door
        self.R(c, 50, 170, 200, FL, fill=mix(PAPER, INK, 0.06))
        kx, ky = self.m(178, 375); c.circle(kx, ky, 6 * s, fill=INK)
        # bench
        self.R(c, BENCH[0], BENCH[2], BENCH[1], BENCH[2] + 14, fill=INK)
        self.L(c, [(BENCH[0] + 12, BENCH[2] + 14), (BENCH[0] + 12, FL)], INK, 5)
        self.L(c, [(BENCH[1] - 12, BENCH[2] + 14), (BENCH[1] - 12, FL)], INK, 5)
        # switch plate
        on = lamp > 0.5
        self.R(c, *SWITCH, fill=PAPER, w=3, r=4)
        a = self.m(484, 309 if not on else 322); b = self.m(496, 322 if not on else 337)
        c.rect(a[0], a[1], b[0], b[1], fill=TEAL if on else INK)
        # sink
        self.R(c, 575, 170, 725, 300, fill=mix(PAPER, TEAL, 0.10), w=3, r=6)
        self.L(c, [(600, 200), (640, 240)], mix(PAPER, TEAL, 0.4), 3)
        self.R(c, 545, 392, 755, 406, fill=INK)
        self.R(c, 560, 406, 740, FL, fill=None, w=4)
        self.L(c, [(650, 406), (650, FL)], INK, 3)
        self.L(c, [(640, 392), (640, 368), (664, 368), (664, 378)], INK, 5)
        # cup + toothbrush
        self.R(c, 695, 358, 722, 392, fill=PAPER, w=3, r=3)
        self.L(c, [(705, 362), (690, 318)], INK, 4)
        self.L(c, [(686, 316), (694, 304)], INK, 6)
        # bath door
        glow = lamp
        self.R(c, BATH[0], BATH[2], BATH[1], FL, fill=PAPER)
        self.R(c, 828, 205, 942, 330, fill=mix(mix(PAPER, INK, 0.12), MUST, glow), w=3, r=4)
        hx, hy = self.m(950, 380); c.rect(hx - 4 * s, hy - 14 * s, hx + 4 * s, hy + 14 * s, fill=INK)
        # lamp
        lx, ly = self.m(*LAMP)
        c.rect(lx - 3 * s, ly - 30 * s, lx + 3 * s, ly - 14 * s, fill=INK)
        if glow > 0:
            for i in range(7):
                ang = math.radians(20 + i * 23.3)
                r0, r1 = 34 * s, (34 + 36 * glow) * s
                c.line([(lx + math.cos(ang) * r0, ly + math.sin(ang) * r0),
                        (lx + math.cos(ang) * r1, ly + math.sin(ang) * r1)], MUST, 5 * s)
        c.circle(lx, ly, 22 * s, fill=mix(PAPER, MUST, glow), outline=INK, w=4 * s)
        c.rect(lx - 24 * s, ly - 1 * s, lx + 24 * s, ly + 24 * s, fill=PAPER)
        c.line([(lx - 24 * s, ly), (lx + 24 * s, ly)], INK, 4 * s)
        # window (night)
        self.R(c, *WINDOW, fill=INK, w=4)
        cx, cy = self.m(1205, 215)
        crescent(c, cx, cy, 28 * s, MUST)
        for (x, y) in ((1110, 190), (1150, 300), (1225, 320), (1120, 260)):
            p = self.m(x, y); c.circle(p[0], p[1], 3.5 * s, fill=PAPER)
        self.L(c, [(1162, 150), (1162, 360)], PAPER, 3)
        # clock
        ccx, ccy = self.m(CLOCK[0], CLOCK[1]); r = CLOCK[2] * s
        c.circle(ccx, ccy, r, fill=mix(PAPER, MUST, 0.35 * clock_hl), outline=INK, w=4 * s)
        for i in range(12):
            a_ = math.radians(i * 30)
            c.line([(ccx + math.sin(a_) * r * 0.78, ccy - math.cos(a_) * r * 0.78),
                    (ccx + math.sin(a_) * r * 0.9, ccy - math.cos(a_) * r * 0.9)], INK, 3 * s)
        mm = clock_min % 720
        ah = math.radians(mm / 720 * 360); am = math.radians((clock_min % 60) / 60 * 360)
        c.line([(ccx, ccy), (ccx + math.sin(ah) * r * 0.5, ccy - math.cos(ah) * r * 0.5)], INK, 6 * s)
        c.line([(ccx, ccy), (ccx + math.sin(am) * r * 0.75, ccy - math.cos(am) * r * 0.75)], INK, 4 * s)
        c.circle(ccx, ccy, 5 * s, fill=INK)
        # sofa
        x0, x1 = SOFA
        self.R(c, x0 + 30, 340, x1 - 30, 445, fill=mix(PAPER, TEAL, 0.18), w=4, r=18)
        self.R(c, x0 + 30, 440, x1 - 30, 490, fill=mix(PAPER, TEAL, 0.30), w=4, r=10)
        self.R(c, x0, 395, x0 + 42, 535, fill=mix(PAPER, TEAL, 0.30), w=4, r=14)
        self.R(c, x1 - 42, 395, x1, 535, fill=mix(PAPER, TEAL, 0.30), w=4, r=14)
        self.R(c, x0 + 30, 490, x1 - 30, 535, fill=mix(PAPER, TEAL, 0.30), w=4)
        self.L(c, [(x0 + 50, 535), (x0 + 50, FL)], INK, 6)
        self.L(c, [(x1 - 50, 535), (x1 - 50, FL)], INK, 6)
        # side table + phone (single instance, fixed)
        self.R(c, TABLE[0], TABLE[2], TABLE[1], TABLE[2] + 12, fill=INK)
        self.L(c, [((TABLE[0] + TABLE[1]) / 2, TABLE[2] + 12), ((TABLE[0] + TABLE[1]) / 2, FL)], INK, 5)
        self.R(c, *PHONE, fill=mix(INK, MUST, phone_glow), w=3, r=4)
        if phone_glow > 0:
            px, py = self.m(1649, 425)
            for ang in (-60, -90, -120):
                a_ = math.radians(ang)
                c.line([(px + math.cos(a_) * 12 * s, py + math.sin(a_) * 12 * s),
                        (px + math.cos(a_) * (12 + 18 * phone_glow) * s, py + math.sin(a_) * (12 + 18 * phone_glow) * s)],
                       MUST, 4 * s)
        # labels under floor
        if labels == 'full':
            labs = [(DOOR_X, '玄関ドア'), (305, 'カバン置き場'), (490, '照明スイッチ'), (650, '洗面台'),
                    (885, '浴室'), (1440, 'ソファ'), (1650, 'スマホ')]
            size = 24
        elif labels == 'short':
            labs = [(DOOR_X, '玄関'), (305, 'カバン'), (490, 'スイッチ'), (650, '洗面台'), (885, '浴室'),
                    (1440, 'ソファ'), (1650, 'スマホ')]
            size = 19
        else:
            labs = []
        for x, s_ in labs:
            p = self.m(x, FL)
            c.text(p[0], p[1] + size * 0.5 + 12, s_, size, INK, 'mm', False)

    # figure helpers (local coords)
    def fig(self, c, pose, bag=False):
        p = self.mpose(pose)
        k = K * self.s
        draw_fig(c, p, k, INK, 6 * max(self.s, 0.7))
        if bag:
            hx, hy = p['lh']
            draw_bag(c, hx, hy, k * 0.95)

    def bag_at(self, c, x, y):
        p = self.m(x, y)
        draw_bag(c, p[0], p[1], K * self.s * 0.95)


def pose_sit(x=SIT_X, slump=1.0):
    k = K
    base = dict(head=(x - 6 - 12 * slump, 360 + 22 * slump), neck=(x - 2, 392 + 18 * slump), hip=(x + 4, 470),
                lh=(x - 40, 480), rh=(x + 46, 470), lk=(x - 22, 505), lf=(x - 26, FL),
                rk=(x + 26, 505), rf=(x + 30, FL))
    return base


def pose_phone(x=SIT_X, slump=1.0):
    p = pose_sit(x, slump)
    p['rh'] = (1640, 452)
    return p


def pose_reach(x=STAND_SWITCH_X):
    p = pose_stand(x, FL, K)
    p['rh'] = (SWITCH_PT[0] - 4, SWITCH_PT[1] + 6)
    return p


def walk_pose(x0, x1, p):
    x = lerp(x0, x1, p)
    if p <= 0 or p >= 1:
        return pose_stand(x, FL, K)
    return pose_walk(x, FL, K, (x - x0) / 26.0)
