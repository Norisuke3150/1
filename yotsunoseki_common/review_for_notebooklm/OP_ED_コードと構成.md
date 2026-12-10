# 4つの席の思考ラボ：OP/ED のコードと構成

この文書は、動画を見られないAI（NotebookLM）向けに、OP・EDがどう作られているかを文章とコードで説明したものです。
スクリーンショットは同梱の「OP_ED調査資料.pdf」にあります。

## 1. OP（約8秒）
- ユーザーが別の動画生成AIで作った素材です。**生成用のコードやプロンプトは Claude Code 側にはありません。**
- 素材：910×512、30fps、240フレーム、8.00秒。音量 約 -28.4 LUFS（本編は約 -17.5 LUFS）。
- 内容：黒 → 赤い和紙の背景にクリーム色の切り絵風の椅子 → 椅子が数字の「4」の形になる → 下に明朝体で「4つの席の思考ラボ」 → 背景が少し明るいオレンジ赤へ。
- 本編への入れ方（dock.py）：本編の 01:50 前後（第2話）に挿入。4K（3840×2160）へ lanczos 拡大＋軽いシャープ（unsharp=5:5:0.45）をかけているだけで、絵は変えていません。
  元が910×512なので、4Kの本編と並ぶと少しぼやけて見えます。

## 2. ED（22.3秒）
- 元はユーザーが別のAIで作った動画（同じ赤い紙と椅子ロゴ。910×512）。
- 元の動画は絵の更新が2〜5コマに1回でカクつき、さらに「ボタンが押される絵」「水紋の絵」「クリック音」がずれていました。
- そこで Claude Code が、元動画と同じ要素（赤い紙の質感、椅子ロゴ＝元動画の静止画から輪郭をトレース、文字）を使い、Python（pycairo）で1コマずつ描き直しました（下の ed_v2.py）。4Kで直接描画。
- 音声は元EDの音（BGM＋締めのナレーション）を使い、クリック音だけ 11.30秒へ移動しています。

### 時間ごとの構成
| 時刻 | 画面 | 音 |
|---|---|---|
| 0.0〜0.6秒 | 黒からフェードイン。赤い紙の背景、中央上に椅子ロゴ（「4」の形） | BGM開始 |
| 0.40〜3.00秒 | 字幕「今回の思考は、ここまでです。」 | ナレーション |
| 3.25〜4.05秒 | 「ご視聴ありがとうございました」（明朝・太字）と「4つの席の思考ラボ」がフェードイン | |
| 3.60〜11.10秒 | 字幕「これからも、当たり前だと思っていた毎日の疑問を、データと研究をもとに、ひとつずつ紐解いていきます。」 | ナレーション |
| 6.6〜7.5秒 | 下に「チャンネル登録」ボタン（枠線のみの角丸）がフェードイン | |
| 11.30秒 | ボタンが押される：塗りつぶしの「✓登録済み」に変わり、ばねのように弾む＋光。同じコマで楕円の水紋が3重に広がり始める | クリック音（同じコマ） |
| 12.00〜16.80秒 | 字幕「よろしければ、高評価とチャンネル登録で応援していただけると嬉しいです。」 | ナレーション |
| 17.60〜20.20秒 | 字幕「それでは、また次の動画でお会いしましょう。」 | ナレーション |
| 18.3〜20.8秒 | 黒へフェードアウト | |

## 3. 本編の画風（比較用）
- 濃紺の教室（本棚・壁時計・長机・卓上ランプ）、太い黒の輪郭線のフラットなベクターアニメ。
- 色：背景 #1b2638、壁 #22314a〜#2c3d5a、文字 #F8FAFC。人物の色：リョウ青 #3f7fc4、アキラ赤橙 #d9603b、ミホ緑 #4fa37a、タクヤ黄 #e0b13e。
- 字幕：Noto Sans JP Bold、白文字＋半透明の黒い帯。図解：濃紺パネルに白文字、黄色アクセント。
- OP/EDは赤い和紙・切り絵風・明朝体で、本編とは色・質感・線・フォントがすべて違います。

## 4. ED描画プログラム（ed_v2.py 全文）
```python
"""ED v2 — a simpler, natively rendered ending (user request 2026-12-09: the AI-made ripple footage never looked in sync
with the click; a simpler animation is fine; highest picture quality).

Everything is drawn here at the output resolution (default 3840x2160), frame-exact:
  * red paper background + the chair-4 logo, traced as vector outlines from the approved master (no AI redraw)
  * title / channel name / subtitles on the master's own timings, same wording as the master's built-in voice
  * 11.30 s (frame 339) — ONE moment: the button is pressed (sinks, turns 「✓ 登録済み」), ripple rings start
    spreading from it, and the click + water-swoosh sounds play (audio = master audio with the click moved there,
    see polish_ed.sync_audio)
Length 669 frames (22.30 s), same as the master; closing voice untouched.

python3 ed_v2.py OUT.mp4 [--scale 2] [--frames a:b] [--still t1,t2,... OUTDIR]"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import wave

import cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = os.path.join(HERE, "masters", "四つの席_ED.mp4")
ED_SHA = "31c88c888f3fdfa96696c712ca0c6f9f3b87e54773b1080b4bdb8ac3d7f963e4"
FPS, N, SR = 30, 669, 24000
BW, BH = 1920, 1080                     # design coordinates
K = 1920 / 910                          # master frame -> design coordinates
PRESS_F = 339                           # 11.30 s
SERIF = ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 0)
SERIF_B = ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0)
SANS_B = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0)
CREAM = (0.902, 0.863, 0.765)
CREAM_TXT = (0.96, 0.93, 0.86)
DEEP = (0.55, 0.16, 0.11)

SUBS = [(0.40, 3.00, "今回の思考は、ここまでです。"),
        (3.60, 11.10, "これからも、当たり前だと思っていた毎日の疑問を、\nデータと研究をもとに、ひとつずつ紐解いていきます。"),
        (12.00, 16.80, "よろしければ、\n高評価とチャンネル登録で応援していただけると嬉しいです。"),
        (17.60, 20.20, "それでは、また次の動画でお会いしましょう。")]
BTN_C = (960, 878)
BTN_W, BTN_H = 430, 92


def lin(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def ease(x):
    return x * x * (3 - 2 * x)


def ease_out(x):
    return 1 - (1 - x) ** 3


# ------------------------------------------------------------------ text (Pillow at the true output size)
_tc = {}


def text_surf(text, size_px, font, rgb, stroke=0, stroke_rgb=(0, 0, 0), spacing=None, tracking=0):
    key = (text, size_px, font, rgb, stroke, stroke_rgb, tracking)
    if key in _tc:
        return _tc[key]
    f = ImageFont.truetype(font[0], size_px, index=font[1])
    lines = text.split("\n")
    sp = int(size_px * 0.42) if spacing is None else spacing
    asc, desc = f.getmetrics()
    lh = asc + desc

    def lw(l):
        return sum(f.getlength(c) for c in l) + tracking * max(0, len(l) - 1)
    wmax = int(max(lw(l) for l in lines) + 2 * stroke + 8)
    htot = int(lh * len(lines) + sp * (len(lines) - 1) + 2 * stroke + 8)
    img = Image.new("RGBA", (wmax, htot), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = tuple(int(c * 255) for c in rgb) + (255,)
    sf = tuple(int(c * 255) for c in stroke_rgb) + (255,)
    for i, l in enumerate(lines):
        x = (wmax - lw(l)) / 2
        y = 4 + stroke + i * (lh + sp)
        for c in l:
            d.text((x, y), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf)
            x += f.getlength(c) + tracking
    a = np.asarray(img, dtype=np.uint16)
    al = a[..., 3:4]
    pre = ((a[..., :3] * al + 127) // 255)[..., ::-1]
    bgra = np.ascontiguousarray(np.concatenate([pre, al], 2).astype(np.uint8))
    s = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, wmax, htot,
                                           cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, wmax))
    _tc[key] = (s, bgra)
    return _tc[key]


def draw_text(ctx, rs, text, x, y, size, font, rgb, alpha=1.0, stroke=0, stroke_rgb=(0, 0, 0), tracking=0, spacing=None):
    s, _ = text_surf(text, int(round(size * rs)), font, rgb, int(round(stroke * rs)), stroke_rgb,
                     None if spacing is None else int(spacing * rs), int(round(tracking * rs)))
    if alpha <= 0:
        return
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_surface(s, x * rs - s.get_width() / 2, y * rs - s.get_height() / 2)
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# ------------------------------------------------------------------ static layer: paper + logo + its shadow
def chair_paths():
    p = os.path.join(HERE, "build", "chair4_paths.json")
    if not os.path.exists(p):
        trace_chair(p)
    return json.load(open(p))["paths"]


def trace_chair(out):
    """vector outlines of the chair-4 mark, traced from a still of the approved master (8x supersampled)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "10.0", "-i", MASTER, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(512, 910, 3)
    hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
    cream = (hsv[..., 1] < 90) & (hsv[..., 2] > 170)
    ys, xs = np.nonzero(cream[:240])
    y0, y1, x0, x1 = ys.min() - 6, ys.max() + 6, xs.min() - 6, xs.max() + 6
    S = 8
    up = cv2.resize(f[y0:y1, x0:x1].astype(np.float32), None, fx=S, fy=S, interpolation=cv2.INTER_LANCZOS4)
    uh = cv2.cvtColor(np.clip(up, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(float)
    score = np.clip((uh[..., 2] - 150) / 60, 0, 1) * np.clip((110 - uh[..., 1]) / 50, 0, 1)
    m = (cv2.GaussianBlur(score, (0, 0), 2.5) > 0.5).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    paths = []
    for c in cnts:
        A, P = cv2.contourArea(c), cv2.arcLength(c, True)
        if A <= 200 or (A < 20000 and 4 * math.pi * A / P ** 2 < 0.6):   # drop shading slivers, keep the round hole
            continue
        p = c[:, 0, :].astype(float)
        k = 9
        pad = np.concatenate([p[-k:], p, p[:k]])
        ker = np.ones(2 * k + 1) / (2 * k + 1)
        ps = np.stack([np.convolve(pad[:, 0], ker, "valid"), np.convolve(pad[:, 1], ker, "valid")], 1)
        eps = 5.0 if cv2.contourArea(c) > 20000 else 0.8          # straight edges; small holes keep their round shape
        ps = cv2.approxPolyDP(ps.astype(np.float32).reshape(-1, 1, 2), eps, True)[:, 0, :]
        paths.append([[x / S + x0, y / S + y0] for x, y in ps])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({"paths": paths}, open(out, "w"))


def path_chair(ctx, paths, dx=0, dy=0, rmax=7.0):
    """straight edges with small rounded corners (fillets)."""
    for p in paths:
        pts = [((x * K) + dx, (y * K) + dy) for x, y in p]
        n = len(pts)
        cs = []
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            la, lc = math.dist(a, b), math.dist(b, c)
            r = min(rmax, 0.45 * la, 0.45 * lc)
            p1 = (b[0] + (a[0] - b[0]) * r / la, b[1] + (a[1] - b[1]) * r / la)
            p2 = (b[0] + (c[0] - b[0]) * r / lc, b[1] + (c[1] - b[1]) * r / lc)
            cs.append((p1, b, p2))
        ctx.move_to(*cs[0][2])
        for i in range(1, n + 1):
            p1, b, p2 = cs[i % n]
            ctx.line_to(*p1)
            c1 = (p1[0] + (b[0] - p1[0]) * 2 / 3, p1[1] + (b[1] - p1[1]) * 2 / 3)
            c2 = (p2[0] + (b[0] - p2[0]) * 2 / 3, p2[1] + (b[1] - p2[1]) * 2 / 3)
            ctx.curve_to(*c1, *c2, *p2)
        ctx.close_path()


def static_layer(rs):
    W, H = int(BW * rs), int(BH * rs)
    # paper: warm radial light from above, darker corners, very fine static grain + faint fibres
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = 0.5 * W, 0.18 * H
    r = np.sqrt(((xx - cx) / (1.05 * W)) ** 2 + ((yy - cy) / (0.95 * H)) ** 2)
    stops = [(0.0, (222, 112, 90)), (0.28, (196, 84, 64)), (0.55, (160, 56, 38)), (0.85, (112, 30, 15)), (1.2, (70, 16, 6))]
    img = np.zeros((H, W, 3), np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        m = (r >= a) & (r < b) if b < 1.2 else (r >= a)
        t = np.clip((r - a) / (b - a), 0, 1)[..., None]
        img = np.where(m[..., None], np.array(ca) * (1 - t) + np.array(cb) * t, img)
    rng = np.random.default_rng(4)
    grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8 * rs) * 2.2
    fib = np.zeros((H, W), np.float32)
    for _ in range(int(900 * rs)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        ang, L = rng.uniform(0, math.pi), rng.uniform(8, 26) * rs
        cv2.line(fib, (int(x), int(y)), (int(x + L * math.cos(ang)), int(y + L * math.sin(ang))), rng.uniform(0.4, 1.0),
                 max(1, int(rs)), cv2.LINE_AA)
    fib = cv2.GaussianBlur(fib, (0, 0), 0.6 * rs) * 5.0
    img = np.clip(img + grain[..., None] + fib[..., None] * np.array([1.0, 0.85, 0.7]), 0, 255)
    paths = chair_paths()
    # logo shadow (soft, down-right) and logo
    sh = cairo.ImageSurface(cairo.FORMAT_A8, W, H)
    c = cairo.Context(sh); c.scale(rs, rs); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    path_chair(c, paths, 7, 11); c.fill()
    sh.flush()
    a = np.ndarray((H, sh.get_stride()), np.uint8, sh.get_data())[:, :W].astype(np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 7 * rs) * 0.45
    img = img * (1 - a[..., None]) + np.array([40, 8, 4]) * a[..., None]
    lg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(lg); c.scale(rs, rs); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    path_chair(c, paths)
    g = cairo.LinearGradient(0, 60, 0, 520)
    g.add_color_stop_rgb(0, 0.95, 0.91, 0.82); g.add_color_stop_rgb(1, 0.86, 0.81, 0.70)
    c.set_source(g); c.fill()
    lg.flush()
    la = np.ndarray((H, lg.get_stride() // 4, 4), np.uint8, lg.get_data())[:, :W].astype(np.float32) / 255
    al = la[..., 3:4]
    img = img * (1 - al) + (la[..., 2::-1][..., :3] * 255)          # premultiplied BGRA -> RGB
    out = np.empty((H, W, 4), np.uint8)
    out[..., :3] = np.clip(img[..., ::-1] + 0.5, 0, 255)
    out[..., 3] = 255
    surf = cairo.ImageSurface.create_for_data(memoryview(out), cairo.FORMAT_ARGB32, W, H,
                                              cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, W))
    return surf, out


# ------------------------------------------------------------------ button + ripple
def pill(ctx, cx, cy, w, h):
    r = h / 2
    ctx.new_path()
    ctx.arc(cx - w / 2 + r, cy, r, math.pi / 2, 3 * math.pi / 2)
    ctx.arc(cx + w / 2 - r, cy, r, -math.pi / 2, math.pi / 2)
    ctx.close_path()


def draw_button(ctx, rs, t, f):
    k_in = ease_out(lin(t, 6.6, 7.5))
    if k_in <= 0:
        return
    cx, cy = BTN_C
    cy += (1 - k_in) * 18
    pressed = f >= PRESS_F
    ft = (f - PRESS_F) / FPS
    # press: sink to 0.92 on the press frame, spring back with a small overshoot
    if pressed:
        sc = 1 + (-0.08 * math.exp(-ft * 9) * math.cos(ft * 26)) if ft < 0.8 else 1.0
    else:
        sc = 1.0
    w, h = BTN_W * sc, BTN_H * sc
    ctx.save()
    if pressed:
        # soft glow right at the press
        gk = math.exp(-ft * 3.2)
        rg = cairo.RadialGradient(cx, cy, 10, cx, cy, 340)
        rg.add_color_stop_rgba(0, 1.0, 0.93, 0.82, 0.38 * gk); rg.add_color_stop_rgba(1, 1.0, 0.9, 0.8, 0)
        ctx.set_source(rg); ctx.paint()
        # drop shadow under the filled button
        pill(ctx, cx + 3, cy + 7, w, h); ctx.set_source_rgba(0.18, 0.03, 0.01, 0.30 * k_in); ctx.fill()
        pill(ctx, cx, cy, w, h); ctx.set_source_rgb(*CREAM); ctx.fill()
        # check mark: drawn in over 5 frames
        ck = ease_out(min(1.0, (ft + 1 / FPS) / (5 / FPS)))
        x0 = cx - 118 * sc
        p = [(x0 - 18 * sc, cy + 0 * sc), (x0 - 4 * sc, cy + 14 * sc), (x0 + 22 * sc, cy - 16 * sc)]
        ctx.set_line_width(7 * sc); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgb(*DEEP)
        seg1 = math.dist(p[0], p[1]); seg2 = math.dist(p[1], p[2]); L = (seg1 + seg2) * ck
        ctx.move_to(*p[0])
        if L <= seg1:
            u = L / seg1; ctx.line_to(p[0][0] + (p[1][0] - p[0][0]) * u, p[0][1] + (p[1][1] - p[0][1]) * u)
        else:
            ctx.line_to(*p[1]); u = (L - seg1) / seg2
            ctx.line_to(p[1][0] + (p[2][0] - p[1][0]) * u, p[1][1] + (p[2][1] - p[1][1]) * u)
        ctx.stroke()
        draw_text(ctx, rs, "登録済み", cx + 22 * sc, cy, 44 * sc, SANS_B, DEEP, tracking=3 * sc)
    else:
        pill(ctx, cx, cy, w, h)
        ctx.set_source_rgba(0.25, 0.05, 0.02, 0.18 * k_in); ctx.fill_preserve()
        ctx.set_source_rgba(*CREAM, 0.95 * k_in); ctx.set_line_width(4); ctx.stroke()
        draw_text(ctx, rs, "チャンネル登録", cx, cy, 42, SANS_B, CREAM_TXT, alpha=k_in, tracking=3)
    ctx.restore()


def draw_ripples(ctx, f):
    """concentric rings spreading from the button, all starting on the press frame."""
    if f < PRESS_F:
        return
    ft = (f - PRESS_F) / FPS
    cx, cy = BTN_C
    for i, d in enumerate((0.0, 0.20, 0.42)):
        u = (ft - d) / 1.9
        if u < 0 or u > 1:
            continue
        e = ease_out(u)
        rx = BTN_W / 2 + 40 + e * (880 - 140 * i)
        ry = BTN_H / 2 + 20 + e * (430 - 70 * i)
        a = (1 - u) ** 1.6 * (0.62 - 0.14 * i)
        ctx.save()
        ctx.translate(cx, cy); ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_line_width(5.5 * (1 - 0.6 * u))
        ctx.set_source_rgba(1.0, 0.92, 0.82, a); ctx.stroke()


def draw_sub(ctx, rs, t):
    for a, b, text in SUBS:
        if a <= t < b:
            al = min(lin(t, a, a + 0.25), 1 - lin(t, b - 0.25, b))
            draw_text(ctx, rs, text, 960, 1000 if "\n" in text else 1010, 34, SANS_B, (1, 1, 1), alpha=al,
                      stroke=4, stroke_rgb=(0.22, 0.05, 0.03), spacing=10)


def frame(ctx, rs, base, f):
    t = f / FPS
    ctx.save(); ctx.identity_matrix(); ctx.set_source_surface(base, 0, 0); ctx.paint(); ctx.restore()
    # title + channel name
    k1 = ease_out(lin(t, 3.25, 4.05)); k2 = ease_out(lin(t, 3.6, 4.4))
    if k1 > 0:
        draw_text(ctx, rs, "ご視聴ありがとうございました", 960, 574 + (1 - k1) * 14, 50, SERIF_B, CREAM_TXT, alpha=k1,
                  tracking=6)
    if k2 > 0:
        draw_text(ctx, rs, "4つの席の思考ラボ", 960, 642 + (1 - k2) * 10, 32, SERIF, (0.93, 0.86, 0.76), alpha=k2 * 0.95,
                  tracking=8)
    draw_ripples(ctx, f)
    draw_button(ctx, rs, t, f)
    draw_sub(ctx, rs, t)
    # fades from / to black
    dark = 1 - ease(lin(t, 0.0, 0.6)) + ease(lin(t, 18.3, 20.8))
    if dark > 0:
        ctx.save(); ctx.identity_matrix(); ctx.set_source_rgba(0, 0, 0, min(1.0, dark)); ctx.paint(); ctx.restore()


def master_audio():
    import sys
    sys.path.insert(0, HERE)
    from polish_ed import sync_audio
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MASTER, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return sync_audio(np.frombuffer(raw, np.float32).astype(np.float64))[: N * SR // FPS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--still", default="")
    ap.add_argument("--crf", default="8")
    a = ap.parse_args()
    if hashlib.sha256(open(MASTER, "rb").read()).hexdigest() != ED_SHA:
        raise SystemExit("ED master hash mismatch")
    rs = a.scale
    W, H = int(BW * rs), int(BH * rs)
    base, _keep = static_layer(rs)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    ctx.scale(rs, rs)
    if a.still:
        os.makedirs(a.out, exist_ok=True)
        for f in [int(x) for x in a.still.split(",")]:
            frame(ctx, rs, base, f); surf.flush()
            surf.write_to_png(os.path.join(a.out, f"ed_{f:03d}.png"))
        return
    au = master_audio()
    wav = a.out.rsplit(".", 1)[0] + ".wav"
    with wave.open(wav, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
        wv.writeframes((np.clip(au, -1, 1 - 1 / 32768) * 32767).round().astype(np.int16).tobytes())
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
                            "-crf", a.crf, "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                            "-ar", str(SR), "-ac", "1", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for f in range(N):
        frame(ctx, rs, base, f); surf.flush()
        enc.stdin.write(bytes(surf.get_data()))
    enc.stdin.close(); enc.wait()
    print(f"ED v2: {N} frames {W}x{H} -> {a.out}")


if __name__ == "__main__":
    main()

```
