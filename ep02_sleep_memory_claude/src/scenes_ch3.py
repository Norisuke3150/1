"""Chapter 3 + ending: S14 card, S15 Takuya's puzzle, S16 Wagner 2x2, S17 four desks, S18 question."""
from engine import *
from props import *
from scenes_ch2 import RYO_CLOCK_X

RY, AK, MI, TA = (SEAT_X[c] for c in ORDER)
WIDE = (1.25, MI, 560, 1000, 545)
TAK_CAM = (1.75, TA, 560, 1220, 545)
ROWS = ["3 1 3 1 9 9", "1 3 3 9 1 9", "9 9 3 1 3 1", "3 3 9 1 9 1"]


def big_puzzle(ctx, x, y, alpha, reveal=0.0, shortcut=0.0, secret=0.0, t=0.0, s=1.6):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.save(); ctx.translate(0, 8); rrect(ctx, -150, -102, 300, 220, 10); ctx.set_source_rgba(0, 0, 0, 0.25 * alpha); ctx.fill(); ctx.restore()
    puzzle_sheet(ctx, 0, 110, w=300, h=220, alpha=alpha, reveal=reveal, shortcut=shortcut, rows=ROWS, t=t)
    if secret > 0:
        rrect(ctx, 62, -156, 96, 40, 20); ctx.set_source_rgba(0.12, 0.16, 0.24, 0.92 * secret * alpha); ctx.fill()
        draw_text(ctx, "近道？", 110, -136, 18, hexc("#ffd84d"), "K", alpha=secret * alpha)
    ctx.restore()


class S14(ChapterCard):
    def __init__(self, E):
        super().__init__(E, "S14")


class S15(Scene):
    sid = "S15"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_names = [T("アキラ、ミホ"), T("ミホ、リョウ"), T("リョウの三人")]
        self.t_tak = T("最後に、一番右")
        self.t_deal = T("今、四人の前")
        self.t_bore = T("一見すると")
        self.t_secret = T("実はこのパズル")
        self.t_ak = T("アキラはさっそく")
        self.t_crump = T("計算用紙が何枚も")
        self.t_tk = T("ところが、隣のタクヤ")
        self.t_try = T("何枚か試しに")
        self.t_put = T("なんと鉛筆を置き")
        self.t_sleep = T("カードの横に枕")
        self.t_glance = T("「こんな大事な")
        self.t_morning = T("その翌朝")
        self.t_wake = T("目を覚ましたタクヤ")
        self.t_open = T("昨日机に置いた")
        self.t_flash = T("その瞬間です")
        self.t_pattern = T("ひとつの規則性")
        self.t_write = T("タクヤは思わず")
        self.sfx += [(self.t_tak + 0.6, "pop", -9), (self.t_deal + 0.4, "paper", -6), (self.t_secret + 1.0, "question", -9),
                     (self.t_ak + 0.6, "tighten", -8), (self.t_put + 0.4, "tick", -7), (self.t_sleep + 0.4, "soft_pop", -7),
                     (self.t_morning, "chime_soft", -7), (self.t_flash + 0.3, "sparkle", -5), (self.t_pattern + 0.5, "chime", -6)]
        self.sfx += [(self.t_crump + 0.4 + i * 1.3, "crumple", -9) for i in range(4)]

    def frame(self, ctx, t):
        E = self.E
        night = ease(lin(t, self.t_sleep + 0.3, self.t_sleep + 1.5)) * (1 - ease(lin(t, self.t_morning, self.t_morning + 1.5)))
        morning = t > self.t_morning + 0.6
        pr, pa, pm, pt = (default_pose() for _ in range(4))
        signature("takuya", pt, lin(t, self.t_tak + 0.6, self.t_tak + 2.2))
        # Akira: brute force
        if t > self.t_ak:
            signature("akira", pa, lin(t, self.t_ak + 0.3, self.t_ak + 1.9))
            if t > self.t_ak + 2.0:
                pa["look"] = (0, 7); pa["expr"] = "determined"; pa["hr"] = (36 + math.sin(t * 9) * 9, -26); pa["hr_shape"] = "pen"
        if t > self.t_crump + 1:
            pa["expr"] = "tired"; pa["sweat"] = 0.7
        if self.t_glance < t < self.t_morning + 0.4:
            pa["turn"] = 1.0; pa["look"] = (7, 0); pa["expr"] = "puzzled"; pa["hr"] = None; pa["hr_shape"] = "fist"
        if morning:
            pa["expr"] = "tired"; pa["look"] = (0, 7); pa["hr"] = (36 + math.sin(t * 9) * 9, -26); pa["hr_shape"] = "pen"
        # Miho: calm card review
        pm["look"] = (0, 6); pm["expr"] = "calm"
        # Takuya
        if self.t_tk < t < self.t_put:
            pt["look"] = (0, 7); pt["expr"] = "focus"
            if t > self.t_try:
                pt["hr"] = (36 + math.sin(t * 5) * 5, -26); pt["hr_shape"] = "pen"
        if self.t_put < t < self.t_sleep:
            pt["expr"] = "calm"; pt["hr"] = lerp2((36, -26), (120, -16), lin(t, self.t_put, self.t_put + 0.6))
        sl = ease(lin(t, self.t_sleep + 0.2, self.t_sleep + 1.2)) * (1 - ease(lin(t, self.t_wake, self.t_wake + 0.8)))
        if sl > 0.05:
            pt["sleep"] = 0.5 + 0.5 * sl; pt["zzz"] = sl
        if t > self.t_wake + 0.6:
            signature("takuya", pt, lin(t, self.t_wake + 0.6, self.t_wake + 2.2))
            pt["look"] = (0, 6)
            if t > self.t_flash:
                pt["expr"] = "surprise" if t < self.t_write else "happy"
                pt["look"] = (0, 6) if t > self.t_write + 1 else (0, 2)
            if t > self.t_write:
                pt["head_dy"] = abs(math.sin((t - self.t_write) * 6)) * 6 * (1 - lin(t, self.t_write + 1, self.t_write + 1.5))
                if t > self.t_write + 1.5:
                    pt["hr"] = (40 + math.sin(t * 10) * 12, -26); pt["hr_shape"] = "pen"; pt["expr"] = "determined"
        # Ryo in the full shot
        pr["look"] = (0, 6); pr["expr"] = "focus"
        poses = {"ryo": pr, "akira": pa, "miho": pm, "takuya": pt}
        kdeal = back_out(lin(t, self.t_deal + 0.2, self.t_deal + 0.7), 1.3)

        def on_desk(cx):
            for c in ORDER:
                x = SEAT_X[c]
                if kdeal > 0:
                    puzzle_sheet(cx, x + 4, DESK_Y + 8 - (1 - kdeal) * 50, w=190, h=104, alpha=clamp(kdeal * 2), rows=["3 1 3 1 9", "1 3 3 9 1"])
            n = int(clamp((t - self.t_crump - 0.4) / 1.3, 0, 4)) + (1 if t > self.t_crump + 0.4 else 0)
            for i in range(min(n, 5)):
                paper_ball(cx, AK + 120 + (i % 3) * 40, DESK_Y + 4 - (i // 3) * 34, r=23, seed=i + 3)
            if t > self.t_put:
                pencil(cx, TA + 120, DESK_Y - 4, 0.15)
            kp = back_out(lin(t, self.t_sleep, self.t_sleep + 0.5), 1.3)
            if kp > 0 and t < self.t_wake + 0.6:
                pillow(cx, TA, DESK_Y + 8 - (1 - kp) * 40, alpha=clamp(kp * 2), squash=sl)
            elif t >= self.t_wake + 0.6:
                pillow(cx, TA + 230, DESK_Y + 8)
            # Miho cards
            for j in range(4):
                card(cx, MI - 120 + j * 62, DESK_Y + 8, w=50, h=70, face="", flip=1)

        # camera
        if t < self.t_tak:
            cam = cam_lerp(CAM_FULL, CAM_FULL, 0)
        elif t < self.t_tk - 0.5:
            cam = cam_lerp(CAM_FULL, WIDE, lin(t, self.t_tak, self.t_tak + 1.5))
        elif t < self.t_glance:
            cam = cam_lerp(WIDE, TAK_CAM, lin(t, self.t_tk - 0.5, self.t_tk + 1.0))
        elif t < self.t_wake - 0.5:
            cam = cam_lerp(TAK_CAM, WIDE, lin(t, self.t_glance - 0.3, self.t_glance + 1.0))
        else:
            cam = cam_lerp(WIDE, TAK_CAM, lin(t, self.t_wake - 0.5, self.t_wake + 1.0))
        lights = [(TA, DESK_Y - 140, 380, 0.25), (AK + 20, DESK_Y - 140, 380, 1.0)]
        E.world(ctx, cam, t, poses, on_desk=on_desk, night=night * 0.9, lights=lights,
                lamps=(1, 1, 1 - night), tint=(1.0, 0.88, 0.6, 0.05) if morning else None)
        # name highlight at the start
        if t < self.t_tak:
            for i, c in enumerate(["akira", "miho", "ryo"]):
                k = ease_out(lin(t, self.t_names[i], self.t_names[i] + 0.5))
                if k > 0:
                    E.chip(ctx, CHAR[c]["name"], SEAT_X[c], 120, COL[c], alpha=k, size=30, anchor="c")
        if night > 0.05:
            E.chip(ctx, "夜", 960, 64, hexc("#3d4f9a"), alpha=night, size=30, anchor="c")
        if morning:
            E.chip(ctx, "翌朝", 960, 64, hexc("#b7862a"), alpha=lin(t, self.t_morning + 0.6, self.t_morning + 1.1), size=30, anchor="c")
        # big puzzle overlays
        k1 = ease_out(lin(t, self.t_bore, self.t_bore + 0.6)) * (1 - lin(t, self.t_ak, self.t_ak + 0.5))
        if k1 > 0:
            big_puzzle(ctx, 960, 330, k1, secret=ease_out(lin(t, self.t_secret + 0.8, self.t_secret + 1.5)), t=t)
        k2 = ease_out(lin(t, self.t_open, self.t_open + 0.6))
        if k2 > 0:
            rev = ease(lin(t, self.t_flash + 0.3, self.t_pattern + 1.0))
            sc = ease(lin(t, self.t_write + 1.6, self.t_write + 4.5))
            big_puzzle(ctx, 640, 360, k2, reveal=rev, shortcut=sc, t=t, s=1.5)
        if self.t_flash + 0.25 < t < self.t_write + 1:
            kb = back_out(lin(t, self.t_flash + 0.2, self.t_flash + 0.7))
            bulb(ctx, 1400, 150, s=clamp(kb, 0, 1.3), alpha=clamp(kb) * (1 - lin(t, self.t_write + 0.5, self.t_write + 1)), t=t)


# ----------------------------------------------------------------------------- S16
class S16(Scene):
    sid = "S16"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_props = T("タクヤの机から")
        self.t_wag = T("神経科学者")
        self.t_test = T("研究チームは")
        self.t_groups = T("そして参加者を")
        self.t_res = T("結果は、とても")
        self.t_sig = T("睡眠を挟んだグループ」は")
        self.t_more = T("しかし、この実験には")
        self.t_noview = T("研究者たちは、一回目")
        self.t_same = T("両方のグループで")
        self.t_mean = T("これが何を意味")
        self.t_order = T("「まず起きているあいだに")
        self.t_recomb = T("この順番を踏んだ")
        self.t_akira = T("もしアキラ")
        self.t_empty = T("逆に、最初から")
        self.t_back = T("実験の図解から")
        self.t_memo = T("「難問に行き詰まったら")
        self.sfx += [(self.t_props + 0.5, "whoosh", -8), (self.t_test + 0.5, "paper", -9), (self.t_groups + 0.6, "draw", -9),
                     (self.t_sig + 0.4, "chime", -6), (self.t_noview + 0.6, "draw", -9), (self.t_same + 0.4, "pop", -7),
                     (self.t_order + 0.4, "chime_soft", -8), (self.t_recomb + 0.6, "sparkle", -9), (self.t_akira + 0.5, "stamp", -9),
                     (self.t_empty + 0.5, "stamp", -9), (self.t_back + 0.3, "whoosh", -9), (self.t_memo + 0.5, "write", -7)]

    def cite_alpha(self, t):
        return lin(t, 0.6, 1.2) * (1 - lin(t, self.t_back, self.t_back + 0.8))

    def frame(self, ctx, t):
        E = self.E
        pt = default_pose(); pt["expr"] = "happy"; pt["look"] = (-3, 4)
        back = t > self.t_back
        if back:
            pt["look"] = (0, 7); pt["expr"] = "calm"
            if t > self.t_memo:
                pt["hr"] = (100 + math.sin(t * 10) * 10, -26); pt["hr_shape"] = "pen"
            km = lin(t, self.dur - 4.5, self.dur - 3.0)
            if km > 0:
                pt["hr"] = lerp2((100, -26), (150, HEAD_Y + 120), pulse(t, self.dur - 4.5, self.dur - 2.0))
                pt["hr_shape"] = "fist"
                pt["expr"] = "happy"
        pm = default_pose(); pm["look"] = (0, 6); pm["expr"] = "calm"
        hl = pulse(t, self.t_props - 0.3, self.t_props + 2.2)

        def on_desk(cx):
            for j in range(4):
                card(cx, MI - 120 + j * 62, DESK_Y + 8, w=50, h=70, flip=1)
            puzzle_sheet(cx, TA - 40, DESK_Y + 8, w=190, h=104, rows=["3 1 3 1 9", "1 3 3 9 1"], reveal=1.0, shortcut=1.0)
            pillow(cx, TA + 230, DESK_Y + 8)
            if hl > 0:
                radial_glow(cx, TA - 40, DESK_Y - 40, 150, hexc("#ffd84d"), 0.5 * hl)
                radial_glow(cx, TA + 230, DESK_Y - 30, 130, hexc("#ffd84d"), 0.5 * hl)
            if back:
                kk = ease_out(lin(t, self.t_memo + 0.3, self.t_memo + 1.2))
                mx = lerp(TA + 110, TA + 175, lin(t, self.dur - 4.5, self.dur - 3.0))
                my = DESK_Y + 4 - 190 * ease(lin(t, self.dur - 4.5, self.dur - 3.0))
                if kk > 0:
                    memo(cx, mx, my, "行き詰まったら\nまず全体を\n眺めて寝る", w=150, h=110, alpha=kk, size=18)

        ks = lin(t, 0.0, 1.2) * (1 - lin(t, self.t_back, self.t_back + 1.4))
        stage(E, ctx, t, ks, TAK_CAM, split_cam("takuya", z=1.35, wx_off=40, sy=470), accent=COL["takuya"],
              poses={"takuya": pt, "miho": pm}, on_desk=on_desk, seats=["miho", "takuya"], tint=(1.0, 0.88, 0.6, 0.05))
        kp = lin(t, 0.4, 1.4) * (1 - lin(t, self.t_back, self.t_back + 0.9))
        if kp > 0:
            E.right_panel(ctx, "洞察と睡眠の実験（Wagner ら）", accent=COL["takuya"], slide=kp)
            ctx.save(); ctx.push_group(); self.chart(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(kp)); ctx.restore()
        kf = lin(t, self.t_props + 0.4, self.t_props + 1.6)
        if 0 < kf < 1:
            k = ease(kf)
            x0 = 490 + (-40 - 40) * 1.35; y0 = 470 + (DESK_Y - 60 - 560) * 1.35
            x = lerp(x0, 1100, k); y = lerp(y0, 250, k) - math.sin(k * math.pi) * 120
            puzzle_sheet(ctx, x, y + 50, w=lerp(250, 110, k), h=lerp(140, 70, k), rows=["3 1 3", "1 3 3"])
            pillow(ctx, x + 150, y + 50)

    def chart(self, ctx, t):
        # flow row
        kf = ease_out(lin(t, self.t_test, self.t_test + 0.8))
        if kf > 0:
            puzzle_sheet(ctx, 1052, 296, w=140, h=104, rows=["3 1 3", "1 3 9"], alpha=kf)
            draw_text(ctx, "数字テスト（隠れた近道ルールあり）", 1140, 214, 26, TEXT, "B", anchor="l", alpha=kf)
        kg = ease_out(lin(t, self.t_groups, self.t_groups + 1.0))
        if kg > 0:
            items = [("1回目テスト", hexc("#5b6b88")), ("眠る／起きている", hexc("#3d4f9a")), ("2回目テスト", hexc("#5b6b88"))]
            x = 1140
            for i, (s, c) in enumerate(items):
                tw, th = text_size(s, 22, "K")
                rrect(ctx, x, 248, tw + 26, 42, 14); ctx.set_source_rgba(*c[:3], kg); ctx.fill()
                draw_text(ctx, s, x + 13 + tw / 2, 269, 22, TEXT, "K", alpha=kg)
                x += tw + 26
                if i < 2:
                    draw_text(ctx, "→", x + 16, 269, 24, MUTED, "K", alpha=kg); x += 32
        # 2x2 grid
        C1, C2, CW = 1230, 1545, 300
        R1, R2, RH = 372, 532, 150
        kh = ease_out(lin(t, self.t_groups + 1.5, self.t_groups + 2.3))
        if kh > 0:
            draw_text(ctx, "間に睡眠", C1 + CW / 2, 352, 28, hexc("#a9b8ff"), "K", alpha=kh)
            draw_text(ctx, "起きたまま", C2 + CW / 2, 352, 28, hexc("#ffd58a"), "K", alpha=kh)
            draw_text(ctx, "問題を", 1092, R1 + RH / 2 - 18, 26, TEXT, "K", alpha=kh)
            draw_text(ctx, "先に見た", 1092, R1 + RH / 2 + 18, 26, TEXT, "K", alpha=kh)
        for (cx_, cy_, t0, txt, col, big) in [
                (C1, R1, self.t_sig, "閃きが有意に多い", hexc("#ffd84d"), True),
                (C2, R1, self.t_sig + 1.5, "少ない", MUTED, False)]:
            k = ease_out(lin(t, t0, t0 + 0.8))
            if kh > 0:
                rrect(ctx, cx_, cy_ + 8, CW, RH - 16, 16); ctx.set_source_rgba(0.16, 0.22, 0.33, 0.9 * kh); ctx.fill()
            if k > 0:
                if big:
                    rrect(ctx, cx_, cy_ + 8, CW, RH - 16, 16); ctx.set_source_rgba(1, 0.84, 0.3, 0.22 * k); ctx.fill_preserve()
                    ctx.set_source_rgba(1, 0.84, 0.3, k); ctx.set_line_width(4); ctx.stroke()
                    bulb(ctx, cx_ + CW / 2, cy_ + 48, s=0.42, alpha=k, t=t)
                    draw_text(ctx, txt, cx_ + CW / 2, cy_ + 104, 30, col, "K", alpha=k)
                else:
                    draw_text(ctx, txt, cx_ + CW / 2, cy_ + RH / 2, 30, col, "K", alpha=k)
        k2 = ease_out(lin(t, self.t_noview, self.t_noview + 1.0))
        if k2 > 0:
            draw_text(ctx, "問題を", 1092, R2 + RH / 2 - 18, 26, TEXT, "K", alpha=k2)
            draw_text(ctx, "見ていない", 1092, R2 + RH / 2 + 18, 26, TEXT, "K", alpha=k2)
            for cx_, s in ((C1, "見ないまま眠る"), (C2, "見ないまま起きる")):
                rrect(ctx, cx_, R2 + 8, CW, RH - 16, 16); ctx.set_source_rgba(0.16, 0.22, 0.33, 0.9 * k2); ctx.fill()
                draw_text(ctx, s, cx_ + CW / 2, R2 + 42, 22, MUTED, "B", alpha=k2)
        k3 = back_out(lin(t, self.t_same + 0.2, self.t_same + 0.8))
        if k3 > 0:
            rrect(ctx, C1 + 30, R2 + 72, C2 + CW - C1 - 60, 56, 28); ctx.set_source_rgba(*COL["takuya"][:3], clamp(k3)); ctx.fill()
            draw_text(ctx, "＝  差がない  ＝", (C1 + C2 + CW) / 2, R2 + 100, 28, hexc("#1b2638"), "K", alpha=clamp(k3))
        # order ribbon
        ko = ease_out(lin(t, self.t_order, self.t_order + 1.0))
        if ko > 0:
            steps = [("① 起きている間に見る", 0.0), ("② 頭の中で試行錯誤", 1.6), ("③ そのあとで眠る", 3.2)]
            for i, (s, d) in enumerate(steps):
                k = ease_out(lin(t, self.t_order + d, self.t_order + d + 0.6))
                x = 976 + i * 292
                rrect(ctx, x, 702, 274, 56, 14); ctx.set_source_rgba(*COL["takuya"][:3], 0.92 * k); ctx.fill()
                draw_text(ctx, s, x + 137, 730, 22, hexc("#1b2638"), "K", alpha=k)
                if i < 2:
                    draw_text(ctx, "▶", x + 283, 730, 16, COL["takuya"], "K", alpha=k)
        kr = ease_out(lin(t, self.t_recomb + 0.5, self.t_recomb + 1.5)) * (1 - lin(t, self.t_akira, self.t_akira + 0.5))
        if kr > 0:
            draw_text(ctx, "→ 眠っている間に記憶が組み替わり、隠れた構造が浮かぶ", 1405, 800, 24, hexc("#ffe9a0"), "B", alpha=kr)
        for (t0, x, s) in [(self.t_akira, 976, "× 夜通し粘る → 夜の作業が始まらない"), (self.t_empty, 1424, "× 何も入れずに寝る → 材料がない")]:
            k = ease_out(lin(t, t0 + 0.4, t0 + 1.0))
            if k > 0:
                rrect(ctx, x, 774, 422, 54, 12); ctx.set_source_rgba(0.25, 0.12, 0.12, 0.95 * k); ctx.fill_preserve()
                ctx.set_source_rgba(*WARN[:3], k); ctx.set_line_width(3); ctx.stroke()
                draw_text(ctx, s, x + 211, 801, 20, hexc("#ffd2c4"), "K", alpha=k)


# ----------------------------------------------------------------------------- S17
TOOLS = {
    "ryo": ("23:50に直した時計", "布団の時間 約8h10mを確保"),
    "akira": ("休憩用タイマー", "ぶっ通しをやめて止まる"),
    "miho": ("30分タイマー＋クッション", "休憩と短い仮眠で定着"),
    "takuya": ("目を通したカード＋枕", "材料を入れてから眠る"),
}


def final_desks(cx, t, glow=None, alpha=1.0):
    glow = glow or {}
    for c in ORDER:
        if glow.get(c, 0) > 0:
            radial_glow(cx, SEAT_X[c], DESK_Y - 40, 230, COL[c], 0.45 * glow[c])
    # Ryo
    book(cx, RY - 175, DESK_Y + 4, w=140, thick=28)
    paper(cx, RY + 4, DESK_Y + 6, w=150, h=96)
    alarm_clock(cx, RYO_CLOCK_X, DESK_Y + 4, r=40, hours=7.9, col=COL["ryo"])
    # Akira
    book(cx, AK - 165, DESK_Y + 4, w=140, thick=30)
    paper(cx, AK + 4, DESK_Y + 6, w=150, h=96)
    timer(cx, AK + 160, DESK_Y + 6, r=38, remain=30, label="休憩", t=t)
    # Miho
    book(cx, MI - 175, DESK_Y + 4, w=140, thick=30)
    timer(cx, MI + 30, DESK_Y + 6, r=38, remain=30, t=t)
    cushion(cx, MI + 165, DESK_Y + 8, w=150, h=52)
    # Takuya
    puzzle_sheet(cx, TA - 40, DESK_Y + 8, w=180, h=100, rows=["3 1 3 1 9", "1 3 3 9 1"], reveal=1.0, shortcut=1.0)
    pillow(cx, TA + 170, DESK_Y + 8)


class S17(Scene):
    sid = "S17"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_same = T("同じ二十四時間")
        self.t_diff = T("翌朝の机の上")
        self.t_line = T("四人の机を、左から")
        self.t_c = {"ryo": T("一番左、眼鏡"), "akira": T("左から二番目"), "miho": T("三番目、髪留め"), "takuya": T("そして一番右")}
        self.t_end = {"ryo": T("左から二番目"), "akira": T("三番目、髪留め"), "miho": T("そして一番右"), "takuya": self.pb + self.adur}
        self.sfx += [(self.t_diff + 0.4, "whoosh_low", -9), (self.t_line + 0.4, "draw", -8)]
        self.sfx += [(v + 0.3, "pop", -7) for v in self.t_c.values()]

    def frame(self, ctx, t):
        E = self.E
        poses = {}
        glow = {}
        for i, c in enumerate(ORDER):
            p = default_pose(); p["expr"] = "calm"
            a, b = self.t_c[c], self.t_end[c]
            if a <= t < b:
                signature(c, p, lin(t, a + 0.4, a + 2.0))
                p["expr"] = "happy" if t > a + 2.0 else p["expr"]
                glow[c] = ease_out(lin(t, a, a + 0.6)) * (1 - lin(t, b - 0.4, b))
            elif t > b:
                p["expr"] = "happy"
            poses[c] = p
        dim = 0.0

        def behind(cx):
            # baseline
            k = ease(lin(t, self.t_line, self.t_line + 1.5))
            if k > 0:
                line(cx, [(200, 236), (lerp(200, 1720, k), 236)], (1, 1, 1, 0.3), 4)
            for c in ORDER:
                kk = ease_out(lin(t, self.t_c[c] + 0.3, self.t_c[c] + 0.9))
                if kk > 0:
                    name, sub = TOOLS[c]
                    E.chip(cx, name, SEAT_X[c], 210, COL[c], alpha=kk, size=26, anchor="c")
                    draw_text(cx, sub, SEAT_X[c], 262, 22, TEXT, "B", alpha=kk, stroke=4)

        def on_desk(cx):
            ks = 1 - lin(t, self.t_diff, self.t_diff + 1.0)
            if ks > 0:
                for c in ORDER:
                    x = SEAT_X[c]
                    book(cx, x - 168, DESK_Y + 2, w=150, thick=32, alpha=ks)
                    paper(cx, x + 4, DESK_Y + 4, w=150, h=96, alpha=ks)
                    disk24(cx, x + 158, DESK_Y + 6, r=52, alpha=ks, persp=0.42, label=False)
            kn = lin(t, self.t_diff + 0.4, self.t_diff + 1.4)
            if kn > 0:
                cx.push_group(); final_desks(cx, t, glow); cx.pop_group_to_source(); cx.paint_with_alpha(kn)

        E.world(ctx, CAM_FULL, t, poses, behind=behind, on_desk=on_desk, clock=7.8 + t / 300, tint=(1.0, 0.88, 0.6, 0.04))


class S18(Scene):
    sid = "S18"

    def __init__(self, E):
        super().__init__(E)
        self.t_you = self.T("今夜、あなた")
        self.t_q = self.T("どの道具を")
        self.sfx += [(self.t_you + 0.3, "chime_soft", -8), (self.t_q + 0.5, "question", -7)]

    def frame(self, ctx, t):
        E = self.E
        poses = {}
        for c in ORDER:
            p = default_pose(); p["expr"] = "calm"; p["look"] = (0, -1)
            if t > self.t_you:
                p["expr"] = "happy"
            poses[c] = p
        cam = cam_lerp(CAM_FULL, (1.06, 960, 560, 960, 590), lin(t, 0, self.dur))

        def on_desk(cx):
            final_desks(cx, t, {c: 0.5 * ease(lin(t, self.t_you, self.t_you + 1.0)) for c in ORDER})

        def behind(cx):
            kq = back_out(lin(t, self.t_q, self.t_q + 0.6))
            if kq > 0:
                draw_text(cx, "？", 960, 245, int(110 * clamp(kq, 0.3, 1.2)), hexc("#ffd84d"), "K", stroke=7)
            for i, c in enumerate(ORDER):
                k = ease_out(lin(t, self.t_you + 0.4 + i * 0.35, self.t_you + 1.0 + i * 0.35))
                if k > 0:
                    E.chip(cx, TOOLS[c][0], SEAT_X[c], 222 - 10 * k, COL[c], alpha=k, size=24, anchor="c")

        E.world(ctx, cam, t, poses, behind=behind, on_desk=on_desk, clock=21.0, tint=(0.05, 0.08, 0.2, 0.12 * lin(t, 0, 3)))


SCENE_CLASSES = {"S14": S14, "S15": S15, "S16": S16, "S17": S17, "S18": S18}
