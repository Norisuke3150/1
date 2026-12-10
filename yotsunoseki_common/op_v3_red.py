"""OP v3 red — same build-up as op_v3 on navy; when the chair becomes a 4 (the ツン・ポーン), the background flips from
navy to the channel red in a circle wipe from the 4, and the 4 settles in the icon's cream instead of white.
python3 op_v3_red.py OUT.mp4 [--scale 2.0] [--still 90,98,110,150 OUTDIR] [--crf 10]"""
import argparse, math, os, subprocess
import cairo
import op_v3 as O
from op_v2 import FPS, N, BW, BH, BG_TOP, BG_BOT, C_RYO, C_MIHO, C_TAKUYA, lin, ease_out, draw_text, draw_round_rect

CREAM = (0xf8 / 255, 0xf0 / 255, 0xdf / 255)
RED_C = (0xcc / 255, 0x31 / 255, 0x22 / 255)    # centre
RED_E = (0xa6 / 255, 0x22 / 255, 0x17 / 255)    # edge
O.TXT_WHITE = CREAM                              # the 4 (and its ring) settle in cream
FLIP = (O.T_FOUR - 0.02, O.T_FOUR + 0.42)
FX, FY = O.CX - 10, O.CY - 20


def bg_navy(ctx):
    bg = cairo.LinearGradient(0, 0, 0, BH)
    bg.add_color_stop_rgb(0, *BG_TOP); bg.add_color_stop_rgb(1, *BG_BOT)
    ctx.set_source(bg); ctx.rectangle(0, 0, BW, BH); ctx.fill()
    g = cairo.RadialGradient(960, 440, 40, 960, 440, 680)
    g.add_color_stop_rgba(0, 0.28, 0.38, 0.55, 0.35); g.add_color_stop_rgba(1, 0.10, 0.15, 0.22, 0.0)
    ctx.set_source(g); ctx.rectangle(0, 0, BW, BH); ctx.fill()


def bg_red(ctx):
    g = cairo.RadialGradient(FX, FY + 40, 60, FX, FY + 40, 1250)
    g.add_color_stop_rgb(0, *RED_C); g.add_color_stop_rgb(1, *RED_E)
    ctx.set_source(g); ctx.rectangle(0, 0, BW, BH); ctx.fill()


def frame(ctx, rs, f):
    t = f / FPS
    bg_navy(ctx)
    k = lin(t, *FLIP)
    if k > 0:
        r = 2300 * ease_out(k) ** 1.15
        ctx.save(); ctx.arc(FX, FY, r, 0, 2 * math.pi); ctx.clip(); bg_red(ctx); ctx.restore()
        if k < 1:   # bright rim on the wipe front ("ピキーン")
            ctx.arc(FX, FY, r, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 0.93, 0.85, 0.75 * (1 - k)); ctx.set_line_width(14 * (1 - k) + 2); ctx.stroke()
    O.draw_chair(ctx, t)
    kt = ease_out(lin(t, *O.T_TITLE))
    if kt > 0:
        O.draw_text(ctx, rs, "4つの席の思考ラボ", 960, 760 + (1 - kt) * 16, 60, CREAM, alpha=kt, tracking=8)
    kb = ease_out(lin(t, *O.T_BARS))
    if kb > 0:
        colors = [C_RYO, CREAM, C_MIHO, C_TAKUYA]     # Akira's orange disappears on red -> cream, as on the banner
        x0 = 960 - (len(colors) * 120 - 10) / 2
        for i, c in enumerate(colors):
            draw_round_rect(ctx, x0 + i * 120, 818, 110 * kb, 8, 4)
            ctx.set_source_rgba(*c, kb); ctx.fill()
    dark = max(1 - lin(t, 0.0, 0.25), lin(t, 7.65, 8.00))
    if dark > 0:
        ctx.set_source_rgba(0, 0, 0, min(1.0, dark)); ctx.rectangle(0, 0, BW, BH); ctx.fill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--still", default=""); ap.add_argument("--crf", default="10")
    a = ap.parse_args()
    rs = a.scale; W, H = int(BW * rs), int(BH * rs)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST); ctx.scale(rs, rs)
    if a.still:
        os.makedirs(a.out, exist_ok=True)
        for f in [int(x) for x in a.still.split(",")]:
            frame(ctx, rs, f); surf.flush(); surf.write_to_png(os.path.join(a.out, f"opred_{f:03d}.png"))
        return
    wav = a.out.rsplit(".", 1)[0] + ".wav"
    O.write_wav(wav, O.master(O.op_audio()), O.SR)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", a.crf,
                            "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "24000", "-ac", "1",
                            "-t", f"{N / FPS:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for f in range(N):
        frame(ctx, rs, f); surf.flush(); enc.stdin.write(bytes(surf.get_data()))
    enc.stdin.close(); enc.wait()
    print(f"OP v3 red: {N} frames {W}x{H} -> {a.out}")


if __name__ == "__main__":
    main()
