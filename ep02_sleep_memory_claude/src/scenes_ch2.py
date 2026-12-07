"""Chapter 2: S10 card, S11 Ryo's 6h45m plan, S12 actual-sleep vs time-in-bed ruler, S13 23:50 + 100-cell grid."""
from engine import *
from props import *

RY = SEAT_X["ryo"]; AK = SEAT_X["akira"]
RYO_CAM = (1.75, RY, 560, 640, 545)
RYO_CLOCK_X = RY + 196


def ryo_desk(ctx, t, hours, ring=0.0, paper_on=True, article=0.0, notebook=True, label=None):
    if notebook:
        book(ctx, RY - 175, DESK_Y + 4, w=140, thick=28, col=hexc("#2f5d8c"))
    if paper_on:
        paper(ctx, RY + 4, DESK_Y + 6, w=170, h=104, title="問題")
    alarm_clock(ctx, RYO_CLOCK_X, DESK_Y + 4, r=30, hours=hours, ring=ring, t=t, col=COL["ryo"], label=label)


def akira_side(t):
    p = default_pose(); p["look"] = (0, 7); p["expr"] = "tired"; p["hr"] = (36 + math.sin(t * 6) * 6, -26); p["hr_shape"] = "pen"
    return p


def akira_desk_simple(ctx, t):
    open_book(ctx, AK - 8, DESK_Y + 6, w=250, h=70)
    for i, nx in enumerate([-52, -30, -8, 14, 36, 58]):
        sticky(ctx, AK - 8 + nx * 1.9, DESK_Y - 64, NOTE_COLS[i % 5], 0.05 * ((i % 3) - 1), 0.85)
    coffee(ctx, AK + 150, DESK_Y + 2, t, steam=0.6)


class S10(ChapterCard):
    def __init__(self, E):
        super().__init__(E, "S10")


class S11(Scene):
    sid = "S11"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_plan = T("リョウはアキラ")
        self.t_night = T("ある夜")
        self.t_art = T("そこには")
        self.t_nod = T("これを読んだ")
        self.t_calc = T("「なるほど")
        self.t_set = T("リョウはその通り")
        self.t_bed = T("深夜の一時十五分にベッド")
        self.t_alarm = T("朝、時計が鳴って")
        self.t_calc2 = T("計算上は")
        self.t_odd = T("ところが、机に")
        self.t_glass = T("何度も眼鏡")
        self.t_reread = T("同じ行を")
        self.t_sigh = T("計算の途中で")
        self.t_q = T("「おかしいな")
        self.sfx += [(0.6, "whoosh_low", -10), (self.t_night, "whoosh_low", -9), (self.t_art + 0.3, "paper", -8),
                     (self.t_calc + 0.5, "pop", -9), (self.t_set + 0.8, "tick", -6), (self.t_set + 1.3, "tick", -6),
                     (self.t_bed + 0.4, "switch", -6), (self.t_alarm, "alarm", -8), (self.t_calc2 + 0.3, "pop", -9)]
        self.sfx += [(self.t_reread + 0.4 + i * 0.9, "tick", -10) for i in range(4)]
        self.sfx += [(self.t_sigh + 1.2, "sigh", -8)]

    def frame(self, ctx, t):
        E = self.E
        p = default_pose()
        signature("ryo", p, lin(t, 0.8, 2.6))
        # night: reading the article
        night = ease(lin(t, self.t_night, self.t_night + 1.2)) * (1 - ease(lin(t, self.t_alarm - 0.2, self.t_alarm + 1.0)))
        sleep = ease(lin(t, self.t_bed + 0.4, self.t_bed + 1.4)) * (1 - ease(lin(t, self.t_alarm + 0.3, self.t_alarm + 1.0)))
        if self.t_night < t < self.t_bed:
            p["look"] = (2, 6); p["expr"] = "focus"
            p["hl"] = (-30, -60); p["hr"] = (40, -60)
            signature("ryo", p, lin(t, self.t_night + 0.4, self.t_night + 2.2))
        if self.t_nod < t < self.t_set:
            p["head_dy"] = abs(math.sin((t - self.t_nod) * 5)) * 8 * (1 - lin(t, self.t_nod + 1.5, self.t_nod + 2.0)); p["expr"] = "happy"
        if self.t_calc < t < self.t_set:
            p["expr"] = "happy"; p["look"] = (0, -4)
        if self.t_set < t < self.t_bed + 0.4:
            k = pulse(t, self.t_set + 0.2, self.t_bed + 0.4)
            p["hr"] = lerp2(REST["r"], (186, -60), min(1, k * 2)); p["look"] = (8, 6); p["expr"] = "focus"
        if sleep > 0:
            p["sleep"] = 0.5 + 0.5 * sleep if sleep > 0.05 else 0.0
            p["zzz"] = sleep
        if t > self.t_alarm + 0.4:
            p["expr"] = "tired"; p["look"] = (0, 6)
            p["hr"] = (40, -26); p["hr_shape"] = "pen"
        if t > self.t_glass:
            signature("ryo", p, lin(t, self.t_glass, self.t_glass + 1.4))
            signature("ryo", p, lin(t, self.t_glass + 1.6, self.t_glass + 3.0))
            p["expr"] = "tired"
        if t > self.t_sigh:
            p["hr"] = (46, -20); p["hr_shape"] = "pen"
            if self.t_sigh + 1.0 < t < self.t_sigh + 2.6:
                p["mouth"] = "sigh"; p["head_dy"] = 6; p["blink"] = 0.0
        if t > self.t_q:
            p["expr"] = "puzzled"; p["sweat"] = lin(t, self.t_q, self.t_q + 0.6)
        pa = akira_side(t)
        if self.t_plan < t < self.t_plan + 4:
            pa["expr"] = "tired"; pa["mouth"] = "o"
        # clock hours
        if t < self.t_night:
            hours = 20.5
        elif t < self.t_bed:
            hours = 23.0 + 2.25 * lin(t, self.t_night, self.t_bed)
        elif t < self.t_alarm:
            hours = 25.25 + 6.75 * ease(lin(t, self.t_bed + 1.0, self.t_alarm))
        else:
            hours = 32.0 + (t - self.t_alarm) / 60
        if self.t_set < t < self.t_bed + 0.4:
            hours = 25.25 if t > self.t_bed - 0.4 else 23.0 + 2.25 * lin(t, self.t_night, self.t_bed)
        ring = clamp(1 - abs(t - self.t_alarm - 0.6) / 1.0) if t > self.t_alarm - 0.2 else 0

        def on_desk(cx):
            akira_desk_simple(cx, t)
            ryo_desk(cx, t, hours % 24, ring=ring, paper_on=t > self.t_alarm + 0.5)

        def top(cx):
            if self.t_night < t < self.t_bed:
                ka = ease_out(lin(t, self.t_night + 0.2, self.t_night + 0.8)) * (1 - lin(t, self.t_set, self.t_set + 0.6))
                if ka > 0:
                    paper(cx, RY + 4, DESK_Y - 52, w=140, h=100, title="記事", alpha=ka, title_col=COL["ryo"])

        lights = [(RY + 30, DESK_Y - 140, 420, 1.0 if sleep < 0.5 else 0.25)]
        cam = cam_lerp(cam_focus("akira", z=1.75, sx=1090, sy=545, wy=560), RYO_CAM, lin(t, 0.0, 1.6)) if t < 1.6 else RYO_CAM
        E.world(ctx, cam, t, {"ryo": p, "akira": pa}, on_desk=on_desk, top=top, night=night * 0.9, lights=lights,
                lamps=(1 - 0.7 * night, 1 - 0.7 * night, 1), seats=["ryo", "akira", "miho"],
                tint=(1.0, 0.85, 0.55, 0.06) if t > self.t_alarm + 0.6 else None)
        # chips
        if night > 0.05:
            E.chip(ctx, "夜" if sleep < 0.3 else "深夜 1:15", 960, 64, hexc("#3d4f9a"), alpha=night, size=30, anchor="c")
        if t > self.t_alarm:
            E.chip(ctx, "朝 8:00", 960, 64, hexc("#b7862a"), alpha=lin(t, self.t_alarm, self.t_alarm + 0.5), size=30, anchor="c")
        # article card (enlarged)
        ka = ease_out(lin(t, self.t_art, self.t_art + 0.7)) * (1 - lin(t, self.t_calc, self.t_calc + 0.5))
        if ka > 0:
            ctx.save(); ctx.translate(1440, 300)
            rrect(ctx, -300, -150, 600, 300, 20); fill_stroke(ctx, PAPER[:3] + (ka,), INK[:3] + (ka,), 4)
            draw_text(ctx, "記事：昔ながらの暮らしの睡眠", 0, -96, 28, COL["ryo"], "K", alpha=ka)
            draw_text(ctx, "平均 約6時間45分", 0, 0, 60, hexc("#1b2638"), "K", alpha=ka)
            draw_text(ctx, "（実際に眠っていた時間）", 0, 80, 24, hexc("#6b7487"), "B", alpha=ka * lin(t, self.t_art + 1.5, self.t_art + 2.2))
            ctx.restore()
        kc = ease_out(lin(t, self.t_calc, self.t_calc + 0.6)) * (1 - lin(t, self.t_bed, self.t_bed + 0.5))
        if kc > 0:
            thought_bubble(ctx, 1380, 270, 560, 210, alpha=kc, tail=(-1, 1))
            draw_text(ctx, "1:15 に寝て 8:00 に起きる", 1380, 220, 32, hexc("#2c3d5a"), "K", alpha=kc)
            draw_text(ctx, "＝ 6時間45分 → 完璧！", 1380, 290, 40, COL["ryo"], "K", alpha=kc * lin(t, self.t_calc + 1.5, self.t_calc + 2.0))
        kk = ease_out(lin(t, self.t_calc2, self.t_calc2 + 0.5)) * (1 - lin(t, self.t_odd + 1.0, self.t_odd + 1.5))
        if kk > 0:
            E.chip(ctx, "計算上は 6時間45分", 1480, 64, COL["ryo"], alpha=kk, size=34, anchor="c")
        # re-reading the same line
        kr = ease_out(lin(t, self.t_reread, self.t_reread + 0.5)) * (1 - lin(t, self.t_q, self.t_q + 0.5))
        if kr > 0:
            ctx.save(); ctx.translate(1420, 300)
            rrect(ctx, -280, -160, 560, 320, 18); fill_stroke(ctx, PAPER[:3] + (kr,), INK[:3] + (kr,), 4)
            for i in range(5):
                y = -110 + i * 52
                col = (0.66, 0.7, 0.78, kr)
                if i == 2:
                    rrect(ctx, -250, y - 18, 500, 36, 10); ctx.set_source_rgba(1, 0.88, 0.3, 0.55 * kr); ctx.fill()
                line(ctx, [(-230, y), (230, y)], col, 6)
            n = min(4, int((t - self.t_reread - 0.4) / 0.9) + 1) if t > self.t_reread + 0.4 else 0
            for j in range(n):
                draw_text(ctx, f"{j + 1}回目", -200 + j * 132, 128, 26, hexc("#d9603b"), "K", alpha=kr)
            ctx.restore()
        if t > self.t_sigh + 1.0:
            ks = pulse(t, self.t_sigh + 1.0, self.t_sigh + 2.8)
            if ks > 0:
                sx = 640 + 40; sy = 545 + (DESK_Y - 272 + 60 - 560) * 1.75
                for i in range(3):
                    circle(ctx, sx + 60 + i * 36 * ks, sy + 10 - i * 8, 16 + i * 6); ctx.set_source_rgba(1, 1, 1, 0.5 * ks); ctx.fill()


# ----------------------------------------------------------------------------- S12
HX0, HX1 = 1060, 1800          # ruler x for 0..9 h


def hx(h):
    return HX0 + (HX1 - HX0) * h / 9


def ruler(ctx, y, alpha=1.0, labels=True):
    line(ctx, [(HX0, y), (HX1, y)], MUTED[:3] + (alpha,), 5)
    for h in range(10):
        line(ctx, [(hx(h), y - 12), (hx(h), y + 12)], MUTED[:3] + (alpha,), 3)
        if labels:
            draw_text(ctx, f"{h}h", hx(h), y + 32, 22, MUTED, "B", alpha=alpha)
    for h in range(9):
        for q in (0.25, 0.5, 0.75):
            line(ctx, [(hx(h + q), y - 6), (hx(h + q), y + 6)], MUTED[:3] + (alpha * 0.5,), 2)


def bar(ctx, y, h0, h1, col, alpha=1.0, hh=34, label=None, lab_col=TEXT):
    if h1 <= h0:
        return
    rrect(ctx, hx(h0), y - hh / 2, hx(h1) - hx(h0), hh, 8)
    ctx.set_source_rgba(*col[:3], alpha); ctx.fill()
    if label:
        draw_text(ctx, label, (hx(h0) + hx(h1)) / 2, y, 22, lab_col, "K", alpha=alpha)


class S12(Scene):
    sid = "S12"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_fly = T("右側のデータ定規")
        self.t_study = T("二〇一五年")
        self.t_tribes = T("タンザニア")
        self.t_device = T("腕に装着")
        self.t_675 = T("その結果、三部族")
        self.t_why = T("では、なぜリョウ")
        self.t_bed = T("答えは、時計の定規")
        self.t_diff = T("同じ研究の中で")
        self.t_15 = T("平均して約十五分")
        self.t_eff = T("さらに、眠っている")
        self.t_85 = T("「睡眠効率」")
        self.t_calc = T("では、この定規")
        self.t_810 = T("「約八時間十分」")
        self.t_band = T("実際に調査された")
        self.t_end = self.pb + self.adur
        self.sfx += [(self.t_fly + 0.5, "whoosh", -8), (self.t_tribes + 0.3, "pop", -10), (self.t_tribes + 2.2, "pop", -10),
                     (self.t_tribes + 4.2, "pop", -10), (self.t_675 + 1.0, "draw", -8), (self.t_bed + 1.0, "chime_soft", -8),
                     (self.t_15 + 0.3, "draw", -9), (self.t_85 + 0.5, "draw", -9), (self.t_810 + 0.2, "chime", -7),
                     (self.t_band + 0.8, "draw", -9)]

    def frame(self, ctx, t):
        E = self.E
        p = default_pose(); p["expr"] = "puzzled"; p["look"] = (6, -2)
        if t > self.t_bed:
            p["expr"] = "focus"; p["look"] = (8, 0)
        if t > self.t_810:
            p["expr"] = "surprise" if t < self.t_810 + 2.5 else "focus"
        kf = lin(t, self.t_fly + 0.3, self.t_fly + 1.5)

        def on_desk(cx):
            akira_desk_simple(cx, t)
            ryo_desk(cx, t, 8.2 + t / 600, paper_on=True)
            if 0 < pulse(t, self.t_fly - 0.4, self.t_fly + 1.0):
                radial_glow(cx, RYO_CLOCK_X, DESK_Y - 40, 110, hexc("#7cc4ff"), 0.6 * pulse(t, self.t_fly - 0.4, self.t_fly + 1.0))

        cam_split = split_cam("ryo", z=1.35, wx_off=60, sy=470)
        stage(E, ctx, t, lin(t, 0, 1.2), RYO_CAM, cam_split, accent=COL["ryo"], poses={"ryo": p, "akira": akira_side(t)},
              on_desk=on_desk, seats=["ryo", "akira"], tint=(1.0, 0.85, 0.55, 0.05))
        kp = lin(t, 0.5, 1.5)
        E.right_panel(ctx, "「実際の睡眠」と「布団の時間」", accent=COL["ryo"], slide=kp)
        ctx.save(); ctx.push_group(); self.chart(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(kp)); ctx.restore()
        if 0 < kf < 1:
            k = ease(kf)
            x0 = 490 + (RYO_CLOCK_X - RY - 60) * 1.35; y0 = 470 + (DESK_Y - 40 - 560) * 1.35
            x = lerp(x0, hx(0) - 40, k); y = lerp(y0, 360, k) - math.sin(k * math.pi) * 120
            alarm_clock(ctx, x, y, r=lerp(40, 26, k), hours=8.0, col=COL["ryo"])

    def chart(self, ctx, t):
        RY1, RY2, RUL = 420, 570, 690
        kr = ease_out(lin(t, self.t_fly + 1.2, self.t_fly + 2.0))
        if kr > 0:
            alarm_clock(ctx, hx(0) - 40, 360, r=22, hours=8.0, col=COL["ryo"], alpha=kr)
            ruler(ctx, RUL, alpha=kr)
            draw_text(ctx, "固定定規 0〜9時間", HX1, RUL + 70, 20, hexc("#8fa0bd"), "M", anchor="r", alpha=kr)
        # study card
        ks = ease_out(lin(t, self.t_study, self.t_study + 0.8)) * (1 - lin(t, self.t_why, self.t_why + 0.8) * 0.0)
        if ks > 0:
            draw_text(ctx, "Yetish ら（2015）：産業化以前の3部族", 1060, 212, 24, TEXT, "K", anchor="l", alpha=ks)
        tribes = [("ハヅァ族", "タンザニア"), ("チマネ族", "ボリビア"), ("サン族", "カラハリ砂漠")]
        for i, (nm, pl) in enumerate(tribes):
            k = back_out(lin(t, self.t_tribes + 0.2 + i * 2.0, self.t_tribes + 0.7 + i * 2.0))
            if k > 0:
                x = 1060 + i * 210
                rrect(ctx, x, 240, 196, 64, 14); ctx.set_source_rgba(0.18, 0.26, 0.4, 0.95 * clamp(k)); ctx.fill()
                draw_text(ctx, nm, x + 98, 260, 22, TEXT, "K", alpha=clamp(k))
                draw_text(ctx, pl, x + 98, 288, 18, MUTED, "B", alpha=clamp(k))
        kd = ease_out(lin(t, self.t_device, self.t_device + 0.6))
        if kd > 0:
            x = 1730; y = 268
            rrect(ctx, x - 40, y - 16, 80, 32, 14); ctx.set_source_rgba(*COL["ryo"][:3], kd); ctx.fill()
            rrect(ctx, x - 18, y - 22, 36, 44, 8); fill_stroke(ctx, hexc("#1d2433", kd), INK[:3] + (kd,), 3)
            draw_text(ctx, "活動量計", x, y + 44, 18, MUTED, "B", alpha=kd)
        # row 1: actual sleep 6h45m
        k1 = ease(lin(t, self.t_675 + 0.6, self.t_675 + 2.2))
        if k1 > 0:
            draw_text(ctx, "実際の睡眠", 1060, RY1 - 44, 24, hexc("#9cc6ff"), "K", anchor="l")
            bar(ctx, RY1, 0, 6.75 * k1, hexc("#3f7fc4"), label="6時間45分" if k1 > 0.6 else None)
        # row 2: time in bed
        kb = ease_out(lin(t, self.t_bed + 0.5, self.t_bed + 1.4))
        if kb > 0:
            draw_text(ctx, "布団の時間（布団に入った瞬間から）", 1060, RY2 - 44, 24, hexc("#ffd58a"), "K", anchor="l", alpha=kb)
            line(ctx, [(hx(0), RY1 - 26), (hx(0), RY2 + 26)], (1, 0.84, 0.54, 0.8 * kb), 3)
        k15 = ease(lin(t, self.t_15 + 0.2, self.t_15 + 1.2))
        if k15 > 0:
            bar(ctx, RY2, 0, 0.25 * k15, hexc("#6b7487"))
            draw_text(ctx, "入眠 約15分", hx(0.12), RY2 + 38, 20, hexc("#b8c1d6"), "B", alpha=k15)
        k85 = ease(lin(t, self.t_85 + 0.3, self.t_85 + 2.0))
        if k85 > 0:
            end = 0.25 + (8.17 - 0.25) * k85
            bar(ctx, RY2, 0.25, end, hexc("#3f7fc4"))
            # brief awakenings (efficiency 85%) as gaps
            for g in (1.4, 2.9, 4.1, 5.3, 6.6, 7.5):
                if g + 0.2 < end:
                    rrect(ctx, hx(g), RY2 - 17, hx(g + 0.2) - hx(g), 34, 3); ctx.set_source_rgba(*hexc("#6b7487")); ctx.fill()
            draw_text(ctx, "夜中の浅い覚醒（睡眠効率 約85%）", hx(4.2), RY2 + 38, 20, hexc("#b8c1d6"), "B", alpha=lin(k85, 0.5, 1))
        k8 = ease_out(lin(t, self.t_810 - 0.2, self.t_810 + 0.6))
        if k8 > 0:
            line(ctx, [(hx(0), RY2 - 28), (hx(0), RY2 - 36), (hx(8.17), RY2 - 36), (hx(8.17), RY2 - 28)], (1, 0.84, 0.54, k8), 3)
            E_ = None
            rrect(ctx, hx(8.17) - 210, RY2 - 104, 230, 50, 25); ctx.set_source_rgba(1, 0.84, 0.54, k8); ctx.fill()
            draw_text(ctx, "約8時間10分", hx(8.17) - 95, RY2 - 79, 28, hexc("#1b2638"), "K", alpha=k8)
        kc = ease_out(lin(t, self.t_calc + 0.5, self.t_calc + 1.3)) * (1 - lin(t, self.t_band, self.t_band + 0.5))
        if kc > 0:
            draw_text(ctx, "6時間45分 ÷ 0.85 ＋ 15分 ＝ 約8時間10分", 1430, 800, 26, hexc("#ffd58a"), "K", alpha=kc)
        kt = ease_out(lin(t, self.t_band + 0.5, self.t_band + 1.5))
        if kt > 0:
            ctx.rectangle(hx(7), 350, hx(8.5) - hx(7), RUL - 350); ctx.set_source_rgba(0.6, 0.9, 0.75, 0.16 * kt); ctx.fill()
            for h in (7, 8.5):
                line(ctx, [(hx(h), 350), (hx(h), RUL)], (0.6, 0.9, 0.75, 0.8 * kt), 2)
            draw_text(ctx, "3部族の「睡眠の機会」毎晩 7〜8.5時間", 1430, 800, 26, hexc("#9ee6c3"), "K", alpha=kt)


# ----------------------------------------------------------------------------- S13
class S13(Scene):
    sid = "S13"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_mix = T("深夜の一時十五分に布団")
        self.t_under = T("入眠時間や浅い覚醒")
        self.t_notice = T("この違いに気づいた")
        self.t_move = T("就寝の目印を")
        self.t_obj = T("ところで、この話")
        self.t_grid = T("では、その「短い睡眠")
        self.t_def = T("睡眠科学のテキスト")
        self.t_1 = T("しかし、その割合")
        self.t_cell = T("百マスのうち")
        self.t_debt = T("しかも、この体質")
        self.t_99 = T("つまり、残りの")
        self.t_back = T("眼鏡を押し上げた")
        self.t_bright = T("翌朝、昨日とは")
        self.sfx += [(self.t_mix + 0.5, "draw", -9), (self.t_under + 0.8, "draw_down", -9), (self.t_notice + 0.5, "whoosh", -9),
                     (self.t_move + 0.6, "rewind", -6), (self.t_obj + 0.4, "question", -9), (self.t_grid + 0.4, "grid", -8),
                     (self.t_1 + 0.6, "chime", -7), (self.t_cell + 0.4, "sparkle", -9), (self.t_debt + 0.8, "stamp", -8),
                     (self.t_99 + 0.6, "draw", -9), (self.t_back + 0.3, "whoosh", -9), (self.t_bright + 0.3, "sparkle", -8)]

    def cite_alpha(self, t):
        return lin(t, 0.6, 1.2) * (1 - lin(t, self.t_back, self.t_back + 0.8))

    def clock_hours(self, t):
        # bedtime marker on Ryo's clock: 1:15 -> 23:50
        k = ease(lin(t, self.t_move + 0.5, self.t_move + 3.0))
        return 25.25 - (25.25 - 23.833) * k

    def frame(self, ctx, t):
        E = self.E
        p = default_pose(); p["expr"] = "focus"; p["look"] = (6, 0)
        kreach = pulse(t, self.t_notice + 0.5, self.t_move + 3.4)
        if kreach > 0:
            p["hr"] = lerp2(REST["r"], (186, -60), min(1, kreach * 2)); p["look"] = (8, 6)
        if t > self.t_obj:
            p["expr"] = "puzzled" if t < self.t_def else "focus"
        bright = t > self.t_back
        if bright:
            signature("ryo", p, lin(t, self.t_back + 0.3, self.t_back + 1.9))
            if t > self.t_bright:
                p["expr"] = "happy" if (t - self.t_bright) % 4 < 1.2 else "determined"
                p["look"] = (0, 6)
                p["hr"] = (40 + math.sin(t * 9) * 10, -26); p["hr_shape"] = "pen"
        hrs = self.clock_hours(t)

        def on_desk(cx):
            akira_desk_simple(cx, t)
            ryo_desk(cx, t, 8.0 if not bright else 7.9, paper_on=True, label=None)
            # bedtime tag on the clock
            if t > self.t_move:
                kk = lin(t, self.t_move, self.t_move + 0.6)
                hh = hrs % 24
                lab = f"就寝 {int(hh):02d}:{int(round((hh % 1) * 60)) % 60:02d}"
                rrect(cx, RYO_CLOCK_X - 62, DESK_Y - 128, 124, 34, 12); ctx_a = kk
                cx.set_source_rgba(*COL["ryo"][:3], kk); cx.fill()
                draw_text(cx, lab, RYO_CLOCK_X, DESK_Y - 111, 20, TEXT, "K", alpha=kk)

        def top(cx):
            if bright and t > self.t_bright:
                for i in range(3):
                    ph = (t * 0.8 + i / 3) % 1
                    sparkle(cx, RY - 110 + i * 110, DESK_Y - 330 - ph * 40, 16 * math.sin(math.pi * ph), alpha=math.sin(math.pi * ph))

        ks = lin(t, 0.0, 1.2) * (1 - lin(t, self.t_back, self.t_back + 1.4))
        stage(E, ctx, t, ks, RYO_CAM, split_cam("ryo", z=1.35, wx_off=60, sy=470), accent=COL["ryo"],
              poses={"ryo": p, "akira": akira_side(t)}, on_desk=on_desk, top=top, seats=["ryo", "akira"],
              tint=(1.0, 0.85, 0.55, 0.06 if bright else 0.03))
        if bright:
            E.chip(ctx, "翌朝", 960, 64, hexc("#b7862a"), alpha=lin(t, self.t_back + 0.8, self.t_back + 1.3), size=30, anchor="c")
            kk = ease_out(lin(t, self.t_back + 1.5, self.t_back + 2.2))
            E.chip(ctx, "就寝 23:50 ／ 起床 8:00", 1460, 64, COL["ryo"], alpha=kk, size=32, anchor="c")
        kp = lin(t, 0.4, 1.4) * (1 - lin(t, self.t_back, self.t_back + 0.9))
        if kp > 0:
            title = "リョウの勘違い" if t < self.t_obj else "「短い睡眠で平気な人」は100人に何人？"
            E.right_panel(ctx, title, accent=COL["ryo"], slide=kp)
            ctx.save(); ctx.push_group(); self.chart(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(kp)); ctx.restore()

    def chart(self, ctx, t):
        part1 = 1 - lin(t, self.t_obj - 0.2, self.t_obj + 0.4)
        if part1 > 0:
            ctx.push_group()
            ruler(ctx, 400)
            draw_text(ctx, "リョウの布団の時間（1:15〜8:00）", 1060, 214, 24, hexc("#ffd58a"), "K", anchor="l")
            bar(ctx, 258, 0, 6.75, hexc("#c29a52"), label="6時間45分", lab_col=hexc("#1b2638"))
            ku = ease(lin(t, self.t_under + 0.4, self.t_under + 1.8))
            if ku > 0:
                draw_text(ctx, "実際に眠れた時間（入眠・浅い覚醒を引く）", 1060, 306, 24, hexc("#9cc6ff"), "K", anchor="l", alpha=ku)
                bar(ctx, 346, 0.25, 0.25 + 5.5 * ku, hexc("#3f7fc4"), hh=26)
                if ku > 0.9:
                    draw_text(ctx, "6時間未満の可能性", hx(5.75) + 12, 346, 22, hexc("#9cc6ff"), "K", anchor="l")
            # bedtime clock
            kc = ease_out(lin(t, self.t_notice + 0.3, self.t_notice + 1.1))
            if kc > 0:
                hrs = self.clock_hours(t)
                alarm_clock(ctx, 1260, 720, r=100, hours=hrs, col=COL["ryo"], alpha=kc)
                hh = hrs % 24
                draw_text(ctx, "就寝の目印", 1500, 520, 26, MUTED, "K", anchor="l", alpha=kc)
                draw_text(ctx, f"{int(hh):02d}:{int(round((hh % 1) * 60)) % 60:02d}", 1500, 584, 64, TEXT, "K", anchor="l", alpha=kc)
                km = ease_out(lin(t, self.t_move + 2.6, self.t_move + 3.3))
                draw_text(ctx, "1:15 → 23:50", 1500, 650, 30, hexc("#ffd58a"), "K", anchor="l", alpha=km)
                draw_text(ctx, "起床 8:00 のまま", 1500, 694, 26, MUTED, "B", anchor="l", alpha=km)
                draw_text(ctx, "布団の時間 8時間10分", 1500, 738, 26, hexc("#9ee6c3"), "K", anchor="l", alpha=km)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(part1)
        part2 = lin(t, self.t_obj, self.t_obj + 0.6)
        if part2 <= 0:
            return
        ctx.push_group()
        kq = ease_out(lin(t, self.t_obj + 0.3, self.t_obj + 0.9)) * (1 - lin(t, self.t_grid, self.t_grid + 0.5))
        if kq > 0:
            thought_bubble(ctx, 1405, 450, 640, 160, alpha=kq, tail=(1, 1))
            draw_text(ctx, "「6時間未満でも平気な人がいる。", 1405, 425, 30, hexc("#2c3d5a"), "K", alpha=kq)
            draw_text(ctx, "　自分もそうかも？」", 1405, 475, 30, hexc("#2c3d5a"), "K", alpha=kq)
        # 10x10 grid
        G0X, G0Y, CS, GAP = 1000, 200, 50, 6
        kg = lin(t, self.t_grid + 0.3, self.t_grid + 2.3)
        k1 = ease_out(lin(t, self.t_1 + 0.5, self.t_1 + 1.3))
        k99 = ease_out(lin(t, self.t_99 + 0.4, self.t_99 + 1.4))
        if kg > 0:
            for i in range(100):
                r, c = divmod(i, 10)
                ki = clamp(kg * 2.2 - (r + c) / 18 * 1.2)
                if ki <= 0:
                    continue
                x = G0X + c * (CS + GAP); y = G0Y + r * (CS + GAP)
                rrect(ctx, x, y, CS, CS, 8)
                col = mix(hexc("#2a3a57"), hexc("#3f7fc4"), k99 if i else 0)
                ctx.set_source_rgba(*col[:3], ki); ctx.fill()
            # top-left cell: less than one full cell
            if k1 > 0:
                x, y = G0X, G0Y
                rrect(ctx, x, y, CS, CS, 8); ctx.set_source_rgba(0.12, 0.16, 0.24, 1); ctx.fill()
                ctx.save(); rrect(ctx, x, y, CS, CS, 8); ctx.clip()
                ctx.rectangle(x, y + CS * (1 - 0.6 * k1), CS, CS * 0.6 * k1); ctx.set_source_rgba(1, 0.84, 0.3, 1); ctx.fill()
                ctx.restore()
                rrect(ctx, x - 4, y - 4, CS + 8, CS + 8, 10)
                ctx.set_source_rgba(1, 0.84, 0.3, k1); ctx.set_line_width(4); ctx.stroke()
            kc = pulse(t, self.t_cell, self.t_cell + 3.5)
            if kc > 0:
                circle(ctx, G0X + CS / 2, G0Y + CS / 2, 46 + 10 * math.sin(t * 6)); ctx.set_source_rgba(1, 0.84, 0.3, 0.8 * kc); ctx.set_line_width(5); ctx.stroke()
        TX = 1580
        kd = ease_out(lin(t, self.t_def + 0.3, self.t_def + 1.0))
        if kd > 0:
            draw_text(ctx, "真のショートスリーパー", TX, 210, 24, hexc("#ffd84d"), "K", anchor="l", alpha=kd)
            items = ["6時間未満でも健康", "休日の寝だめ不要", "眠気・カフェインに", "　頼らない"]
            for j, it in enumerate(items):
                kj = ease_out(lin(t, self.t_def + 1.0 + j * 1.2, self.t_def + 1.6 + j * 1.2))
                draw_text(ctx, ("✓ " if not it.startswith("　") else "　") + it.strip("　"), TX, 256 + j * 36, 21, TEXT, "B", anchor="l", alpha=kj)
        if k1 > 0:
            draw_text(ctx, "全人口の", TX, 430, 24, MUTED, "K", anchor="l", alpha=k1)
            draw_text(ctx, "1%未満", TX, 486, 60, hexc("#ffd84d"), "K", anchor="l", alpha=k1)
            draw_text(ctx, "左上1マスにも届かない", TX, 540, 20, hexc("#ffe9a0"), "B", anchor="l", alpha=lin(t, self.t_cell, self.t_cell + 0.6))
        kb = back_out(lin(t, self.t_debt + 0.6, self.t_debt + 1.2))
        if kb > 0:
            rrect(ctx, TX - 8, 572, 268, 104, 12); ctx.set_source_rgba(0.2, 0.1, 0.1, 0.9 * clamp(kb)); ctx.fill_preserve()
            ctx.set_source_rgba(*WARN[:3], clamp(kb)); ctx.set_line_width(3); ctx.stroke()
            draw_text(ctx, "訓練では身につかない", TX + 126, 596, 20, hexc("#ffd2c4"), "K", alpha=clamp(kb))
            draw_text(ctx, "寝だめ・カフェイン頼み", TX + 126, 626, 20, hexc("#ffd2c4"), "K", alpha=clamp(kb))
            draw_text(ctx, "＝睡眠負債のサイン", TX + 126, 654, 20, WARN, "K", alpha=clamp(kb))
        if k99 > 0:
            draw_text(ctx, "残り 99マス以上", TX, 720, 30, hexc("#9cc6ff"), "K", anchor="l", alpha=k99)
            draw_text(ctx, "削ると脳の働きが", TX, 764, 21, TEXT, "B", anchor="l", alpha=k99)
            draw_text(ctx, "静かに削られる", TX, 794, 21, TEXT, "B", anchor="l", alpha=k99)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(part2)


SCENE_CLASSES = {"S10": S10, "S11": S11, "S12": S12, "S13": S13}
