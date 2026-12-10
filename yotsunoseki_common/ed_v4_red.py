"""ED v4 red — pairs with op_v3_red: the ED opens on the channel red with the cream 4-chair, and as the chair comes apart
into drones the background closes back to navy in a circle wipe from the chair. Everything else (drones, hand, press at
11.30 s, audio) is ed_v4 unchanged.  python3 ed_v4_red.py OUT.mp4 [--scale 2.0] [--still 0,90,110,130 OUTDIR]"""
import math
import cairo
import numpy as np
import ed_v4 as E
import op_v3_red as R
from ed_v3 import BW, BH, BG_TOP, BG_BOT, lin, ease, ease_out

E.TXT_WHITE = R.CREAM                      # solid chair in the icon's cream
CXY = tuple(float(v) for v in E.drones(0.0)[0].mean(axis=0))
BACK = (E.T_SPLIT + 0.05, E.T_SPLIT + 0.75)


def bg_navy(ctx):
    bg = cairo.LinearGradient(0, 0, 0, BH)
    bg.add_color_stop_rgb(0, *BG_TOP); bg.add_color_stop_rgb(1, *BG_BOT)
    ctx.set_source(bg); ctx.rectangle(0, 0, BW, BH); ctx.fill()
    g = cairo.RadialGradient(960, 440, 40, 960, 440, 700)
    g.add_color_stop_rgba(0, 0.28, 0.38, 0.55, 0.30); g.add_color_stop_rgba(1, 0.10, 0.15, 0.22, 0.0)
    ctx.set_source(g); ctx.rectangle(0, 0, BW, BH); ctx.fill()


def bg_red(ctx):
    x, y = CXY
    g = cairo.RadialGradient(x, y + 40, 60, x, y + 40, 1250)
    g.add_color_stop_rgb(0, *R.RED_C); g.add_color_stop_rgb(1, *R.RED_E)
    ctx.set_source(g); ctx.rectangle(0, 0, BW, BH); ctx.fill()


def frame(ctx, rs, f):
    t = f / E.FPS
    k = lin(t, *BACK)
    if k <= 0:
        bg_red(ctx)
    else:
        bg_red(ctx)
        r = 2300 * ease_out(k) ** 1.2
        ctx.save(); ctx.arc(*CXY, r, 0, 2 * math.pi); ctx.clip(); bg_navy(ctx); ctx.restore()
    k1 = ease_out(lin(t, 5.0, 5.9))
    if k1 > 0:
        E.draw_text(ctx, rs, "ご視聴ありがとうございました", 960, 92 + (1 - k1) * 14, 46, R.CREAM, alpha=k1, tracking=4)
        E.draw_text(ctx, rs, "4つの席の思考ラボ", 960, 150 + (1 - k1) * 10, 30, E.C_TAKUYA, alpha=k1 * 0.95, tracking=6)
    E.draw_ripples(ctx, f)
    E.E3.draw_button(ctx, rs, t, f)
    E.draw_drones(ctx, t)
    E.draw_sub(ctx, rs, t)
    dark = max(1 - ease(lin(t, 0.0, 0.6)), ease(lin(t, 18.3, 20.8)))
    if dark > 0:
        ctx.set_source_rgba(0, 0, 0, min(1.0, dark)); ctx.rectangle(0, 0, BW, BH); ctx.fill()


E.frame = frame
if __name__ == "__main__":
    E.main()
