"""YouTubeチャンネルアイコン（800x800）＆バナー（2560x1440）生成スクリプト
Design proposed by NotebookLM (2026-12-10). Banner title unified to 「4つの席の思考ラボ」 (as in OP/ED).
  python3 brand_assets.py out_dir [--colorful-icon]
"""
import argparse
import math
import os
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SANS_B = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0)
BG_TOP = (0x1b / 255, 0x26 / 255, 0x38 / 255)
BG_BOT = (0x2c / 255, 0x3d / 255, 0x5a / 255)
LINE_DARK = (0.07, 0.09, 0.14)
TXT_WHITE = (0xF8 / 255, 0xFA / 255, 0xFC / 255)
C_RYO = (0x3f / 255, 0x7f / 255, 0xc4 / 255)
C_AKIRA = (0xd9 / 255, 0x60 / 255, 0x3b / 255)
C_MIHO = (0x4f / 255, 0xa3 / 255, 0x7a / 255)
C_TAKUYA = (0xe0 / 255, 0xb1 / 255, 0x3e / 255)


def draw_round_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def draw_poly_part(ctx, pts, fill_rgb, stroke_w=8.0):
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*fill_rgb)
    ctx.fill_preserve()
    ctx.set_source_rgb(*LINE_DARK)
    ctx.set_line_width(stroke_w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.restore()


def draw_chair_logo(ctx, cx, cy, scale, colorful=False):
    """OP/EDと共通の「4の椅子」ロゴ"""
    c_miho = C_MIHO if colorful else TXT_WHITE
    c_akira = C_AKIRA if colorful else TXT_WHITE
    c_ryo = C_RYO if colorful else TXT_WHITE
    c_takuya = C_TAKUYA if colorful else TXT_WHITE
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    draw_round_rect(ctx, 42, -160, 28, 320, 10)
    ctx.set_source_rgb(*c_miho); ctx.fill_preserve()
    ctx.set_source_rgb(*LINE_DARK); ctx.set_line_width(8); ctx.stroke()
    draw_poly_part(ctx, [(-125, 22), (82, 22), (82, 50), (-88, 50), (-102, 160), (-130, 160), (-116, 48)], c_akira)
    draw_round_rect(ctx, 32, -185, 42, 115, 14)
    ctx.set_source_rgb(*c_ryo); ctx.fill_preserve()
    ctx.set_source_rgb(*LINE_DARK); ctx.set_line_width(8); ctx.stroke()
    ctx.arc(53, -155, 6, 0, 2 * math.pi)
    ctx.set_source_rgb(*LINE_DARK); ctx.fill()
    draw_poly_part(ctx, [(42, -125), (62, -110), (-58, 28), (-82, 28)], c_takuya)
    ctx.restore()


def draw_text(ctx, text, x, y, size_px, font_tuple, rgb, tracking=0, align="center"):
    font_path, font_idx = font_tuple
    f = ImageFont.truetype(font_path, size_px, index=font_idx)
    asc, desc = f.getmetrics()
    lh = asc + desc
    lw = sum(f.getlength(c) for c in text) + tracking * max(0, len(text) - 1)
    wmax, htot = int(lw + 16), int(lh + 16)
    img = Image.new("RGBA", (wmax, htot), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = tuple(int(c * 255) for c in rgb) + (255,)
    tx, ty = 8.0, 8.0
    for c in text:
        d.text((tx, ty), c, font=f, fill=fill)
        tx += f.getlength(c) + tracking
    a = np.asarray(img, dtype=np.uint16)
    al = a[..., 3:4]
    pre = ((a[..., :3] * al + 127) // 255)[..., ::-1]
    bgra = np.ascontiguousarray(np.concatenate([pre, al], 2).astype(np.uint8))
    s = cairo.ImageSurface.create_for_data(
        memoryview(bgra), cairo.FORMAT_ARGB32, wmax, htot,
        cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, wmax))
    ctx.save()
    ox = x - wmax / 2 if align == "center" else (x - 8 if align == "left" else x - wmax + 8)
    ctx.set_source_surface(s, ox, y - htot / 2)
    ctx.paint()
    ctx.restore()


def draw_bg_and_glow(ctx, w, h, gx, gy, gr):
    bg = cairo.LinearGradient(0, 0, 0, h)
    bg.add_color_stop_rgb(0, *BG_TOP)
    bg.add_color_stop_rgb(1, *BG_BOT)
    ctx.set_source(bg); ctx.rectangle(0, 0, w, h); ctx.fill()
    glow = cairo.RadialGradient(gx, gy, 20, gx, gy, gr)
    glow.add_color_stop_rgba(0, 0.28, 0.38, 0.55, 0.40)
    glow.add_color_stop_rgba(1, 0.10, 0.15, 0.22, 0.0)
    ctx.set_source(glow); ctx.rectangle(0, 0, w, h); ctx.fill()


def make_icon(out_path, colorful=False):
    W, H = 800, 800
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    draw_bg_and_glow(ctx, W, H, W / 2, H / 2 - 20, 420)
    draw_chair_logo(ctx, W / 2 + 12, H / 2 - 22, 1.35, colorful=colorful)
    colors = [C_RYO, C_AKIRA, C_MIHO, C_TAKUYA]
    bar_w, gap = 76, 14
    start_x = W / 2 - (len(colors) * bar_w + (len(colors) - 1) * gap) / 2
    for i, c in enumerate(colors):
        draw_round_rect(ctx, start_x + i * (bar_w + gap), 638, bar_w, 12, 6)
        ctx.set_source_rgb(*c); ctx.fill()
    surf.flush(); surf.write_to_png(out_path)
    print(f"Icon saved -> {out_path}")


def make_banner(out_path):
    W, H = 2560, 1440   # safe area: centre 1546x423
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    draw_bg_and_glow(ctx, W, H, W / 2, H / 2, 1100)
    ctx.save(); ctx.set_source_rgba(1, 1, 1, 0.04); ctx.set_line_width(2)
    for y_line in (360, 1080):
        ctx.move_to(0, y_line); ctx.line_to(W, y_line); ctx.stroke()
    ctx.restore()
    draw_chair_logo(ctx, 790, H / 2 - 6, 0.86, colorful=True)
    title_x = 975
    draw_text(ctx, "4つの席の思考ラボ", title_x, H / 2 - 38, 92, SANS_B, TXT_WHITE, tracking=10, align="left")
    draw_text(ctx, "日常の「なぜ？」を、4つの視点と研究データで紐解く", title_x + 4, H / 2 + 52, 32, SANS_B,
              (0.78, 0.84, 0.92), tracking=3, align="left")
    colors = [C_RYO, C_AKIRA, C_MIHO, C_TAKUYA]
    bar_w, gap = 160, 18
    for i, c in enumerate(colors):
        draw_round_rect(ctx, title_x + 4 + i * (bar_w + gap), H / 2 + 104, bar_w, 10, 5)
        ctx.set_source_rgb(*c); ctx.fill()
    surf.flush(); surf.write_to_png(out_path)
    print(f"Banner saved -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--colorful-icon", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    make_icon(os.path.join(a.out_dir, "channel_icon.png"), colorful=a.colorful_icon)
    make_banner(os.path.join(a.out_dir, "channel_banner.png"))


if __name__ == "__main__":
    main()
