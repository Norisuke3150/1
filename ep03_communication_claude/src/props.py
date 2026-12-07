"""Desk props. All functions draw in world (or screen) coordinates around (x, y) = bottom-centre on the desk."""
import math, random
from common import *
from room import clock_face, clock_hands

BOOK_COL = hexc("#2f5d8c")


def book(ctx, x, y, w=170, thick=34, col=BOOK_COL, title="参考書", alpha=1.0, tilt=0.0):
    """Closed thick reference book lying on the desk, seen from slightly above."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt)
    if alpha < 1:
        ctx.push_group()
    d = 22
    # page block (front edge)
    ctx.move_to(-w / 2, -thick); ctx.line_to(w / 2, -thick); ctx.line_to(w / 2, 0); ctx.line_to(-w / 2, 0); ctx.close_path()
    fill_stroke(ctx, PAPER, INK, 3.5)
    for i in range(1, 5):
        yy = -thick + i * thick / 5
        line(ctx, [(-w / 2 + 8, yy), (w / 2 - 4, yy)], hexc("#d8d0bd"), 1.6)
    # cover top
    ctx.move_to(-w / 2 - 4, -thick); ctx.line_to(-w / 2 + d - 4, -thick - d); ctx.line_to(w / 2 + d + 2, -thick - d)
    ctx.line_to(w / 2 + 4, -thick); ctx.close_path()
    fill_stroke(ctx, col, INK, 3.5)
    # spine (left)
    ctx.move_to(-w / 2 - 4, -thick); ctx.line_to(-w / 2 + d - 4, -thick - d); ctx.line_to(-w / 2 + d - 4, -d + 2)
    ctx.line_to(-w / 2 - 4, 2); ctx.close_path()
    fill_stroke(ctx, shade(col, 0.7), INK, 3.5)
    if title:
        ctx.save(); ctx.translate(d / 2 + 4, -thick - d / 2); ctx.scale(1, 0.55)
        draw_text(ctx, title, 0, 0, 22, hexc("#f3f6fb"), "B")
        ctx.restore()
    if alpha < 1:
        ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def open_book(ctx, x, y, w=220, h=60, flip=0.0, alpha=1.0, lines_col=hexc("#b8c2d6")):
    ctx.save(); ctx.translate(x, y)
    for s in (-1, 1):
        ctx.move_to(0, -h + 6); ctx.curve_to(s * w * 0.2, -h - 8, s * w * 0.4, -h - 4, s * w / 2, -h)
        ctx.line_to(s * w / 2 + s * 4, -2); ctx.curve_to(s * w * 0.4, -6, s * w * 0.2, -10, 0, 0); ctx.close_path()
        fill_stroke(ctx, PAPER, INK, 3.5)
        for i in range(4):
            yy = -h + 16 + i * 11
            line(ctx, [(s * 18, yy), (s * (w / 2 - 14), yy + 2)], lines_col, 2.5)
    if 0 < flip < 1:   # turning page
        a = flip * math.pi
        px = math.cos(a) * w / 2
        ctx.move_to(0, -h + 6); ctx.curve_to(px * 0.4, -h - 20 * math.sin(a), px * 0.8, -h - 10, px, -h)
        ctx.line_to(px, -2); ctx.line_to(0, 0); ctx.close_path()
        fill_stroke(ctx, shade(PAPER, 0.94), INK, 3)
    ctx.restore()


def paper(ctx, x, y, w=120, h=84, title="問題", alpha=1.0, rot=0.0, lines=4, col=PAPER, title_col=hexc("#d9603b")):
    """Exam sheet lying on the desk, drawn slightly foreshortened."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1, 0.62)
    ctx.push_group()
    rrect(ctx, -w / 2, -h, w, h, 4); fill_stroke(ctx, col, INK, 3.5)
    if title:
        draw_text(ctx, title, -w / 2 + 12, -h + 18, 20, title_col, "K", anchor="l")
    for i in range(lines):
        yy = -h + 36 + i * (h - 44) / max(1, lines)
        line(ctx, [(-w / 2 + 12, yy), (w / 2 - 12, yy)], hexc("#a9b3c6"), 2.5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def disk24(ctx, x, y, r=70, sleep_h=8.0, alpha=1.0, label=True, persp=0.5, start_h=22.0, highlight=0.0, small_icons=True):
    """24-hour day disk. sleep sector (indigo, moon) + activity (warm, sun)."""
    ctx.save(); ctx.translate(x, y - r * persp); ctx.scale(1, persp)
    ctx.push_group()
    circle(ctx, 0, 0, r + 6); ctx.set_source_rgba(*INK); ctx.fill()
    a0 = -math.pi / 2 + start_h / 24 * 2 * math.pi
    a1 = a0 + sleep_h / 24 * 2 * math.pi
    ctx.move_to(0, 0); ctx.arc(0, 0, r, a1, a0 + 2 * math.pi); ctx.close_path()
    ctx.set_source_rgba(*hexc("#f6d58a")); ctx.fill()
    if sleep_h > 0.01:
        ctx.move_to(0, 0); ctx.arc(0, 0, r, a0, a1); ctx.close_path()
        ctx.set_source_rgba(*mix(hexc("#3d4f9a"), hexc("#7f93ff"), highlight)); ctx.fill()
    for i in range(24):
        a = -math.pi / 2 + i / 24 * 2 * math.pi
        r0 = r * (0.84 if i % 6 == 0 else 0.91)
        line(ctx, [(math.cos(a) * r0, math.sin(a) * r0), (math.cos(a) * r, math.sin(a) * r)], hexc("#1d2433"), 3 if i % 6 == 0 else 1.6)
    circle(ctx, 0, 0, r * 0.32); fill_stroke(ctx, hexc("#ffffff"), INK, 3)
    if label:
        draw_text(ctx, "24h", 0, 0, int(r * 0.3), hexc("#1d2433"), "K", scale=1 / persp if persp < 1 else 1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def coffee(ctx, x, y, t=0.0, alpha=1.0, steam=1.0, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.push_group()
    ctx.move_to(-26, -58); ctx.line_to(26, -58); ctx.line_to(22, 0); ctx.line_to(-22, 0); ctx.close_path()
    fill_stroke(ctx, hexc("#e9eef6"), INK, 4)
    ctx.move_to(24, -46); ctx.curve_to(48, -46, 48, -16, 22, -14)
    ctx.set_source_rgba(*INK); ctx.set_line_width(5); ctx.stroke()
    ellipse(ctx, 0, -58, 26, 7); fill_stroke(ctx, hexc("#5a3522"), INK, 3)
    ctx.rectangle(-22, -36, 44, 9); ctx.set_source_rgba(*hexc("#d9603b")); ctx.fill()
    if steam > 0:
        for i in range(3):
            ph = (t * 0.6 + i / 3) % 1
            sx = -12 + i * 12
            ctx.move_to(sx, -66 - ph * 10)
            ctx.curve_to(sx + 8, -80 - ph * 30, sx - 8, -92 - ph * 30, sx + 2, -106 - ph * 34)
            ctx.set_source_rgba(1, 1, 1, 0.45 * steam * math.sin(math.pi * ph)); ctx.set_line_width(4); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


NOTE_COLS = [hexc("#ffd84d"), hexc("#ff9aa8"), hexc("#8fe3b0"), hexc("#8cc8ff"), hexc("#ffb36b")]


def sticky(ctx, x, y, col, rot=0.0, s=1.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.rectangle(-11, -16, 22, 32)
    ctx.set_source_rgba(*col[:3], alpha); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(2.5); ctx.stroke()
    ctx.rectangle(-11, -16, 22, 8); ctx.set_source_rgba(*shade(col, 0.85)[:3], alpha); ctx.fill()
    ctx.restore()


def timer(ctx, x, y, r=34, remain=30.0, ring=0.0, t=0.0, alpha=1.0, label=None):
    """Kitchen timer (round, digital). remain in minutes."""
    shake = math.sin(t * 60) * 4 * ring
    ctx.save(); ctx.translate(x + shake, y)
    ctx.push_group()
    circle(ctx, 0, -r, r); fill_stroke(ctx, hexc("#f4f6fa"), INK, 4)
    circle(ctx, 0, -r, r * 0.8); ctx.set_source_rgba(*COL["miho"]); ctx.fill()
    rrect(ctx, -r * 0.62, -r * 1.3, r * 1.24, r * 0.6, 6); fill_stroke(ctx, hexc("#1d2a24"), INK, 2.5)
    m = int(remain); sec = int(round((remain - m) * 60)) % 60
    draw_text(ctx, label or f"{m:02d}:{sec:02d}", 0, -r, int(r * 0.42), hexc("#b8ffcf"), "K")
    rrect(ctx, -10, -2 * r - 9, 20, 10, 3); fill_stroke(ctx, hexc("#d0d6e2"), INK, 3)
    if ring > 0:
        for k in range(2):
            for s in (-1, 1):
                ctx.arc(0, -r, r + 12 + k * 12, (-0.5 + s * 0.35) * math.pi - 0.3, (-0.5 + s * 0.35) * math.pi + 0.3)
                ctx.set_source_rgba(1, 0.9, 0.5, ring * (0.9 - 0.3 * k)); ctx.set_line_width(4); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def cushion(ctx, x, y, w=150, h=46, col=hexc("#9ad3b8"), alpha=1.0, squash=0.0):
    ctx.save(); ctx.translate(x, y)
    ctx.push_group()
    hh = h * (1 - 0.25 * squash)
    ctx.move_to(-w / 2, -hh * 0.5)
    ctx.curve_to(-w / 2, -hh * 1.15, w / 2, -hh * 1.15, w / 2, -hh * 0.5)
    ctx.curve_to(w / 2 + 6, -hh * 0.1, w / 2, 0, w / 2 - 10, 0)
    ctx.line_to(-w / 2 + 10, 0); ctx.curve_to(-w / 2, 0, -w / 2 - 6, -hh * 0.1, -w / 2, -hh * 0.5); ctx.close_path()
    fill_stroke(ctx, col, INK, 4)
    ctx.move_to(-w / 2 + 20, -hh * 0.75); ctx.curve_to(-10, -hh * 0.95, 10, -hh * 0.95, w / 2 - 20, -hh * 0.75)
    ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(4); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def pillow(ctx, x, y, alpha=1.0, squash=0.0):
    cushion(ctx, x, y, 170, 52, hexc("#e8ecf6"), alpha, squash)
    ctx.save(); ctx.translate(x, y)
    for s in (-1, 1):
        line(ctx, [(s * 60, -10), (s * 60, -36)], hexc("#b8c1d6")[:3] + (alpha,), 3)
    ctx.restore()


def card(ctx, x, y, w=64, h=88, face="", flip=1.0, alpha=1.0, rot=0.0, col=hexc("#ffffff"), text_col=hexc("#2c3d5a"), fsize=22):
    """Memory/puzzle card standing slightly. flip: 1 = face shown, 0 = edge-on, -1 = back."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(max(0.02, abs(flip)), 1)
    ctx.push_group()
    rrect(ctx, -w / 2, -h, w, h, 8)
    if flip >= 0:
        fill_stroke(ctx, col, INK, 3.5)
        if face:
            draw_text(ctx, face, 0, -h / 2, fsize, text_col, "K")
    else:
        fill_stroke(ctx, hexc("#7c8fb8"), INK, 3.5)
        rrect(ctx, -w / 2 + 8, -h + 8, w - 16, h - 16, 5); ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(3); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def alarm_clock(ctx, x, y, r=46, hours=8.0, ring=0.0, t=0.0, alpha=1.0, col=hexc("#3f7fc4"), label=None):
    shake = math.sin(t * 55) * 4 * ring
    ctx.save(); ctx.translate(x + shake, y)
    ctx.push_group()
    for s in (-1, 1):   # bells
        circle(ctx, s * r * 0.62, -2 * r - 6, r * 0.34); fill_stroke(ctx, hexc("#d9dee8"), INK, 3.5)
    for s in (-1, 1):   # legs
        line(ctx, [(s * r * 0.5, -r * 0.3), (s * r * 0.75, 0)], INK, 6)
    circle(ctx, 0, -r - 8, r + 6); fill_stroke(ctx, col, INK, 4)
    circle(ctx, 0, -r - 8, r * 0.86); ctx.set_source_rgba(*hexc("#f7f8fb")); ctx.fill()
    for i in range(12):
        a = i * math.pi / 6
        r0 = r * (0.62 if i % 3 == 0 else 0.72)
        line(ctx, [(math.sin(a) * r0, -r - 8 - math.cos(a) * r0), (math.sin(a) * r * 0.8, -r - 8 - math.cos(a) * r * 0.8)], hexc("#2a3446"), 3 if i % 3 == 0 else 1.6)
    clock_hands(ctx, 0, -r - 8, r * 0.86, hours)
    if ring > 0:
        for s in (-1, 1):
            for k in range(2):
                ctx.arc(0, -r - 8, r + 18 + k * 12, (-0.5 + s * 0.28) * math.pi - 0.25, (-0.5 + s * 0.28) * math.pi + 0.25)
                ctx.set_source_rgba(1, 0.9, 0.5, ring * (0.9 - 0.3 * k)); ctx.set_line_width(4); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    if label:
        draw_text(ctx, label, 0, 26, 24, TEXT, "K", alpha=alpha, stroke=4)
    ctx.restore()


def paper_ball(ctx, x, y, r=20, seed=0, alpha=1.0):
    rnd = random.Random(seed)
    ctx.save(); ctx.translate(x, y - r)
    n = 9
    ctx.move_to(r, 0)
    for i in range(1, n + 1):
        a = i / n * 2 * math.pi
        rr = r * rnd.uniform(0.78, 1.08)
        ctx.line_to(math.cos(a) * rr, math.sin(a) * rr)
    ctx.close_path()
    ctx.set_source_rgba(*shade(PAPER, 0.96)[:3], alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(3); ctx.stroke()
    for i in range(3):
        a = rnd.uniform(0, 6.28)
        line(ctx, [(0, 0), (math.cos(a) * r * 0.7, math.sin(a) * r * 0.7)], hexc("#b6ae9b")[:3] + (alpha,), 2)
    ctx.restore()


def pencil(ctx, x, y, ang=0.0, L=110, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.push_group()
    ctx.rectangle(-L / 2, -7, L - 18, 14); fill_stroke(ctx, hexc("#f2c14e"), INK, 3)
    ctx.move_to(L / 2 - 18, -7); ctx.line_to(L / 2, 0); ctx.line_to(L / 2 - 18, 7); ctx.close_path()
    fill_stroke(ctx, hexc("#f1dcb5"), INK, 3)
    ctx.rectangle(-L / 2 - 10, -7, 12, 14); fill_stroke(ctx, hexc("#ef8f9a"), INK, 3)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def bulb(ctx, x, y, s=1.0, alpha=1.0, t=0.0):
    if s <= 1e-3 or alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    radial_glow(ctx, 0, 0, 90, hexc("#fff2a8"), 0.55 * alpha)
    for i in range(8):
        a = i * math.pi / 4 + t * 0.6
        line(ctx, [(math.cos(a) * 48, math.sin(a) * 48), (math.cos(a) * 66, math.sin(a) * 66)], hexc("#ffe27a")[:3] + (alpha,), 5)
    circle(ctx, 0, -6, 30)
    ctx.set_source_rgba(*hexc("#fff3a0")[:3], alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(-14, 22, 28, 16)
    ctx.set_source_rgba(*hexc("#aeb7c8")[:3], alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], alpha); ctx.stroke()
    ctx.restore()


def sparkle(ctx, x, y, r, alpha=1.0, col=hexc("#fff3a0")):
    ctx.save(); ctx.translate(x, y)
    ctx.move_to(0, -r)
    for i in range(4):
        a = -math.pi / 2 + (i + 0.5) * math.pi / 2
        b = -math.pi / 2 + (i + 1) * math.pi / 2
        ctx.line_to(math.cos(a) * r * 0.25, math.sin(a) * r * 0.25)
        ctx.line_to(math.cos(b) * r, math.sin(b) * r)
    ctx.close_path(); ctx.set_source_rgba(*col[:3], alpha); ctx.fill()
    ctx.restore()


def thought_bubble(ctx, x, y, w, h, alpha=1.0, tail=(-1, 1), col=hexc("#f7f9fc")):
    ctx.save(); ctx.translate(x, y)
    rrect(ctx, -w / 2, -h / 2, w, h, h * 0.45)
    ctx.set_source_rgba(*col[:3], 0.97 * alpha); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(4); ctx.stroke()
    for k, rr in enumerate((14, 9)):
        cx = tail[0] * (w * 0.28 + k * 26); cy = h / 2 + 18 + k * 22
        circle(ctx, cx, cy, rr); ctx.set_source_rgba(*col[:3], 0.97 * alpha); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], alpha); ctx.stroke()
    ctx.restore()


def memo(ctx, x, y, text, w=170, h=96, alpha=1.0, rot=-0.05, col=hexc("#fff3a8"), size=19):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.push_group()
    rrect(ctx, -w / 2, -h, w, h, 4); fill_stroke(ctx, col, INK, 3.5)
    ctx.rectangle(-w / 2, -h, w, 14); ctx.set_source_rgba(*shade(col, 0.88)); ctx.fill()
    draw_text(ctx, text, 0, -h / 2 + 6, size, hexc("#2c3d5a"), "B")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def puzzle_sheet(ctx, x, y, w=240, h=170, alpha=1.0, reveal=0.0, shortcut=0.0, rows=None, rot=0.0, t=0.0):
    """Number-puzzle card. reveal: pattern glow; shortcut: draws the shortcut line."""
    rows = rows or ["1 4 4 9 1 9", "9 1 4 1 4 4", "4 9 9 1 9 1", "1 1 4 9 4 9"]
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.push_group()
    rrect(ctx, -w / 2, -h, w, h, 10); fill_stroke(ctx, hexc("#fbfaf4"), INK, 4)
    draw_text(ctx, "数字パズル", -w / 2 + 14, -h + 20, 18, COL["takuya"], "K", anchor="l")
    ncol = max(len(r.split()) for r in rows)
    cw = (w - 40) / ncol
    fs = int(min(22, cw * 0.85, (h - 64) / len(rows) * 0.8))
    colx = lambda j: -w / 2 + 20 + cw * (j + 0.5)
    rowy = lambda i: -h + 52 + i * (h - 64) / max(1, len(rows) - 1) * (len(rows) - 1) / len(rows)
    if reveal > 0:
        for i in range(len(rows)):
            rrect(ctx, colx(1) - cw * 0.45, rowy(i) - fs * 0.75, cw * 0.9, fs * 1.5, 6)
            ctx.set_source_rgba(1, 0.85, 0.25, 0.55 * reveal); ctx.fill()
    for i, r in enumerate(rows):
        for j, d in enumerate(r.split()):
            draw_text(ctx, d, colx(j), rowy(i), fs, hexc("#2c3d5a"), "B")
    if shortcut > 0:
        y0 = rowy(0); y1 = rowy(len(rows) - 1)
        yy = lerp(y0, y1, ease(clamp(shortcut / 0.9)))
        line(ctx, [(colx(1), y0 - fs * 0.7), (colx(1), yy + fs * 0.7)], hexc("#e85d3b"), 5)
        if shortcut > 0.9:
            k = lin(shortcut, 0.9, 1.0)
            line(ctx, [(colx(1), y1 + fs * 0.8), (lerp(colx(1), w / 2 - 26, k), y1 + fs * 0.8)], hexc("#e85d3b"), 5)
            draw_text(ctx, "答", w / 2 - 20, y1 + fs * 0.8, max(14, fs), hexc("#e85d3b"), "K", alpha=k)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()
