"""Episode-5 props. World coords; (x, y) = bottom-centre on the desk unless noted.
Common item on every desk: the same 30-item gift catalogue (締切17時)."""
import math
from common import *
from props3 import _grp, _end, RED, BLUE_PEN, NAVY_TXT

STICKY = [hexc("#ffd84d"), hexc("#ff9e7a"), hexc("#8fd3ff"), hexc("#9be29b"), hexc("#f6a9d6")]
CAT_DX = -40          # catalogue position relative to the seat


def _stickies(ctx, n, w, h, seed, top_only=False):
    rng = np.random.default_rng(seed)
    for i in range(int(n)):
        side = 0 if top_only or i % 3 else (1 if i % 2 else -1)
        col = STICKY[int(rng.integers(0, len(STICKY)))]
        if side == 0:
            x = -w / 2 + 10 + (i * 37 + rng.integers(0, 12)) % max(10, int(w - 24))
            rrect(ctx, x, -h - 16 - rng.integers(0, 6), 12, 22, 2)
        else:
            y = -h + 8 + (i * 23) % max(10, int(h - 20))
            rrect(ctx, side * (w / 2) - (0 if side > 0 else 18), y, 18, 11, 2)
        fill_stroke(ctx, col, INK, 2)


def catalog(ctx, x, y, state="closed", stickies=0, red=0.0, alpha=1.0, rot=-0.02, seed=0, label=True, scale=1.0):
    """state: closed / open / folded (pages folded in, 6 items visible)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    if state == "closed":
        w, h = 112, 82
        _stickies(ctx, stickies, w, h, seed, top_only=True)
        rrect(ctx, -w / 2, -h, w, h, 5); fill_stroke(ctx, hexc("#f2e6cf"), INK, 3.5)
        rrect(ctx, -w / 2 + 8, -h + 8, w - 16, 22, 4); ctx.set_source_rgba(*hexc("#c0563b")); ctx.fill()
        draw_text(ctx, "GIFT", 0, -h + 19, 12, hexc("#fff6e6"), "K")
        draw_text(ctx, "30", 0, -h + 50, 24, hexc("#6b4a2c"), "K")
        draw_text(ctx, "締切17:00", 0, -12, 9, hexc("#6b4a2c"), "B")
    else:
        w, h = 176, 80
        _stickies(ctx, stickies, w, h, seed)
        for s in (-1, 1):
            ctx.move_to(0, -h); ctx.line_to(s * w / 2, -h + 4); ctx.line_to(s * w / 2, 0); ctx.line_to(0, -4); ctx.close_path()
            fill_stroke(ctx, hexc("#fbf6ea"), INK, 3)
        n_cols = 2
        for s in (-1, 1):
            for r in range(2):
                for c in range(n_cols):
                    cx = s * (w / 4) + (c - 0.5) * 36
                    cy = -h + 22 + r * 30
                    folded = state == "folded" and not (s == -1 and r == 0) and not (s == 1 and r == 0 and c == 0)
                    rrect(ctx, cx - 14, cy - 10, 28, 22, 3)
                    if folded:
                        ctx.set_source_rgba(*hexc("#d9d2c2")); ctx.fill()
                    else:
                        fill_stroke(ctx, [hexc("#cfe3f7"), hexc("#f7d9cf"), hexc("#d9efd9"), hexc("#f7edc9")][(r + c + (s > 0)) % 4], hexc("#8a94a6"), 1.5)
        if state == "folded":
            draw_text(ctx, "6", w / 2 - 14, -10, 12, hexc("#4fa37a"), "K")
        line(ctx, [(0, -h + 2), (0, -4)], hexc("#b7ae9c"), 2)
        if red > 0:   # red circle on the mug (left page, top-left item)
            ctx.save(); ctx.translate(-w / 4 - 18, -h + 22)
            ctx.arc(0, 0, 18, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(red))
            ctx.set_source_rgba(*RED[:3], 0.95); ctx.set_line_width(3.5); ctx.stroke(); ctx.restore()
    _end(ctx, alpha); ctx.restore()


def choice_board(ctx, x, y, n=0, full=0.0, hold=0.0, alpha=1.0, rot=0.03, scale=1.0):
    """アキラの「今日の選択」枠 (small, on the desk)."""
    if alpha <= 0:
        return
    w, h = 96, 76
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -h, w, h, 5); fill_stroke(ctx, hexc("#ffffff"), INK, 3)
    draw_text(ctx, "今日の選択", 0, -h + 10, 9, NAVY_TXT, "K")
    k = int(n + full * 14)
    for i in range(min(k, 18)):
        r, c = divmod(i, 5)
        rrect(ctx, -w / 2 + 6 + c * 17.5, -h + 20 + r * 13, 15, 11, 2)
        fill_stroke(ctx, STICKY[i % len(STICKY)], INK, 1.2)
    if hold > 0:
        ctx.save(); ctx.translate(w / 2 - 6, -12); ctx.rotate(-0.15)
        rrect(ctx, -24, -10, 40, 20, 4); fill_stroke(ctx, hexc("#fff3a8")[:3] + (hold,), INK[:3] + (hold,), 2)
        draw_text(ctx, "保留", -4, 0, 11, RED, "K", alpha=hold); ctx.restore()
    _end(ctx, alpha); ctx.restore()


def compare_note(ctx, x, y, pages=1, q=0.0, alpha=1.0, rot=0.02):
    """リョウの比較表ノート (lined grid). pages 1 or 2 (spread)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); _grp(ctx, alpha)
    for p in range(int(pages)):
        ox = -46 + p * 92 - (46 if pages > 1 else 0)
        rrect(ctx, ox - 44, -70, 88, 70, 4); fill_stroke(ctx, hexc("#ffffff"), INK, 3)
        for i in range(6):
            line(ctx, [(ox - 38, -60 + i * 10), (ox + 38, -60 + i * 10)], hexc("#9fb3d1"), 1.2)
        for j in range(4):
            line(ctx, [(ox - 20 + j * 16, -64), (ox - 20 + j * 16, -8)], hexc("#9fb3d1"), 1.2)
    if q > 0:
        draw_text(ctx, "？", 30, -40, 26, RED, "K", alpha=q)
    _end(ctx, alpha); ctx.restore()


def onigiri_wrap(ctx, x, y, alpha=1.0):
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); _grp(ctx, alpha)
    ctx.move_to(-22, 0); ctx.line_to(0, -30); ctx.line_to(22, 0); ctx.close_path(); fill_stroke(ctx, hexc("#eef2f6"), INK, 2.5)
    ctx.rectangle(-9, -14, 18, 14); ctx.set_source_rgba(*hexc("#2b3a2e")); ctx.fill()
    _end(ctx, alpha); ctx.restore()


def onigiri(ctx, x, y, bite=0.0, alpha=1.0, s=1.0):
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); _grp(ctx, alpha)
    ctx.move_to(-26, 0); ctx.curve_to(-30, -20, -8, -44, 0, -44); ctx.curve_to(8, -44, 30, -20, 26, 0); ctx.close_path()
    fill_stroke(ctx, hexc("#fbfbf6"), INK, 3)
    ctx.rectangle(-12, -18, 24, 18); ctx.set_source_rgba(*hexc("#22302a")); ctx.fill()
    if bite > 0:
        ctx.set_operator(cairo.OPERATOR_CLEAR)
        circle(ctx, 18, -36, 14 * bite); ctx.fill(); ctx.set_operator(cairo.OPERATOR_OVER)
    _end(ctx, alpha); ctx.restore()


def desk_phone(ctx, x, y, ring=0.0, t=0.0, alpha=1.0, glow=0.0):
    """phone lying on the desk, screen up; ring>0 shakes + sound waves."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x + (math.sin(t * 60) * 2.0 * ring), y); _grp(ctx, alpha)
    if glow > 0:
        radial_glow(ctx, 0, -12, 60, hexc("#9fd0ff"), 0.5 * glow)
    ctx.move_to(-30, 0); ctx.line_to(30, 0); ctx.line_to(24, -24); ctx.line_to(-24, -24); ctx.close_path()
    fill_stroke(ctx, hexc("#20242d"), INK, 3)
    ctx.move_to(-24, -4); ctx.line_to(24, -4); ctx.line_to(20, -20); ctx.line_to(-20, -20); ctx.close_path()
    ctx.set_source_rgba(*(hexc("#bfe3ff") if (ring > 0 or glow > 0) else hexc("#3a4458"))); ctx.fill()
    if ring > 0:
        for i in range(2):
            ph = (t * 1.6 + i * 0.5) % 1.0
            ctx.arc(0, -14, 26 + 26 * ph, -2.6, -0.5)
            ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - ph) * ring); ctx.set_line_width(3); ctx.stroke()
    _end(ctx, alpha); ctx.restore()


def desk_sticky(ctx, x, y, text, alpha=1.0, rot=-0.05, col=hexc("#fff3a8"), checks=0, w=74, size=9):
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); _grp(ctx, alpha)
    rrect(ctx, -w / 2, -34, w, 34, 2); fill_stroke(ctx, col, INK, 2)
    draw_text(ctx, text, 0, -17, size, NAVY_TXT, "K")
    for i in range(checks):
        line(ctx, [(-w / 2 + 4 + i * 10, -6), (-w / 2 + 7 + i * 10, -2), (-w / 2 + 13 + i * 10, -10)], hexc("#2f9e58"), 2)
    _end(ctx, alpha); ctx.restore()


# ----------------------------------------------------------------------------- screen-space insert graphics
def screen_card(ctx, x, y, w, h, alpha=1.0, col=hexc("#f7f9fc"), edge=INK, r=18, lw=4):
    rrect(ctx, x, y, w, h, r); ctx.set_source_rgba(*col[:3], alpha * col[3]); ctx.fill_preserve()
    ctx.set_source_rgba(*edge[:3], alpha); ctx.set_line_width(lw); ctx.stroke()


def big_sticky(ctx, x, y, text, col, alpha=1.0, rot=0.0, w=150, h=64, size=28, txt=NAVY_TXT):
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rrect(ctx, -w / 2, -h / 2, w, h, 6)
    ctx.set_source_rgba(*col[:3], alpha); ctx.fill_preserve(); ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, text, 0, 0, size, txt, "K", alpha=alpha)
    ctx.restore()


def phone_screen(ctx, x, y, w, h, alpha=1.0, title="", lines=(), call=None, t=0.0, notif=None):
    """big phone (screen space): x,y top-left. lines: [(text, side, k)]; call: caller name (ringing)."""
    if alpha <= 0:
        return
    ctx.save(); ctx.push_group()
    rrect(ctx, x, y, w, h, 36); fill_stroke(ctx, hexc("#1d222c"), INK, 5)
    sx, sy, sw, sh = x + 14, y + 40, w - 28, h - 80
    rrect(ctx, sx, sy, sw, sh, 18); ctx.set_source_rgba(*hexc("#eef3fa")); ctx.fill()
    ctx.save(); rrect(ctx, sx, sy, sw, sh, 18); ctx.clip()
    if call:
        g = cairo.LinearGradient(0, sy, 0, sy + sh); g.add_color_stop_rgba(0, *hexc("#2c3d5a")); g.add_color_stop_rgba(1, *hexc("#3f5f8a"))
        ctx.set_source(g); ctx.rectangle(sx, sy, sw, sh); ctx.fill()
        cx, cy = sx + sw / 2, sy + sh * 0.36
        for i in range(3):
            ph = (t * 0.9 + i / 3) % 1
            circle(ctx, cx, cy, 50 + 70 * ph); ctx.set_source_rgba(1, 1, 1, 0.35 * (1 - ph)); ctx.set_line_width(3); ctx.stroke()
        circle(ctx, cx, cy, 50); fill_stroke(ctx, hexc("#8a96ab"), INK, 3)
        draw_text(ctx, call[0], cx, cy, 34, TEXT, "K")
        draw_text(ctx, call, cx, sy + sh * 0.64, 34, TEXT, "K")
        draw_text(ctx, "スピーカー通話中", cx, sy + sh * 0.74, 20, MUTED, "B")
    else:
        ctx.rectangle(sx, sy, sw, 46); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
        draw_text(ctx, title, sx + sw / 2, sy + 23, 22, TEXT, "K")
        yy = sy + 66
        for text, side, k in lines:
            if k <= 0:
                continue
            k = ease_out(clamp(k))
            fs = 24
            ls = text.split("\n")
            bw = min(sw - 20, max(text_size(l, fs, "B")[0] for l in ls) + 28)
            bh = len(ls) * (fs + 8) + 18
            bx = sx + sw - bw - 10 if side == "me" else sx + 10
            col = hexc("#9fd0ff") if side == "me" else hexc("#ffffff")
            ctx.save(); ctx.translate(bx + bw / 2, yy + bh / 2); ctx.scale(k, k)
            rrect(ctx, -bw / 2, -bh / 2, bw, bh, 14); fill_stroke(ctx, col, hexc("#5b6b88"), 2)
            for i, l in enumerate(ls):
                draw_text(ctx, l, -bw / 2 + 14, -bh / 2 + 9 + fs / 2 + 2 + i * (fs + 8), fs, hexc("#1d2a40"), "B", anchor="l")
            ctx.restore()
            yy += (bh + 12) * k
    if notif:
        text, k = notif
        if k > 0:
            k = ease_out(clamp(k))
            ny = sy + 10 - (1 - k) * 90
            rrect(ctx, sx + 10, ny, sw - 20, 78, 14); fill_stroke(ctx, hexc("#ffffff"), hexc("#5b6b88"), 2)
            draw_text(ctx, text, sx + 26, ny + 39, 22, hexc("#1d2a40"), "B", anchor="l")
    ctx.restore()
    rrect(ctx, x + w / 2 - 40, y + 16, 80, 10, 5); ctx.set_source_rgba(*hexc("#0b0d12")); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def mug_icon(ctx, x, y, s=1.0, col=hexc("#d9603b")):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -22, -26, 40, 48, 6); fill_stroke(ctx, col, INK, 3)
    ctx.arc(22, -2, 11, -1.3, 1.3); ctx.set_source_rgba(*INK); ctx.set_line_width(5); ctx.stroke()
    line(ctx, [(-14, -16), (8, -16)], hexc("#ffffff", 0.7), 3)
    ctx.restore()


def item_icon(ctx, kind, x, y, s=1.0):
    """small catalogue item pictograms."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if kind == "mug":
        mug_icon(ctx, 0, 0, 1.0)
    elif kind == "beans":
        rrect(ctx, -22, -28, 44, 56, 8); fill_stroke(ctx, hexc("#8a5a36"), INK, 3)
        for i in range(3):
            ellipse(ctx, -8 + i * 8, 4 + (i % 2) * 6, 5, 7); ctx.set_source_rgba(*hexc("#3b2416")); ctx.fill()
    elif kind == "album":
        rrect(ctx, -26, -24, 52, 46, 4); fill_stroke(ctx, hexc("#4fa37a"), INK, 3)
        rrect(ctx, -16, -14, 32, 22, 3); ctx.set_source_rgba(*hexc("#fff3c4")); ctx.fill()
    elif kind == "blanket":
        rrect(ctx, -28, -20, 56, 40, 8); fill_stroke(ctx, hexc("#3f7fc4"), INK, 3)
        for i in range(3):
            line(ctx, [(-20 + i * 18, -16), (-20 + i * 18, 16)], hexc("#ffffff", 0.6), 3)
    elif kind == "drip":
        ctx.move_to(-22, -24); ctx.line_to(22, -24); ctx.line_to(8, 0); ctx.line_to(-8, 0); ctx.close_path(); fill_stroke(ctx, hexc("#e9e2d2"), INK, 3)
        rrect(ctx, -18, 2, 36, 22, 4); fill_stroke(ctx, hexc("#8a5a36"), INK, 3)
    elif kind == "tumbler":
        ctx.move_to(-16, -28); ctx.line_to(16, -28); ctx.line_to(12, 26); ctx.line_to(-12, 26); ctx.close_path(); fill_stroke(ctx, hexc("#9aa7bd"), INK, 3)
    ctx.restore()


def bread_bag(ctx, x, y, s=1.0, alpha=1.0, rot=-0.08):
    """empty, crumpled bakery bag (lunch) with a bread crust peeking out."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.push_group()
    ctx.move_to(-46, 40); ctx.line_to(-40, -34); ctx.line_to(-30, -44); ctx.line_to(-14, -36); ctx.line_to(2, -46); ctx.line_to(18, -36)
    ctx.line_to(34, -44); ctx.line_to(42, -30); ctx.line_to(48, 40); ctx.close_path()
    fill_stroke(ctx, hexc("#f2e2c4"), INK, 3.5)
    for dx in (-22, 4, 26):
        line(ctx, [(dx, -28), (dx + 4, 30)], hexc("#d9c29c"), 2.5)
    ellipse(ctx, 0, 6, 22, 14); fill_stroke(ctx, hexc("#c98a3e"), INK, 3)
    line(ctx, [(-10, 2), (-4, 10)], hexc("#8a5a26"), 2.5); line(ctx, [(4, 0), (10, 8)], hexc("#8a5a26"), 2.5)
    rrect(ctx, -26, 20, 52, 14, 4); ctx.set_source_rgba(*hexc("#e0b13e")); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def workbook(ctx, x, y, s=1.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -70, -46, 140, 92, 6); fill_stroke(ctx, hexc("#3f7fc4"), INK, 4)
    rrect(ctx, -70, -46, 16, 92, 4); ctx.set_source_rgba(*hexc("#2c5f96")); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()
    draw_text(ctx, "問題集", x + 8 * s, y, int(26 * s), TEXT, "K", alpha=alpha)


def battery(ctx, x, y, level, alpha=1.0, blink=1.0, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -40, -20, 80, 40, 8); ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, 40, -8, 8, 16, 3); ctx.set_source_rgba(*INK[:3], alpha); ctx.fill()
    col = hexc("#d8443a") if level < 0.3 else hexc("#4fbf72")
    if level > 0:
        rrect(ctx, -34, -14, 68 * level, 28, 5); ctx.set_source_rgba(*col[:3], alpha * blink); ctx.fill()
    ctx.restore()
