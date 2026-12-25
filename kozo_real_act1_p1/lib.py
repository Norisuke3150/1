"""描画の共通部品: 写真カメラワーク / グレーディング / 明朝テロップ / 68棟グリッド"""
import cv2, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from timeline import *
cv2.setNumThreads(1)
FONTS = {}
def sm(x, a=0., b=1.):
    t = min(1., max(0., (x - a) / (b - a))) if b != a else float(x >= a); return t * t * (3 - 2 * t)
def win(t, a, b, fi=.5, fo=.4): return sm(t, a, a + fi) * (1 - sm(t, b - fo, b))

# ---- 文字 ----
@lru_cache(None)
def text(s, size, color=(255, 255, 255), weight='SemiBold', track=0., shadow=True):
    f = ImageFont.truetype(f"{FONTS['dir']}/ShipporiMincho-{weight}.ttf", size)
    P = 40; adv = [f.getlength(c) + track * size for c in s]
    w = int(sum(adv) - track * size) + 2 * P; h = int(size * 1.5) + 2 * P
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); x = P
    for c, a in zip(s, adv): d.text((x, P), c, font=f, fill=255); x += a
    m = np.asarray(m).astype(np.float32) / 255
    sh = np.clip(cv2.GaussianBlur(m, (0, 0), 3) * .55 + cv2.GaussianBlur(m, (0, 0), 14) * .75, 0, .8) if shadow else m * 0
    return m, sh, np.array(color[::-1], np.float32), P
def put(fr, s, x, y, size, a=1., anchor='l', **k):
    """fr: float32 BGR。(x,y)=文字の左上。暗い影だけで読ませ、帯や枠は使わない"""
    if a <= 0: return
    m, sh, col, P = text(s, size, **k); h, w = m.shape
    x = int(round(x - P - {'l': 0, 'c': (w - 2 * P) / 2, 'r': w - 2 * P}[anchor])); y = int(round(y - P))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    m, sh = m[y0-y:y1-y, x0-x:x1-x, None] * a, sh[y0-y:y1-y, x0-x:x1-x, None] * a
    r = fr[y0:y1, x0:x1]; r *= 1 - sh; r *= 1 - m; r += m * col

# ---- 写真 ----
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .34 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2 * 1.9) / .7, 0, 1) ** 1.3)[..., None]
def grade(im, sat=.8, lift=0., gamma=1., con=.18, warm=.0):
    f = im.astype(np.float32) / 255
    f = np.clip(f, 0, 1) ** gamma
    g = f @ np.array([.114, .587, .299], np.float32); f = g[..., None] + (f - g[..., None]) * sat
    f = f * (1 - con) + (f * f * (3 - 2 * f)) * con + lift
    g = np.clip(g, 0, 1)[..., None]            # 影を僅かに青、光を僅かに暖色へ
    f += (1 - g) ** 2 * np.array([.022, .004, -.008], np.float32) + g ** 2 * np.array([-.03 - warm, 0, .014 + warm], np.float32)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)
class Photo:
    """focus=(cx,cy,rx,ry) 画像比。楕円の外を緩やかにぼかして被写界深度を作る"""
    def __init__(s, path, focus=None, blur=5., size=2700, crop=None, **g):
        im = cv2.imread(path)
        if crop: h, w = im.shape[:2]; im = im[int(crop[1]*h):int(crop[3]*h), int(crop[0]*w):int(crop[2]*w)]
        h, w = im.shape[:2]; k = size / w
        im = cv2.resize(im, (size, round(h * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4)
        im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -.35, 0)
        im = grade(im, **g); s.h, s.w = im.shape[:2]
        s.soft = cv2.GaussianBlur(im, (0, 0), 11)
        if focus:
            Y, X = np.mgrid[0:s.h, 0:s.w].astype(np.float32); cx, cy, rx, ry = focus
            d = np.sqrt(((X / s.w - cx) / rx) ** 2 + ((Y / s.h - cy) / ry) ** 2)
            m = np.clip((d - 1) / .7, 0, 1); m = (m * m * (3 - 2 * m))[..., None]
            im = (im * (1 - m) + cv2.GaussianBlur(im, (0, 0), blur) * m).astype(np.uint8)
        s.im = im
    def mat(s, cx, cy, sw):
        """画面に写す範囲: 中心(cx,cy)画像比、幅sw画像比。はみ出しは内側へ寄せる"""
        pw = min(s.w * sw, s.w, s.h * W / H); ph = pw * H / W
        x = min(max(cx * s.w, pw / 2), s.w - pw / 2) - pw / 2; y = min(max(cy * s.h, ph / 2), s.h - ph / 2) - ph / 2
        k = W / pw; return np.array([[k, 0, -x * k], [0, k, -y * k]], np.float32)
    def draw(s, a, b, p, defocus=0.):
        p = p * .72 + sm(p) * .28            # ほぼ等速、端だけ柔らかく
        c = [u + (v - u) * p for u, v in zip(a, b)]; M = s.mat(*c)
        f = cv2.warpAffine(s.im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        if defocus > 0: f += (cv2.warpAffine(s.soft, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - f) * defocus
        return f * VIG, M
def fade_low(fr, a=.5):  # 下部のテロップ域を自然に落とす
    fr *= 1 - a * np.clip((yy[..., None] / H - .62) / .38, 0, 1) ** 1.4

# ---- 線 ----
def polyline(fr, pts, prog, a, width=2., color=(255, 255, 255)):
    """閉多角形を prog(0-1) まで描く細い白線。両端は切りっぱなし"""
    pts = np.array(pts, np.float32); P = np.vstack([pts, pts[:1]]); L = np.linalg.norm(np.diff(P, axis=0), axis=1); rem = L.sum() * prog
    m = np.zeros((H, W), np.uint8)
    for i, l in enumerate(L):
        if rem <= 0: break
        q = P[i] + (P[i + 1] - P[i]) * min(1, rem / l); rem -= l
        cv2.line(m, tuple(int(v * 16) for v in P[i]), tuple(int(v * 16) for v in q), 255, max(1, round(width)), cv2.LINE_AA, 4)
    s = cv2.GaussianBlur(m, (0, 0), 5).astype(np.float32)[..., None] / 255 * a * .8; m = m.astype(np.float32)[..., None] / 255 * a
    fr *= 1 - np.clip(s, 0, .55); fr *= 1 - m; fr += m * np.array(color[::-1], np.float32)

# ---- 68棟グリッド (枠線なし) ----
CX, CY, U, CELL = 1290, 540, 47, 35
def cell(side, n):  # nは「中心から外を向いて右が正」
    o = 9 * U; return {'N': (CX + n*U, CY - o), 'E': (CX + o, CY + n*U), 'S': (CX - n*U, CY + o), 'W': (CX - o, CY - n*U)}[side]
RING = [(s, n) for s, r in (('N', range(-8, 9)), ('E', range(-8, 9)), ('S', range(-8, 9)), ('W', range(-8, 9))) for n in r]
assert len(RING) == 68 and len(set(SITES)) == 26 and set(SITES) <= set(RING)
BGV = np.clip((np.array([233, 233, 231], np.float32) * (1 - .17 * np.clip(((xx / W - .56) ** 2 + (yy / H - .48) ** 2) / .5, 0, 1))[..., None]), 0, 255)
INK, RED, SUB = (34, 36, 41), (172, 38, 42), (104, 107, 112)
def sq(fr, x, y, c, a, col):
    if a <= 0: return
    r = c / 2; x0, y0, x1, y1 = x - r, y - r, x + r, y + r
    X0, Y0, X1, Y1 = int(x0) - 1, int(y0) - 1, int(x1) + 2, int(y1) + 2
    gx = np.clip(np.minimum(np.arange(X0, X1) + 1, x1) - np.maximum(np.arange(X0, X1), x0), 0, 1)
    gy = np.clip(np.minimum(np.arange(Y0, Y1) + 1, y1) - np.maximum(np.arange(Y0, Y1), y0), 0, 1)
    m = (gy[:, None] * gx[None])[..., None].astype(np.float32) * a
    R = fr[Y0:Y1, X0:X1]; R *= 1 - m; R += m * np.array(col[::-1], np.float32)
def dots(fr, x, y, a):
    r = CELL / 2 - 2
    for i in range(5):
        k = -r + 2 * r * i / 5
        for px, py in ((x + k, y - r), (x + r, y + k), (x - k, y + r), (x - r, y - k)): sq(fr, px, py, 3.2, a, (132, 135, 139))
def viz(t):
    fr = BGV.copy(); order = {s: i for i, s in enumerate(SITES)}
    t0, lightA, lightB, last, none = V(40.4), V(44.5), V(46.75), V(48.5), V(52.3)
    dash = sm(t, V(47.7), V(48.5))
    for i, c in enumerate(RING):
        x, y = cell(*c); ap = sm(t, t0 + .1 + i / 68 * 1.25, t0 + .4 + i / 68 * 1.25)
        if c in order:
            k = order[c]; tl = lightA + (lightB - lightA) * k / 25; li = sm(t, tl, tl + .3); isl = c == SITES[-1]
            sq(fr, x, y, CELL * (.6 + .4 * ap), ap * (1 - li), (188, 190, 191))
            sq(fr, x, y, CELL * (1 + .12 * np.sin(np.pi * sm(t, tl, tl + .4))), li, INK)
            if isl:
                q = sm(t, last, last + .5); sq(fr, x, y, CELL * (1 + .22 * q), q, RED)
        else:
            sq(fr, x, y, CELL * (.6 + .4 * ap), ap * (1 - dash), (188, 190, 191)); dots(fr, x, y, dash)
    k = dict(shadow=False); X = 150
    a1 = win(t, t0 + .1, V(44.4), .5, .3); a2 = win(t, V(44.6), V(48.4), .4, .35); a3 = win(t, last + .1, V(52.1), .5, .35); a4 = sm(t, none, none + .5)
    put(fr, '計画', X, 400, 44, a1, color=SUB, weight='Medium', **k); put(fr, '68棟', X, 455, 150, a1, color=INK, **k)
    cnt = 1 + int(np.clip((t - lightA) / (lightB - lightA) * 25, 0, 25))
    put(fr, '50年かけて、建ったのは', X, 400, 44, a2, color=SUB, weight='Medium', **k); put(fr, f'{cnt}棟', X, 455, 150, a2, color=INK, **k)
    put(fr, '最後の新棟　南右第2棟', X, 400, 44, a3, color=SUB, weight='Medium', **k); put(fr, '2005年10月', X, 470, 104, a3, color=RED, **k)
    put(fr, 'それから21年間の新棟', X, 400, 44, a4, color=SUB, weight='Medium', **k); put(fr, '0棟', X, 455, 150, a4, color=INK, **k)
    put(fr, '建った棟 26　　　未建設 42', CX, 512, 34, sm(t, V(50.9), V(51.8)), 'c', color=SUB, weight='Medium', **k)
    return fr
