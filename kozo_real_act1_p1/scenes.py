"""本編のカット表。時刻はすべて V(元WAVの秒)"""
import pymupdf
from lib import *
ASSETS = {}
@lru_cache(None)
def photo(n):
    p = f"{ASSETS['img']}/{n:02d}.jpg"
    return {
        1: lambda: Photo(p, size=3840, sat=0, gamma=.92, con=.32),
        2: lambda: Photo(p, (.5, .52, .40, .34), size=3400),
        3: lambda: Photo(p, (.5, .5, .42, .42), size=3400, gamma=.88),
        4: lambda: Photo(p, (.5, .5, .42, .46), size=3400, gamma=.85),
        5: lambda: Photo(p, (.62, .42, .50, .46), size=3400, gamma=.92),
        6: lambda: Photo(p, (.5, .42, .48, .46), size=2700, gamma=1.08),
        7: lambda: Photo(p, (.5, .40, .48, .46), size=2700, gamma=1.08),
        8: lambda: Photo(p, (.5, .5, .46, .42), size=2700),
        9: lambda: Photo(p, (.5, .42, .46, .42), size=3400),
        10: lambda: Photo(p, (.45, .5, .48, .48), size=2700, gamma=1.08),
    }[n]()
# (開始, 終了, 写真, カメラ始点(中心x,中心y,幅), 終点)
PHOTO_CUTS = [
    (0.0,   12.25, 1, (.50, .50, 1.00), (.50, .47, .90)),
    (12.25, 15.0,  1, (.47, .70, .56), (.51, .73, .50)),      # 1954年: 基礎工事に集まる人々
    (15.0,  22.35, 2, (.50, .56, .74), (.50, .54, .98)),
    (22.35, 25.1,  4, (.50, .50, .98), (.50, .46, .80)),
    (25.1,  26.75, 5, (.62, .42, .90), (.65, .39, .82)),
    (26.75, 28.1,  6, (.50, .45, .95), (.50, .44, .88)),
    (28.1,  31.4,  7, (.47, .41, .94), (.52, .39, .82)),
    (31.4,  35.25, 4, (.30, .45, .58), (.52, .44, .52)),      # 規格化された反復 (回廊の寄り)
    (35.25, 40.4,  2, (.36, .50, .46), (.62, .50, .48)),
    (69.82, 73.0,  8, (.46, .50, .86), (.54, .50, .76)),
    (73.0,  76.2,  9, (.52, .42, .86), (.50, .43, .98)),
    (76.2,  78.65, 3, (.50, .50, .96), (.50, .53, .80)),
    (78.65, 81.8,  10, (.46, .50, .98), (.43, .47, .86)),
    (81.8,  84.25, 8, (.36, .54, .66), (.48, .54, .66)),
    (84.25, 87.85, 3, (.50, .62, .46), (.50, .60, .60)),
    (87.85, 92.35, 10, (.30, .72, .64), (.48, .70, .70)),
    (92.35, 99.0,  2, (.50, .55, .58), (.50, .50, 1.0)),
]
# (開始, 終了, 行, 大きさ)  左下・控えめな白明朝
CAPS = [
    (1.4, 5.2, '奈良盆地　天理市', 46), (12.45, 14.9, '1954年', 60), (15.2, 21.9, '68棟の建物で、街を囲む計画。', 46),
    (25.45, 26.7, '天理大学', 44), (26.85, 28.05, '天理参考館', 44), (28.4, 31.3, '1,000床超', 44),
    (36.1, 39.9, '完成の期限は、決められていない。', 46),
    (70.0, 72.9, '枠の中には、今も。', 46), (73.2, 76.1, '約17％　民間地と商店街', 46), (76.4, 78.55, '立ち退きを強制しない教団', 46),
    (78.9, 81.7, '政教分離で関与できない市役所', 46), (81.95, 84.15, '暮らし続ける住民', 46),
    (84.45, 87.7, '誰も間違っていない。悪役もいない。', 46), (88.05, 92.2, '全員が、合理的に動いている。', 46),
]
# ---- 1954年航空写真に重ねる872mの正方形 (写真の区画の向きに沿わせた模式線。測量位置ではない) ----
QUAD = [(.470, .100), (.885, .445), (.500, .850), (.090, .455)]
def overlay(fr, M, ph, t):
    a = 1 - sm(t, V(11.75), V(12.2)); p = sm(t, V(5.3), V(8.3))
    if p <= 0 or a <= 0: return
    pts = [tuple(M @ np.array([x * ph.w, y * ph.h, 1])) for x, y in QUAD]
    polyline(fr, pts, p, a * .95, 2.4)
    b = a * sm(t, V(5.75), V(6.5))
    put(fr, '一辺 872m', 120, 868, 64, b, track=.02)
    put(fr, '東京ドーム16個分', 124, 962, 34, a * sm(t, V(8.55), V(9.3)), weight='Medium')
    put(fr, '線は規模を示す模式図', 1800, 975, 25, b * .8, 'r', weight='Medium')
# ---- 都市計画マスタープランの実物紙面 ----
PG = 220 / 72
@lru_cache(None)
def page(n):
    d = pymupdf.open(ASSETS['pdf']); x = d[n - 1].get_pixmap(dpi=220)
    im = np.frombuffer(x.samples, np.uint8).reshape(x.h, x.w, x.n)[:, :, :3][:, :, ::-1]
    im = (im.astype(np.float32) * np.array([.93, .965, .98], np.float32)).astype(np.uint8)       # 紙の色
    lines = [l['bbox'] for b in d[n - 1].get_text('dict')['blocks'] if b['type'] == 0 for l in b['lines'] if l['bbox'][2] - l['bbox'][0] > 60]
    return im, sorted((np.array(b) * PG for b in lines), key=lambda b: b[1])
SX = .645   # 紙は画面右寄り、左の余白にテロップ
DESK = (np.array([70, 74, 78], np.float32) * (1.25 - .55 * np.clip(((xx / W - .4) ** 2 + (yy / H - .35) ** 2) / .6, 0, 1))[..., None])
def sheet(fr, n, cx, cy, z, rot, hl=None, focus=None):
    """ページn の点(cx,cy)[割合]を画面中央に。z=紙幅/画面幅。hl=0-1で行を順に走るマーカー"""
    im, lines = page(n); h, w = im.shape[:2]; k = z * W / w; c, s = k * np.cos(rot), k * np.sin(rot)
    M = np.array([[c, -s, 0], [s, c, 0]], np.float32); M[:, 2] = np.array([W * SX, H / 2]) - M[:, :2] @ np.array([cx * w, cy * h])
    m = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (480, 270)), (0, 0), 9), (W, H))
    fr *= 1 - np.roll(sh, (14, 8), (0, 1)).astype(np.float32)[..., None] / 255 * .55
    src = im if k > .75 else cv2.GaussianBlur(im, (0, 0), .45 / k)
    p = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
    if hl is not None:
        vis = [b for b in lines if 0 < (M @ np.array([b[0], b[1], 1]))[1] < H - 30]
        g = np.zeros((H, W), np.uint8); pos = hl * (len(vis) + 1.5)
        for i, b in enumerate(vis):
            q = min(1, max(0, pos - i)); fade = 1 - min(1, max(0, (pos - i - 1.2) / 3))
            if q <= 0 or fade <= 0: continue
            x0, y0, x1, y1 = b[0] - 6, b[1] - 1, b[0] + (b[2] - b[0]) * q + 6, b[3] + 1
            P = np.array([M @ np.array([x, y, 1]) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
            cv2.fillConvexPoly(g, (P * 16).astype(np.int32), int(255 * fade), cv2.LINE_AA, 4)
        g = g.astype(np.float32)[..., None] / 255; p *= 1 - g * np.array([.50, .13, .02], np.float32)
    if focus:                                                       # 上下を浅くぼかす
        d = np.clip((np.abs(yy / H - focus[0]) - focus[1]) / .28, 0, 1)[..., None]
        p += (cv2.GaussianBlur(p, (0, 0), 6) - p) * d
    a = m.astype(np.float32)[..., None] / 255; fr *= 1 - a; fr += p * a
def doc(t):
    fr = DESK.copy(); T = [V(56.55), V(60.75), V(63.95), V(65.45), V(66.6), V(67.75)]
    f = lambda a, b: sm(t, a, b) * .35 + min(1, max(0, (t - a) / (b - a))) * .65
    if t < T[1]:   # 表紙
        p = f(T[0], T[1]); sheet(fr, 1, .5, .30 + .03 * p, .60 + .06 * p, -.022 + .008 * p)
    elif t < T[2]: # 表紙 → 目次 → 概況 → 22頁 を縦に送る
        seq = [1, 3, 11, 22]; u = sm(t, T[1], T[2] - .35) * 3 + .30; gap = 1.03
        for i, n in enumerate(seq):
            if abs(i * gap - (u - .3) * gap) < 1.6: sheet(fr, n, .5, .33 - .095 * (u - .3) / 3 - (i - (u - .3)) * gap, .66, -.014)
    else:          # 検索: 天理教の施設に触れているページを順に走査
        i = 0 if t < T[3] else 1 if t < T[4] else 2; a, b = T[2 + i], T[3 + i]; p = f(a, b)
        n, cy, z = ((22, .235, .66), (73, .37, .66), (95, .38, .66))[i]
        sheet(fr, n, .5, cy + .02 * p, z + .05 * p, (-.014, .010, -.008)[i], hl=(t - a) / (b - a) * 1.02, focus=(.46, .34))
    fr *= VIG
    if t < T[1]:
        c = win(t, T[0] + .5, T[1], .6, .3); put(fr, '天理市都市計画', 90, 440, 40, c); put(fr, 'マスタープラン（第2次）', 90, 500, 40, c); put(fr, '平成25年4月　天理市', 92, 580, 28, c, weight='Medium')
    elif t > T[2] - .25:
        c = sm(t, T[2] - .25, T[2] + .15); put(fr, '「おやさとやかた」', 70, 440, 46, c); put(fr, 'を、探す。', 90, 508, 46, c); put(fr, '全106ページ', 92, 590, 28, c, weight='Medium')
    return fr
def frame(i):
    t = i / FPS; black = np.zeros((H, W, 3), np.float32)
    if t >= SPEECH_END:   # 無音3秒: 写真の残り→暗転→ロゴ
        put(black, '構造PRESS', W // 2, 478, 84, sm(t, SPEECH_END + .75, SPEECH_END + 1.75), 'c', track=.16, shadow=False); return black
    Z = (V(67.75), V(67.75) + 2.0)
    if Z[0] <= t < Z[1]:
        put(black, '出現回数、0回。', W // 2, 470, 96, sm(t, Z[0], Z[0] + .12), 'c', track=.06, shadow=False); return black
    def base(tt, t=t):
        for a, b, n, c0, c1 in PHOTO_CUTS:
            if V(a) <= tt < V(b) or (a == 69.82 and Z[1] <= tt < V(b)):
                ph = photo(n); s = V(a); fr, M = ph.draw(c0, c1, min(1, (t - s) / (V(b) - s)), .85 * (1 - sm(t, s, s + .45)) if s else 1 - sm(t, 0, 1.2))
                if n == 1 and a == 0: overlay(fr, M, ph, t)
                return fr
        return viz(t) if tt < V(56.55) else doc(t)
    fr = base(t)
    for a, b, *_ in PHOTO_CUTS[1:]:                                 # 写真同士は短いディゾルブ
        d = t - V(a)
        if 0 <= d < .3 and a not in (69.82,): fr = base(V(a) - 1e-3) * (1 - sm(d, 0, .3)) + fr * sm(d, 0, .3); break
    else:
        for a in (40.4, 56.55):
            d = t - V(a)
            if 0 <= d < .35: fr = base(V(a) - 1e-3) * (1 - sm(d, 0, .35)) + fr * sm(d, 0, .35)
    for a, b, s, z in CAPS:
        c = win(t, V(a), V(b), .45, .3)
        if c > 0: fade_low(fr, .66 * c); put(fr, s, 120, 990 - int(z * 1.45), z, c, track=.03)
    if t < .6: fr *= sm(t, 0, .6)
    fr *= 1 - sm(t, SPEECH_END - .75, SPEECH_END - .03)
    return fr
