"""Shared scene helpers for the parts: room states, walking, crossfades, the 30-minute dial, Part base class."""
import math

import cairo

import room5 as R
import ui5 as U
from common5 import (W, H, TEAL, PAPER, BRASS, INK, TEAL_D, TEAL_L, BRASS_D, MUTE, WARN, hexc, mix, clamp, lin, ease,
                     ease_out, fade, lerp, rrect, circle, fill, stroke, glow, text, text_size, part_span, ph)


def state(**kw):
    st = R.default_state()
    st.update(kw)
    return st


def walk_x(t, t0, t1, x0, x1):
    """position and walk phase for a walk from x0 to x1 during [t0, t1]."""
    k = lin(t, t0, t1)
    x = lerp(x0, x1, ease(k))
    moving = t0 <= t <= t1
    phase = abs(x - x0) / 62.0 if moving else None
    return x, phase


def blend(ctx, draw_a, draw_b, k):
    """crossfade two full-frame drawings (k=0 → a, 1 → b)."""
    k = clamp(k)
    if k <= 0.001:
        draw_a(ctx); return
    if k >= 0.999:
        draw_b(ctx); return
    draw_a(ctx)
    ctx.push_group(); draw_b(ctx); ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(k))


def dial30(ctx, cx, cy, r, minutes, a=1.0, warn=0.0, label="布団の中で経過"):
    """instrument dial 0–30 minutes with a needle (fiction: the story's minutes, not research)."""
    if a <= 0:
        return
    circle(ctx, cx, cy, r + 26); fill(ctx, hexc("#0B2522"), 0.82 * a)
    circle(ctx, cx, cy, r + 26); stroke(ctx, BRASS, 2.2, a)
    for i in range(31):
        ang = -math.pi / 2 + i * 2 * math.pi / 30
        r0 = r; r1 = r - (20 if i % 5 == 0 else 9)
        ctx.move_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)); ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
        stroke(ctx, PAPER, 2.2 if i % 5 == 0 else 1.2, 0.85 * a)
    for m in (0, 10, 20):
        ang = -math.pi / 2 + m * 2 * math.pi / 30
        text(ctx, str(m), cx + (r - 42) * math.cos(ang), cy + (r - 42) * math.sin(ang), 24, PAPER, "M", alpha=0.8 * a)
    e = clamp(minutes / 30)
    col = mix(BRASS, WARN, warn)
    if e > 0:
        ctx.arc(cx, cy, r + 12, -math.pi / 2, -math.pi / 2 + 2 * math.pi * e)
        ctx.set_source_rgba(col[0], col[1], col[2], 0.9 * a); ctx.set_line_width(8); ctx.stroke()
    ang = -math.pi / 2 + e * 2 * math.pi
    ctx.move_to(cx, cy); ctx.line_to(cx + (r - 14) * math.cos(ang), cy + (r - 14) * math.sin(ang)); stroke(ctx, col, 5, a)
    circle(ctx, cx, cy, 9); fill(ctx, col, a)
    text(ctx, f"{int(round(minutes))}分", cx, cy + 46, 34, PAPER, "serif", alpha=a)
    text(ctx, label, cx, cy + r + 52, 26, PAPER, "B", alpha=0.9 * a)


def rewind_fx(ctx, k, t, a=1.0):
    """'時間を巻き戻す' overlay: brass tint, scan lines, a counter-clockwise dial arrow."""
    if a <= 0:
        return
    ctx.rectangle(0, 0, W, H); fill(ctx, hexc("#3A2A12"), 0.28 * a)
    off = (t * 900) % 24
    for y in range(int(-24 + off), H, 24):
        ctx.rectangle(0, y, W, 2); fill(ctx, PAPER, 0.06 * a)
    cx, cy, r = 1720, 300, 70
    ctx.arc_negative(cx, cy, r, -math.pi / 2, -math.pi / 2 - 2 * math.pi * (0.15 + 0.85 * ((t * 1.4) % 1)))
    stroke(ctx, BRASS, 6, a)
    text(ctx, "巻き戻し", cx, cy + r + 36, 30, PAPER, "B", alpha=a)
    for dx in (-26, 6):
        ctx.move_to(cx + dx + 20, cy - 18); ctx.line_to(cx + dx, cy); ctx.line_to(cx + dx + 20, cy + 18)
        stroke(ctx, PAPER, 5, a)


def step_tag(ctx, s, x, y, a, size=36):
    """numbered action tag on the room (paper chip with a brass edge)."""
    if a <= 0:
        return
    tw, th = text_size(s, size, "B")
    pw, phh = tw + 48, th + 22
    rrect(ctx, x, y, pw, phh, 16); fill(ctx, PAPER, 0.94 * a)
    rrect(ctx, x, y, pw, phh, 16); stroke(ctx, BRASS, 2, a)
    text(ctx, s, x + pw / 2, y + phh / 2, size, INK, "B", alpha=a)


def scrim(ctx, a, col=hexc("#04131A")):
    if a > 0:
        ctx.rectangle(0, 0, W, H); fill(ctx, col, a)


DIP = 0.28


class Part:
    pid = ""
    head = ""
    key = ""

    def __init__(self):
        self.t0, self.t1 = part_span(self.pid)
        self.setup()

    def setup(self):
        pass

    def T(self, phrase, which="start", occ=0):
        return ph(self.pid, phrase, which, occ)

    def head_span(self):
        return self.t0 + 0.25, self.t1 + 0.4

    def key_span(self):
        return None

    def body(self, ctx, t):
        raise NotImplementedError

    prev = None          # set by timeline5: the part before (a dark dip joins them)
    dip_out = False

    def frame(self, ctx, t):
        self.body(ctx, t)
        # boundary dip through dark ink (no crossfade: a prop never shows twice on screen)
        d = 0.0
        if self.prev is not None and t < self.t0 + DIP:
            d = 1 - (t - self.t0) / DIP
        if self.dip_out and t > self.t1 - DIP:
            d = max(d, 1 - (self.t1 - t) / DIP)
        if d > 0:
            scrim(ctx, ease(d), hexc("#06120F"))
        U.top_scrim(ctx, 1.0)
        a, b = self.head_span()
        if self.head:
            U.heading(ctx, self.head, t, a, b)
        ks = self.key_span()
        if ks and self.key:
            U.keyline(ctx, self.key, t, *ks)
        U.chrome(ctx, 1.0)
        self.overlay(ctx, t)

    def overlay(self, ctx, t):
        pass
