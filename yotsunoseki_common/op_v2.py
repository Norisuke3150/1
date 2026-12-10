"""OP v2 — 4人のカラーパーツが組み上がって「4の椅子」になる新OP（4K・本編画風統一）
Design proposed by NotebookLM (2026-12-10); bugs fixed in Claude Code (font index, polygon start point).
python3 op_v2.py OUT_OP.mp4 [--scale 2.0] [--audio masters/四つの席_OP.mp4] [--still 30,90,180 OUTDIR]
"""
import argparse
import math
import os
import subprocess
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS, N = 30, 240  # 8.00秒
BW, BH = 1920, 1080
SANS_B = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0)

BG_TOP = (0x1b / 255, 0x26 / 255, 0x38 / 255)      # #1b2638
BG_BOT = (0x2c / 255, 0x3d / 255, 0x5a / 255)      # #2c3d5a
LINE_DARK = (0.07, 0.09, 0.14)
TXT_WHITE = (0xF8 / 255, 0xFA / 255, 0xFC / 255)   # #F8FAFC

C_RYO = (0x3f / 255, 0x7f / 255, 0xc4 / 255)
C_AKIRA = (0xd9 / 255, 0x60 / 255, 0x3b / 255)
C_MIHO = (0x4f / 255, 0xa3 / 255, 0x7a / 255)
C_TAKUYA = (0xe0 / 255, 0xb1 / 255, 0x3e / 255)


def lin(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_back(x):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def mix_rgb(c1, c2, k):
    return tuple(a * (1 - k) + b * k for a, b in zip(c1, c2))


_tc = {}


def text_surf(text, size_px, font, rgb, tracking=0):
    key = (text, size_px, font, rgb, tracking)
    if key in _tc:
        return _tc[key]
    f = ImageFont.truetype(font[0], size_px, index=font[1])
    asc, desc = f.getmetrics()
    lh = asc + desc
    lw = sum(f.getlength(c) for c in text) + tracking * max(0, len(text) - 1)
    wmax, htot = int(lw + 16), int(lh + 16)
    img = Image.new("RGBA", (wmax, htot), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = tuple(int(c * 255) for c in rgb) + (255,)
    x, y = 8.0, 8.0
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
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


def draw_text(ctx, rs, text, x, y, size, rgb, alpha=1.0, tracking=0):
    if alpha <= 0:
        return
    s, _ = text_surf(text, int(round(size * rs)), SANS_B, rgb, int(round(tracking * rs)))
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


def draw_poly_part(ctx, pts, fill_rgb, alpha=1.0, stroke_w=8.0):
    if alpha <= 0:
        return
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*fill_rgb, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*LINE_DARK, alpha)
    ctx.set_line_width(stroke_w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.restore()


def draw_chair_parts(ctx, cx, cy, scale, t):
    """4つのパーツを無から組み上げる（中心基準 cx, cy）"""
    k1 = ease_back(lin(t, 0.35, 1.15))
    k2 = ease_back(lin(t, 0.85, 1.65))
    k3 = ease_back(lin(t, 1.35, 2.15))
    k4 = ease_back(lin(t, 1.95, 2.85))
    k_unify = ease_out(lin(t, 3.30, 4.20))

    def part_transform(dx, dy, ang, k):
        ctx.save()
        ctx.translate(cx + dx * (1 - k), cy + dy * (1 - k))
        ctx.rotate(ang * (1 - k))
        ctx.scale(scale, scale)

    if lin(t, 0.35, 0.55) > 0:          # 1. 縦の柱（緑）
        part_transform(0, -240, 0.0, k1)
        a = lin(t, 0.35, 0.60)
        col = mix_rgb(C_MIHO, TXT_WHITE, k_unify)
        draw_round_rect(ctx, 42, -160, 28, 320, 10)
        ctx.set_source_rgba(*col, a); ctx.fill_preserve()
        ctx.set_source_rgba(*LINE_DARK, a); ctx.set_line_width(8); ctx.stroke()
        ctx.restore()

    if lin(t, 0.85, 1.05) > 0:          # 2. 座面＋左脚（赤橙）
        part_transform(-260, 0, -0.15, k2)
        a = lin(t, 0.85, 1.10)
        col = mix_rgb(C_AKIRA, TXT_WHITE, k_unify)
        pts = [(-125, 22), (82, 22), (82, 50), (-88, 50), (-102, 160), (-130, 160), (-116, 48)]
        draw_poly_part(ctx, pts, col, alpha=a, stroke_w=8)
        ctx.restore()

    if lin(t, 1.35, 1.55) > 0:          # 3. 背もたれ（青）
        part_transform(220, -140, 0.25, k3)
        a = lin(t, 1.35, 1.60)
        col = mix_rgb(C_RYO, TXT_WHITE, k_unify)
        draw_round_rect(ctx, 32, -185, 42, 115, 14)
        ctx.set_source_rgba(*col, a); ctx.fill_preserve()
        ctx.set_source_rgba(*LINE_DARK, a); ctx.set_line_width(8); ctx.stroke()
        ctx.arc(53, -155, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(*LINE_DARK, a); ctx.fill()
        ctx.restore()

    if lin(t, 1.95, 2.15) > 0:          # 4. 斜めバー（「4」の完成・黄）
        part_transform(-180, -180, -0.35, k4)
        a = lin(t, 1.95, 2.20)
        col = mix_rgb(C_TAKUYA, TXT_WHITE, k_unify)
        pts = [(42, -125), (62, -110), (-58, 28), (-82, 28)]
        draw_poly_part(ctx, pts, col, alpha=a, stroke_w=8)
        ctx.restore()


def frame(ctx, rs, f):
    t = f / FPS
    bg = cairo.LinearGradient(0, 0, 0, BH)
    bg.add_color_stop_rgb(0, *BG_TOP)
    bg.add_color_stop_rgb(1, *BG_BOT)
    ctx.set_source(bg)
    ctx.rectangle(0, 0, BW, BH)
    ctx.fill()

    glow = cairo.RadialGradient(960, 440, 40, 960, 440, 680)
    glow.add_color_stop_rgba(0, 0.28, 0.38, 0.55, 0.35)
    glow.add_color_stop_rgba(1, 0.10, 0.15, 0.22, 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, BW, BH)
    ctx.fill()

    draw_chair_parts(ctx, 960, 410, 1.15, t)

    kt = ease_out(lin(t, 3.60, 4.30))
    if kt > 0:
        draw_text(ctx, rs, "4つの席の思考ラボ", 960, 700 + (1 - kt) * 16, 56, TXT_WHITE, alpha=kt, tracking=8)

    kb = ease_out(lin(t, 4.10, 4.70))
    if kb > 0:
        bar_w = 110 * kb
        colors = [C_RYO, C_AKIRA, C_MIHO, C_TAKUYA]
        start_x = 960 - (len(colors) * 120 - 10) / 2
        for i, c in enumerate(colors):
            draw_round_rect(ctx, start_x + i * 120, 756, bar_w, 8, 4)
            ctx.set_source_rgba(*c, kb)
            ctx.fill()

    dark = max(1 - lin(t, 0.0, 0.25), lin(t, 7.65, 8.00))
    if dark > 0:
        ctx.set_source_rgba(0, 0, 0, min(1.0, dark))
        ctx.rectangle(0, 0, BW, BH)
        ctx.fill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--audio", default="", help="元のOP音声を含む動画/音声ファイル（-17.5 LUFSへ正規化）")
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
            surf.write_to_png(os.path.join(a.out, f"op_{f:03d}.png"))
        return

    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if a.audio and os.path.exists(a.audio):
        cmd += ["-i", a.audio, "-map", "0:v", "-map", "1:a",
                "-af", "loudnorm=I=-17.5:TP=-1.5:LRA=11,aresample=24000",
                "-c:a", "aac", "-b:a", "256k", "-ac", "1", "-shortest"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-map", "0:v", "-map", "1:a",
                "-c:a", "aac", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", a.crf,
            "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out]

    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(N):
        frame(ctx, rs, f)
        surf.flush()
        enc.stdin.write(bytes(surf.get_data()))
    enc.stdin.close()
    enc.wait()
    print(f"OP v2: {N} frames {W}x{H} -> {a.out}")


if __name__ == "__main__":
    main()
