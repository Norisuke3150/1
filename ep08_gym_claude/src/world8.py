"""ep08 world pieces: classroom windows, locations (library, kitchen, riverside, rooms), back views, study props
(blank A4, reading packet, markers, summary note, word cards, envelope + prediction cards, tablet).  1920x1080 design units."""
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


# ============================================================================ ep08 study props
BLUE_M, RED_M, YEL_M = hexc("#3f7fc4"), hexc("#e0524a"), hexc("#f2cf3a")
PEN_INK = hexc("#2c3d5a")


def scribble(ctx, x, y, w, seed=0, col=PEN_INK, lw=2.6, alpha=1.0):
    """one handwritten line (a wavy stroke)."""
    rnd = random.Random(seed)
    ctx.move_to(x, y)
    xx = x
    while xx < x + w:
        st = rnd.uniform(8, 16)
        ctx.curve_to(xx + st * 0.3, y - rnd.uniform(2, 6), xx + st * 0.7, y + rnd.uniform(2, 6), min(x + w, xx + st), y + rnd.uniform(-1.5, 1.5))
        xx += st
    ctx.set_source_rgba(*col[:3], alpha); ctx.set_line_width(lw); ctx.stroke()


def a4(ctx, x, y, s=1.0, rows=0.0, n_rows=10, date="", alpha=1.0, rot=0.0, title="", marks=(), seed=0, write_x=None, persp=1.0,
       first_line=0.0):
    """white A4 (portrait) centred at (x, y). rows: how many handwritten rows (fractional = row being written).
    date: 「月」「水」「木」 tag at top-right.  marks: row indices with a small red check (書けなかった印).
    first_line: 0..1 a single short line started on row 0 (the last shot)."""
    if alpha <= 0:
        return
    w, h = 210, 297
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s * persp); ctx.push_group()
    ctx.rectangle(-w / 2 + 5, -h / 2 + 7, w, h); ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    ctx.rectangle(-w / 2, -h / 2, w, h); fill_stroke(ctx, hexc("#fbfbf7"), INK, 3)
    if title:
        draw_text(ctx, title, -w / 2 + 16, -h / 2 + 22, 15, PEN_INK, "K", anchor="l")
    if date:
        circle(ctx, w / 2 - 26, -h / 2 + 24, 15); fill_stroke(ctx, hexc("#fbfbf7"), RED, 2.5)
        draw_text(ctx, date, w / 2 - 26, -h / 2 + 24, 17, RED, "K")
    y0 = -h / 2 + 52
    full = int(rows)
    for i in range(min(n_rows, int(math.ceil(rows)))):
        frac = 1.0 if i < full else rows - full
        lw_ = (w - 40) * (0.55 + 0.4 * random.Random(seed * 31 + i).random()) * frac
        scribble(ctx, -w / 2 + 18, y0 + i * 23, lw_, seed=seed * 97 + i)
    if first_line > 0:
        scribble(ctx, -w / 2 + 18, y0, 70 * first_line, seed=seed + 5)
    for i in marks:
        yy = y0 + i * 23
        ctx.move_to(w / 2 - 34, yy - 2); ctx.line_to(w / 2 - 28, yy + 4); ctx.line_to(w / 2 - 16, yy - 8)
        ctx.set_source_rgba(*RED); ctx.set_line_width(3); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def clip_stack(ctx, x, y, s=1.0, dates=("月", "水", "木"), alpha=1.0, card=0.0, rot=0.0):
    """Miho's dated blank sheets clipped together (+ her prediction card 「14」 clipped on top when card > 0)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    for i, d in enumerate(dates):
        a4(ctx, -18 + i * 16, -10 + i * 8, 1.0, rows=8 + i, date=d, seed=11 + i, rot=(-0.05, 0.02, -0.02)[i % 3])
    if card > 0:
        pred_card(ctx, 58, -70, 0.9, "14", alpha=card, rot=0.12)
    rrect(ctx, -26, -170, 52, 26, 6); fill_stroke(ctx, hexc("#b9c2d0"), INK, 3)     # clip
    line(ctx, [(-14, -160), (14, -160)], INK, 3)
    ctx.restore()


def reading(ctx, x, y, s=1.0, hl=0.0, alpha=1.0, rot=0.0, face_down=False, title=True, persp=1.0, marks=0):
    """the 4-page reading 『深海の生き物』 (stapled). hl: 0..1 how much is highlighted in three colours."""
    if alpha <= 0:
        return
    w, h = 210, 297
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s * persp); ctx.push_group()
    for k in (3, 2, 1):
        ctx.rectangle(-w / 2 + k * 4, -h / 2 + k * 4, w, h); fill_stroke(ctx, shade(PAPER, 1 - 0.03 * k), INK, 2.5)
    ctx.rectangle(-w / 2, -h / 2, w, h); fill_stroke(ctx, PAPER if not face_down else hexc("#e9e4d6"), INK, 3)
    if face_down:
        draw_text(ctx, "（裏）", 0, 0, 20, hexc("#a29a88"), "K")
    else:
        if title:
            draw_text(ctx, "深海の生き物", 0, -h / 2 + 26, 20, PEN_INK, "K")
        cols = (BLUE_M, RED_M, YEL_M)
        rnd = random.Random(7)
        for i in range(11):
            yy = -h / 2 + 58 + i * 21
            ww = w - 40 - rnd.uniform(0, 40)
            if hl > 0 and rnd.random() < 0.75:
                kk = clamp(hl * 11 - i * 0.8)
                if kk > 0:
                    c = cols[rnd.randrange(3)]
                    ctx.rectangle(-w / 2 + 18, yy - 8, ww * kk, 16); ctx.set_source_rgba(*c[:3], 0.45); ctx.fill()
            line(ctx, [(-w / 2 + 20, yy), (-w / 2 + 20 + ww, yy)], hexc("#8d96a8"), 3)
        for i in range(marks):
            yy = -h / 2 + 58 + (2 + i * 3) * 21
            circle(ctx, w / 2 - 14, yy, 7); ctx.set_source_rgba(*RED); ctx.set_line_width(2.5); ctx.stroke()
    rrect(ctx, -w / 2 + 8, -h / 2 + 6, 18, 5, 2); ctx.set_source_rgba(*hexc("#9aa3b2")); ctx.fill()   # staple
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def marker(ctx, x, y, col, s=1.0, rot=0.0, cap=True, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -9, -60, 18, 92, 6); fill_stroke(ctx, hexc("#f4f6fa"), INK, 3)
    ctx.rectangle(-9, -10, 18, 20); ctx.set_source_rgba(*col); ctx.fill()
    if cap:
        rrect(ctx, -10, -66, 20, 34, 6); fill_stroke(ctx, col, INK, 3)
    else:
        ctx.move_to(-6, -60); ctx.line_to(6, -60); ctx.line_to(3, -74); ctx.line_to(-3, -74); ctx.close_path(); fill_stroke(ctx, col, INK, 2.5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def markers3(ctx, x, y, s=1.0, caps_off=0.0, alpha=1.0):
    """the three markers (blue, red, yellow); caps_off: caps lined up next to them."""
    for i, c in enumerate((BLUE_M, RED_M, YEL_M)):
        marker(ctx, x + i * 30 * s, y, c, s=0.8 * s, rot=1.45, cap=caps_off < 0.5, alpha=alpha)
        if caps_off >= 0.5:
            rrect(ctx, x + i * 30 * s - 10 * s, y + 46 * s, 20 * s, 30 * s, 6 * s); fill_stroke(ctx, c, INK, 2.5)


def tally(ctx, x, y, n, s=1.0, alpha=1.0, blur=True):
    """正の字 strokes (n strokes); drawn soft so the count can't be read exactly."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    strokes = [((0, 0), (22, 0)), ((11, 0), (11, 30)), ((11, 14), (20, 14)), ((3, 12), (3, 30)), ((0, 30), (22, 30))]
    for k in range(int(n)):
        g, j = divmod(k, 5)
        a, b = strokes[j]
        ox = g * 30
        for d in ((0, 0), (2.6, 2.0), (-2.2, 1.6), (1.2, -2.6), (-1.6, -1.8)) if blur else ((0, 0),):
            line(ctx, [(ox + a[0] + d[0], a[1] + d[1]), (ox + b[0] + d[0], b[1] + d[1])], RED, 3.2)
    if blur:
        ctx.rectangle(-6, -6, 30 * ((int(n) + 4) // 5) + 6, 44); ctx.set_source_rgba(0.98, 0.97, 0.94, 0.5 * alpha); ctx.fill()
    ctx.restore()


def summary_note(ctx, x, y, s=1.0, tally_n=0, alpha=1.0, closed=0.0, sheet_in=0.0, persp=1.0, rot=0.0, build=1.0):
    """Ryo's summary notebook (open double page; 3-colour headings + arrows; 正の字 top-right).
    closed 0..1 closes it; sheet_in: a white sheet sticking out between cover and page 1."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s * persp); ctx.push_group()
    if closed < 1:
        w = 360 * (1 - 0.5 * closed)
        rrect(ctx, -w / 2, -130, w, 260, 6); fill_stroke(ctx, hexc("#fbfbf7"), INK, 3.5)
        line(ctx, [(0, -130), (0, 130)], hexc("#c9cfda"), 3)
        if closed < 0.4:
            rnd = random.Random(3)
            for side in (-1, 1):
                for i in range(6):
                    if (i + (side > 0) * 6) / 12 > build:
                        continue
                    yy = -96 + i * 38
                    c = (BLUE_M, RED_M, YEL_M)[(i + (side > 0)) % 3]
                    x0 = side * 14 if side > 0 else -166
                    rrect(ctx, x0, yy - 10, 60, 20, 4); ctx.set_source_rgba(*c[:3], 0.55); ctx.fill()
                    line(ctx, [(x0 + 68, yy), (x0 + 68 + rnd.uniform(50, 80), yy)], hexc("#8d96a8"), 3)
                    if i % 2 == 0 and i < 5:
                        arrow_small(ctx, x0 + 30, yy + 12, x0 + 30, yy + 28)
            tally(ctx, 110, -118, tally_n, s=0.8)
    if closed > 0:
        k = clamp(closed)
        w = 180
        rrect(ctx, -w / 2 + (1 - k) * 90, -130, w * k + 2, 260, 6); fill_stroke(ctx, hexc("#3f7fc4"), INK, 3.5)
        if k > 0.9:
            draw_text(ctx, "まとめ", 0, -80, 26, TEXT, "K")
        if sheet_in > 0:
            ctx.rectangle(w / 2 - 6, -110, 26 * sheet_in, 200); fill_stroke(ctx, hexc("#fbfbf7"), INK, 2.5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def arrow_small(ctx, x0, y0, x1, y1, col=PEN_INK):
    line(ctx, [(x0, y0), (x1, y1)], col, 2.5)
    ctx.move_to(x1 - 5, y1 - 6); ctx.line_to(x1, y1); ctx.line_to(x1 + 5, y1 - 6); ctx.set_source_rgba(*col); ctx.set_line_width(2.5); ctx.stroke()


def word_card(ctx, x, y, s=1.0, text="", back=False, alpha=1.0, rot=0.0, flip=0.0):
    """a white word card (front: question / back: answer). flip 0..1 turns it over (squash)."""
    if alpha <= 0:
        return
    sx = abs(math.cos(flip * math.pi)) if flip else 1.0
    show_back = back ^ (flip > 0.5)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * max(0.05, sx), s); ctx.push_group()
    rrect(ctx, -120, -70, 240, 140, 10); fill_stroke(ctx, hexc("#ffffff") if not show_back else hexc("#f4f7ff"), INK, 3.5)
    circle(ctx, -100, -50, 7); ctx.set_source_rgba(*INK); ctx.set_line_width(2.5); ctx.stroke()
    if text:
        ls = text.split("\n")
        for i, l in enumerate(ls):
            draw_text(ctx, l, 0, (i - (len(ls) - 1) / 2) * 30, 24, PEN_INK if not show_back else hexc("#3f7fc4"), "K")
    else:
        line(ctx, [(-70, 0), (70, 0)], hexc("#a9b3c6"), 4)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def card_stack(ctx, x, y, s=1.0, n=30, band=0, top="", alpha=1.0, rot=0.0, persp=1.0):
    """stack of word cards; band = number of rubber bands (0, 1, 2)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s * persp)
    h = min(60, 4 + n * 1.6)
    for k in range(int(h / 4)):
        rrect(ctx, -120, -70 + h - k * 4, 240, 140, 10); fill_stroke(ctx, shade(hexc("#ffffff"), 0.94 - 0.01 * (k % 2)), INK, 2.5)
    word_card(ctx, 0, 0, 1.0, top)
    for b in range(band):
        xx = -40 + b * 70
        rrect(ctx, xx - 7, -74, 14, 148 + h, 6); ctx.set_source_rgba(*hexc("#c8743a")); ctx.fill_preserve()
        ctx.set_source_rgba(*INK); ctx.set_line_width(2); ctx.stroke()
    ctx.restore()


def envelope(ctx, x, y, s=1.0, sealed=1.0, open_k=0.0, alpha=1.0, rot=0.0, label="予測"):
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -150, -90, 300, 180, 8); fill_stroke(ctx, hexc("#efe3c6"), INK, 4)
    ctx.move_to(-150, 90); ctx.line_to(0, 0); ctx.line_to(150, 90); ctx.set_source_rgba(*shade(hexc("#efe3c6"), 0.8)); ctx.set_line_width(3); ctx.stroke()
    # flap: closed (down) -> open (up)
    fy = lerp(40, -170, clamp(open_k))
    ctx.move_to(-150, -90); ctx.line_to(0, fy); ctx.line_to(150, -90); ctx.close_path(); fill_stroke(ctx, hexc("#e6d6b2"), INK, 4)
    if sealed > 0 and open_k < 0.1:
        circle(ctx, 0, 30, 18); ctx.set_source_rgba(*RED[:3], sealed); ctx.fill()
    if label:
        draw_text(ctx, label, -100, 60, 22, hexc("#6b5a3a"), "K", anchor="l")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def pred_card(ctx, x, y, s=1.0, num="", alpha=1.0, rot=0.0, name="", hide=0.0, blank_q=False):
    """名刺くらいの白いカード. num shown (handwritten big). hide: cover the number with the writer's hand."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -91, -55, 182, 110, 6); fill_stroke(ctx, hexc("#ffffff"), INK, 3.5)
    if name:
        draw_text(ctx, name, -78, -36, 18, hexc("#6b7487"), "K", anchor="l")
    if num:
        draw_text(ctx, num, 10, 10, 56, PEN_INK, "K")
        draw_text(ctx, "/30", 66, 26, 18, hexc("#6b7487"), "K")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def tablet(ctx, x, y, w=420, h=300, alpha=1.0, rot=0.0, content=None, face_down=False, paused=False, progress=None, k_ui=1.0):
    """tablet (landscape) centred at (x, y). content(ctx, sx, sy, sw, sh) draws the screen."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.push_group()
    rrect(ctx, -w / 2, -h / 2, w, h, 22); fill_stroke(ctx, hexc("#1e222b"), INK, 4)
    if face_down:
        rrect(ctx, -w / 2 + 10, -h / 2 + 10, w - 20, h - 20, 16); ctx.set_source_rgba(*hexc("#2b3140")); ctx.fill()
        circle(ctx, w / 2 - 50, -h / 2 + 46, 12); ctx.set_source_rgba(*hexc("#151821")); ctx.fill()
    else:
        sx, sy, sw, sh = -w / 2 + 16, -h / 2 + 16, w - 32, h - 32
        ctx.save(); rrect(ctx, sx, sy, sw, sh, 10); ctx.clip()
        ctx.set_source_rgba(*hexc("#dfe8f3")); ctx.paint()
        if content:
            content(ctx, sx, sy, sw, sh)
        if progress is not None and k_ui > 0:
            ctx.rectangle(sx + 16, sy + sh - 18, sw - 32, 6); ctx.set_source_rgba(1, 1, 1, 0.5 * k_ui); ctx.fill()
            ctx.rectangle(sx + 16, sy + sh - 18, (sw - 32) * clamp(progress), 6); ctx.set_source_rgba(*hexc("#e0524a")[:3], k_ui); ctx.fill()
        if paused:
            ctx.set_source_rgba(0, 0, 0, 0.18); ctx.paint()
            for dx in (-16, 10):
                rrect(ctx, dx, -26, 14, 52, 3); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
        ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def board(ctx, x, y, w, h, alpha=1.0):
    """whiteboard (world or screen)."""
    rrect(ctx, x, y, w, h, 10); fill_stroke(ctx, hexc("#f3f6f9"), INK, 5)
    rrect(ctx, x + 10, y + h - 4, w - 20, 14, 4); fill_stroke(ctx, hexc("#9aa6b8"), INK, 3)


def ball(ctx, x, y, r=34, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    circle(ctx, 0, 0, r); fill_stroke(ctx, hexc("#ffffff"), INK, 4)
    for a in range(5):
        ang = a * 2 * math.pi / 5
        ctx.save(); ctx.translate(math.cos(ang) * r * 0.62, math.sin(ang) * r * 0.62); ctx.rotate(ang)
        ctx.move_to(-r * 0.2, -r * 0.18); ctx.line_to(r * 0.2, -r * 0.18); ctx.line_to(r * 0.28, r * 0.12); ctx.line_to(0, r * 0.3)
        ctx.line_to(-r * 0.28, r * 0.12); ctx.close_path(); ctx.set_source_rgba(*hexc("#2a2f3a")); ctx.fill(); ctx.restore()
    circle(ctx, 0, 0, r * 0.22); ctx.set_source_rgba(*hexc("#2a2f3a")); ctx.fill()
    ctx.restore()


# ============================================================================ ep08 locations (screen space)
def table_top(ctx, y, col=WOOD_TOP, edge=WOOD):
    """a table edge across the frame at screen y (front of the character)."""
    ctx.rectangle(-20, y, W + 40, H - y + 20); ctx.set_source_rgba(*col); ctx.fill()
    ctx.rectangle(-20, y, W + 40, 14); ctx.set_source_rgba(*shade(col, 1.12)); ctx.fill()
    line(ctx, [(-20, y), (W + 20, y)], INK, 5)


def library(ctx, t):
    bg_grad(ctx, hexc("#2f3f5c"), hexc("#1f2b40"))
    # tall shelves
    for i in range(6):
        x = 40 + i * 320
        ctx.rectangle(x, 60, 280, 620); fill_stroke(ctx, hexc("#5a4030"), INK, 4)
        rnd = random.Random(i)
        for r in range(5):
            yy = 80 + r * 120
            line(ctx, [(x, yy + 112), (x + 280, yy + 112)], INK, 4)
            xx = x + 10
            while xx < x + 260:
                bw = rnd.randint(14, 30); bh = rnd.randint(70, 104)
                c = rnd.choice((hexc("#3f7fc4"), hexc("#d9603b"), hexc("#4fa37a"), hexc("#e0b13e"), hexc("#7a6fb0"), hexc("#c9c3b5")))
                ctx.rectangle(xx, yy + 112 - bh, bw, bh); fill_stroke(ctx, shade(c, 0.8), INK, 2); xx += bw + 2
    ctx.set_source_rgba(0.06, 0.09, 0.15, 0.35); ctx.paint()
    radial_glow(ctx, 960, 300, 900, hexc("#fff1c8"), 0.18)
    # partition between the two seats
    ctx.rectangle(940, 520, 40, 260); fill_stroke(ctx, hexc("#7f8aa0"), INK, 4)


def kitchen(ctx, t, tod="morning"):
    top = {"morning": hexc("#f3e9d2"), "noon": hexc("#f1e6cc"), "evening": hexc("#f0c79a")}[tod]
    bg_grad(ctx, top, shade(top, 0.82))
    # window
    wx, wy, ww, wh = 1180, 110, 520, 330
    sky = {"morning": "morning", "noon": "day", "evening": "evening"}[tod]
    window_view(ctx, wx, wy, ww, wh, t, sky, with_tree=True, tree_x=0.78, tree_s=0.5)
    # cupboards + fridge
    for i in range(3):
        rrect(ctx, 80 + i * 260, 90, 240, 220, 8); fill_stroke(ctx, hexc("#e8dcc0"), INK, 4)
        circle(ctx, 80 + i * 260 + 200, 200, 8); fill_stroke(ctx, hexc("#b8a77f"), INK, 2)
    ctx.rectangle(0, 560, W, 30); ctx.set_source_rgba(*hexc("#cdbf9f")); ctx.fill()
    if tod == "evening":
        ctx.set_source_rgba(1.0, 0.55, 0.2, 0.12); ctx.paint()


def riverside(ctx, t):
    bg_grad(ctx, hexc("#8fc2e6"), hexc("#e2f1f8"))
    clouds(ctx, 0, 40, W, 300, t, "day", speed=10)
    # far bank + bridge
    ctx.move_to(0, 520); ctx.curve_to(500, 480, 1300, 500, W, 470); ctx.line_to(W, 560); ctx.line_to(0, 560); ctx.close_path()
    ctx.set_source_rgba(*hexc("#7aa86a")); ctx.fill()
    for i in range(8):
        x = 120 + i * 230
        ctx.rectangle(x, 420, 26, 130); ctx.set_source_rgba(*hexc("#9aa3b2")); ctx.fill()
    ctx.rectangle(0, 400, W, 26); fill_stroke(ctx, hexc("#b5bdc9"), INK, 3)
    # river
    ctx.rectangle(0, 560, W, 120); ctx.set_source_rgba(*hexc("#6fa9d6")); ctx.fill()
    for i in range(10):
        xx = (i * 220 + t * 30) % (W + 200) - 100
        line(ctx, [(xx, 600 + (i % 3) * 22), (xx + 90, 600 + (i % 3) * 22)], hexc("#d6ecfa"), 4)
    # near grass bank + concrete wall
    ctx.rectangle(0, 680, W, 400); ctx.set_source_rgba(*hexc("#5f9a55")); ctx.fill()
    ctx.rectangle(1300, 540, 560, 300); fill_stroke(ctx, hexc("#b9b4a8"), INK, 4)
    for i in range(30):
        rnd = random.Random(i)
        x = rnd.uniform(0, W); y = rnd.uniform(720, 1060)
        line(ctx, [(x, y), (x + 4, y - 18)], hexc("#4c8445"), 4)


def home_room(ctx, t, who="ryo", lamp=1.0):
    """a bedroom at night with a desk lamp; wall colour hints the owner."""
    wall = {"ryo": hexc("#25324a"), "miho": hexc("#2c3a4a"), "takuya": hexc("#2e3446"), "akira": hexc("#2b3242")}[who]
    bg_grad(ctx, shade(wall, 1.1), shade(wall, 0.8))
    # window with night sky + curtain
    ctx.rectangle(1380, 120, 380, 300); ctx.set_source_rgba(*hexc("#0f1a2e")); ctx.fill()
    for i in range(10):
        rnd = random.Random(i + 40)
        circle(ctx, 1380 + rnd.uniform(10, 370), 120 + rnd.uniform(10, 200), rnd.uniform(1, 2.2)); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
    ctx.rectangle(1380, 120, 380, 300); ctx.set_source_rgba(*hexc("#3a4866")); ctx.set_line_width(12); ctx.stroke()
    ctx.move_to(1360, 100); ctx.curve_to(1400, 250, 1380, 380, 1410, 440); ctx.line_to(1340, 440); ctx.line_to(1340, 100); ctx.close_path()
    fill_stroke(ctx, {"ryo": hexc("#3f5f8a"), "miho": hexc("#4f8a6a"), "takuya": hexc("#8a7a3f"), "akira": hexc("#8a4f3f")}[who], INK, 4)
    # shelf / poster
    ctx.rectangle(160, 150, 360, 20); fill_stroke(ctx, hexc("#6b4a33"), INK, 3)
    for i in range(7):
        ctx.rectangle(180 + i * 40, 70, 30, 80); fill_stroke(ctx, shade((hexc("#3f7fc4"), hexc("#d9603b"), hexc("#4fa37a"), hexc("#e0b13e"))[i % 4], 0.7), INK, 2)
    if lamp > 0:
        g = cairo.RadialGradient(960, 600, 30, 960, 600, 900)
        g.add_color_stop_rgba(0, 1.0, 0.86, 0.55, 0.28 * lamp); g.add_color_stop_rgba(1, 1.0, 0.86, 0.55, 0)
        ctx.set_source(g); ctx.paint()


def desk_lamp(ctx, x, y, s=1.0, on=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, 0, 50, 12); fill_stroke(ctx, hexc("#3a4258"), INK, 3)
    line(ctx, [(0, 0), (30, -150), (110, -210)], INK, 12); line(ctx, [(0, 0), (30, -150), (110, -210)], hexc("#4f5a78"), 7)
    ctx.save(); ctx.translate(110, -210); ctx.rotate(0.6)
    ctx.move_to(-40, 0); ctx.line_to(40, 0); ctx.line_to(24, -46); ctx.line_to(-24, -46); ctx.close_path(); fill_stroke(ctx, hexc("#4f5a78"), INK, 3)
    ctx.restore()
    if on > 0:
        radial_glow(ctx, 130, -180, 260, hexc("#ffd98a"), 0.25 * on)
    ctx.restore()


def bed(ctx, y=700):
    """bed seen from the side across the lower frame (Takuya's room)."""
    rrect(ctx, 120, y, 1680, 260, 30); fill_stroke(ctx, hexc("#5a6f9a"), INK, 5)
    rrect(ctx, 140, y - 40, 1640, 90, 30); fill_stroke(ctx, hexc("#e9edf5"), INK, 4)
    rrect(ctx, 1500, y - 90, 260, 90, 34); fill_stroke(ctx, hexc("#f4f6fa"), INK, 4)


def drawer(ctx, x, y, w, h, open_k=0.0, inside=None):
    """a desk drawer front at (x, y, w, h); open_k pulls it out (inside(ctx, x, y, w, depth) draws contents)."""
    ctx.rectangle(x - 40, y - 60, w + 80, h + 120); fill_stroke(ctx, WOOD, INK, 5)
    d = 140 * open_k
    if open_k > 0:
        ctx.rectangle(x, y - d, w, d); ctx.set_source_rgba(*hexc("#2a1e16")); ctx.fill()
        if inside:
            inside(ctx, x, y - d, w, d)
    ctx.rectangle(x, y, w, h); fill_stroke(ctx, WOOD_TOP, INK, 4)
    rrect(ctx, x + w / 2 - 50, y + h / 2 - 10, 100, 20, 8); fill_stroke(ctx, hexc("#c9b07a"), INK, 3)
