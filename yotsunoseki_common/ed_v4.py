"""ED v4 — 白い「4の椅子」がドローンの群れのように細かくほどけて「手」になり、手を振る。
手は指差しの形に組み替わって「チャンネル登録」ボタンを押す（押下・水紋・クリック音は同じフレーム 339 = 11.30 s）。
User direction 2026-12-10: NEXT VIDEO 枠はなし（終了画面のリンクは YouTube 側で貼る）。4本の柱ではなく、手の形が作れるほど細かく分解。
Audio = the approved ED master audio, click moved to 11.30 s (polish_ed.sync_audio), same as ed_v2 / ed_v3.
python3 ed_v4.py OUT_ED.mp4 [--scale 2.0] [--still 30,120,339 OUTDIR]
"""
import argparse
import hashlib
import math
import os
import subprocess
import wave

import cairo
import numpy as np
from scipy.optimize import linear_sum_assignment

import ed_v3 as E3
from ed_v3 import (FPS, N, SR, BW, BH, PRESS_F, BG_TOP, BG_BOT, PANEL_BG, LINE_DARK, TXT_WHITE, C_RYO, C_AKIRA, C_MIHO, C_TAKUYA,
                   lin, ease, ease_out, lerp, draw_text, draw_round_rect, draw_sub, pill, MASTER, ED_SHA)
from op_v3 import B_FOUR, T_FOUR_PT

BTN_C = (960, 770)
BTN_W, BTN_H = 440, 92
E3.BTN_C, E3.BTN_W, E3.BTN_H = BTN_C, BTN_W, BTN_H
HAND_C = (960, 500)               # open hand: wrist pivot sits below this
CHAIR_C, CHAIR_S = (960, 400), 1.15
NP = 380                          # drones
DOT_R = 5.6

T_SPLIT = 3.20                    # chair begins to come apart
T_FLY = 3.55                      # drones leave
T_HAND = 5.50                     # open hand complete
T_WAVE1 = (5.6, 9.7)
T_POINT = (9.75, 10.55)           # open hand -> pointing hand, travels to the button
T_PRESS = PRESS_F / FPS           # 11.30 s
T_BACK = (11.75, 12.65)           # back to an open hand at the centre
T_WAVE2 = (12.7, 18.6)

RNG = np.random.default_rng(20261210)


# ----------------------------------------------------------------------------- shapes (sampled as point clouds)
def _sample(path_fn, bbox, n, rng, spacing):
    """jittered grid inside the cairo path; returns exactly n points (subsampled / topped up)."""
    x0, y0, x1, y1 = bbox
    surf = cairo.ImageSurface(cairo.FORMAT_A8, 4, 4)
    ctx = cairo.Context(surf)
    path_fn(ctx)
    pts = []
    for y in np.arange(y0, y1, spacing * 0.866):
        off = (spacing / 2) if int(round((y - y0) / (spacing * 0.866))) % 2 else 0
        for x in np.arange(x0 + off, x1, spacing):
            if ctx.in_fill(x, y):
                pts.append((x, y))
    pts = np.array(pts, float)
    if len(pts) >= n:
        idx = np.sort(rng.choice(len(pts), n, replace=False))
        pts = pts[idx]
    else:
        extra = []
        while len(extra) < n - len(pts):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if ctx.in_fill(x, y):
                extra.append((x, y))
        pts = np.vstack([pts, np.array(extra)])
    return pts + rng.normal(0, 0.8, pts.shape)


def _capsule(ctx, p0, p1, r):
    (x0, y0), (x1, y1) = p0, p1
    a = math.atan2(y1 - y0, x1 - x0)
    ctx.new_sub_path()
    ctx.arc(x1, y1, r, a - math.pi / 2, a + math.pi / 2)
    ctx.arc(x0, y0, r, a + math.pi / 2, a + 3 * math.pi / 2)
    ctx.close_path()


def chair_path(ctx):
    """the white 4-chair (op_v3 final state), chair units."""
    def poly(pts):
        ctx.move_to(*pts[0])
        for q in pts[1:]:
            ctx.line_to(*q)
        ctx.close_path()
    poly([(-130, 160), (-102, 160), (-89, 36), (-117, 36)])
    draw_round_rect(ctx, 42, -160, 28, 320, 10)
    poly([(-125, 22), (82, 22), (82, 50), (-125, 50)])
    _capsule(ctx, B_FOUR, T_FOUR_PT, 13)


def chair_part_of(x, y):
    """which coloured part a chair point belongs to (for the drone colours)."""
    if 36 <= x <= 76:
        return C_MIHO
    if y > 52:
        return C_TAKUYA
    if 18 <= y <= 52:
        return C_AKIRA
    return C_RYO


# open hand (palm facing the viewer), wrist at (0, 150)
FINGERS = [((-66, -10), (-118, -150), 18), ((-24, -22), (-46, -198), 19), ((22, -22), (34, -204), 19), ((64, -10), (110, -160), 17)]
THUMB = ((-86, 74), (-176, 0), 20)


def hand_open_path(ctx):
    draw_round_rect(ctx, -92, -40, 184, 178, 46)
    for p0, p1, r in FINGERS:
        _capsule(ctx, p0, p1, r)
    _capsule(ctx, *THUMB)
    draw_round_rect(ctx, -62, 120, 124, 52, 18)      # wrist


# pointing hand: index finger straight up (rotated later to point down), other fingers curled
TIP_LOCAL = (-22, -222)


def hand_point_path(ctx):
    draw_round_rect(ctx, -92, -40, 184, 178, 46)
    _capsule(ctx, (-22, -22), (-22, -205), 19)                      # index
    for cx in (22, 62):                                             # curled knuckles
        _capsule(ctx, (cx - 4, -34), (cx + 4, -52), 21)
    _capsule(ctx, (-70, 60), (-40, 2), 22)                          # thumb tucked over the palm edge
    draw_round_rect(ctx, -62, 120, 124, 52, 18)


P_CHAIR = _sample(chair_path, (-140, -175, 95, 172), NP, RNG, 9.5)
COLS = np.array([chair_part_of(x, y) for x, y in P_CHAIR])
P_OPEN = _sample(hand_open_path, (-200, -230, 135, 175), NP, RNG, 12.5)
P_POINT = _sample(hand_point_path, (-100, -212, 100, 175), NP, RNG, 12.0)


def _match(a, b):
    d = ((a[:, None, :] - b[None, :, :]) ** 2).sum(-1)
    r, c = linear_sum_assignment(d)
    out = np.empty_like(b)
    out[r] = b[c]
    return out


# chair -> open hand: match in world space so flights are short and do not tangle
_cw = P_CHAIR * CHAIR_S + np.array(CHAIR_C)
_hw = P_OPEN + np.array(HAND_C) - np.array([0, 0])
P_OPEN = _match(_cw, _hw) - np.array(HAND_C)
P_POINT = _match(P_OPEN, P_POINT)

# per-drone flight personality
DELAY = (np.argsort(np.argsort(-P_CHAIR[:, 1] + RNG.normal(0, 30, NP))) / NP) * 0.75   # top of the chair leaves first
SWIRL = RNG.normal(0, 1, (NP, 2)) * 90
PHASE = RNG.uniform(0, 2 * math.pi, NP)
BLINK = RNG.uniform(0, 1, NP)


# ----------------------------------------------------------------------------- hand pose over time
def hand_pose(t):
    """returns (shape_k  0=open 1=pointing, (wx, wy) world position of the local origin, rotation, scale)."""
    pivot = np.array([0.0, 150.0])                 # wrist: rotations happen around it
    # waving angle
    def wave(a, b, amp):
        k = min(lin(t, a, a + 0.5), 1 - lin(t, b - 0.5, b))
        return amp * k * math.sin(2 * math.pi * 1.15 * (t - a))
    ang = wave(*T_WAVE1, 0.30) + wave(*T_WAVE2, 0.22)
    k_pt = ease(lin(t, *T_POINT)) * (1 - ease(lin(t, *T_BACK)))
    rot_pt = math.radians(168)
    # world position of the fingertip during the press
    tip_hover = np.array([BTN_C[0] + 150, BTN_C[1] - 70])
    tip_touch = np.array([BTN_C[0] + 150, BTN_C[1] - 4])
    d_in = lin(t, T_PRESS - 0.30, T_PRESS)          # dip onto the button, contact on the press frame
    d_out = ease_out(lin(t, T_PRESS + 0.04, T_PRESS + 0.45))
    dip = (d_in ** 2) * (1 - d_out)
    tip_w = tip_hover + (tip_touch - tip_hover) * dip
    rot = ang * (1 - k_pt) + rot_pt * k_pt
    sc = 1.22 * (1.0 - 0.12 * k_pt)
    # origin so that the (rotated, scaled) tip lands on tip_w
    c, s = math.cos(rot), math.sin(rot)
    tl = (np.array(TIP_LOCAL) - pivot) * sc
    tip_off = np.array([c * tl[0] - s * tl[1], s * tl[0] + c * tl[1]])
    org_point = tip_w - tip_off                     # world position of the pivot
    org_open = np.array(HAND_C) + pivot
    org = org_open + (org_point - org_open) * k_pt
    return k_pt, org, rot, sc, pivot


def hand_world(t, local):
    k_pt, org, rot, sc, pivot = hand_pose(t)
    c, s = math.cos(rot), math.sin(rot)
    q = (local - pivot) * sc
    return np.stack([c * q[:, 0] - s * q[:, 1], s * q[:, 0] + c * q[:, 1]], 1) + org


def drones(t):
    """world positions, colour mix towards the part colours, alpha."""
    k_pt = hand_pose(t)[0]
    shape = P_OPEN + (P_POINT - P_OPEN) * k_pt
    target = hand_world(t, shape)
    start = P_CHAIR * CHAIR_S + np.array(CHAIR_C)
    u = np.clip((t - T_FLY - DELAY) / 1.25, 0, 1)
    e = u * u * (3 - 2 * u)
    mid = (start + target) / 2 + SWIRL * np.array([1.0, 0.6])
    pos = (1 - e)[:, None] ** 2 * start + 2 * ((1 - e) * e)[:, None] * mid + (e ** 2)[:, None] * target
    # pre-flight shiver: the chair "unlocks"
    sh = lin(t, T_SPLIT, T_FLY) * (1 - (u > 0))
    pos = pos + sh[:, None] * np.stack([np.sin(t * 40 + PHASE), np.cos(t * 37 + PHASE)], 1) * 1.6
    # hover once landed (drones never sit perfectly still)
    hov = np.clip((u - 0.95) / 0.05, 0, 1)
    pos = pos + hov[:, None] * np.stack([np.sin(t * 2.1 + PHASE), np.cos(t * 1.7 + PHASE)], 1) * 1.4
    return pos, u


def draw_drones(ctx, t):
    k_col = ease(lin(t, T_SPLIT, T_FLY + 0.3))
    if t < T_SPLIT:
        # solid white chair (the OP's last image)
        ctx.save(); ctx.translate(*CHAIR_C); ctx.scale(CHAIR_S, CHAIR_S)
        _draw_solid_chair(ctx, 1.0)
        ctx.restore()
        return
    # chair dissolves into dots over T_SPLIT..T_FLY
    kd = lin(t, T_SPLIT, T_SPLIT + 0.35)
    if kd < 1:
        ctx.save(); ctx.translate(*CHAIR_C); ctx.scale(CHAIR_S, CHAIR_S)
        _draw_solid_chair(ctx, 1 - kd)
        ctx.restore()
    pos, u = drones(t)
    flying = (u > 0) & (u < 1)
    for i in np.argsort(flying):                       # flying drones on top
        x, y = pos[i]
        col = tuple(w * (1 - k_col) + q * k_col for w, q in zip(TXT_WHITE, COLS[i]))
        a = min(1.0, kd * 1.5)
        if flying[i]:                                  # short light trail
            ctx.set_source_rgba(*col, 0.18 * a)
            ctx.arc(x, y, DOT_R * 1.9, 0, 2 * math.pi); ctx.fill()
        ctx.arc(x, y, DOT_R + 1.6, 0, 2 * math.pi)
        ctx.set_source_rgba(*LINE_DARK, 0.9 * a); ctx.fill()
        ctx.arc(x, y, DOT_R, 0, 2 * math.pi)
        ctx.set_source_rgba(*col, a); ctx.fill()
        # navigation light blink
        b = (t * 1.3 + BLINK[i]) % 1.0
        if b < 0.12 and u[i] >= 1:
            ctx.arc(x - 1.5, y - 1.5, 2.4, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.9 * (1 - b / 0.12)); ctx.fill()


def _draw_solid_chair(ctx, a):
    if a <= 0:
        return
    chair_path(ctx)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.set_source_rgba(*TXT_WHITE, a); ctx.fill_preserve()
    ctx.set_source_rgba(*LINE_DARK, a); ctx.set_line_width(8); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()


# ----------------------------------------------------------------------------- button + ripples (centred, no end-screen panel)
def draw_ripples(ctx, f):
    if f < PRESS_F:
        return
    ft = (f - PRESS_F) / FPS
    cx, cy = BTN_C
    for i, d in enumerate((0.0, 0.20, 0.42)):
        u = (ft - d) / 1.9
        if u < 0 or u > 1:
            continue
        e = ease_out(u)
        rx = BTN_W / 2 + 30 + e * (300 - 50 * i)
        ry = BTN_H / 2 + 16 + e * (110 - 20 * i)
        a = (1 - u) ** 1.6 * (0.65 - 0.14 * i)
        ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        ctx.set_line_width(5.0 * (1 - 0.6 * u)); ctx.set_source_rgba(*C_TAKUYA, a); ctx.stroke()


def frame(ctx, rs, f):
    t = f / FPS
    bg = cairo.LinearGradient(0, 0, 0, BH)
    bg.add_color_stop_rgb(0, *BG_TOP); bg.add_color_stop_rgb(1, *BG_BOT)
    ctx.set_source(bg); ctx.rectangle(0, 0, BW, BH); ctx.fill()
    glow = cairo.RadialGradient(960, 440, 40, 960, 440, 700)
    glow.add_color_stop_rgba(0, 0.28, 0.38, 0.55, 0.30); glow.add_color_stop_rgba(1, 0.10, 0.15, 0.22, 0.0)
    ctx.set_source(glow); ctx.rectangle(0, 0, BW, BH); ctx.fill()

    k1 = ease_out(lin(t, 5.0, 5.9))
    if k1 > 0:
        draw_text(ctx, rs, "ご視聴ありがとうございました", 960, 92 + (1 - k1) * 14, 46, TXT_WHITE, alpha=k1, tracking=4)
        draw_text(ctx, rs, "4つの席の思考ラボ", 960, 150 + (1 - k1) * 10, 30, C_TAKUYA, alpha=k1 * 0.95, tracking=6)

    draw_ripples(ctx, f)
    E3.draw_button(ctx, rs, t, f)
    draw_drones(ctx, t)
    draw_sub(ctx, rs, t)

    dark = max(1 - ease(lin(t, 0.0, 0.6)), ease(lin(t, 18.3, 20.8)))
    if dark > 0:
        ctx.set_source_rgba(0, 0, 0, min(1.0, dark)); ctx.rectangle(0, 0, BW, BH); ctx.fill()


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
            frame(ctx, rs, f); surf.flush(); surf.write_to_png(os.path.join(a.out, f"ed_{f:03d}.png"))
        return
    if hashlib.sha256(open(MASTER, "rb").read()).hexdigest() != ED_SHA:
        raise SystemExit("ED master hash mismatch")
    au = E3.master_audio()
    wav = a.out.rsplit(".", 1)[0] + ".wav"
    with wave.open(wav, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
        wv.writeframes((np.clip(au, -1, 1 - 1 / 32768) * 32767).round().astype(np.int16).tobytes())
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", a.crf,
                            "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "1",
                            "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for f in range(N):
        frame(ctx, rs, f); surf.flush(); enc.stdin.write(bytes(surf.get_data()))
    enc.stdin.close(); enc.wait()
    print(f"ED v4: {N} frames {W}x{H} -> {a.out}")


if __name__ == "__main__":
    main()
