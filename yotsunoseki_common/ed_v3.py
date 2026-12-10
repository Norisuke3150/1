"""ED v3 — 本編画風統一・椅子解体→ボタン組み替え・終了画面カード対応レイアウト（4K）
Design proposed by NotebookLM (2026-12-10); bugs fixed in Claude Code (font index, check-mark path, wav path).
Press / ripple / click stay on one frame (PRESS_F = 339, 11.30 s) as in ed_v2.py.
python3 ed_v3.py OUT_ED.mp4 [--scale 2.0] [--still 30,180,339,350 OUTDIR]
"""
import argparse
import hashlib
import math
import os
import subprocess
import wave
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = os.path.join(HERE, "masters", "四つの席_ED.mp4")
ED_SHA = "31c88c888f3fdfa96696c712ca0c6f9f3b87e54773b1080b4bdb8ac3d7f963e4"

FPS, N, SR = 30, 669, 24000
BW, BH = 1920, 1080
PRESS_F = 339  # 11.30 s

SANS_B = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0)

BG_TOP = (0x1b / 255, 0x26 / 255, 0x38 / 255)
BG_BOT = (0x2c / 255, 0x3d / 255, 0x5a / 255)
PANEL_BG = (0.09, 0.13, 0.21)
LINE_DARK = (0.07, 0.09, 0.14)
TXT_WHITE = (0xF8 / 255, 0xFA / 255, 0xFC / 255)

C_RYO = (0x3f / 255, 0x7f / 255, 0xc4 / 255)
C_AKIRA = (0xd9 / 255, 0x60 / 255, 0x3b / 255)
C_MIHO = (0x4f / 255, 0xa3 / 255, 0x7a / 255)
C_TAKUYA = (0xe0 / 255, 0xb1 / 255, 0x3e / 255)

SUBS = [
    (0.40, 3.00, "今回の思考は、ここまでです。"),
    (3.60, 11.10, "これからも、当たり前だと思っていた毎日の疑問を、\nデータと研究をもとに、ひとつずつ紐解いていきます。"),
    (12.00, 16.80, "よろしければ、\n高評価とチャンネル登録で応援していただけると嬉しいです。"),
    (17.60, 20.20, "それでは、また次の動画でお会いしましょう。"),
]

LEFT_X = 580
BTN_C = (LEFT_X, 740)
BTN_W, BTN_H = 440, 92


def lin(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def ease(x):
    return x * x * (3 - 2 * x)


def ease_out(x):
    return 1 - (1 - x) ** 3


def lerp(a, b, k):
    return a + (b - a) * k


_tc = {}


def text_surf(text, size_px, font, rgb, stroke=0, stroke_rgb=(0, 0, 0), spacing=None, tracking=0):
    key = (text, size_px, font, rgb, stroke, stroke_rgb, spacing, tracking)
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
    s = cairo.ImageSurface.create_for_data(
        memoryview(bgra), cairo.FORMAT_ARGB32, wmax, htot,
        cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, wmax),
    )
    _tc[key] = (s, bgra)
    return _tc[key]


def draw_text(ctx, rs, text, x, y, size, rgb, alpha=1.0, stroke=0, stroke_rgb=(0, 0, 0), tracking=0, spacing=None):
    if alpha <= 0:
        return
    s, _ = text_surf(
        text, int(round(size * rs)), SANS_B, rgb, int(round(stroke * rs)), stroke_rgb,
        None if spacing is None else int(spacing * rs), int(round(tracking * rs)),
    )
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_surface(s, x * rs - s.get_width() / 2, y * rs - s.get_height() / 2)
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def draw_round_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


CHAIR_PARTS = [  # same geometry as op_v2.py: (kind, data, colour)
    ("rect", (42, -160, 28, 320, 10), C_MIHO),                                                       # 縦の柱
    ("poly", [(-125, 22), (82, 22), (82, 50), (-88, 50), (-102, 160), (-130, 160), (-116, 48)], C_AKIRA),  # 座面＋左脚
    ("rect", (32, -185, 42, 115, 14), C_RYO),                                                        # 背もたれ
    ("poly", [(42, -125), (62, -110), (-58, 28), (-82, 28)], C_TAKUYA),                             # 「4」の斜めバー
]
CHAIR_C, CHAIR_S = (LEFT_X, 330), 0.95


def _part_path(ctx, kind, data):
    if kind == "rect":
        draw_round_rect(ctx, *data)
    else:
        ctx.move_to(*data[0])
        for q in data[1:]:
            ctx.line_to(*q)
        ctx.close_path()


def draw_deconstructing_chair(ctx, t):
    """0〜3.25秒：OPと同じ白い「4の椅子」。3.25〜5.2秒で4色のパーツに分かれてボタン位置へ降り、6.6秒までに消える"""
    k_break = ease(lin(t, 3.25, 5.20))
    k_col = ease(lin(t, 3.25, 3.90))
    alpha = 1.0 - ease_out(lin(t, 5.20, 6.60))
    if alpha <= 0:
        return
    targets = [(-60, 410), (140, 390), (-140, 390), (60, 410)]
    rots = [0.15, 0.25, -0.35, -0.45]
    for (kind, data, col), (tx, ty), rot in zip(CHAIR_PARTS, targets, rots):
        c = tuple(w * (1 - k_col) + q * k_col for w, q in zip(TXT_WHITE, col))
        ctx.save()
        ctx.translate(CHAIR_C[0] + tx * k_break, CHAIR_C[1] + ty * k_break)
        ctx.rotate(rot * k_break)
        ctx.scale(lerp(CHAIR_S, 0.45, k_break), lerp(CHAIR_S, 0.45, k_break))
        _part_path(ctx, kind, data)
        ctx.set_source_rgba(*c, alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(*LINE_DARK, alpha)
        ctx.set_line_width(8)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
        if kind == "rect" and col == C_RYO:
            ctx.arc(53, -155, 6, 0, 2 * math.pi)
            ctx.set_source_rgba(*LINE_DARK, alpha)
            ctx.fill()
        ctx.restore()


def pill(ctx, cx, cy, w, h):
    r = h / 2
    ctx.new_path()
    ctx.arc(cx - w / 2 + r, cy, r, math.pi / 2, 3 * math.pi / 2)
    ctx.arc(cx + w / 2 - r, cy, r, -math.pi / 2, math.pi / 2)
    ctx.close_path()


def draw_button(ctx, rs, t, f):
    k_in = ease_out(lin(t, 5.80, 6.80))
    if k_in <= 0:
        return
    cx, cy = BTN_C
    pressed = f >= PRESS_F
    ft = (f - PRESS_F) / FPS
    sc = (1 + (-0.08 * math.exp(-ft * 9) * math.cos(ft * 26)) if ft < 0.8 else 1.0) if pressed else 1.0
    w, h = BTN_W * sc, BTN_H * sc

    ctx.save()
    if pressed:
        gk = math.exp(-ft * 3.2)
        rg = cairo.RadialGradient(cx, cy, 10, cx, cy, 340)
        rg.add_color_stop_rgba(0, *C_TAKUYA, 0.35 * gk)
        rg.add_color_stop_rgba(1, *C_TAKUYA, 0)
        ctx.set_source(rg)
        ctx.paint()

        pill(ctx, cx, cy, w, h)
        ctx.set_source_rgb(*C_TAKUYA)
        ctx.fill_preserve()
        ctx.set_source_rgb(*LINE_DARK)
        ctx.set_line_width(5)
        ctx.stroke()

        # チェックマーク（5フレームで描画）
        ck = ease_out(min(1.0, (ft + 1 / FPS) / (5 / FPS)))
        x0 = cx - 118 * sc
        p = [(x0 - 18 * sc, cy), (x0 - 4 * sc, cy + 14 * sc), (x0 + 22 * sc, cy - 16 * sc)]
        ctx.set_line_width(7 * sc)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgb(*LINE_DARK)
        seg1, seg2 = math.dist(p[0], p[1]), math.dist(p[1], p[2])
        L = (seg1 + seg2) * ck
        ctx.move_to(*p[0])
        if L <= seg1:
            u = L / seg1
            ctx.line_to(p[0][0] + (p[1][0] - p[0][0]) * u, p[0][1] + (p[1][1] - p[0][1]) * u)
        else:
            ctx.line_to(*p[1])
            u = (L - seg1) / seg2
            ctx.line_to(p[1][0] + (p[2][0] - p[1][0]) * u, p[1][1] + (p[2][1] - p[1][1]) * u)
        ctx.stroke()

        draw_text(ctx, rs, "登録済み", cx + 22 * sc, cy, 42 * sc, LINE_DARK, tracking=3 * sc)
    else:
        pill(ctx, cx, cy, w, h)
        ctx.set_source_rgba(*PANEL_BG, 0.85 * k_in)
        ctx.fill_preserve()
        ctx.set_source_rgba(*TXT_WHITE, 0.95 * k_in)
        ctx.set_line_width(4)
        ctx.stroke()
        draw_text(ctx, rs, "チャンネル登録", cx, cy, 40, TXT_WHITE, alpha=k_in, tracking=3)
    ctx.restore()


def draw_ripples(ctx, f):
    if f < PRESS_F:
        return
    ft = (f - PRESS_F) / FPS
    cx, cy = BTN_C
    ctx.save()
    ctx.rectangle(0, 0, 1010, BH)   # keep rings clear of the end-screen panel
    ctx.clip()
    for i, d in enumerate((0.0, 0.20, 0.42)):
        u = (ft - d) / 1.9
        if u < 0 or u > 1:
            continue
        e = ease_out(u)
        rx = BTN_W / 2 + 30 + e * (230 - 40 * i)
        ry = BTN_H / 2 + 16 + e * (120 - 20 * i)
        a = (1 - u) ** 1.6 * (0.65 - 0.14 * i)
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_line_width(5.0 * (1 - 0.6 * u))
        ctx.set_source_rgba(*C_TAKUYA, a)
        ctx.stroke()
    ctx.restore()


def draw_endscreen_panel(ctx, rs, t):
    """右側：YouTube終了画面カード（おすすめ動画）を置くための専用パネル"""
    k = ease_out(lin(t, 1.5, 2.5))
    if k <= 0:
        return
    px, py, pw, ph = 1040, 180, 760, 620
    ctx.save()
    draw_round_rect(ctx, px, py + (1 - k) * 20, pw, ph, 24)
    ctx.set_source_rgba(*PANEL_BG, 0.78 * k)
    ctx.fill_preserve()
    ctx.set_source_rgba(*C_RYO, 0.55 * k)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.restore()
    draw_text(ctx, rs, "NEXT VIDEO", px + pw / 2, py + 46 + (1 - k) * 20, 24, C_TAKUYA, alpha=k, tracking=4)


def draw_sub(ctx, rs, t):
    """本編統一の字幕（半透明の黒い帯＋白ゴシック太字）"""
    for a, b, text in SUBS:
        if a <= t < b:
            al = min(lin(t, a, a + 0.25), 1 - lin(t, b - 0.25, b))
            y_pos = 965 if "\n" in text else 985
            box_w = 1320
            box_h = 128 if "\n" in text else 76
            ctx.save()
            draw_round_rect(ctx, 960 - box_w / 2, y_pos - box_h / 2, box_w, box_h, 18)
            ctx.set_source_rgba(0.05, 0.07, 0.11, 0.78 * al)
            ctx.fill()
            ctx.restore()
            draw_text(ctx, rs, text, 960, y_pos, 34, TXT_WHITE, alpha=al, spacing=12)


def frame(ctx, rs, f):
    t = f / FPS
    bg = cairo.LinearGradient(0, 0, 0, BH)
    bg.add_color_stop_rgb(0, *BG_TOP)
    bg.add_color_stop_rgb(1, *BG_BOT)
    ctx.set_source(bg)
    ctx.rectangle(0, 0, BW, BH)
    ctx.fill()

    draw_endscreen_panel(ctx, rs, t)
    draw_deconstructing_chair(ctx, t)

    k1 = ease_out(lin(t, 4.20, 5.10))
    if k1 > 0:
        draw_text(ctx, rs, "ご視聴ありがとうございました", LEFT_X, 340 + (1 - k1) * 16, 46, TXT_WHITE, alpha=k1, tracking=4)
        draw_text(ctx, rs, "4つの席の思考ラボ", LEFT_X, 415 + (1 - k1) * 12, 30, C_TAKUYA, alpha=k1 * 0.95, tracking=6)

    draw_ripples(ctx, f)
    draw_button(ctx, rs, t, f)
    draw_sub(ctx, rs, t)

    dark = max(1 - ease(lin(t, 0.0, 0.6)), ease(lin(t, 18.3, 20.8)))
    if dark > 0:
        ctx.set_source_rgba(0, 0, 0, min(1.0, dark))
        ctx.rectangle(0, 0, BW, BH)
        ctx.fill()


def master_audio():
    import sys
    sys.path.insert(0, HERE)
    from polish_ed import sync_audio
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", MASTER, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return sync_audio(np.frombuffer(raw, np.float32).astype(np.float64))[: N * SR // FPS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--still", default="")
    ap.add_argument("--crf", default="10")
    a = ap.parse_args()

    rs = a.scale
    W, H = int(BW * rs), int(BH * rs)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    ctx.scale(rs, rs)

    if a.still:
        os.makedirs(a.out, exist_ok=True)
        for f in [int(x) for x in a.still.split(",")]:
            frame(ctx, rs, f)
            surf.flush()
            surf.write_to_png(os.path.join(a.out, f"ed_{f:03d}.png"))
        return

    if hashlib.sha256(open(MASTER, "rb").read()).hexdigest() != ED_SHA:
        raise SystemExit("ED master hash mismatch")

    au = master_audio()
    wav = a.out.rsplit(".", 1)[0] + ".wav"
    with wave.open(wav, "wb") as wv:
        wv.setnchannels(1)
        wv.setsampwidth(2)
        wv.setframerate(SR)
        wv.writeframes((np.clip(au, -1, 1 - 1 / 32768) * 32767).round().astype(np.int16).tobytes())

    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
         "-crf", a.crf, "-tune", "animation", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "1",
         "-movflags", "+faststart", a.out],
        stdin=subprocess.PIPE,
    )
    for f in range(N):
        frame(ctx, rs, f)
        surf.flush()
        enc.stdin.write(bytes(surf.get_data()))
    enc.stdin.close()
    enc.wait()
    print(f"ED v3: {N} frames {W}x{H} -> {a.out}")


if __name__ == "__main__":
    main()
