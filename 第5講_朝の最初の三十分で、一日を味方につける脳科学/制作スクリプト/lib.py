# -*- coding: utf-8 -*-
"""Drawing library for EP03 (Pillow, 2x supersampling)."""
import math, json
from PIL import Image, ImageDraw, ImageFont

W, H, SS = 1920, 1080, 2
PAPER = (0xF6, 0xF4, 0xEE)
INK = (0x18, 0x33, 0x2E)
TEAL = (0x13, 0x65, 0x5D)
MUST = (0xCF, 0x9B, 0x55)

FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FM = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'     # 明朝 (serif) for the short series line
_fc = {}


def font(size, bold=True):
    """bold: True (gothic bold) / False (gothic regular) / 'serif' (明朝 bold)"""
    k = (int(round(size * SS)), bold)
    if k not in _fc:
        f = FM if bold == 'serif' else (FB if bold else FR)
        _fc[k] = ImageFont.truetype(f, k[0], index=0)
    return _fc[k]


def mix(bg, c, a):
    a = max(0.0, min(1.0, a))
    return tuple(int(round(bg[i] + (c[i] - bg[i]) * a)) for i in range(3))


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# --- animation recorder (state key for frame caching) ---
REC = []
OPS = []


def _rec(name, loc):
    OPS.append((name, tuple((k, v) for k, v in loc.items() if k != 'self' and not callable(v))))


def P(t, t0, dur=0.5):
    v = ease((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)
    v = round(v, 3)
    REC.append(v)
    return v


def L(t, t0, dur):
    """linear progress (no ease)"""
    v = max(0.0, min(1.0, (t - t0) / dur))
    v = round(v, 3)
    REC.append(v)
    return v


def lerp(a, b, p):
    return a + (b - a) * p


def lerpp(p0, p1, p):
    return (lerp(p0[0], p1[0], p), lerp(p0[1], p1[1], p))


class Canvas:
    def __init__(self, dry=False, bg=PAPER):
        self.dry = dry
        self.texts = []  # (bbox in 1080p, string, zone)
        if not dry:
            self.im = Image.new('RGB', (W * SS, H * SS), bg)
            self.d = ImageDraw.Draw(self.im)

    def _p(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def line(self, pts, col, w=4, curve=True):
        if self.dry:
            _rec('line', locals())
            return
        if len(pts) < 2:
            return
        self.d.line(self._p(pts), fill=col, width=max(1, int(round(w * SS))), joint='curve' if curve else None)
        r = w * SS / 2
        for x, y in (pts[0], pts[-1]):
            if w >= 3:
                self.d.ellipse([x * SS - r + 0.5, y * SS - r + 0.5, x * SS + r - 0.5, y * SS + r - 0.5], fill=col)

    def poly(self, pts, fill=None, outline=None, w=4):
        if self.dry:
            _rec('poly', locals())
            return
        self.d.polygon(self._p(pts), fill=fill)
        if outline:
            self.line(list(pts) + [pts[0]], outline, w)

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=4, r=0):
        if self.dry:
            _rec('rect', locals())
            return
        b = [x0 * SS, y0 * SS, x1 * SS, y1 * SS]
        if r > 0:
            self.d.rounded_rectangle(b, radius=r * SS, fill=fill, outline=outline, width=int(w * SS) if outline else 0)
        else:
            self.d.rectangle(b, fill=fill, outline=outline, width=int(w * SS) if outline else 0)

    def circle(self, x, y, r, fill=None, outline=None, w=4):
        if self.dry:
            _rec('circle', locals())
            return
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=fill, outline=outline,
                       width=int(w * SS) if outline else 0)

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, w=4):
        if self.dry:
            _rec('ellipse', locals())
            return
        self.d.ellipse([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill, outline=outline, width=int(w * SS) if outline else 0)

    def arc(self, x, y, r, a0, a1, col, w=4):
        if self.dry:
            _rec('arc', locals())
            return
        self.d.arc([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], a0, a1, fill=col, width=int(w * SS))

    def dashed(self, pts, col, w=4, dash=14, gap=10):
        segs = _resample(pts, 2)
        acc = 0
        cur = []
        on = True
        for i in range(len(segs) - 1):
            a, b = segs[i], segs[i + 1]
            l = math.dist(a, b)
            acc += l
            if on:
                cur.append(a)
            if on and acc >= dash:
                cur.append(b); self.line(cur, col, w, True); cur = []; on = False; acc = 0
            elif not on and acc >= gap:
                on = True; acc = 0
        if on and cur:
            cur.append(segs[-1]); self.line(cur, col, w)

    def arrow(self, pts, col, w=6, head=22, prog=1.0, outline=None):
        if prog <= 0:
            return
        pts = _trim(pts, prog)
        if len(pts) < 2:
            return
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        hx, hy = x1 - math.cos(ang) * head * 0.6, y1 - math.sin(ang) * head * 0.6
        body = pts[:-1] + [(hx, hy)]
        tri = [(x1, y1), (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45)),
               (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))]
        if outline:
            self.line(body, outline, w + 6)
            self.poly(tri, fill=outline, outline=outline, w=6)
        self.line(body, col, w)
        self.poly(tri, fill=col)

    def text(self, x, y, s, size, col, anchor='mm', bold=True, maxw=None, zone='c', a=1.0, bg=PAPER, reg=True):
        size0 = size
        if maxw:
            while size > 12 and font(size, bold).getlength(s) / SS > maxw:
                size -= 1
        f = font(size, bold)
        bb = f.getbbox(s, anchor=anchor)
        box = (x + bb[0] / SS, y + bb[1] / SS, x + bb[2] / SS, y + bb[3] / SS)
        if reg:
            self.texts.append((box, s, zone, size, size0))
        if self.dry:
            _rec('text', dict(x=x, y=y, s=s, size=size, col=col, a=a, bg=bg))
        if not self.dry and a > 0:
            self.d.text((x * SS, y * SS), s, font=f, fill=mix(bg, col, a), anchor=anchor)
        return box

    def textw(self, s, size, bold=True):
        return font(size, bold).getlength(s) / SS

    def paste_mask(self, mask_fn, col):
        """mask_fn(draw, SS) draws on L mask at SS scale"""
        if self.dry:
            _rec('paste_mask', locals())
            return
        m = Image.new('L', self.im.size, 0)
        mask_fn(ImageDraw.Draw(m), SS)
        self.im.paste(col, (0, 0), m)

    def clipped(self, box, fn, bg=INK):
        """run fn(sub) on a full-size sub canvas, paste only box (x0,y0,x1,y1)"""
        sub = Canvas(dry=self.dry, bg=bg)
        fn(sub)
        self.texts += [t for t in sub.texts if box[0] <= t[0][0] and t[0][2] <= box[2] and box[1] <= t[0][1] and t[0][3] <= box[3]]
        if not self.dry:
            b = tuple(int(v * SS) for v in box)
            self.im.paste(sub.im.crop(b), b[:2])

    def final(self):
        return self.im.reduce(SS)


def _resample(pts, step):
    out = [pts[0]]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        n = max(1, int(math.dist(a, b) / step))
        for k in range(1, n + 1):
            out.append(lerpp(a, b, k / n))
    return out


def _trim(pts, prog):
    if prog >= 1:
        return list(pts)
    total = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    goal = total * prog
    out = [pts[0]]
    acc = 0
    for i in range(len(pts) - 1):
        l = math.dist(pts[i], pts[i + 1])
        if acc + l >= goal:
            out.append(lerpp(pts[i], pts[i + 1], (goal - acc) / l if l else 0))
            return out
        acc += l
        out.append(pts[i + 1])
    return out


def bezier(p0, p1, p2, n=30):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def crescent(c, x, y, r, col, dx=0.45, dy=-0.15, rot=0):
    def fn(d, s):
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)
        ix, iy = x + r * dx, y + r * dy
        d.ellipse([(ix - r * 0.9) * s, (iy - r * 0.9) * s, (ix + r * 0.9) * s, (iy + r * 0.9) * s], fill=0)
    c.paste_mask(fn, col)


# ---------------- common frame layout ----------------
HEAD_Y = 74
SUB_Y = 985
SEP_Y = 905


LECTURE = '05 / 100'


def dial_ticks(c, x0, x1, y, col, n=80, major=10, h=7, hm=14, w=1.6):
    """thin instrument-dial ruler (series motif)"""
    c.line([(x0, y), (x1, y)], col, w)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        c.line([(x, y), (x, y - (hm if i % major == 0 else h))], col, w)


def frame_base(c, heading, subtitle, ha=1.0, sa=1.0, lec=True):
    if heading and ha > 0:
        c.text(W / 2, HEAD_Y, heading, 58, INK, 'mm', True, maxw=1480, zone='h', a=ha)
        c.rect(W / 2 - 60, 128, W / 2 + 60, 134, fill=mix(PAPER, MUST, ha))
    if lec:
        c.text(1880, 44, LECTURE, 32, MUST, 'rm', 'serif', zone='h')
    dial_ticks(c, 160, 1760, SEP_Y, mix(PAPER, INK, 0.28))
    if subtitle and sa > 0:
        c.text(W / 2, SUB_Y, subtitle, 50, INK, 'mm', True, maxw=1640, zone='s', a=sa)


def tag(c, x, y, s, col=MUST, size=26, anchor='lm', bg=PAPER, a=1.0, fill=None):
    """bordered label tag; x,y = left-middle"""
    w = c.textw(s, size) + 28
    hh = size * 0.8 + 10
    x0 = x if anchor == 'lm' else x - w / 2
    if fill:
        c.rect(x0, y - hh, x0 + w, y + hh, fill=mix(bg, fill, a), r=8)
    c.rect(x0, y - hh, x0 + w, y + hh, outline=mix(bg, col, a), w=3, r=8)
    c.text(x0 + w / 2, y, s, size, INK if not fill else PAPER, 'mm', True, a=a, bg=bg if not fill else fill)
    return x0 + w


# ---------------- stick figure ----------------
def pose_stand(x, F, k):
    return dict(head=(x, F - 205 * k), neck=(x, F - 178 * k), hip=(x, F - 100 * k),
                lh=(x - 28 * k, F - 100 * k), rh=(x + 28 * k, F - 100 * k),
                lk=(x - 9 * k, F - 50 * k), lf=(x - 16 * k, F), rk=(x + 9 * k, F - 50 * k), rf=(x + 16 * k, F))


def pose_walk(x, F, k, ph):
    p = pose_stand(x, F, k)
    a = math.sin(ph) * 0.42
    hip = p['hip']
    def leg(sign):
        ang = sign * a
        fx = hip[0] + math.sin(ang) * 100 * k
        kx = hip[0] + math.sin(ang) * 50 * k + (6 * k if sign * a > 0 else 0)
        return (kx, F - 50 * k), (fx, F)
    p['lk'], p['lf'] = leg(1)
    p['rk'], p['rf'] = leg(-1)
    sh = p['neck']
    p['lh'] = (sh[0] - math.sin(a) * 60 * k - 8 * k, sh[1] + 76 * k)
    p['rh'] = (sh[0] + math.sin(a) * 60 * k + 8 * k, sh[1] + 76 * k)
    return p


def pose_lerp(a, b, t):
    return {k: lerpp(a[k], b[k], t) for k in a}


def draw_fig(c, p, k, col=INK, w=6, bg=PAPER):
    c.line([p['neck'], p['hip']], col, w)
    c.line([p['neck'], p['lh']], col, w)
    c.line([p['neck'], p['rh']], col, w)
    c.line([p['hip'], p['lk'], p['lf']], col, w)
    c.line([p['hip'], p['rk'], p['rf']], col, w)
    hx, hy = p['head']
    r = 23 * k
    c.circle(hx, hy, r, fill=bg, outline=col, w=w)


def draw_bag(c, x, y, k=1.0, col=INK, bg=PAPER):
    """bag with top-center handle at (x,y)"""
    c.arc(x, y + 8 * k, 11 * k, 180, 360, col, 4 * k)
    c.rect(x - 22 * k, y + 8 * k, x + 22 * k, y + 44 * k, fill=MUST, outline=col, w=4 * k, r=5 * k)
