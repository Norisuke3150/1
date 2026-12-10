"""ep06 world pieces: classroom windows with the tree, other locations, back views, desk props (test sheets, phones, timer,
stickies, bag), diagram helpers.  All in 1920x1080 design units."""
import math, random
import cairo
from common import *
from room import DESK_Y
from chars import HAIR, CAP_GREEN, Character, default_pose, idle
from props import timer as _timer, paper as _paper
from props3 import phone_down, phone_flat_up, RED, NAVY_TXT

YELLOW = hexc("#ffd84d")
SKY = {"day": (hexc("#7fb8e0"), hexc("#d4ecf7")), "evening": (hexc("#e9875a"), hexc("#f6c98a")),
       "morning": (hexc("#9cc9ea"), hexc("#eaf4f6")), "night": (hexc("#0d1626"), hexc("#1c2a44"))}
LEAF = {"day": hexc("#4f9a5a"), "evening": hexc("#6b6a3a"), "morning": hexc("#5aa765"), "night": hexc("#1f3326")}
WIN = [(232, 62, 470, 196), (1218, 62, 470, 196)]        # x, y, w, h (world) – above the moulding rail (y 272)


# ============================================================================ tree / window
def tree(ctx, x, y, s, t, tod="day", sway=1.0):
    """trunk base at (x, y)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    trunk = hexc("#6b4a33") if tod != "night" else hexc("#2a2420")
    ctx.move_to(-16, 0); ctx.curve_to(-14, -80, -10, -150, -6, -210); ctx.line_to(8, -210); ctx.curve_to(12, -150, 16, -80, 18, 0)
    ctx.close_path(); fill_stroke(ctx, trunk, INK, 4)
    line(ctx, [(-4, -150), (-50, -205)], trunk, 10); line(ctx, [(4, -170), (48, -222)], trunk, 9)
    leaf = LEAF[tod]
    blobs = [(-60, -230, 62), (0, -270, 78), (62, -236, 60), (-30, -300, 56), (34, -306, 54), (-80, -270, 44), (84, -280, 42)]
    for i, (bx, by, r) in enumerate(blobs):
        dx = math.sin(t * 1.3 + i * 0.9) * 5 * sway; dy = math.cos(t * 1.1 + i) * 2 * sway
        circle(ctx, bx + dx, by + dy, r); fill_stroke(ctx, shade(leaf, 0.85 + 0.06 * (i % 3)), INK, 4)
    for i, (bx, by, r) in enumerate(blobs[:5]):
        dx = math.sin(t * 1.3 + i * 0.9) * 5 * sway
        circle(ctx, bx + dx - r * 0.3, by - r * 0.35, r * 0.35); ctx.set_source_rgba(*shade(leaf, 1.25)[:3], 0.55); ctx.fill()
    ctx.restore()


def clouds(ctx, x0, y0, w, h, t, tod="day", speed=6.0):
    a = 0.85 if tod != "night" else 0.15
    col = hexc("#ffffff") if tod != "evening" else hexc("#ffe2c4")
    for i, (u, v, r) in enumerate([(0.1, 0.25, 26), (0.55, 0.18, 32), (0.85, 0.4, 22), (0.35, 0.5, 18)]):
        cx = x0 + ((u * w + t * speed * (1 + 0.2 * i)) % (w + 160)) - 80
        cy = y0 + v * h
        for dx, dy, rr in ((0, 0, r), (r * 0.9, 4, r * 0.8), (-r * 0.9, 6, r * 0.7)):
            circle(ctx, cx + dx, cy + dy, rr); ctx.set_source_rgba(*col[:3], a); ctx.fill()


def window_view(ctx, x, y, w, h, t, tod="day", with_tree=True, tree_x=0.5, tree_s=0.55, frame=12):
    """a window: sky, clouds, the tree, frame + mullions (world or screen coords)."""
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    top, bot = SKY[tod]
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bot)
    ctx.set_source(g); ctx.paint()
    if tod == "evening":
        radial_glow(ctx, x + w * 0.8, y + h * 0.85, h * 0.9, hexc("#ffd27a"), 0.7)
    clouds(ctx, x, y, w, h * 0.6, t, tod)
    # far hills
    ctx.move_to(x, y + h); ctx.curve_to(x + w * 0.3, y + h * 0.78, x + w * 0.6, y + h * 0.86, x + w, y + h * 0.74); ctx.line_to(x + w, y + h)
    ctx.close_path(); ctx.set_source_rgba(*shade(LEAF[tod], 0.7)[:3], 0.55); ctx.fill()
    if with_tree:
        tree(ctx, x + w * tree_x, y + h + 6, tree_s * h / 196, t, tod)
    if tod == "night":
        ctx.set_source_rgba(0, 0, 0, 0.25); ctx.paint()
    ctx.restore()
    # frame
    ctx.rectangle(x, y, w, h); ctx.set_source_rgba(*hexc("#e7ecf3")); ctx.set_line_width(frame); ctx.stroke()
    line(ctx, [(x + w / 2, y), (x + w / 2, y + h)], hexc("#e7ecf3"), frame * 0.6, cairo.LINE_CAP_BUTT)
    ctx.rectangle(x - frame / 2 - 2, y - frame / 2 - 2, w + frame + 4, h + frame + 4); ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
    rrect(ctx, x - 16, y + h + frame / 2, w + 32, 12, 4); fill_stroke(ctx, hexc("#cfd6e2"), INK, 3)


def class_windows(ctx, t, tod="day"):
    """the two high classroom windows (world coords); the tree lives in the right one (Miho's side)."""
    for i, (x, y, w, h) in enumerate(WIN):
        window_view(ctx, x, y, w, h, t, tod, with_tree=(i == 1), tree_x=0.62, tree_s=0.42)


# ============================================================================ other locations
def bg_grad(ctx, top, bottom):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bottom)
    ctx.set_source(g); ctx.paint()


def hallway(ctx, t):
    bg_grad(ctx, hexc("#2c3d5a"), hexc("#1b2638"))
    # perspective corridor: floor, wall windows on the left, lockers on the right
    ctx.move_to(0, H); ctx.line_to(760, 600); ctx.line_to(1160, 600); ctx.line_to(W, H); ctx.close_path()
    ctx.set_source_rgba(*hexc("#3a4a66")); ctx.fill()
    for i in range(6):
        u = i / 6
        y = 600 + (H - 600) * u ** 1.6
        line(ctx, [(760 - 760 * u ** 1.6, y), (1160 + 760 * u ** 1.6, y)], hexc("#2f3d56"), 3)
    for i in range(4):          # windows on the left wall
        x0 = 40 + i * 180; x1 = x0 + 130
        y0 = 160 + i * 70; y1 = 520 - i * 10
        ctx.move_to(x0, y0); ctx.line_to(x1, y0 + 40); ctx.line_to(x1, y1 - 10); ctx.line_to(x0, y1); ctx.close_path()
        g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *hexc("#8fc2e6")); g.add_color_stop_rgba(1, *hexc("#d8eef8"))
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*INK); ctx.set_line_width(4); ctx.stroke()
    for i in range(7):          # lockers on the right wall
        x0 = 1240 + i * 100
        ctx.rectangle(x0, 240 - i * 20, 92, 420 + i * 40); fill_stroke(ctx, hexc("#4f6688"), INK, 3)
        line(ctx, [(x0 + 70, 420), (x0 + 70, 470)], hexc("#c9d3e2"), 5)
    # sunlight patches on the floor
    for i in range(3):
        ctx.move_to(300 + i * 160, 900 - i * 60); ctx.line_to(520 + i * 150, 860 - i * 60); ctx.line_to(600 + i * 140, 980 - i * 70)
        ctx.line_to(360 + i * 150, 1040 - i * 70); ctx.close_path(); ctx.set_source_rgba(1, 0.95, 0.75, 0.12); ctx.fill()


def station(ctx, t, train=0.0):
    bg_grad(ctx, hexc("#e58b5f"), hexc("#f3c48b"))
    radial_glow(ctx, 1500, 520, 520, hexc("#ffe0a0"), 0.7)
    # far city silhouette
    rnd = random.Random(4)
    x = 0
    while x < W:
        bw = rnd.randint(60, 140); bh = rnd.randint(80, 220)
        ctx.rectangle(x, 560 - bh, bw, bh + 40); ctx.set_source_rgba(*hexc("#7a4a52")[:3], 0.55); ctx.fill(); x += bw + 6
    # tracks
    ctx.rectangle(0, 600, W, 90); ctx.set_source_rgba(*hexc("#4a3a44")); ctx.fill()
    for i in range(0, W, 60):
        ctx.rectangle(i, 640, 34, 10); ctx.set_source_rgba(*hexc("#2e2630")); ctx.fill()
    line(ctx, [(0, 628), (W, 628)], hexc("#c9c3cf"), 5); line(ctx, [(0, 668), (W, 668)], hexc("#c9c3cf"), 5)
    if train > 0:
        tx = W - ease_out(train) * (W + 400)
        rrect(ctx, tx, 400, 2200, 250, 26); fill_stroke(ctx, hexc("#dfe6ef"), INK, 5)
        ctx.rectangle(tx, 560, 2200, 26); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
        for k in range(14):
            rrect(ctx, tx + 60 + k * 150, 430, 110, 90, 10); fill_stroke(ctx, hexc("#9fc4e6"), INK, 3)
    # platform
    ctx.move_to(0, 690); ctx.line_to(W, 690); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    ctx.set_source_rgba(*hexc("#8d8794")); ctx.fill()
    ctx.rectangle(0, 690, W, 22); ctx.set_source_rgba(*hexc("#f1d34a")); ctx.fill()
    for i in range(0, W, 46):
        circle(ctx, i + 20, 701, 4); ctx.set_source_rgba(*hexc("#c9a92c")); ctx.fill()
    # roof pillar + sign
    ctx.rectangle(260, 0, 34, 690); fill_stroke(ctx, hexc("#5c5866"), INK, 3)
    rrect(ctx, 120, 150, 320, 70, 10); fill_stroke(ctx, hexc("#f4f6fa"), INK, 4)
    draw_text(ctx, "のぼり　2番線", 280, 185, 30, hexc("#2c3d5a"), "K")


def night_room(ctx, t, glow=0.0):
    """Ryo's dark bedroom seen from the bed: ceiling + window frame, faint."""
    bg_grad(ctx, hexc("#0a1220"), hexc("#141f33"))
    ctx.rectangle(0, 0, W, 330); ctx.set_source_rgba(*hexc("#0e1828")); ctx.fill()
    line(ctx, [(0, 330), (W, 330)], hexc("#22314a"), 4)
    circle(ctx, 960, 150, 70); ctx.set_source_rgba(*hexc("#1c2a42")); ctx.fill()   # ceiling light (off)
    circle(ctx, 960, 150, 70); ctx.set_source_rgba(*INK); ctx.set_line_width(3); ctx.stroke()
    # window with moonlight
    ctx.rectangle(1460, 380, 300, 260); ctx.set_source_rgba(*hexc("#1a2a48")); ctx.fill()
    ctx.rectangle(1460, 380, 300, 260); ctx.set_source_rgba(*hexc("#2c3d5a")); ctx.set_line_width(10); ctx.stroke()
    line(ctx, [(1610, 380), (1610, 640)], hexc("#2c3d5a"), 8)
    radial_glow(ctx, 1700, 430, 60, hexc("#dfe9ff"), 0.6)
    if glow > 0:
        g = cairo.RadialGradient(960, 330, 10, 960, 330, 900)
        g.add_color_stop_rgba(0, 0.85, 0.92, 1.0, 0.45 * glow); g.add_color_stop_rgba(1, 0.85, 0.92, 1.0, 0)
        ctx.set_source(g); ctx.paint()


def exterior_night(ctx, t, lit=(False, True)):
    bg_grad(ctx, hexc("#0b1424"), hexc("#1b2638"))
    for i in range(40):
        rnd = random.Random(i)
        circle(ctx, rnd.uniform(0, W), rnd.uniform(0, 420), rnd.uniform(1, 2.5))
        ctx.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(t * 2 + i)); ctx.fill()
    circle(ctx, 1640, 160, 54); ctx.set_source_rgba(*hexc("#f3f0dc")); ctx.fill()
    # two houses: Miho (left, dark window) / Ryo (right, lit window)
    for k, (x, w, h) in enumerate(((330, 520, 420), (1120, 520, 420))):
        ctx.move_to(x - 30, 1000 - h); ctx.line_to(x + w / 2, 1000 - h - 170); ctx.line_to(x + w + 30, 1000 - h); ctx.close_path()
        fill_stroke(ctx, hexc("#2a3248"), INK, 5)
        ctx.rectangle(x, 1000 - h, w, h); fill_stroke(ctx, hexc("#33405c"), INK, 5)
        on = lit[k]
        rrect(ctx, x + w / 2 - 90, 1000 - h + 90, 180, 130, 6)
        fill_stroke(ctx, hexc("#ffe3a0") if on else hexc("#141c2c"), INK, 5)
        if on:
            radial_glow(ctx, x + w / 2, 1000 - h + 155, 260, hexc("#ffd98a"), 0.35)
        line(ctx, [(x + w / 2, 1000 - h + 90), (x + w / 2, 1000 - h + 220)], INK, 4)
        rrect(ctx, x + 70, 1000 - 170, 90, 170, 6); fill_stroke(ctx, hexc("#24304a"), INK, 4)
    ctx.rectangle(0, 1000, W, 80); ctx.set_source_rgba(*hexc("#141c2c")); ctx.fill()


# ============================================================================ characters seen from behind
def back_view(ctx, cid, x, y, s=1.0, t=0.0, alpha=1.0, turn=0.0):
    """upper body from behind; (x, y) = waist centre. turn: -1..1 head turned a little."""
    col = COL[cid]; hc = HAIR[cid]
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    bob = math.sin(t * 1.5 + ORDER.index(cid) if cid in ORDER else t) * 1.5
    ctx.move_to(-86, -168); ctx.curve_to(-112, -160, -118, -120, -120, -60); ctx.line_to(-126, 40); ctx.line_to(126, 40)
    ctx.line_to(120, -60); ctx.curve_to(118, -120, 112, -160, 86, -168); ctx.curve_to(40, -184, -40, -184, -86, -168); ctx.close_path()
    fill_stroke(ctx, col, INK, 5)
    ctx.move_to(-20, -170); ctx.line_to(-20, 40); ctx.set_source_rgba(*shade(col, 0.82)); ctx.set_line_width(3); ctx.stroke()
    if cid == "takuya":      # hood lying on the back
        ctx.move_to(-70, -172); ctx.curve_to(-70, -90, 70, -90, 70, -172); ctx.close_path(); fill_stroke(ctx, shade(col, 0.8), INK, 4)
    ctx.rectangle(-18, -206, 36, 40); fill_stroke(ctx, SKIN_SH, INK, 4)
    ctx.translate(turn * 10, -272 + bob)
    for sd in (-1, 1):
        ellipse(ctx, sd * 76, 8, 13, 18); fill_stroke(ctx, SKIN, INK, 4)
    if cid == "miho":
        ctx.move_to(-92, 0); ctx.curve_to(-100, -80, -60, -108, 0, -108); ctx.curve_to(60, -108, 100, -80, 92, 0)
        ctx.curve_to(94, 50, 90, 80, 74, 90); ctx.line_to(-74, 90); ctx.curve_to(-90, 80, -94, 50, -92, 0); ctx.close_path()
        fill_stroke(ctx, hc, INK, 5)
        ctx.save(); ctx.translate(62, -54); ctx.rotate(0.6)
        rrect(ctx, -26, -8, 52, 16, 8); fill_stroke(ctx, hexc("#f4c53d"), INK, 4); ctx.restore()
    elif cid == "senpai":
        ctx.move_to(-94, 0); ctx.curve_to(-104, -84, -60, -110, 0, -110); ctx.curve_to(60, -110, 104, -84, 94, 0)
        ctx.curve_to(100, 70, 96, 130, 80, 160); ctx.line_to(-80, 160); ctx.curve_to(-96, 130, -100, 70, -94, 0); ctx.close_path()
        fill_stroke(ctx, hc, INK, 5)
    else:
        ellipse(ctx, 0, -6, 84, 90); fill_stroke(ctx, hc, INK, 5)
        for k in range(5):     # hair strands so the back of the head never reads as a face
            xx = -48 + k * 24
            ctx.move_to(xx, -60); ctx.curve_to(xx - 6, -10, xx + 4, 40, xx - 2, 76)
            ctx.set_source_rgba(*shade(hc, 0.7)); ctx.set_line_width(3.5); ctx.stroke()
        if cid == "ryo":
            for sd in (-1, 1):
                line(ctx, [(sd * 72, -8), (sd * 82, 0)], hexc("#2a2f3a"), 5)
        if cid == "akira":
            ctx.move_to(-86, -36); ctx.curve_to(-40, -20, 40, -20, 86, -36); ctx.line_to(86, -12); ctx.curve_to(40, 4, -40, 4, -86, -12)
            ctx.close_path(); fill_stroke(ctx, hexc("#f6f7fb"), INK, 4)
            sw = math.sin(t * 3.1) * 6
            for dx, dy in ((-18, 70 + sw), (16, 66 - sw)):
                ctx.move_to(0, -18); ctx.curve_to(dx * 0.5, 20, dx, dy - 20, dx + 6, dy); ctx.line_to(dx - 8, dy + 4)
                ctx.curve_to(dx * 0.4 - 6, 30, -8, 10, -6, -14); ctx.close_path(); fill_stroke(ctx, hexc("#f6f7fb"), INK, 3.5)
            circle(ctx, 0, -18, 12); fill_stroke(ctx, hexc("#ffffff"), INK, 4)
        if cid == "takuya":
            ctx.move_to(-90, -30); ctx.curve_to(-94, -110, -40, -128, 0, -128); ctx.curve_to(40, -128, 94, -110, 90, -30)
            ctx.close_path(); fill_stroke(ctx, CAP_GREEN, INK, 5)
            rrect(ctx, -26, -44, 52, 22, 10); fill_stroke(ctx, hc, INK, 3)     # strap opening
            line(ctx, [(-24, -34), (24, -34)], shade(CAP_GREEN, 0.6), 4)
            circle(ctx, 0, -126, 7); fill_stroke(ctx, COL["takuya"], INK, 3)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


# ============================================================================ props
def sheet(ctx, x, y, s=1.0, alpha=1.0, rot=0.0, label="答案", blanks=0, filled=0, flip=0.0, pages=1):
    """test sheet stack lying on the desk (world). blanks: empty boxes drawn at the bottom rows."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s * 0.62); ctx.push_group()
    for k in range(min(pages, 4) - 1, -1, -1):
        rrect(ctx, -70 + k * 5, -110 - k * 4, 140, 110, 4); fill_stroke(ctx, shade(PAPER, 1 - 0.04 * k), INK, 3)
    if label:
        draw_text(ctx, label, -58, -96, 18, hexc("#2c3d5a"), "K", anchor="l")
    for i in range(4):
        yy = -76 + i * 18
        line(ctx, [(-58, yy), (34, yy)], hexc("#a9b3c6"), 2.5)
        rrect(ctx, 40, yy - 7, 20, 14, 2)
        filled_i = i < filled
        ctx.set_source_rgba(*(hexc("#2c3d5a") if filled_i else hexc("#ffffff"))); ctx.fill_preserve()
        ctx.set_source_rgba(*INK); ctx.set_line_width(2); ctx.stroke()
    for i in range(blanks):
        rrect(ctx, -58 + i * 34, -12, 26, 10, 2); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill_preserve()
        ctx.set_source_rgba(*RED); ctx.set_line_width(2.5); ctx.stroke()
    if flip > 0:     # turning page corner
        ctx.move_to(70, -110); ctx.line_to(70 - 60 * flip, -110); ctx.line_to(70, -110 + 50 * flip); ctx.close_path()
        fill_stroke(ctx, shade(PAPER, 0.9), INK, 2.5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def kitchen_timer(ctx, x, y, r=34, remain=15.0, ring=0.0, t=0.0, alpha=1.0, label=None):
    _timer(ctx, x, y, r=r, remain=remain, ring=ring, t=t, alpha=alpha, label=label)


def hand_phone(ctx, x, y, s=1.0, glow=1.0, alpha=1.0, rot=-0.12):
    """phone held up in a hand (world), screen towards the face; glow lights the face."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.push_group()
    if glow > 0:
        radial_glow(ctx, 0, -60, 140, hexc("#bfe0ff"), 0.35 * glow)
    rrect(ctx, -26, -48, 52, 92, 10); fill_stroke(ctx, hexc("#20242d"), INK, 4)
    rrect(ctx, -21, -42, 42, 80, 6); ctx.set_source_rgba(*mix(hexc("#33405c"), hexc("#d8ecff"), glow)); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def bag(ctx, x, y, s=1.0, zip_k=1.0, phone_in=0.0, alpha=1.0):
    """Takuya's bag on the desk; zip_k: 0 open .. 1 closed."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.move_to(-80, 0); ctx.curve_to(-86, -60, -70, -96, -40, -100); ctx.line_to(40, -100); ctx.curve_to(70, -96, 86, -60, 80, 0)
    ctx.close_path(); fill_stroke(ctx, hexc("#3e5d4a"), INK, 4)
    ctx.move_to(-40, -100); ctx.curve_to(-30, -140, 30, -140, 40, -100); ctx.set_source_rgba(*INK); ctx.set_line_width(8); ctx.stroke()
    if phone_in > 0:
        rrect(ctx, -20, -100 - 50 * (1 - phone_in), 40, 70, 8); fill_stroke(ctx, hexc("#20242d"), INK, 3)
    line(ctx, [(-56, -96), (56, -96)], hexc("#22332a"), 6)
    zx = -56 + 112 * clamp(zip_k)
    line(ctx, [(-56, -96), (zx, -96)], hexc("#c9d3e2"), 3)
    rrect(ctx, zx - 6, -104, 12, 20, 3); fill_stroke(ctx, hexc("#e0b13e"), INK, 2.5)
    rrect(ctx, -46, -60, 92, 40, 10); ctx.set_source_rgba(*hexc("#35503f")); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def yellow_sticky(ctx, x, y, rows, s=1.0, alpha=1.0, rot=-0.04, k_rows=None, strike=0.0, rewrite=0.0, size=26, w=300, title=""):
    """Miho's yellow sticky: rows of text (screen or world)."""
    if alpha <= 0:
        return
    n = len(rows)
    h = 30 + n * (size + 16) + (size + 10 if title else 0)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.push_group()
    ctx.rectangle(-w / 2 + 6, -h / 2 + 8, w, h); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    ctx.rectangle(-w / 2, -h / 2, w, h); fill_stroke(ctx, YELLOW, INK, 3.5)
    ctx.rectangle(-w / 2, -h / 2, w, 14); ctx.set_source_rgba(*shade(YELLOW, 0.88)); ctx.fill()
    y0 = -h / 2 + 22 + size / 2
    if title:
        draw_text(ctx, title, 0, y0, size, NAVY_TXT, "K"); y0 += size + 10
    for i, r in enumerate(rows):
        k = 1.0 if k_rows is None else clamp(k_rows[i])
        if k <= 0:
            continue
        yy = y0 + i * (size + 16)
        tw, _ = draw_text(ctx, r, -w / 2 + 18, yy + (1 - k) * 6, size, NAVY_TXT, "K", anchor="l", alpha=k)
        if i == 1 and strike > 0:
            line(ctx, [(-w / 2 + 14, yy), (-w / 2 + 14 + (tw + 10) * clamp(strike), yy)], RED, 4)
    if rewrite > 0 and n > 1:
        yy = y0 + 1 * (size + 16)
        draw_text(ctx, "スマホを見ない", w / 2 - 14, yy + size * 0.95, int(size * 0.8), RED, "K", anchor="r", alpha=clamp(rewrite))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def frame_box(ctx, x, y, w, h, k=1.0, col=TEXT, fill=None, dashed=False):
    """the 'white blank frame' used in the diagrams."""
    if k <= 0:
        return
    rrect(ctx, x, y, w, h, 18)
    if fill is not None:
        ctx.set_source_rgba(*fill[:3], fill[3] * k); ctx.fill_preserve()
    if dashed:
        ctx.set_dash([14, 10])
    ctx.set_source_rgba(*col[:3], 0.9 * k); ctx.set_line_width(4); ctx.stroke(); ctx.set_dash([])


def pop(t, t0, d=0.35):
    return back_out(lin(t, t0, t0 + d)) if t > t0 else 0.0
