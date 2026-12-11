"""Episode 8 world: gym locations (screen space) and the recurring story props.
Story numbers (円・回・日付) only ever appear on these handwritten props; research numbers live on the navy panels."""
from world8 import *
from props3 import RED, NAVY_TXT

PENCIL = hexc("#3a3f4a")
TEAL = hexc("#3fb6a8")
ORANGE = hexc("#f08a3c")
GOLDC = hexc("#e9c25a")
PAPER_W = hexc("#fbf8f0")
GYM_TEAL = hexc("#2f6f6a")
REDPEN = hexc("#d9443b")


class G:
    """local group: translate / rotate / scale (+ y squash for desk perspective) and paint with alpha."""
    def __init__(self, ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0):
        self.c, self.a = ctx, (x, y, s, rot, alpha, sy)

    def __enter__(self):
        x, y, s, rot, alpha, sy = self.a
        c = self.c
        c.save(); c.translate(x, y); c.scale(1, sy); c.rotate(rot); c.scale(s, s); c.push_group()
        return c

    def __exit__(self, *e):
        c = self.c
        c.pop_group_to_source(); c.paint_with_alpha(self.a[4]); c.restore()
        return False


def ring(ctx, cx, cy, rx, ry, k, col=PENCIL, lw=4.0, start=-2.6):
    """hand-drawn ellipse drawn progressively (k 0..1), overshooting a little."""
    if k <= 0:
        return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, start, start + 2 * math.pi * 1.08 * clamp(k)); ctx.restore()
    ctx.set_source_rgba(*col); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def hw(ctx, text, x, y, size=24, col=PENCIL, anchor="c", alpha=1.0, rot=-0.02, weight="M"):
    """handwritten-ish text (slightly tilted)."""
    if alpha <= 0 or not text:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    draw_text(ctx, text, 0, 0, size, col, weight, anchor=anchor, alpha=alpha)
    ctx.restore()


def paper(ctx, w, h, col=PAPER_W, shadow=True, lw=3.5):
    if shadow:
        ctx.rectangle(-w / 2 + 6, -h / 2 + 8, w, h); ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    ctx.rectangle(-w / 2, -h / 2, w, h); fill_stroke(ctx, col, INK, lw)


# ============================================================================ story props
FLYER_ROWS = ("月額　8,000円", "年額　80,000円（12か月）", "回数券　10回 10,000円")


def flyer(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, circ=None, circ_k=1.0, red_k=0.0, calc_k=0.0, note_k=0.0, otoku=0.0):
    """the 入会案内 (320 x 430). circ: row index circled in pencil; red_k: Akira's red circle on 回数券."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        paper(c, 320, 430)
        hw(c, "駅前のジム", 0, -176, 30, NAVY_TXT, weight="B", rot=0)
        hw(c, "入会案内", 0, -140, 22, PENCIL, rot=0)
        line(c, [(-130, -118), (130, -118)], PENCIL, 2.5)
        for i, r in enumerate(FLYER_ROWS):
            hw(c, r, -132, -70 + i * 72, 23 if i != 1 else 21, PENCIL, anchor="l", rot=-0.01)
        rrect(c, -130, 128, 260, 50, 10); c.set_dash([8, 6]); c.set_source_rgba(*REDPEN); c.set_line_width(3); c.stroke(); c.set_dash([])
        hw(c, "今月中、入会金0円", 0, 153, 22, REDPEN, rot=0)
        if otoku > 0:
            star(c, 150, -14, 40, GOLDC, otoku)
            hw(c, "2か月分\nおトク", 150, -14, 14, NAVY_TXT, alpha=otoku, weight="B", rot=0.1)
        if circ is not None:
            ring(c, -10, -70 + circ * 72, 150, 30, circ_k, PENCIL, 3.5)
        if red_k > 0:
            ring(c, -6, -70 + 2 * 72, 158, 36, red_k, REDPEN, 6.5, start=-2.2)
        if calc_k > 0:
            hw(c, "8,000÷1,000＝8", 60, 106, 17, PENCIL, anchor="c", alpha=calc_k, rot=-0.05)
        if note_k > 0:
            hw(c, "いつでもやめられる", -20, 198, 18, PENCIL, alpha=note_k, rot=-0.04)


def star(ctx, x, y, r, col, k=1.0, n=10):
    if k <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    for i in range(2 * n):
        a = i * math.pi / n - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.72
        (ctx.move_to if i == 0 else ctx.line_to)(math.cos(a) * rr, math.sin(a) * rr)
    ctx.close_path(); fill_stroke(ctx, col, INK, 2.5); ctx.restore()


RYO_VISITS = ("8回", "7回", "6回", "5回", "4回", "3回", "2回", "1回", "1回", "", "", "", "", "", "")
MONTHS15 = ("4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月", "1月", "2月", "3月", "4月", "5月", "6月")


def meisai(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, month="", visit=None, readable=False):
    """one monthly statement slip (180 x 120). The amount is a squiggle (never readable next to a panel)."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        paper(c, 180, 120, hexc("#f3f6fa"), lw=3)
        c.rectangle(-90, -60, 180, 26); c.set_source_rgba(*hexc("#3f7fc4")); c.fill()
        draw_text(c, "ご利用明細", -78, -47, 15, TEXT, "B", anchor="l")
        if month:
            draw_text(c, month, 80, -47, 15, TEXT, "B", anchor="r")
        draw_text(c, "月会費", -78, -12, 15, NAVY_TXT, "M", anchor="l")
        if readable:
            draw_text(c, "8,000円", 78, -12, 16, NAVY_TXT, "B", anchor="r")
        else:
            scribble(c, 10, -12, 64, seed=3, col=hexc("#8a93a6"), lw=2.2)
        draw_text(c, "ご来場", -78, 24, 15, NAVY_TXT, "M", anchor="l")
        rrect(c, 4, 10, 74, 30, 4); fill_stroke(c, hexc("#ffffff"), hexc("#9aa6b8"), 2)
        if visit:
            hw(c, visit, 41, 25, 17, PENCIL, rot=-0.03)


def meisai_stack(ctx, x, y, s=1.0, n=1, alpha=1.0, sy=1.0, rot=0.0, top_k=1.0):
    """a growing pile; the newest (n-th) slip drops in with top_k."""
    if alpha <= 0 or n <= 0:
        return
    for i in range(int(n)):
        k = top_k if i == int(n) - 1 else 1.0
        if k <= 0:
            continue
        rr = rot + math.sin(i * 2.1) * 0.06
        yy = y - i * 2.2 * s - (1 - k) * 60 * s
        meisai(ctx, x + math.sin(i * 1.3) * 6 * s, yy, s, rr, alpha * clamp(k * 2), sy, month=MONTHS15[i % 15])


def meisai_spread(ctx, x, y, s=1.0, n=15, k=1.0, alpha=1.0, cols=8, gap=(196, 136), blank_hi=0.0):
    """slips laid out in rows (left->right), each appearing with k; the last 6 have a blank visit field."""
    for i in range(n):
        kk = clamp(k * n - i) if k < 1 else 1.0
        if kk <= 0:
            continue
        r, cc = divmod(i, cols)
        xx = x + (cc - (cols - 1) / 2) * gap[0] * s
        yy = y + r * gap[1] * s
        meisai(ctx, xx, yy - (1 - kk) * 30, s, math.sin(i * 1.7) * 0.03, alpha * kk, month=MONTHS15[i], visit=RYO_VISITS[i])
        if blank_hi > 0 and i >= 9:
            rrect(ctx, xx + 2 * s, yy + 8 * s, 78 * s, 34 * s, 6 * s)
            ctx.set_source_rgba(*ORANGE[:3], 0.9 * blank_hi); ctx.set_line_width(4); ctx.stroke()


def gold_card(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, worn=0.0, shine=0.0):
    """Takuya's annual card (220 x 140)."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        rrect(c, -110, -70, 220, 140, 14)
        g = cairo.LinearGradient(-110, -70, 110, 70)
        g.add_color_stop_rgba(0, *hexc("#f7dc7c")); g.add_color_stop_rgba(0.5, *hexc("#e2b444")); g.add_color_stop_rgba(1, *hexc("#c8932c"))
        c.set_source(g); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(4); c.stroke()
        draw_text(c, "駅前のジム", -92, -44, 18, hexc("#5a3d10"), "B", anchor="l")
        draw_text(c, "年額会員", 0, 4, 32, hexc("#5a3d10"), "K")
        rrect(c, -92, 30, 120, 24, 12); c.set_source_rgba(*hexc("#fff4c8")); c.fill()
        draw_text(c, "2か月分おトク", -32, 42, 14, hexc("#8a5a10"), "B")
        rrect(c, 52, 26, 38, 30, 5); fill_stroke(c, hexc("#d8c08a"), hexc("#8a6a2a"), 2)
        if worn > 0:
            c.save(); rrect(c, -110, -70, 220, 140, 14); c.clip()
            for (cx_, cy_) in ((-110, -70), (110, -70), (110, 70), (-110, 70)):
                circle(c, cx_, cy_, 16 * worn); c.set_source_rgba(*hexc("#f2e2b0")[:3], 0.9); c.fill()
            for i in range(6):
                rnd = random.Random(i)
                line(c, [(rnd.uniform(-100, 60), rnd.uniform(-60, 60)), (rnd.uniform(-60, 100), rnd.uniform(-60, 60))],
                     (1, 1, 1, 0.45 * worn), 2)
            c.restore()
        if shine > 0:
            sx = -160 + 360 * clamp(shine)
            c.save(); rrect(c, -110, -70, 220, 140, 14); c.clip()
            c.move_to(sx, -80); c.line_to(sx + 40, -80); c.line_to(sx - 20, 80); c.line_to(sx - 60, 80); c.close_path()
            c.set_source_rgba(1, 1, 1, 0.55 * math.sin(math.pi * clamp(shine))); c.fill(); c.restore()


def member_card(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, col=None):
    """plain monthly member card."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        rrect(c, -110, -70, 220, 140, 14); fill_stroke(c, col or hexc("#dfe7f2"), INK, 4)
        c.rectangle(-110, -40, 220, 22); c.set_source_rgba(*GYM_TEAL); c.fill()
        draw_text(c, "駅前のジム", -92, -54, 17, NAVY_TXT, "B", anchor="l")
        draw_text(c, "月額会員", 0, 24, 30, NAVY_TXT, "K")


def ticket_book(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, dates=(), new_k=1.0, holes=0, n=10, label="回数券　10回"):
    """回数券, back side: 2 x 5 squares. dates fill squares in order (the last one writes in with new_k); holes punch squares."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        paper(c, 300, 200, hexc("#fff8e6"))
        c.rectangle(-150, -100, 300, 34); c.set_source_rgba(*COL["miho"]); c.fill()
        draw_text(c, label, 0, -83, 18, TEXT, "B")
        for i in range(n):
            r, cc = divmod(i, 5)
            bx, by = -138 + cc * 55, -54 + r * 72
            rrect(c, bx, by, 50, 62, 4); fill_stroke(c, hexc("#ffffff"), hexc("#b9a98a"), 2)
            if i < holes:
                circle(c, bx + 25, by + 31, 12); c.set_source_rgba(*hexc("#3a2e22")); c.fill()
            if i < len(dates):
                kk = new_k if i == len(dates) - 1 else 1.0
                hw(c, dates[i], bx + 25, by + 31, 15, PENCIL, alpha=kk, rot=-0.06)


def techo(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, rows=(), k_rows=None, title="", foot="", foot_k=0.0, size=30, w=380, h=480,
          pocket=0.0, col=None):
    """Miho's notebook page (single open page with a coloured spine)."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        rrect(c, -w / 2 - 22, -h / 2 - 12, w + 44, h + 24, 16); fill_stroke(c, col or shade(COL["miho"], 0.8), INK, 4)
        paper(c, w, h, PAPER_W, shadow=False, lw=3)
        for i in range(1, 9):
            line(c, [(-w / 2 + 16, -h / 2 + i * h / 9), (w / 2 - 16, -h / 2 + i * h / 9)], hexc("#d6dbe6"), 1.6)
        y0 = -h / 2 + 50
        if title:
            hw(c, title, -w / 2 + 26, y0, size - 4, NAVY_TXT, anchor="l", weight="B"); y0 += size + 20
        for i, r in enumerate(rows):
            k = 1.0 if k_rows is None else clamp(k_rows[i])
            hw(c, r, -w / 2 + 30, y0 + i * (size + 22), size, PENCIL, anchor="l", alpha=k)
        if foot_k > 0:
            hw(c, foot, w / 2 - 26, h / 2 - 40, size - 4, REDPEN, anchor="r", alpha=foot_k, weight="B")
        if pocket > 0:
            c.rectangle(-w / 2, h / 2 - 110, w, 110); c.set_source_rgba(*shade(COL["miho"], 0.9)[:3], 0.95); c.fill()
            line(c, [(-w / 2, h / 2 - 110), (w / 2, h / 2 - 110)], INK, 3)
            ticket_book(c, 0, h / 2 - 110 - 40 * (1 - pocket), 0.7, 0.02, 1.0, holes=2)
            c.rectangle(-w / 2, h / 2 - 104, w, 104); c.set_source_rgba(*shade(COL["miho"], 0.9)); c.fill()


SCHED_DAYS = ("月", "水", "金")


def schedule(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, marks="", mark_k=None, extra_o=0, strike=0.0, note="", note_k=0.0,
             month="", rows=4, sticker=0.0):
    """Akira's handwritten 予定表: header 「毎週 月・水・金　ジム」, big 「週3！」, a weeks x (月水金) grid of ○/×."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        paper(c, 360, 460)
        hw(c, "毎週 月・水・金　ジム", 0, -196, 22, PENCIL, rot=0)
        hw(c, "週3！", 0, -146, 50, REDPEN, weight="K", rot=-0.04)
        if strike > 0:
            for dy in (-8, 6):
                line(c, [(-70, -146 + dy), (-70 + 140 * clamp(strike), -146 + dy - 4)], PENCIL, 5)
        if note_k > 0:
            hw(c, note, 40, -96, 30, PENCIL, alpha=note_k, weight="B", rot=-0.05)
        if month:
            hw(c, month, -150, -100, 22, PENCIL, anchor="l", rot=0)
        gx, gy, cw, rh = -120, -70, 80, 60
        for j, d in enumerate(SCHED_DAYS):
            hw(c, d, gx + 40 + j * cw + 40, gy + 6, 22, PENCIL, rot=0)
        for r in range(rows):
            for j in range(3):
                bx, by = gx + 40 + j * cw, gy + 26 + r * rh
                c.rectangle(bx, by, cw, rh); c.set_source_rgba(*PENCIL[:3], 0.55); c.set_line_width(2); c.stroke()
                i = r * 3 + j
                if i < len(marks):
                    k = 1.0 if mark_k is None else clamp(mark_k[i])
                    if k <= 0:
                        continue
                    mx, my = bx + cw / 2, by + rh / 2
                    if marks[i] == "o":
                        ring(c, mx, my, 22, 20, k, REDPEN, 4.5)
                    elif marks[i] == "x":
                        line(c, [(mx - 18, my - 18), (mx - 18 + 36 * clamp(k * 2), my - 18 + 36 * clamp(k * 2))], PENCIL, 4.5)
                        if k > 0.5:
                            line(c, [(mx + 18, my - 18), (mx + 18 - 36 * clamp(k * 2 - 1), my - 18 + 36 * clamp(k * 2 - 1))], PENCIL, 4.5)
        for e in range(extra_o):        # ○ spilling into the margin
            ex = -150 + (e % 3) * 22 + 6
            ey = gy + 60 + (e // 3) * 40 + (e % 2) * 10
            ring(c, ex, ey, 12, 11, 1.0, REDPEN, 3.5)
        if sticker > 0:      # tournament schedule taped on top
            with G(c, 60, 120, 1.0, 0.08, sticker):
                paper(c, 220, 150, hexc("#e9f1ff"))
                c.rectangle(-30, -82, 60, 18); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
                hw(c, "大会日程", 0, -44, 22, NAVY_TXT, weight="B", rot=0)
                for i in range(3):
                    line(c, [(-80, -6 + i * 30), (80, -6 + i * 30)], hexc("#9aa6b8"), 2)


def senpai_paper(ctx, x, y, s=1.0, rot=0.0, alpha=1.0, sy=1.0, k_rows=(1, 1, 1, 1)):
    """先輩の紙: 15 months of payments vs visits."""
    rows = ("15か月の支払い　120,000円", "来場　83回", "1回あたり　約1,450円", "（回数券なら　1回1,000円）")
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        paper(c, 420, 300)
        for i, r in enumerate(rows):
            col = REDPEN if i == 2 else PENCIL
            hw(c, r, -186, -96 + i * 62, 26 if i < 3 else 22, col, anchor="l", alpha=clamp(k_rows[i]), weight="B" if i == 2 else "M")
        if k_rows[2] > 0:
            line(c, [(-180, -96 + 2 * 62 + 22), (-180 + 300 * clamp(k_rows[2]), -96 + 2 * 62 + 22)], REDPEN, 3)


def wallet(ctx, x, y, s=1.0, depth=0.0, receipts=0, alpha=1.0, card_k=1.0, pull=0.0):
    """open wallet seen from above; the gold card sinks behind receipts as depth grows (0 top .. 1 deep). pull draws it out."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, 0, alpha) as c:
        rrect(c, -300, -170, 600, 340, 30); fill_stroke(c, hexc("#6b4430"), INK, 5)
        rrect(c, -280, -150, 560, 300, 22); c.set_source_rgba(*hexc("#57361f")); c.fill()
        # card slot pocket (front)
        gy = -40 + 120 * depth - 180 * pull
        gold_card(c, -40, gy, 1.3, -0.04, card_k)
        member_card(c, 140, 30 + 30 * depth, 1.05, 0.05, 1.0, col=hexc("#e8d0e8"))
        for i in range(int(receipts)):
            rnd = random.Random(i + 7)
            with G(c, rnd.uniform(-140, 120), 10 + rnd.uniform(-30, 40), 1.0, rnd.uniform(-0.25, 0.25), 1.0):
                paper(c, 150, 220, hexc("#fbfbf7"), lw=2.5)
                for k in range(6):
                    line(c, [(-56, -80 + k * 26), (rnd.uniform(0, 56), -80 + k * 26)], hexc("#9aa0ab"), 2.5)
        rrect(c, -280, 40, 560, 130, 18); fill_stroke(c, hexc("#7a5038"), INK, 4)
        line(c, [(-260, 70), (260, 70)], hexc("#5a3a26"), 3)


def game_cards(ctx, x, y, s=1.0, gold_k=0.0, alpha=1.0, sy=1.0, rot=0.0):
    """a bundle of game cards with a rubber band; the expired gold card slid into the middle (worn corners)."""
    if alpha <= 0:
        return
    cols = (hexc("#c94f6d"), hexc("#3f7fc4"), hexc("#7a6fb0"), hexc("#4fa37a"), hexc("#d9603b"))
    with G(ctx, x, y, s, rot, alpha, sy) as c:
        for i in range(10):
            dy = -i * 3
            if i == 5 and gold_k > 0:
                gold_card(c, 70 + 120 * (1 - gold_k), dy - 30, 0.78, 0.32, clamp(gold_k * 3), worn=0.8)
            rrect(c, -80 + i * 0.6, -110 + dy, 160, 220, 12); fill_stroke(c, cols[i % 5], INK, 3)
            rrect(c, -64 + i * 0.6, -94 + dy, 128, 120, 8); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
        c.rectangle(-84, -20, 172, 16); c.set_source_rgba(*hexc("#c9a45a")); c.fill()


def ice_cream(ctx, x, y, s=1.0, bite=0.0, rot=0.2):
    with G(ctx, x, y, s, rot) as c:
        rrect(c, -10, 40, 20, 90, 6); fill_stroke(c, hexc("#e8d2a8"), INK, 3)
        c.move_to(-50, 60); c.line_to(-50, -60); c.curve_to(-50, -100, 50, -100, 50, -60); c.line_to(50, 60); c.close_path()
        fill_stroke(c, hexc("#9fd4f0"), INK, 4)
        if bite > 0:
            for i in range(3):
                circle(c, 30 - i * 26, -86, 18 * bite); c.set_operator(cairo.OPERATOR_CLEAR); c.fill(); c.set_operator(cairo.OPERATOR_OVER)


def conbini_bag(ctx, x, y, s=1.0):
    with G(ctx, x, y, s) as c:
        c.move_to(-80, -40); c.line_to(80, -40); c.line_to(70, 110); c.line_to(-70, 110); c.close_path()
        fill_stroke(c, hexc("#f4f6fa"), INK, 4)
        for sd in (-1, 1):
            c.move_to(sd * 60, -40); c.curve_to(sd * 60, -110, sd * 20, -110, sd * 20, -40); c.set_source_rgba(*INK); c.set_line_width(4); c.stroke()
        line(c, [(-74, 10), (74, 10)], hexc("#4fa37a"), 6)


def poster(ctx, x, y, s=1.0, alpha=1.0, hi=0.0):
    """reception poster: 年額プラン　10か月分のお値段で12か月！　2か月分おトク (story prop)."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, 0.0, alpha) as c:
        paper(c, 420, 300, hexc("#fff6dc"))
        c.rectangle(-210, -150, 420, 60); c.set_source_rgba(*GOLDC); c.fill()
        draw_text(c, "年額プラン", 0, -120, 34, hexc("#5a3d10"), "K")
        hw(c, "10か月分のお値段で", 0, -50, 28, NAVY_TXT, rot=0, weight="B")
        hw(c, "12か月！", 0, 0, 40, NAVY_TXT, rot=0, weight="K")
        star(c, 120, 90, 70 + 6 * hi, hexc("#ff6b4a"))
        draw_text(c, "2か月分\nおトク", 120, 90, 24, TEXT, "K")
        gold_card(c, -100, 88, 0.6, -0.12)


def seasonal(ctx, kind, x, y, s=1.0, alpha=1.0, rot=0.0):
    """small seasonal passers-by: sakura petal / young leaf / umbrella / maple / snow."""
    if alpha <= 0:
        return
    with G(ctx, x, y, s, rot, alpha) as c:
        if kind == "sakura":
            for i in range(5):
                c.save(); c.rotate(i * 2 * math.pi / 5)
                c.move_to(0, 0); c.curve_to(-14, -14, -10, -34, 0, -30); c.curve_to(10, -34, 14, -14, 0, 0)
                fill_stroke(c, hexc("#f7c3d3"), INK, 2.5); c.restore()
            circle(c, 0, 0, 5); c.set_source_rgba(*hexc("#e0b13e")); c.fill()
        elif kind == "leaf":
            c.move_to(0, 30); c.curve_to(-30, 0, -20, -30, 0, -36); c.curve_to(20, -30, 30, 0, 0, 30); fill_stroke(c, hexc("#7cc46a"), INK, 3)
            line(c, [(0, 30), (0, -30)], hexc("#3f7a3a"), 2.5)
        elif kind == "umbrella":
            c.move_to(-50, 0); c.curve_to(-50, -50, 50, -50, 50, 0)
            for i in range(4):
                c.curve_to(50 - 25 * i - 6, -10, 50 - 25 * (i + 1) + 6, -10, 50 - 25 * (i + 1), 0)
            c.close_path(); fill_stroke(c, hexc("#5a8fd6"), INK, 3)
            line(c, [(0, 0), (0, 50)], INK, 4); c.arc(-8, 50, 8, 0, math.pi); c.set_source_rgba(*INK); c.set_line_width(4); c.stroke()
        elif kind == "maple":
            star(c, 0, 0, 28, hexc("#e0703a"), 1.0, n=5)
        elif kind == "snow":
            for i in range(3):
                c.save(); c.rotate(i * math.pi / 3); line(c, [(-22, 0), (22, 0)], hexc("#e8f2ff"), 4); c.restore()


def season_strip(ctx, t, kinds, y=120, speed=260, alpha=1.0, seed=0):
    """seasonal props drifting across the top of a close-up."""
    for i, kd in enumerate(kinds):
        rnd = random.Random(seed + i)
        for j in range(3):
            x = (W + 200) - ((t * speed + j * 640 + i * 300 + rnd.uniform(0, 200)) % (W + 400))
            seasonal(ctx, kd, x, y + rnd.uniform(-40, 60) + math.sin(t * 2 + j) * 14, 1.0, alpha * 0.9, t * 0.8 + j)


# ============================================================================ screens
def laptop(ctx, x, y, w, content=None, alpha=1.0, open_k=1.0):
    """laptop seen from the front: screen (w x 0.62w) and keyboard deck."""
    if alpha <= 0:
        return
    h = w * 0.62
    ctx.save(); ctx.push_group()
    ctx.move_to(x - w * 0.62, y + 30); ctx.line_to(x + w * 0.62, y + 30); ctx.line_to(x + w * 0.56, y); ctx.line_to(x - w * 0.56, y); ctx.close_path()
    fill_stroke(ctx, hexc("#b9c2d0"), INK, 5)
    hh = h * open_k
    rrect(ctx, x - w / 2, y - hh, w, hh, 14); fill_stroke(ctx, hexc("#2a2f3a"), INK, 5)
    if content and open_k > 0.9:
        sx, sy, sw, sh = x - w / 2 + 16, y - hh + 16, w - 32, hh - 32
        ctx.save(); ctx.rectangle(sx, sy, sw, sh); ctx.clip()
        ctx.rectangle(sx, sy, sw, sh); ctx.set_source_rgba(*hexc("#f4f6fa")); ctx.fill()
        content(ctx, sx, sy, sw, sh)
        ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


def spreadsheet(ctx, sx, sy, sw, sh, rows, k_rows=None, fname="ジム_損益.xlsx", head=("", "来場回数"), hi=None, hi_col=None, size=26,
                top=None, top_k=1.0, scroll=0.0):
    """table on a laptop screen. rows: [(label, value)], values type in with k_rows."""
    ctx.rectangle(sx, sy, sw, 44); ctx.set_source_rgba(*hexc("#2f7a4a")); ctx.fill()
    draw_text(ctx, fname, sx + 18, sy + 22, 22, TEXT, "B", anchor="l")
    y0 = sy + 56
    if top:
        for i, tx in enumerate(top):
            draw_text(ctx, tx, sx + 24, y0 + 22 + i * 38, size - 2, NAVY_TXT, "B", anchor="l", alpha=top_k)
        y0 += 38 * len(top) + 16
    rh = size + 22
    c0, c1 = sx + 20, sx + sw * 0.42
    ctx.save(); ctx.rectangle(sx, y0, sw, sy + sh - y0); ctx.clip()
    yy0 = y0 - scroll * rh
    ctx.rectangle(c0, yy0, sw - 40, rh); ctx.set_source_rgba(*hexc("#dfe7f2")); ctx.fill()
    draw_text(ctx, head[0], c0 + 16, yy0 + rh / 2, size - 4, NAVY_TXT, "B", anchor="l")
    draw_text(ctx, head[1], c1 + 16, yy0 + rh / 2, size - 4, NAVY_TXT, "B", anchor="l")
    for i, (lab, val) in enumerate(rows):
        yy = yy0 + (i + 1) * rh
        k = 1.0 if k_rows is None else clamp(k_rows[i])
        ctx.rectangle(c0, yy, sw - 40, rh); ctx.set_source_rgba(*hexc("#c9d3e2")); ctx.set_line_width(1.5); ctx.stroke()
        line(ctx, [(c1, yy), (c1, yy + rh)], hexc("#c9d3e2"), 1.5)
        if hi is not None and i == hi:
            ctx.rectangle(c1 + 2, yy + 2, sw - 40 - (c1 - c0) - 4, rh - 4); ctx.set_source_rgba(*(hi_col or ORANGE)[:3], 0.3); ctx.fill()
        draw_text(ctx, lab, c0 + 16, yy + rh / 2, size - 2, NAVY_TXT, "M", anchor="l")
        if k > 0:
            draw_text(ctx, val, c1 + 16, yy + rh / 2, size, NAVY_TXT, "B", anchor="l", alpha=k)
            if k < 1:
                ctx.rectangle(c1 + 2, yy + 2, sw - 40 - (c1 - c0) - 4, rh - 4); ctx.set_source_rgba(*hexc("#2f7a4a")); ctx.set_line_width(3); ctx.stroke()
    ctx.restore()


def phone_frame(ctx, x, y, w, alpha=1.0):
    """big phone body; returns the screen rect."""
    h = w * 1.9
    rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.14); fill_stroke(ctx, hexc("#1e222b"), INK, 6)
    sx, sy, sw, sh = x - w / 2 + w * 0.06, y - h / 2 + w * 0.15, w * 0.88, h - w * 0.3
    rrect(ctx, sx, sy, sw, sh, w * 0.06); ctx.set_source_rgba(*hexc("#f2f5fa")); ctx.fill()
    return sx, sy, sw, sh


def app_phone(ctx, x, y, w, title, rows, k_rows=None, hi=None, hi_k=1.0, alpha=1.0, head_col=None, size=26, notif=None, notif_k=0.0,
              scroll=0.0, mark=None, mark_k=0.0):
    """phone showing an app list (rows: text, or (left, right))."""
    if alpha <= 0:
        return
    ctx.save(); ctx.push_group()
    sx, sy, sw, sh = phone_frame(ctx, x, y, w)
    ctx.save(); rrect(ctx, sx, sy, sw, sh, w * 0.06); ctx.clip()
    ctx.rectangle(sx, sy, sw, 70); ctx.set_source_rgba(*(head_col or GYM_TEAL)); ctx.fill()
    draw_text(ctx, title, sx + sw / 2, sy + 35, 28, TEXT, "B")
    rh = size + 34
    for i, r in enumerate(rows):
        yy = sy + 84 + (i - scroll) * rh
        if yy < sy + 70 - rh or yy > sy + sh:
            continue
        k = 1.0 if k_rows is None else clamp(k_rows[i])
        if k <= 0:
            continue
        if hi is not None and i == hi:
            rrect(ctx, sx + 10, yy, sw - 20, rh - 8, 10); ctx.set_source_rgba(*GOLD_HI[:3], 0.55 * hi_k); ctx.fill()
        if isinstance(r, tuple):
            draw_text(ctx, r[0], sx + 26, yy + rh / 2 - 4, size, NAVY_TXT, "B", anchor="l", alpha=k)
            draw_text(ctx, r[1], sx + sw - 26, yy + rh / 2 - 4, size, NAVY_TXT, "M", anchor="r", alpha=k)
        else:
            draw_text(ctx, r, sx + 26, yy + rh / 2 - 4, size, NAVY_TXT, "B", anchor="l", alpha=k)
        line(ctx, [(sx + 20, yy + rh - 4), (sx + sw - 20, yy + rh - 4)], hexc("#d6dbe6"), 1.5)
        if mark is not None and i == mark and mark_k > 0:
            ring(ctx, sx + sw / 2, yy + rh / 2 - 4, sw / 2 - 16, rh / 2 - 2, mark_k, REDPEN, 5)
    ctx.restore()
    if notif and notif_k > 0:
        banner(ctx, x, sy + 40 + 30 * ease_out(notif_k), w * 0.86, notif, notif_k)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


GOLD_HI = hexc("#ffd84d")


def banner(ctx, x, y, w, text, k=1.0, title="通知"):
    """a phone notification banner."""
    if k <= 0:
        return
    lines_ = text.split("\n")
    fs = 24
    while fs > 14 and max(text_size(l, fs, "B")[0] for l in lines_) > w - 40:
        fs -= 1
    h = 50 + 34 * len(lines_)
    rrect(ctx, x - w / 2, y - 26 * (1 - k), w, h, 18); ctx.set_source_rgba(1, 1, 1, 0.97 * k); ctx.fill_preserve()
    ctx.set_source_rgba(*INK[:3], k); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, title, x - w / 2 + 20, y + 22 - 26 * (1 - k), 18, hexc("#6b7487"), "B", anchor="l", alpha=k)
    for i, l in enumerate(lines_):
        draw_text(ctx, l, x - w / 2 + 20, y + 54 + i * 34 - 26 * (1 - k), fs, NAVY_TXT, "B", anchor="l", alpha=k)


# ============================================================================ locations (screen space)
def gym_wall(ctx, col=hexc("#2c4a52"), sign=True, t=0.0):
    bg_grad(ctx, shade(col, 1.15), shade(col, 0.8))
    if sign:
        rrect(ctx, 640, 60, 640, 96, 16); fill_stroke(ctx, hexc("#1d2f36"), INK, 4)
        draw_text(ctx, "駅前のジム", 960, 108, 52, hexc("#dff4f0"), "K")
        radial_glow(ctx, 960, 108, 380, hexc("#8fe0d4"), 0.12)


def gym_counter_bg(ctx, t, poster_k=0.0, poster_hi=0.0, tod="evening"):
    gym_wall(ctx)
    # window to the street (left)
    window_view(ctx, 60, 200, 380, 320, t, "evening" if tod == "evening" else "day", with_tree=True, tree_x=0.6, tree_s=0.4)
    # brochure rack + plant (right)
    ctx.rectangle(1520, 300, 300, 260); fill_stroke(ctx, hexc("#3e5560"), INK, 4)
    for i in range(3):
        for j in range(3):
            rrect(ctx, 1536 + j * 96, 316 + i * 82, 84, 70, 4); fill_stroke(ctx, (hexc("#f4f6fa"), hexc("#ffe6a8"), hexc("#cfe9e4"))[(i + j) % 3], INK, 2)
    ctx.move_to(1460, 560); ctx.line_to(1440, 470); ctx.line_to(1500, 470); ctx.line_to(1480, 560); ctx.close_path(); fill_stroke(ctx, hexc("#b46a3f"), INK, 3)
    for a in (-0.9, -0.4, 0.1, 0.6):
        ctx.save(); ctx.translate(1470, 470); ctx.rotate(a)
        ctx.move_to(0, 0); ctx.curve_to(-20, -40, -10, -90, 0, -100); ctx.curve_to(10, -90, 20, -40, 0, 0); fill_stroke(ctx, hexc("#4f9a5a"), INK, 2.5)
        ctx.restore()
    poster(ctx, 960, 360, 0.95, poster_k, poster_hi)


def counter_front(ctx, y=700, t=0.0, x0=-20, x1=W + 20):
    """reception counter (front) from x0 to x1."""
    ctx.rectangle(x0, y, x1 - x0, H - y + 20); ctx.set_source_rgba(*hexc("#e9eef2")); ctx.fill()
    ctx.rectangle(x0, y, x1 - x0, 26); ctx.set_source_rgba(*hexc("#c9d3da")); ctx.fill()
    ctx.rectangle(x0, y + 26, x1 - x0, 10); ctx.set_source_rgba(*GYM_TEAL); ctx.fill()
    line(ctx, [(x0, y), (x1, y)], INK, 5)
    if x1 < W:
        line(ctx, [(x1, y), (x1, H + 10)], INK, 5)


def gym_floor_bg(ctx, t, tod="evening"):
    """training area: big windows to the evening street, mirror strip, dumbbell rack."""
    bg_grad(ctx, hexc("#2b3a4c"), hexc("#1d2836"))
    for i in range(4):
        window_view(ctx, 80 + i * 450, 90, 400, 360, t, tod, with_tree=(i % 2 == 0), tree_x=0.5, tree_s=0.45, frame=14)
    ctx.rectangle(0, 470, W, 30); ctx.set_source_rgba(*hexc("#3b4c62")); ctx.fill()
    # dumbbell rack
    ctx.rectangle(60, 560, 340, 24); fill_stroke(ctx, hexc("#4a5568"), INK, 3)
    for i in range(6):
        x = 90 + i * 52
        line(ctx, [(x - 12, 548), (x + 12, 548)], hexc("#9aa6b8"), 6)
        for sd in (-1, 1):
            rrect(ctx, x + sd * 16 - 8, 532, 16, 32, 4); fill_stroke(ctx, hexc("#2a2f3a"), INK, 2)
    ctx.rectangle(0, 700, W, H - 700); ctx.set_source_rgba(*hexc("#3a4250")); ctx.fill()
    for i in range(0, W, 160):
        line(ctx, [(i, 700), (i - 200, H)], hexc("#333a47"), 3)


def treadmill_front(ctx, x, y, s=1.0, t=0.0, run=1.0, screen="", screen_col=None):
    """console + handrails in front of a standing bust (bust waist at y); belt below."""
    with G(ctx, x, y, s) as c:
        for sd in (-1, 1):
            line(c, [(sd * 160, 300), (sd * 160, -70), (sd * 100, -90)], INK, 16); line(c, [(sd * 160, 300), (sd * 160, -70), (sd * 100, -90)], hexc("#9aa6b8"), 9)
        c.move_to(-150, -10); c.line_to(150, -10); c.line_to(170, 320); c.line_to(-170, 320); c.close_path(); fill_stroke(c, hexc("#3a4150"), INK, 5)
        for i in range(5):
            yy = 30 + ((i * 60 + t * 220 * run) % 290)
            line(c, [(-150 - 20 * yy / 320, yy), (150 + 20 * yy / 320, yy)], hexc("#2e3440"), 4)
        rrect(c, -130, -130, 260, 90, 14); fill_stroke(c, hexc("#2f3644"), INK, 4)
        rrect(c, -108, -118, 216, 64, 8); c.set_source_rgba(*(screen_col or hexc("#7fd6c8"))); c.fill()
        if screen:
            draw_text(c, screen, 0, -86, 30, NAVY_TXT, "K")


def gym_locker_bg(ctx, t, mirror=True):
    bg_grad(ctx, hexc("#334256"), hexc("#222c3b"))
    for i in range(12):
        x0 = 60 + i * 150
        if mirror and 4 <= i <= 6:
            continue
        ctx.rectangle(x0, 140, 140, 600); fill_stroke(ctx, hexc("#5d7491"), INK, 4)
        line(ctx, [(x0, 440), (x0 + 140, 440)], INK, 3)
        for yy in (170, 470):
            for k in range(4):
                line(ctx, [(x0 + 40, yy + k * 10), (x0 + 100, yy + k * 10)], hexc("#46596f"), 3)
            draw_text(ctx, str(i * 2 + (1 if yy == 170 else 2)), x0 + 120, yy + 4, 18, hexc("#dfe7f2"), "B", anchor="r")
            line(ctx, [(x0 + 116, yy + 150), (x0 + 116, yy + 190)], hexc("#c9d3e2"), 5)
    if mirror:
        rrect(ctx, 670, 170, 420, 520, 12); fill_stroke(ctx, hexc("#9fb6cf"), INK, 6)
        g = cairo.LinearGradient(670, 170, 1090, 690); g.add_color_stop_rgba(0, 1, 1, 1, 0.35); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0)
        g.add_color_stop_rgba(1, 1, 1, 1, 0.2); rrect(ctx, 676, 176, 408, 508, 10); ctx.set_source(g); ctx.fill()
    ctx.rectangle(0, 740, W, H - 740); ctx.set_source_rgba(*hexc("#4a5363")); ctx.fill()
    rrect(ctx, 200, 820, 1520, 40, 10); fill_stroke(ctx, hexc("#8a5a36"), INK, 4)     # bench


def gym_gate(ctx, x, y, s=1.0, light=0, bar=0.0, alpha=1.0):
    """turnstile gate with a card reader (light: 0 idle, 1 green, -1 red); bar 0 closed .. 1 open."""
    with G(ctx, x, y, s, 0, alpha) as c:
        rrect(c, -60, -260, 120, 260, 18); fill_stroke(c, hexc("#c9d3da"), INK, 5)
        rrect(c, -40, -240, 80, 60, 10); fill_stroke(c, hexc("#2a2f3a"), INK, 3)
        lc = {0: hexc("#5a6478"), 1: hexc("#4fd47a"), -1: hexc("#ff5a4a")}[light]
        circle(c, 0, -210, 16); c.set_source_rgba(*lc); c.fill()
        if light:
            radial_glow(c, 0, -210, 80, lc, 0.6)
        rrect(c, -30, -160, 60, 40, 6); fill_stroke(c, hexc("#3e4554"), INK, 3)
        c.save(); c.translate(60, -150); c.rotate(-math.pi / 2 * bar)
        rrect(c, 0, -10, 300, 20, 10); fill_stroke(c, hexc("#ff7a5a") if light == -1 else hexc("#e9eef2"), INK, 4); c.restore()


def gym_entrance_bg(ctx, t, tod="day"):
    gym_wall(ctx, col=hexc("#2f4f58"))
    for i in range(2):     # glass doors
        rrect(ctx, 120 + i * 260, 200, 240, 540, 8); fill_stroke(ctx, hexc("#9fc4d6"), INK, 5)
        ctx.move_to(140 + i * 260, 230); ctx.line_to(220 + i * 260, 230); ctx.line_to(150 + i * 260, 400); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.fill()
    ctx.rectangle(1300, 520, 620, 200); fill_stroke(ctx, hexc("#e9eef2"), INK, 4)     # counter in the back
    ctx.rectangle(0, 740, W, H - 740); ctx.set_source_rgba(*hexc("#55606e")); ctx.fill()


def street_bg(ctx, t, tod="day"):
    """outside the gym: facade with the sign, a convenience store on the right."""
    sky = {"day": (hexc("#7fb8e0"), hexc("#d4ecf7")), "evening": (hexc("#e9875a"), hexc("#f6c98a"))}[tod]
    bg_grad(ctx, *sky)
    clouds(ctx, 0, 30, W, 200, t, tod, speed=8)
    ctx.rectangle(80, 160, 900, 620); fill_stroke(ctx, hexc("#52657a"), INK, 5)
    rrect(ctx, 200, 190, 660, 100, 14); fill_stroke(ctx, hexc("#1d2f36"), INK, 4)
    draw_text(ctx, "駅前のジム", 530, 240, 56, hexc("#dff4f0"), "K")
    for i in range(3):
        rrect(ctx, 140 + i * 280, 330, 240, 200, 6); fill_stroke(ctx, hexc("#9fc4d6"), INK, 4)
    rrect(ctx, 420, 560, 220, 220, 6); fill_stroke(ctx, hexc("#9fc4d6"), INK, 4)
    ctx.rectangle(1180, 300, 680, 480); fill_stroke(ctx, hexc("#f4f6fa"), INK, 5)
    ctx.rectangle(1180, 300, 680, 50); ctx.set_source_rgba(*hexc("#4fa37a")); ctx.fill()
    ctx.rectangle(1180, 350, 680, 24); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
    rrect(ctx, 1240, 420, 560, 360, 6); fill_stroke(ctx, hexc("#fff2c8"), INK, 4)
    radial_glow(ctx, 1520, 600, 420, hexc("#fff2c8"), 0.3)
    ctx.rectangle(0, 780, W, H - 780); ctx.set_source_rgba(*hexc("#9a9ba3")); ctx.fill()
    for i in range(0, W, 120):
        line(ctx, [(i, 780), (i, H)], hexc("#8a8b93"), 3)
    line(ctx, [(1050, 780), (1050, 140)], hexc("#5a6478"), 12)
    circle(ctx, 1050, 140, 22); fill_stroke(ctx, hexc("#fff2c8"), INK, 3)


def room_desk(ctx, t, who, lamp=1.0, y=640):
    """a bedroom at night with the desk edge across the frame."""
    home_room(ctx, t, who=who, lamp=lamp)
    desk_lamp(ctx, 220, y + 10, 1.1, on=lamp)


def rain(ctx, t, a=1.0, n=60):
    if a <= 0:
        return
    for i in range(n):
        rnd = random.Random(i)
        x = (rnd.uniform(0, W) + t * 120) % W
        y = (rnd.uniform(0, H) + t * 900 * rnd.uniform(0.8, 1.2)) % (H + 100) - 50
        line(ctx, [(x, y), (x - 8, y + 34)], (0.8, 0.88, 1.0, 0.45 * a), 2.5)


# ============================================================================ diagram bits
def person_icon(ctx, x, y, h, col, alpha=1.0, outline=True):
    if alpha <= 0:
        return
    r = h * 0.2
    circle(ctx, x, y - h + r, r); ctx.set_source_rgba(*col[:3], alpha); ctx.fill()
    ctx.move_to(x - h * 0.3, y); ctx.curve_to(x - h * 0.3, y - h * 0.55, x + h * 0.3, y - h * 0.55, x + h * 0.3, y); ctx.close_path()
    ctx.set_source_rgba(*col[:3], alpha); ctx.fill()


def icon_band(ctx, x, y, w, n, hi_n, k_hi=1.0, base=hexc("#5d6b82"), hi=None, h=56, alpha=1.0, rows=1):
    """n person icons in a band; the first hi_n get coloured (with k_hi)."""
    hi = hi or ACCENT_Y
    per = math.ceil(n / rows)
    step = w / per
    for i in range(n):
        r, c = divmod(i, per)
        col = mix(base, hi, clamp(k_hi * 3 - (i / max(1, hi_n)) * 2)) if i < hi_n else base
        person_icon(ctx, x + step * (c + 0.5), y + r * (h + 14), h, col, alpha)


ACCENT_Y = hexc("#e0b13e")


def band(ctx, x, y, w, h, alpha=1.0, col=hexc("#3a4b66"), lw=3, edge=TEXT):
    if alpha <= 0:
        return
    rrect(ctx, x, y, w, h, min(14, h / 2)); ctx.set_source_rgba(*col[:3], 0.95 * alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*edge[:3], 0.8 * alpha); ctx.set_line_width(lw); ctx.stroke()
