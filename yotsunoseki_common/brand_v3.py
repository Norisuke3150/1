"""Channel icon + banner drawn from the OP v3 '4' (same shape and part colours as the OP's finished chair).
python3 brand_v3.py out_dir"""
import os, sys
import cairo
import op_v3
import brand_assets as BA


def chair4(ctx, cx, cy, sc):
    op_v3.CX, op_v3.CY, op_v3.SC = cx, cy, sc
    op_v3.draw_chair(ctx, op_v3.T_FOUR - 1e-4)   # finished 4, still in its four colours, before the flash


def bars(ctx, x0, y, bw, gap, h):
    for i, c in enumerate([BA.C_RYO, BA.C_AKIRA, BA.C_MIHO, BA.C_TAKUYA]):
        BA.draw_round_rect(ctx, x0 + i * (bw + gap), y, bw, h, h / 2)
        ctx.set_source_rgb(*c); ctx.fill()


def icon(path):
    W = H = 800
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    BA.draw_bg_and_glow(ctx, W, H, W / 2, H / 2 - 20, 420)
    chair4(ctx, 434, 352, 1.42)
    bars(ctx, W / 2 - (4 * 76 + 3 * 14) / 2, 640, 76, 14, 12)
    s.write_to_png(path)


def banner(path):
    W, H = 2560, 1440
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    BA.draw_bg_and_glow(ctx, W, H, W / 2, H / 2, 1100)
    chair4(ctx, 808, H / 2 - 18, 0.9)
    tx = 1000
    BA.draw_text(ctx, "4つの席の思考ラボ", tx, H / 2 - 38, 92, BA.SANS_B, BA.TXT_WHITE, tracking=10, align="left")
    BA.draw_text(ctx, "日常の「なぜ？」を、4つの視点と研究データで紐解く", tx + 4, H / 2 + 52, 32, BA.SANS_B, (0.78, 0.84, 0.92),
                 tracking=3, align="left")
    bars(ctx, tx + 4, H / 2 + 104, 160, 18, 10)
    s.write_to_png(path)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    icon(os.path.join(out, "チャンネルアイコン.png")); banner(os.path.join(out, "チャンネルバナー.png"))
    print("ok")
