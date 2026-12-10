"""OP v3 — 普通の椅子が足元から組み上がり、背もたれが斜めにスッと上がって「4」になる（その瞬間に「ツン・ポーン」）。
Based on op_v2.py (NotebookLM design). User direction 2026-12-10:
  * 最初は普通の椅子。足元（脚）→座面→背もたれの順に組み上がる
  * 背もたれが斜めにツーっと上がって「4」の斜め線になる
  * 「4」になった瞬間に通知音「ツン・ポーン」
Audio is synthesised here (the old master OP sting was timed to the old animation).
python3 op_v3.py OUT_OP.mp4 [--scale 2.0] [--still 30,90,180 OUTDIR]
"""
import argparse
import math
import os
import subprocess
import wave

import cairo
import numpy as np

from op_v2 import (FPS, N, BW, BH, BG_TOP, BG_BOT, LINE_DARK, TXT_WHITE, C_RYO, C_AKIRA, C_MIHO, C_TAKUYA,
                   lin, ease_out, ease_back, mix_rgb, draw_text, draw_round_rect, draw_poly_part)

SR = 48000
CX, CY, SC = 960, 400, 1.42

# timing (seconds)
T_LEGS = (0.30, 0.95)       # 脚が床から伸びる
T_SEAT = (0.95, 1.40)       # 座面が降りてくる
T_BACK = (1.40, 1.90)       # 背もたれが立ち上がる（普通の椅子が完成）
T_RISE = (2.55, 3.25)       # 背もたれが斜めにツーっと上がる
T_FOUR = T_RISE[1]          # 「4」完成 = ツン
T_POON = T_FOUR + 0.13      # ポーン
T_UNI = (3.25, 3.85)        # 白に統一
T_TITLE = (3.75, 4.45)
T_BARS = (4.25, 4.85)

# backrest: thick bar between bottom B and top T (chair units)
B_CHAIR, T_CHAIR = (56, 14), (56, -150)        # 普通の椅子：座面の右端に立つ背もたれ
B_FOUR, T_FOUR_PT = (-70, 28), (52, -126)     # 「4」の斜め線（左下→柱の上端）


def ease_io(x):
    return x * x * (3 - 2 * x)


def bar(ctx, p0, p1, w, col, a):
    if a <= 0:
        return
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*p0); ctx.line_to(*p1)
    ctx.set_source_rgba(*LINE_DARK, a); ctx.set_line_width(w + 16); ctx.stroke()
    ctx.move_to(*p0); ctx.line_to(*p1)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.stroke()
    ctx.restore()


def draw_chair(ctx, t):
    ku = ease_out(lin(t, *T_UNI))
    ctx.save(); ctx.translate(CX, CY); ctx.scale(SC, SC)
    # floor shadow
    ks = lin(t, T_LEGS[0], T_LEGS[1])
    if ks > 0:
        ctx.save(); ctx.translate(-30, 172); ctx.scale(150, 12)
        ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.22 * ks); ctx.fill()

    # 1. 脚（足元から）：前脚（黄）と後ろ脚＝縦柱の下半分（緑）が床から上へ伸びる
    kl = ease_out(lin(t, *T_LEGS))
    if kl > 0:
        top = 160 - (160 - 36) * kl
        col = mix_rgb(C_TAKUYA, TXT_WHITE, ku)
        draw_poly_part(ctx, [(-130, 160), (-102, 160), (-89, top), (-117, top)], col, alpha=1.0, stroke_w=8)
        # 後ろ脚＋柱：脚の段階では座面まで、背もたれ段階で柱が上端まで伸びる
        kr_ = ease_io(lin(t, *T_RISE))
        post_top = top if kl < 1 else 36 - (36 + 160) * kr_
        col = mix_rgb(C_MIHO, TXT_WHITE, ku)
        draw_round_rect(ctx, 42, post_top, 28, 160 - post_top, 10)
        ctx.set_source_rgb(*col); ctx.fill_preserve()
        ctx.set_source_rgb(*LINE_DARK); ctx.set_line_width(8); ctx.stroke()

    # 2. 座面（赤橙）が上から降りてきて、脚に乗る
    k = lin(t, *T_SEAT)
    if k > 0:
        kk = ease_back(k)
        dy = -120 * (1 - kk)
        col = mix_rgb(C_AKIRA, TXT_WHITE, ku)
        draw_poly_part(ctx, [(-125, 22 + dy), (82, 22 + dy), (82, 50 + dy), (-125, 50 + dy)], col, alpha=min(1, k * 3), stroke_w=8)

    # 3. 背もたれ（青）：座面の右端から立ち上がる → 斜めにツーっと上がって「4」の斜め線になる
    kb = ease_out(lin(t, *T_BACK))
    if kb > 0:
        kr = lin(t, *T_RISE)
        # slow start, quick glide, tiny settle ("ツー…ッ")
        kr = ease_io(kr) if kr < 1 else 1.0
        b = (B_CHAIR[0] + (B_FOUR[0] - B_CHAIR[0]) * kr, B_CHAIR[1] + (B_FOUR[1] - B_CHAIR[1]) * kr)
        tp_chair = (T_CHAIR[0], B_CHAIR[1] + (T_CHAIR[1] - B_CHAIR[1]) * kb)
        tp = (tp_chair[0] + (T_FOUR_PT[0] - tp_chair[0]) * kr, tp_chair[1] + (T_FOUR_PT[1] - tp_chair[1]) * kr)
        w = 30 - 4 * kr
        col = mix_rgb(C_RYO, TXT_WHITE, ku)
        bar(ctx, b, tp, w, col, 1.0)
        # motion streak while it glides
        if 0 < lin(t, *T_RISE) < 1:
            sk = math.sin(math.pi * lin(t, *T_RISE))
            ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(1, 4):
                q = max(0.0, kr - 0.07 * i)
                bb = (B_CHAIR[0] + (B_FOUR[0] - B_CHAIR[0]) * q, B_CHAIR[1] + (B_FOUR[1] - B_CHAIR[1]) * q)
                tt = (tp_chair[0] + (T_FOUR_PT[0] - tp_chair[0]) * q, tp_chair[1] + (T_FOUR_PT[1] - tp_chair[1]) * q)
                ctx.move_to(*bb); ctx.line_to(*tt)
                ctx.set_source_rgba(*C_RYO, 0.16 * sk / i); ctx.set_line_width(w); ctx.stroke()
            ctx.restore()
    ctx.restore()

    # 「4」完成の瞬間：白いリング（ツン）＋柔らかい光（ポーン）
    ft = t - T_FOUR
    if 0 <= ft < 1.2:
        u = ft / 1.2
        r = 120 + 420 * ease_out(u)
        ctx.save(); ctx.arc(CX - 10, CY - 20, r, 0, 2 * math.pi)
        ctx.set_source_rgba(*TXT_WHITE, 0.55 * (1 - u) ** 2); ctx.set_line_width(6 * (1 - u) + 1); ctx.stroke(); ctx.restore()
        g = cairo.RadialGradient(CX, CY - 20, 10, CX, CY - 20, 520)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.18 * math.exp(-ft * 3.5)); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(g); ctx.rectangle(0, 0, BW, BH); ctx.fill()


def frame(ctx, rs, f):
    t = f / FPS
    bg = cairo.LinearGradient(0, 0, 0, BH)
    bg.add_color_stop_rgb(0, *BG_TOP); bg.add_color_stop_rgb(1, *BG_BOT)
    ctx.set_source(bg); ctx.rectangle(0, 0, BW, BH); ctx.fill()
    glow = cairo.RadialGradient(960, 440, 40, 960, 440, 680)
    glow.add_color_stop_rgba(0, 0.28, 0.38, 0.55, 0.35); glow.add_color_stop_rgba(1, 0.10, 0.15, 0.22, 0.0)
    ctx.set_source(glow); ctx.rectangle(0, 0, BW, BH); ctx.fill()

    draw_chair(ctx, t)

    kt = ease_out(lin(t, *T_TITLE))
    if kt > 0:
        draw_text(ctx, rs, "4つの席の思考ラボ", 960, 760 + (1 - kt) * 16, 60, TXT_WHITE, alpha=kt, tracking=8)
    kb = ease_out(lin(t, *T_BARS))
    if kb > 0:
        colors = [C_RYO, C_AKIRA, C_MIHO, C_TAKUYA]
        x0 = 960 - (len(colors) * 120 - 10) / 2
        for i, c in enumerate(colors):
            draw_round_rect(ctx, x0 + i * 120, 818, 110 * kb, 8, 4)
            ctx.set_source_rgba(*c, kb); ctx.fill()

    dark = max(1 - lin(t, 0.0, 0.25), lin(t, 7.65, 8.00))
    if dark > 0:
        ctx.set_source_rgba(0, 0, 0, min(1.0, dark)); ctx.rectangle(0, 0, BW, BH); ctx.fill()


# ----------------------------------------------------------------------------- audio
def _env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def tone(freqs, amps, dur, attack, decay):
    t = np.arange(int(dur * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in zip(freqs, amps))
    return x * _env(len(t), attack, decay)


def knock(dur=0.12, f=210):
    """soft wooden 'コッ' when a part lands."""
    t = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(int(f))
    x = 0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.035) + 0.25 * rng.standard_normal(len(t)) * np.exp(-t / 0.008)
    return x


def place(buf, t0, x, g):
    i = int(t0 * SR)
    buf[i:i + len(x)] += g * x[: max(0, len(buf) - i)]


def op_audio():
    n = int(N / FPS * SR)
    y = np.zeros(n)
    # soft pad under the whole OP (A major add9, very quiet), fades in/out
    t = np.arange(n) / SR
    pad = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((220, 1, 0), (277.2, .6, 1), (329.6, .7, 2), (493.9, .3, 3)))
    pad *= np.minimum(1, t / 1.5) * np.clip((7.9 - t) / 1.6, 0, 1) * (0.5 + 0.5 * np.minimum(1, np.maximum(0, t - T_FOUR) / 0.4))
    y += 0.035 * pad
    # assembly knocks: legs, seat, backrest
    place(y, T_LEGS[1] - 0.05, knock(f=180), 0.35)
    place(y, T_SEAT[0] + (T_SEAT[1] - T_SEAT[0]) * 0.55, knock(f=230), 0.45)
    place(y, T_BACK[1] - 0.08, knock(f=260), 0.35)
    # "ツー": a soft rising glide while the backrest slides up
    d = T_RISE[1] - T_RISE[0]
    tt = np.arange(int(d * SR)) / SR
    fr = 520 * (2 ** (tt / d * 1.0))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    glide = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.sin(np.pi * tt / d) ** 1.5
    place(y, T_RISE[0], glide, 0.06)
    # "ツン": short bright tick on the exact frame the 4 completes
    place(y, T_FOUR, tone([1760, 3520, 5280], [1, .35, .12], 0.18, 0.002, 0.045), 0.42)
    # "ポーン": bell with inharmonic partials, long decay
    place(y, T_POON, tone([1046.5, 2093, 2637, 3140, 523.25], [1, .45, .18, .1, .35], 2.6, 0.004, 0.75), 0.40)
    return y


def write_wav(path, y, sr):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(y, -1, 1 - 1 / 32768) * 32767).round().astype(np.int16).tobytes())


def master(y):
    import pyloudnorm as pyln
    m = pyln.Meter(SR)
    lufs = m.integrated_loudness(y)
    y = y * 10 ** ((-19.0 - lufs) / 20)       # slightly under the body (-17.5) — it is mostly a chime
    pk = np.max(np.abs(y))
    if pk > 10 ** (-2.0 / 20):
        y *= 10 ** (-2.0 / 20) / pk
    return y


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
            frame(ctx, rs, f); surf.flush(); surf.write_to_png(os.path.join(a.out, f"op_{f:03d}.png"))
        return
    wav = a.out.rsplit(".", 1)[0] + ".wav"
    write_wav(wav, master(op_audio()), SR)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", a.crf,
                            "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "24000", "-ac", "1",
                            "-t", f"{N / FPS:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for f in range(N):
        frame(ctx, rs, f); surf.flush(); enc.stdin.write(bytes(surf.get_data()))
    enc.stdin.close(); enc.wait()
    print(f"OP v3: {N} frames {W}x{H} -> {a.out}  (4 completes at {T_FOUR:.2f}s = frame {round(T_FOUR * FPS)})")


if __name__ == "__main__":
    main()
