"""The one bedroom of 第5講. Fixed layout (world = 1920x1080 at camera zoom 1):
   bed (left) · nightstand · window + curtain + sill with the alarm clock · table with the one mug (right).
Every prop exists once; state dict decides where it is and how lit the room is."""
import math

import cairo

from common5 import (W, H, TEAL, PAPER, BRASS, INK, INK2, TEAL_D, TEAL_L, BRASS_D, MUTE, hexc, mix, with_a, clamp,
                     lerp, ease, rrect, circle, set_col, fill, stroke, poly, glow, text)

FLOOR_Y = 800
# layout constants (world px)
BED = dict(x0=70, x1=700, top=640, base=868)
PILLOW = (150, 600, 160, 52)                   # x, y, w, h
NIGHT = dict(x0=716, x1=816, top=704)
WIN = dict(x0=990, x1=1370, y0=196, y1=592)
SILL = dict(x0=968, x1=1392, y=592, h=20)
ALARM_SILL = (1030, 592)                        # bottom-centre of the clock on the sill
ALARM_NIGHT = (766, 704)
TABLE = dict(x0=1490, x1=1780, top=692, base=878)
MUG_TABLE = (1610, 692)                         # bottom-centre of the mug on the table
NOTE_TABLE = (1704, 692)
CHAIR = dict(x0=1800, x1=1905, seat=748)
LAMP = (1180, 0)

SKIN = hexc("#E8C6A4")
SKIN_D = hexc("#C99C76")
PJ = hexc("#5E9C93")          # pajama
PJ_D = hexc("#3F7A71")
HAIR = hexc("#22302D")


def default_state():
    return dict(light=0.15, dawn=0.25, curtain=0.0, ceiling=0.0, night=0.0, cloudy=0.0,
                phone="night", phone_glow=0.0, phone_face_down=False,
                alarm="sill", alarm_ring=0.0, mug="table", mug_fill="water", steam=0.0, mug_tilt=0.0,
                note=0.0, note_touch=0.0, clothes=0.0, duvet="full", person=None, extra=None, rings=None)


# ---------------------------------------------------------------- camera
def apply_cam(ctx, cam):
    z, cx, cy = cam
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)


CAM_FULL = (1.0, 960, 540)


def cam_lerp(a, b, k):
    k = ease(k)
    # zoom interpolated in log space so the motion feels even
    z = math.exp(lerp(math.log(a[0]), math.log(b[0]), k))
    return (z, lerp(a[1], b[1], k), lerp(a[2], b[2], k))


def cam_path(t, keys, start=CAM_FULL):
    """keys: [(t0, t1, cam)] ; holds between moves."""
    cur = start
    for t0, t1, cam in keys:
        if t < t0:
            return cur
        if t < t1:
            return cam_lerp(cur, cam, (t - t0) / (t1 - t0))
        cur = cam
    return cur


# ---------------------------------------------------------------- room shell
def wall_colour(st):
    night = hexc("#0E2A31"); dim = hexc("#1D4A47"); morn = hexc("#4F8279")
    c = mix(night, dim, clamp(st["light"] * 2)) if st["light"] < 0.5 else mix(dim, morn, (st["light"] - 0.5) * 2)
    return mix(c, hexc("#0A1C2A"), st["night"])


def draw_shell(ctx, st):
    wc = wall_colour(st)
    ctx.rectangle(-400, -400, W + 800, FLOOR_Y + 400); fill(ctx, wc)
    # wainscot line + skirting
    ctx.rectangle(-400, FLOOR_Y - 18, W + 800, 18); fill(ctx, mix(wc, INK, 0.35))
    # floor (warm wood)
    fl = mix(hexc("#3B2E22"), hexc("#8A6A47"), st["light"])
    fl = mix(fl, hexc("#151B22"), st["night"] * 0.8)
    ctx.rectangle(-400, FLOOR_Y, W + 800, H - FLOOR_Y + 400); fill(ctx, fl)
    for i in range(-2, 14):
        x = i * 170 + 40
        ctx.move_to(x, FLOOR_Y); ctx.line_to(x - 60, H + 200)
        stroke(ctx, mix(fl, INK, 0.25), 2)
    # ceiling lamp
    lx, ly = LAMP
    ctx.move_to(lx, -50); ctx.line_to(lx, 64); stroke(ctx, mix(wc, INK, 0.5), 3)
    on = st["ceiling"]
    ctx.move_to(lx - 70, 112); ctx.curve_to(lx - 60, 60, lx + 60, 60, lx + 70, 112); ctx.close_path()
    fill(ctx, mix(mix(wc, INK, 0.3), hexc("#FFE7B8"), on))
    ctx.move_to(lx - 70, 112); ctx.line_to(lx + 70, 112); stroke(ctx, BRASS, 3)


def draw_window(ctx, st):
    x0, x1, y0, y1 = WIN["x0"], WIN["x1"], WIN["y0"], WIN["y1"]
    d = st["dawn"]
    top = mix(mix(hexc("#0C1A2C"), hexc("#7FA9C2"), d), hexc("#8F9AA0"), st["cloudy"])
    bot = mix(mix(hexc("#1B2D3E"), hexc("#F3D9A8"), d), hexc("#B4B8B4"), st["cloudy"])
    top = mix(top, hexc("#06101C"), st["night"]); bot = mix(bot, hexc("#0B1828"), st["night"])
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bot)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()
    # sun disc low on the horizon (morning only, not on cloudy mornings)
    sun = d * (1 - st["cloudy"]) * (1 - st["night"])
    glow(ctx, x0 + 250, y1 - 70, 150, hexc("#FFE2A6"), 0.55 * sun)
    if sun > 0:
        circle(ctx, x0 + 250, y1 - 70, 34); fill(ctx, hexc("#FFF1D0"), sun)
    # distant roofs
    ctx.move_to(x0, y1); ctx.line_to(x0, y1 - 40); ctx.line_to(x0 + 80, y1 - 60); ctx.line_to(x0 + 150, y1 - 38)
    ctx.line_to(x0 + 210, y1 - 38); ctx.line_to(x0 + 210, y1 - 75); ctx.line_to(x0 + 290, y1 - 75); ctx.line_to(x0 + 290, y1 - 30)
    ctx.line_to(x1, y1 - 52); ctx.line_to(x1, y1); ctx.close_path()
    fill(ctx, mix(mix(hexc("#0A1422"), hexc("#6E7F86"), d), hexc("#06101A"), st["night"]))
    if st["night"] > 0:   # night: a few stars + moon
        for sx, sy in ((x0 + 60, y0 + 60), (x0 + 200, y0 + 110), (x0 + 320, y0 + 50), (x0 + 120, y0 + 190)):
            circle(ctx, sx, sy, 2.5); fill(ctx, PAPER, 0.8 * st["night"])
        circle(ctx, x1 - 80, y0 + 80, 26); fill(ctx, hexc("#F1E7C9"), 0.9 * st["night"])
    # frame + mullions
    fr = mix(PAPER, INK, 0.25 + 0.5 * (1 - st["light"]))
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); stroke(ctx, fr, 14)
    ctx.move_to((x0 + x1) / 2, y0); ctx.line_to((x0 + x1) / 2, y1); stroke(ctx, fr, 8)
    ctx.move_to(x0, (y0 + y1) / 2 - 20); ctx.line_to(x1, (y0 + y1) / 2 - 20); stroke(ctx, fr, 8)


def curtain_left_edge(open_k):
    """x of the curtain's leading (left) edge; it gathers to the right end of the rod."""
    return lerp(WIN["x0"] - 26, WIN["x1"] - 40, clamp(open_k))


def draw_curtain(ctx, st):
    k = clamp(st["curtain"])
    xl = curtain_left_edge(k)
    xr = WIN["x1"] + 30
    y0, y1 = WIN["y0"] - 28, SILL["y"] - 2
    base = mix(hexc("#2F6F68"), hexc("#7FB3A8"), st["light"])
    base = mix(base, hexc("#123033"), st["night"] * 0.7)
    # rod
    ctx.move_to(WIN["x0"] - 60, y0); ctx.line_to(WIN["x1"] + 60, y0); stroke(ctx, BRASS, 7)
    for x in (WIN["x0"] - 60, WIN["x1"] + 60):
        circle(ctx, x, y0, 9); fill(ctx, BRASS)
    # panel with folds (folds bunch up as it opens)
    w = xr - xl
    folds = 7
    ctx.move_to(xl, y0)
    for i in range(folds + 1):
        x = xl + w * i / folds
        ctx.line_to(x, y0 + 4)
    ctx.line_to(xr, y1)
    for i in range(folds, -1, -1):
        x = xl + w * i / folds
        ctx.line_to(x + (6 if i % 2 else -6) * (1 - k), y1 + (8 if i % 2 else 0))
    ctx.close_path(); fill(ctx, base)
    for i in range(1, folds + 1):
        x = xl + w * (i - 0.5) / folds
        ctx.move_to(x, y0 + 8); ctx.line_to(x, y1 - 4)
        stroke(ctx, mix(base, INK, 0.35), max(2.0, 6 * w / 400))
    ctx.move_to(xl, y0 + 4); ctx.line_to(xl, y1); stroke(ctx, mix(base, INK, 0.45), 4)
    # rings
    for i in range(folds + 1):
        circle(ctx, xl + w * i / folds, y0, 6); stroke(ctx, BRASS_D, 3)


def draw_sill(ctx, st):
    c = mix(hexc("#C9C2B0"), PAPER, st["light"]); c = mix(c, hexc("#33414A"), 0.6 * (1 - st["light"]))
    ctx.rectangle(SILL["x0"], SILL["y"], SILL["x1"] - SILL["x0"], SILL["h"]); fill(ctx, c)
    ctx.rectangle(SILL["x0"], SILL["y"] + SILL["h"], SILL["x1"] - SILL["x0"], 6); fill(ctx, mix(c, INK, 0.4))


def light_beam(ctx, st):
    """sunlight falling from the window onto the floor; drawn after the darkness overlay."""
    k = clamp(st["curtain"]) * st["dawn"] * (1 - st["night"]) * (1 - 0.75 * st["cloudy"])
    if k <= 0.01:
        return
    xl = WIN["x0"]
    xr = curtain_left_edge(st["curtain"])
    y0, y1 = WIN["y0"], WIN["y1"]
    g = cairo.LinearGradient(xl, y0, xl - 380, FLOOR_Y + 220)
    g.add_color_stop_rgba(0, 1.0, 0.93, 0.74, 0.34 * k)
    g.add_color_stop_rgba(1, 1.0, 0.93, 0.74, 0.0)
    ctx.move_to(xl, y0); ctx.line_to(xr, y0); ctx.line_to(xr - 300, FLOOR_Y + 250); ctx.line_to(xl - 520, FLOOR_Y + 250)
    ctx.close_path(); ctx.set_source(g); ctx.fill()


# ---------------------------------------------------------------- furniture
def draw_bed(ctx, st, under=True):
    b = BED
    wood = mix(hexc("#5A4330"), hexc("#A7825A"), st["light"])
    if under:
        ctx.rectangle(b["x0"], 468, 40, b["base"] - 468); fill(ctx, wood)          # headboard
        rrect(ctx, b["x0"] - 6, 458, 52, 24, 8); fill(ctx, mix(wood, INK, 0.25))
        ctx.rectangle(b["x0"], b["top"] + 40, b["x1"] - b["x0"], b["base"] - b["top"] - 40); fill(ctx, wood)
        ctx.rectangle(b["x1"] - 20, 690, 20, b["base"] - 690); fill(ctx, mix(wood, INK, 0.2))
        rrect(ctx, b["x0"] + 30, b["top"], b["x1"] - b["x0"] - 40, 52, 14)       # mattress
        fill(ctx, mix(hexc("#BFC6C0"), PAPER, st["light"]))
        x, y, w, h = PILLOW
        rrect(ctx, x, y, w, h, 24); fill(ctx, mix(hexc("#C9CEC6"), PAPER, st["light"]))
        rrect(ctx, x, y, w, h, 24); stroke(ctx, mix(PAPER, INK, 0.3), 2)


def duvet_path(ctx, mode):
    b = BED
    if mode == "full":          # covers the body up to the shoulders
        ctx.move_to(268, 618); ctx.curve_to(330, 570, 470, 575, 560, 602); ctx.curve_to(620, 615, 680, 630, b["x1"] - 4, 640)
        ctx.line_to(b["x1"] - 4, 742); ctx.curve_to(500, 752, 300, 752, 252, 740); ctx.close_path()
    elif mode == "waist":       # sitting up: legs covered
        ctx.move_to(372, 650); ctx.curve_to(450, 610, 560, 612, 620, 625); ctx.curve_to(660, 630, 690, 636, b["x1"] - 4, 640)
        ctx.line_to(b["x1"] - 4, 742); ctx.curve_to(560, 752, 420, 752, 356, 740); ctx.close_path()
    else:                       # thrown back, folded at the foot end
        ctx.move_to(470, 640); ctx.curve_to(540, 612, 650, 612, b["x1"] - 4, 630)
        ctx.line_to(b["x1"] - 4, 742); ctx.curve_to(620, 752, 520, 752, 468, 742); ctx.close_path()


def draw_duvet(ctx, st):
    c = mix(hexc("#2F5F68"), hexc("#E3E6DA"), st["light"])
    c = mix(c, hexc("#14262E"), st["night"] * 0.6)
    duvet_path(ctx, st["duvet"]); fill(ctx, c)
    duvet_path(ctx, st["duvet"]); stroke(ctx, mix(c, INK, 0.35), 3)
    # stripe
    ctx.save(); duvet_path(ctx, st["duvet"]); ctx.clip()
    for i in range(4):
        ctx.move_to(220 + i * 140, 560); ctx.line_to(180 + i * 140, 760)
        stroke(ctx, mix(c, TEAL, 0.35), 10)
    ctx.restore()


def draw_nightstand(ctx, st):
    n = NIGHT
    wood = mix(hexc("#4D3A2A"), hexc("#9A7752"), st["light"])
    ctx.rectangle(n["x0"], n["top"], n["x1"] - n["x0"], 868 - n["top"]); fill(ctx, wood)
    ctx.rectangle(n["x0"] - 6, n["top"] - 10, n["x1"] - n["x0"] + 12, 12); fill(ctx, mix(wood, INK, 0.25))
    ctx.move_to(n["x0"] + 20, 770); ctx.line_to(n["x1"] - 20, 770); stroke(ctx, mix(wood, INK, 0.4), 3)
    circle(ctx, (n["x0"] + n["x1"]) / 2, 790, 5); fill(ctx, BRASS)


def draw_table(ctx, st):
    t = TABLE
    wood = mix(hexc("#4D3A2A"), hexc("#A7825A"), st["light"])
    wood = mix(wood, hexc("#1B2026"), st["night"] * 0.6)
    ctx.rectangle(t["x0"] + 22, t["top"] + 14, 18, t["base"] - t["top"] - 14); fill(ctx, mix(wood, INK, 0.2))
    ctx.rectangle(t["x1"] - 40, t["top"] + 14, 18, t["base"] - t["top"] - 14); fill(ctx, mix(wood, INK, 0.2))
    rrect(ctx, t["x0"], t["top"], t["x1"] - t["x0"], 18, 4); fill(ctx, wood)
    ctx.move_to(t["x0"], t["top"] + 18); ctx.line_to(t["x1"], t["top"] + 18); stroke(ctx, mix(wood, INK, 0.4), 3)


def draw_chair(ctx, st):
    c = CHAIR
    wood = mix(hexc("#4D3A2A"), hexc("#A7825A"), st["light"])
    wood = mix(wood, hexc("#1B2026"), st["night"] * 0.6)
    ctx.rectangle(c["x1"] - 16, 560, 14, c["seat"] - 560); fill(ctx, wood)
    rrect(ctx, c["x0"], c["seat"], c["x1"] - c["x0"], 14, 3); fill(ctx, wood)
    for x in (c["x0"] + 8, c["x1"] - 16):
        ctx.rectangle(x, c["seat"] + 14, 10, 880 - c["seat"] - 14); fill(ctx, mix(wood, INK, 0.2))
    if st["clothes"] > 0.01:      # folded clothes bundle on the seat
        a = st["clothes"]
        rrect(ctx, c["x0"] + 6, c["seat"] - 34, 92, 34, 8); fill(ctx, hexc("#D9D3C4"), a)
        rrect(ctx, c["x0"] + 12, c["seat"] - 58, 80, 26, 8); fill(ctx, TEAL_L, a)
        ctx.move_to(c["x0"] + 12, c["seat"] - 46); ctx.line_to(c["x0"] + 92, c["seat"] - 46); stroke(ctx, PAPER, 2, a)


# ---------------------------------------------------------------- small props
def draw_alarm(ctx, x, y, s=1.0, ring=0.0, t=0.0, lit=1.0):
    """bottom-centre at (x, y). ring>0 shakes and shows ring marks."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if ring > 0:
        ctx.rotate(0.07 * ring * math.sin(t * 60))
    for dx in (-18, 18):
        ctx.move_to(dx, -6); ctx.line_to(dx * 1.4, 4); stroke(ctx, BRASS_D, 5)
    circle(ctx, 0, -38, 34); fill(ctx, mix(BRASS_D, BRASS, lit))
    circle(ctx, 0, -38, 26); fill(ctx, mix(hexc("#9E9A8E"), PAPER, lit))
    for i in range(12):
        a = i * math.pi / 6
        ctx.move_to(20 * math.sin(a), -38 - 20 * math.cos(a)); ctx.line_to(24 * math.sin(a), -38 - 24 * math.cos(a))
        stroke(ctx, INK, 1.6)
    ctx.move_to(0, -38); ctx.line_to(0, -54); stroke(ctx, INK, 2.6)
    ctx.move_to(0, -38); ctx.line_to(11, -33); stroke(ctx, INK, 2.6)
    for dx in (-22, 22):          # bells
        circle(ctx, dx, -72, 9); fill(ctx, BRASS)
    if ring > 0:
        for side in (-1, 1):
            for k in range(3):
                r = 48 + k * 12
                ctx.arc(0, -38, r, -math.pi / 2 + side * 0.5 - 0.25, -math.pi / 2 + side * 0.5 + 0.25) if side > 0 else \
                    ctx.arc(0, -38, r, -math.pi / 2 - 0.75, -math.pi / 2 - 0.25)
                stroke(ctx, BRASS, 3, ring * (0.9 - k * 0.25))
                ctx.new_path()
    ctx.restore()


def draw_phone(ctx, x, y, s=1.0, glow_k=0.0, face_down=False, angle=0.0, lit=1.0):
    """centre at (x, y), portrait. glow_k lights the screen."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle); ctx.scale(s, s)
    if glow_k > 0 and not face_down:
        glow(ctx, 0, 0, 130, hexc("#9FD3FF"), 0.28 * glow_k)
    rrect(ctx, -17, -30, 34, 60, 6); fill(ctx, hexc("#1A1F24"))
    if face_down:
        rrect(ctx, -14, -27, 28, 54, 5); fill(ctx, hexc("#3A4148"))
        circle(ctx, -6, -19, 3.5); fill(ctx, hexc("#16191C"))
    else:
        rrect(ctx, -14, -26, 28, 52, 4); fill(ctx, mix(hexc("#24303A"), hexc("#CFE9FF"), glow_k))
        if glow_k > 0.2:
            for i in range(4):
                rrect(ctx, -10, -20 + i * 11, 20, 6, 2); fill(ctx, hexc("#5E8DB5"), glow_k)
    ctx.restore()


def draw_mug(ctx, x, y, s=1.0, fill_kind="water", steam=0.0, t=0.0, tilt=0.0, lit=1.0, level=1.0):
    """bottom-centre at (x, y). fill_kind: water | warm | empty."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    body = mix(hexc("#B9B4A7"), PAPER, lit)
    # handle
    ctx.arc(30, -30, 15, -math.pi / 2, math.pi / 2); stroke(ctx, body, 8)
    rrect(ctx, -30, -64, 60, 64, 10); fill(ctx, body)
    ctx.rectangle(-30, -48, 60, 9); fill(ctx, TEAL)                  # series stripe
    # rim + liquid seen from slightly above
    ctx.save(); ctx.translate(0, -64); ctx.scale(1, 0.26)
    circle(ctx, 0, 0, 30); fill(ctx, mix(body, INK, 0.12))
    if fill_kind != "empty" and level > 0:
        col = hexc("#A8D4E6") if fill_kind == "water" else hexc("#8A5A35")
        circle(ctx, 0, 0, 24 * (0.7 + 0.3 * level)); fill(ctx, col)
    ctx.restore()
    ctx.restore()
    if steam > 0.01:
        for i, dx in enumerate((-12, 2, 16)):
            ph = t * 1.3 + i * 0.9
            ctx.save(); ctx.translate(x + dx * s, y - 72 * s)
            ctx.move_to(0, 0)
            for k in range(1, 9):
                yy = -k * 12 * s
                xx = 7 * s * math.sin(ph * 2.4 + k * 0.8)
                ctx.line_to(xx, yy)
            stroke(ctx, PAPER, 4 * s, steam * (0.75 - 0.18 * i))
            ctx.restore()


def draw_notebook(ctx, x, y, s=1.0, a=1.0, lit=1.0):
    """closed notebook lying on the table, bottom-centre at (x, y), seen from the front."""
    if a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -46, -16, 92, 16, 3); fill(ctx, TEAL_D, a)
    ctx.rectangle(-44, -13, 86, 5); fill(ctx, PAPER, a * 0.9)
    ctx.rectangle(-46, -16, 6, 16); fill(ctx, BRASS, a)
    ctx.restore()


# ---------------------------------------------------------------- person
def _ik(sx, sy, tx, ty, l1, l2, bend=1):
    dx, dy = tx - sx, ty - sy
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 0.5))
    a = math.atan2(dy, dx)
    c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    b = math.acos(c) * bend
    ex, ey = sx + l1 * math.cos(a - b), sy + l1 * math.sin(a - b)
    return (ex, ey), (sx + d * math.cos(a), sy + d * math.sin(a))


def draw_face(ctx, x, y, r, face="r", eyes="open", t=0.0, mood=0):
    # hair cap
    ctx.save()
    circle(ctx, x, y, r); fill(ctx, SKIN)
    ctx.new_sub_path(); ctx.arc(x, y, r + 1, math.pi * 1.02, math.pi * 1.98)
    ctx.curve_to(x + r * 0.7, y - r * 0.55, x - r * 0.4, y - r * 0.35, x - r, y - r * 0.05); ctx.close_path()
    fill(ctx, HAIR)
    ex = {"r": 0.32, "l": -0.32, "f": 0.0}[face] * r
    for dx in ((-0.28, 0.28) if face == "f" else (-0.05, 0.42) if face == "r" else (-0.42, 0.05)):
        cx, cy = x + dx * r + (ex * 0.3 if face == "f" else 0), y + 0.05 * r
        if eyes == "closed":
            ctx.arc(cx, cy, r * 0.11, 0.15 * math.pi, 0.85 * math.pi); stroke(ctx, INK, 2.6); ctx.new_path()
        elif eyes == "sleepy":
            ctx.move_to(cx - r * 0.1, cy); ctx.line_to(cx + r * 0.1, cy); stroke(ctx, INK, 3)
        else:
            circle(ctx, cx, cy, r * 0.075); fill(ctx, INK)
    mx = x + {"r": 0.2, "l": -0.2, "f": 0.0}[face] * r
    if mood > 0:
        ctx.arc(mx, y + 0.36 * r, r * 0.16, 0.15 * math.pi, 0.85 * math.pi); stroke(ctx, INK, 2.4)
    elif mood < 0:
        ctx.arc(mx, y + 0.5 * r, r * 0.14, 1.15 * math.pi, 1.85 * math.pi); stroke(ctx, INK, 2.4)
    else:
        ctx.move_to(mx - r * 0.1, y + 0.4 * r); ctx.line_to(mx + r * 0.1, y + 0.4 * r); stroke(ctx, INK, 2.4)
    ctx.new_path()
    ctx.restore()


def person_bed(ctx, st, p, t):
    """in bed. p['sit'] 0 = lying (head on pillow), 1 = sitting up. hand targets optional."""
    sit = clamp(p.get("sit", 0.0))
    hip = (lerp(350, 420, sit), lerp(628, 640, sit))
    ang = lerp(-math.pi / 2 + 0.12, -0.05, ease(sit))       # torso direction from hip to neck (0 = up)
    L = 128
    neck = (hip[0] + L * math.sin(ang), hip[1] - L * math.cos(ang))
    head = (neck[0] + 46 * math.sin(ang), neck[1] - 46 * math.cos(ang))
    # torso
    ctx.move_to(*hip); ctx.line_to(*neck); stroke(ctx, PJ, 46)
    draw_duvet(ctx, st)
    face = p.get("face", "r")
    draw_face(ctx, head[0], head[1], 40, face if sit > 0.4 else "f", p.get("eyes", "closed"), t, p.get("mood", 0))
    # arms
    sh = (neck[0] + 10 * math.cos(ang), neck[1] + 10 * math.sin(ang))
    for hk in ("hand_r", "hand_l"):
        tgt = p.get(hk)
        if tgt is None:
            continue
        el, hd = _ik(sh[0], sh[1], tgt[0], tgt[1], 72, 70, bend=-1 if hk == "hand_r" else 1)
        poly(ctx, [sh, el, hd]); stroke(ctx, PJ_D if hk == "hand_l" else PJ, 20)
        circle(ctx, hd[0], hd[1], 12); fill(ctx, SKIN)
    return head


def person_stand(ctx, st, p, t):
    """standing / walking. p: x, foot (y), face, walk (phase or None), hand_r/hand_l targets, lean."""
    x, fy = p["x"], p.get("foot", 872)
    face = p.get("face", "r")
    sgn = 1 if face == "r" else -1 if face == "l" else 0
    walk = p.get("walk")
    bob = 4 * abs(math.sin(walk * math.pi)) if walk is not None else 0
    hip = (x, fy - 168 - bob)
    lean = p.get("lean", 0.0)
    neck = (hip[0] + 140 * math.sin(lean), hip[1] - 140 * math.cos(lean))
    head = (neck[0] + 48 * math.sin(lean), neck[1] - 48 * math.cos(lean))
    # legs
    for i, side in enumerate((-1, 1)):
        sw = 0.0 if walk is None else math.sin(walk * math.pi + i * math.pi) * 0.42
        lift = 10 * max(0.0, math.sin(walk * math.pi + i * math.pi)) if walk is not None else 0
        foot = (x + 14 * side + 120 * math.sin(sw), fy - lift)
        kn, ft = _ik(hip[0], hip[1] + 4, foot[0], foot[1], 88, 88, bend=-(sgn or 1))
        poly(ctx, [hip, kn, ft]); stroke(ctx, PJ_D if i == 0 else PJ, 26)
        ctx.move_to(ft[0], ft[1]); ctx.line_to(ft[0] + 20 * (sgn or 1), ft[1]); stroke(ctx, SKIN_D, 14)
    ctx.move_to(*hip); ctx.line_to(*neck); stroke(ctx, PJ, 54)
    sh = (neck[0], neck[1] + 14)
    for hk, col in (("hand_l", PJ_D), ("hand_r", PJ)):
        tgt = p.get(hk)
        if tgt is None:
            sw = 0.0 if walk is None else math.sin(walk * math.pi + (0 if hk == "hand_r" else math.pi)) * 0.5
            tgt = (sh[0] + 40 * math.sin(sw) + (8 if hk == "hand_r" else -8), sh[1] + 138)
        el, hd = _ik(sh[0], sh[1], tgt[0], tgt[1], 74, 72, bend=sgn if sgn else 1)
        poly(ctx, [sh, el, hd]); stroke(ctx, col, 20)
        circle(ctx, hd[0], hd[1], 12); fill(ctx, SKIN)
    # head last: a reaching arm passes behind it, never across the face
    draw_face(ctx, head[0], head[1], 40, face, p.get("eyes", "open"), t, p.get("mood", 0))
    return head


# ---------------------------------------------------------------- scene
def draw_room(ctx, st, t, cam=CAM_FULL):
    ctx.save(); apply_cam(ctx, cam)
    draw_shell(ctx, st)
    draw_window(ctx, st)
    draw_curtain(ctx, st)
    draw_sill(ctx, st)
    draw_bed(ctx, st)
    draw_nightstand(ctx, st)
    draw_table(ctx, st)
    draw_chair(ctx, st)
    lit = 0.55 + 0.45 * st["light"]
    # alarm clock
    if st["alarm"] == "sill":
        draw_alarm(ctx, *ALARM_SILL, 1.0, st["alarm_ring"], t, lit)
    elif st["alarm"] == "night":
        draw_alarm(ctx, ALARM_NIGHT[0] - 20, ALARM_NIGHT[1] - 10, 0.9, st["alarm_ring"], t, lit)
    # notebook + mug on the table
    draw_notebook(ctx, *NOTE_TABLE, 1.0, st["note"], lit)
    if st["mug"] == "table":
        draw_mug(ctx, *MUG_TABLE, 1.0, st["mug_fill"], st["steam"], t, 0.0, lit, st.get("mug_level", 1.0))
    # phone at its place
    ph = st["phone"]
    if ph == "night":
        draw_phone(ctx, 790, 690, 1.0, st["phone_glow"], st["phone_face_down"], -1.45, lit)
    elif ph == "pillow":
        draw_phone(ctx, 318, 592, 1.0, st["phone_glow"], False, -1.45, lit)
    elif ph == "sill":
        draw_phone(ctx, 1118, 586, 1.0, 0.0, True, -1.5708, lit)
    # person
    p = st["person"]
    head = None
    if p is None or p.get("mode") == "away":
        draw_duvet(ctx, st)
    elif p["mode"] == "bed":
        head = person_bed(ctx, st, p, t)
    else:
        draw_duvet(ctx, st)
        head = person_stand(ctx, st, p, t)
    # held objects
    if p is not None:
        hold = p.get("hold")
        if hold == "phone":
            hx, hy = p["hand_r"]
            draw_phone(ctx, hx + 6, hy - 18, 1.0, st["phone_glow"], False, p.get("phone_ang", -0.3), lit)
        if st["mug"] == "hand" and p.get("hand_r") is not None:
            hx, hy = p["hand_r"]
            draw_mug(ctx, hx - 8, hy + 30, 1.0, st["mug_fill"], st["steam"], t, st["mug_tilt"], lit, st.get("mug_level", 1.0))
    if st.get("extra"):
        st["extra"](ctx, st, t)
    # darkness, then light that cuts through it
    dark = (1 - st["light"]) * 0.55 + st["night"] * 0.25
    dark *= 1 - 0.75 * st["ceiling"]
    if dark > 0:
        ctx.rectangle(-400, -400, W + 800, H + 800); fill(ctx, hexc("#04131A"), dark)
    if st["ceiling"] > 0:
        glow(ctx, LAMP[0], 120, 900, hexc("#FFE7B8"), 0.22 * st["ceiling"])
        glow(ctx, LAMP[0], 112, 110, hexc("#FFF4DA"), 0.8 * st["ceiling"])
    light_beam(ctx, st)
    if ph in ("pillow",) and st["phone_glow"] > 0:
        glow(ctx, 318, 592, 160, hexc("#9FD3FF"), 0.25 * st["phone_glow"])
    if p is not None and p.get("hold") == "phone" and st["phone_glow"] > 0:
        hx, hy = p["hand_r"]
        glow(ctx, hx, hy - 20, 200, hexc("#9FD3FF"), 0.3 * st["phone_glow"])
    ctx.restore()
    return head
