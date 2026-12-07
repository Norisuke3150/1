"""Chapter 1: S04 (card), S05 Akira, S06 sleep-deprivation timeline, S07 Miho, S08 consolidation, S09 Greek siesta study."""
from engine import *
from props import *

AK = SEAT_X["akira"]; MI = SEAT_X["miho"]; RY = SEAT_X["ryo"]; TA = SEAT_X["takuya"]
NOTE_X = [-52, -30, -8, 14, 36, 58]


def notes_on_book(ctx, bx, by, n, fallen_k=None, t=0.0, thick=32):
    """sticky tabs poking up from the page block of a closed book at (bx, by). fallen_k: list of fall progress (s)"""
    for i in range(n):
        col = NOTE_COLS[i % len(NOTE_COLS)]
        x = bx + NOTE_X[i % len(NOTE_X)] * 1.9
        y = by - thick - 4
        if fallen_k and fallen_k[i] is not None and fallen_k[i] > 0:
            s = fallen_k[i]
            y += 380 * s * s + 30 * s
            x += math.sin(s * 9 + i) * 34 * s
            rot = math.sin(s * 7 + i * 2) * 1.2 * s
            sticky(ctx, x, y, col, rot, 1.15)
        else:
            sticky(ctx, x, y, col, 0.04 * ((i % 3) - 1), 1.15)


def akira_desk_clock(ctx, t, hours, x=AK + 205, alpha=1.0):
    alarm_clock(ctx, x, DESK_Y + 4, r=28, hours=hours, col=COL["akira"], alpha=alpha)


class S04(ChapterCard):
    def __init__(self, E):
        super().__init__(E, "S04")


class S05(Scene):
    sid = "S05"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_read = T("一分一秒")
        self.t_note = T("重要なところに")
        self.t_sip = T("眠気が来たら")
        self.t_night = T("夜が深まって")
        self.t_off = T("周りの三人")
        self.t_dawn = T("やがて夜が明け")
        self.t_sit = T("アキラは再び")
        self.t_stop = T("しかし、ここで")
        self.t_rub = T("目をこすった")
        self.t_fall = T("付箋の半分")
        self.t_look = T("アキラは落ちた")
        self.t_blank = T("けれど、昨日")
        self.note_times = [self.t_note + 0.3 + i * 0.55 for i in range(6)]
        self.fall_t = {1: self.t_fall + 0.2, 3: self.t_fall + 0.45, 4: self.t_fall + 0.7}
        self.sfx += [(0.1, "whoosh_low", -10)]
        self.sfx += [(tt, "tick", -10) for tt in self.note_times]
        self.sfx += [(self.t_read + 0.8, "page", -8), (self.t_read + 3.5, "page", -9), (self.t_sip + 0.6, "sip", -10),
                     (self.t_night, "whoosh_low", -8), (self.t_off + 0.5, "switch", -6), (self.t_dawn, "chime_soft", -7),
                     (self.t_stop + 0.2, "thud", -8), (self.t_fall + 0.2, "flutter", -6), (self.t_blank + 0.6, "fade_down", -8)]

    def frame(self, ctx, t):
        E = self.E
        night = ease(lin(t, self.t_night, self.t_night + 1.5)) * (1 - ease(lin(t, self.t_dawn, self.t_dawn + 1.6)))
        day2 = t >= self.t_dawn + 0.8
        poses = {c: default_pose() for c in ORDER}
        p = poses["akira"]
        signature("akira", p, lin(t, 0.3, 2.0))
        reading = self.t_read - 0.3 < t < self.t_dawn
        if reading:
            p["look"] = (0, 7); p["expr"] = "focus"
            p["hr"] = (34 + math.sin(t * 4) * 4, -30); p["hr_shape"] = "fist"
            p["hl"] = (-40, -30)
            # coffee sip
            ks = pulse(t, self.t_sip + 0.2, self.t_sip + 2.0)
            if ks > 0:
                p["hr"] = lerp2((150, -40), (40, HEAD_Y + 70), ks)
                p["look"] = (0, 0); p["expr"] = "tired" if ks > 0.6 else "focus"
            if t > self.t_night + 2:
                p["expr"] = "tired"
                p["head_dy"] = math.sin(t * 1.3) * 4
        if day2:
            p["expr"] = "focus"; p["look"] = (0, 6)
            p["hr"] = (40, -26); p["hr_shape"] = "pen"
            if t > self.t_stop:
                p["expr"] = "tired"
                p["hr"] = (46, -22)
            kr = pulse(t, self.t_rub, self.t_rub + 1.6)
            if kr > 0:
                a = t * 12
                p["hl"] = lerp2(REST["l"], (-30 + math.cos(a) * 6, HEAD_Y + 18 + math.sin(a) * 4), min(1, kr * 2))
                p["blink"] = 0.0 if kr > 0.4 else None
            if t > self.t_fall + 0.3:
                p["expr"] = "surprise" if t < self.t_look else "worried"
                p["look"] = (6, 10)
            if t > self.t_blank:
                p["look"] = (0, -4); p["expr"] = "worried"; p["sweat"] = lin(t, self.t_blank, self.t_blank + 0.6)
        # neighbours
        out = ease(lin(t, self.t_off, self.t_off + 1.2)) * (1 - ease(lin(t, self.t_dawn + 0.3, self.t_dawn + 1.3)))
        yoff = {"ryo": out * 520, "miho": out * 520, "takuya": out * 520}
        for c in ("ryo", "miho", "takuya"):
            q = poses[c]
            if t < self.t_night:
                q["look"] = (0, 6); q["expr"] = "focus"
            elif t < self.t_off:
                q["expr"] = "tired"; q["blink"] = 0.4
            if day2:
                q["expr"] = "calm" if c != "miho" else "happy"
        hours = 21.5 + 1.0 * lin(t, 0, self.t_night) + 4.5 * ease(lin(t, self.t_night, self.t_dawn))
        if day2:
            hours = 13.5 + 0.8 * lin(t, self.t_dawn, self.dur)

        def on_desk(cx):
            # Akira's desk
            if not day2:
                n = sum(1 for tt in self.note_times if t >= tt)
                flip = (t - self.t_read) % 3.0 / 0.6 if t > self.t_read and (t - self.t_read) % 3.0 < 0.6 else 0
                open_book(cx, AK - 8, DESK_Y + 6, w=250, h=70, flip=flip)
                for i in range(n):
                    kk = back_out(lin(t, self.note_times[i], self.note_times[i] + 0.3))
                    sticky(cx, AK - 8 + NOTE_X[i] * 1.9, DESK_Y - 58 - 6 * kk, NOTE_COLS[i % 5], 0.05 * ((i % 3) - 1), 0.85 * kk)
                if not (pulse(t, self.t_sip + 0.2, self.t_sip + 2.0) > 0):
                    coffee(cx, AK + 150, DESK_Y + 2, t)
            else:
                kp = ease_out(lin(t, self.t_dawn + 0.8, self.t_dawn + 1.4))
                fk = [None] * 6
                for i, ft in self.fall_t.items():
                    fk[i] = clamp((t - ft) / 1.7) if t > ft else 0
                book(cx, AK - 172, DESK_Y + 4, w=150, thick=32)
                notes_on_book(cx, AK - 172, DESK_Y + 4, 6, fk, t)
                paper(cx, AK + 6, DESK_Y + 6, w=170, h=104, alpha=kp, title="問題")
                coffee(cx, AK + 150, DESK_Y + 2, t, steam=0)
            akira_desk_clock(cx, t, hours, x=AK - 238)

        def top(cx):
            ks = pulse(t, self.t_sip + 0.2, self.t_sip + 2.0)
            if reading and ks > 0:
                hx, hy = lerp2((150, -40), (40, HEAD_Y + 70), ks)
                coffee(cx, AK + hx + 6, DESK_Y + hy + 30, t, s=0.9)

        cam_a = cam_focus("akira", z=1.75, sx=720, sy=545, wy=560)
        cam = cam_lerp(CAM_FULL, cam_a, lin(t, 0.0, 1.4))
        lights = [(AK + 30, DESK_Y - 140, 430, 1.0)]
        tint = (1.0, 0.85, 0.55, 0.05) if day2 else None
        E.world(ctx, cam, t, poses, on_desk=on_desk, top=top, lamps=(1 - night, 1.0, 1 - night), lamp_aim=(0, -0.9 * night, 0),
                night=night * 0.95, lights=lights, clock=hours, yoff=yoff, tint=tint)
        # time chips
        if night > 0.05:
            E.chip(ctx, "深夜", 1066, 64, hexc("#3d4f9a"), alpha=night, size=30, anchor="c")
        if day2:
            E.chip(ctx, "翌日 午後", 1066, 64, hexc("#b7862a"), alpha=lin(t, self.t_dawn + 0.8, self.t_dawn + 1.3), size=30, anchor="c")
        # memory fading bubble
        kb = ease_out(lin(t, self.t_blank, self.t_blank + 0.6))
        if kb > 0:
            BX, BY = 1080, 190
            thought_bubble(ctx, BX, BY, 330, 140, alpha=kb, tail=(-1, 1))
            words = ["単語", "手順", "公式"]
            for i, w_ in enumerate(words):
                d = clamp((t - self.t_blank - 1.2 - i * 0.9) / 1.2)
                draw_text(ctx, w_, BX - 100 + i * 100, BY + d * 40, 38, hexc("#2c3d5a"), "K", alpha=kb * (1 - d))
            if t > self.t_blank + 3.4:
                draw_text(ctx, "…？", BX, BY, 48, hexc("#8a94a8"), "K", alpha=lin(t, self.t_blank + 3.4, self.t_blank + 4.0))


# ----------------------------------------------------------------------------- S06
class S06(Scene):
    sid = "S06"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_props = T("アキラの机から")
        self.t_obs = T("ヒトのボランティア")
        self.t_body = T("この極端な")
        self.t_band = T("ところが、眠らず")
        self.t_symp = T("注意力が散漫")
        self.t_akira = T("もちろん、アキラ")
        self.t_emph = T("睡眠が削られた")
        self.t_end = self.pb + self.adur - 2.2
        self.sfx += [(self.t_props + 0.6, "whoosh", -8), (self.t_obs + 0.4, "draw", -10), (self.t_band + 0.5, "chime_soft", -8),
                     (self.t_symp + 0.4, "pop", -9), (self.t_symp + 2.0, "pop", -9), (self.t_symp + 3.6, "pop", -9),
                     (self.t_akira + 0.5, "paper", -9), (self.t_emph + 0.6, "chime_soft", -7)]

    def cite_alpha(self, t):
        return lin(t, 0.6, 1.2) * (1 - lin(t, self.t_end, self.t_end + 0.6))

    def frame(self, ctx, t):
        E = self.E
        ks = lin(t, 0.0, 1.2) * (1 - lin(t, self.t_end, self.t_end + 1.4))
        p = default_pose(); p["expr"] = "puzzled"; p["look"] = (4, -4)
        p["hl"] = lerp2(REST["l"], (-62, HEAD_Y + 72), pulse(t, 0.5, 6.0))
        if t > self.t_akira:
            p["expr"] = "tired"; p["look"] = (0, 6)
        if t > self.t_emph:
            kr = pulse(t, self.t_emph, self.t_emph + 3.0)
            p["hl"] = lerp2(REST["l"], (-74, HEAD_Y - 10), kr); p["hr"] = lerp2(REST["r"], (74, HEAD_Y - 10), kr)
        poses = {"akira": p}
        hl = pulse(t, self.t_props - 0.2, self.t_props + 2.4)

        def on_desk(cx):
            book(cx, AK - 172, DESK_Y + 4, w=150, thick=32)
            notes_on_book(cx, AK - 172, DESK_Y + 4, 6, [None, 1.5, None, 1.5, 1.5, None])
            if hl > 0:
                radial_glow(cx, AK - 172, DESK_Y - 30, 130, hexc("#7cc4ff"), 0.5 * hl)
                radial_glow(cx, AK - 238, DESK_Y - 50, 100, hexc("#7cc4ff"), 0.5 * hl)
            paper(cx, AK + 6, DESK_Y + 6, w=170, h=104, title="問題")
            coffee(cx, AK + 150, DESK_Y + 2, t, steam=0)
            akira_desk_clock(cx, t, 14.3 + t / 120, x=AK - 238)

        cam_full = cam_focus("akira", z=1.75, sx=720, sy=545, wy=560)
        cam_split = split_cam("akira", z=1.35, wx_off=-90, sy=470)
        stage(E, ctx, t, ks, cam_full, cam_split, accent=COL["akira"], poses=poses, on_desk=on_desk,
              seats=["ryo", "akira", "miho"], tint=(1.0, 0.85, 0.55, 0.05))
        kp = lin(t, 0.6, 1.6) * (1 - lin(t, self.t_end, self.t_end + 1.0))
        if kp > 0:
            E.right_panel(ctx, "断眠の観察記録（ヒト）", accent=COL["akira"], slide=kp)
            ctx.save(); ctx.push_group()
            self.chart(ctx, t)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(kp)); ctx.restore()
        # prop -> chart flight (clock & book)
        kf = lin(t, self.t_props + 0.4, self.t_props + 1.6)
        if 0 < kf < 1:
            k = ease(kf)
            x0, y0 = 490 - 200 * 1.35 + 0, 470 + (DESK_Y - 60 - 560) * 1.35
            x1, y1 = 1040, 360
            x = lerp(x0, x1, k); y = lerp(y0, y1, k) - math.sin(k * math.pi) * 140
            alarm_clock(ctx, x, y, r=34 * lerp(1.35, 1.0, k), hours=14.3, col=COL["akira"])
            book(ctx, x + 70, y + 30, w=lerp(200, 90, k), thick=lerp(42, 20, k), title="")

    def chart(self, ctx, t):
        X0, X1 = 1060, 1790          # axis x range for 0..114h
        AY = 330                     # axis y
        def hx(h):
            return X0 + (X1 - X0) * h / 114
        ka = ease_out(lin(t, self.t_props + 1.4, self.t_props + 2.4))
        if ka > 0:
            alarm_clock(ctx, X0 - 40, AY + 10, r=20, hours=14.3, col=COL["akira"], alpha=ka)
        kx = ease(lin(t, self.t_obs - 0.2, self.t_obs + 1.4))
        if kx > 0:
            line(ctx, [(X0, AY), (lerp(X0, X1, kx), AY)], MUTED, 5)
            for h in (0, 24, 48, 72, 96, 114):
                if hx(h) <= lerp(X0, X1, kx) + 1:
                    line(ctx, [(hx(h), AY - 10), (hx(h), AY + 10)], MUTED, 4)
                    draw_text(ctx, f"{h}h", hx(h), AY + 32, 22, MUTED, "B")
            draw_text(ctx, "起きていた時間（固定軸 0〜114時間）", (X0 + X1) / 2, AY + 66, 20, hexc("#8fa0bd"), "M", alpha=kx)
        ko = ease_out(lin(t, self.t_obs + 1.6, self.t_obs + 2.6))
        if ko > 0:
            rrect(ctx, hx(60), AY - 62, hx(114) - hx(60), 34, 10)
            ctx.set_source_rgba(*hexc("#7cc4ff")[:3], 0.85 * ko); ctx.fill()
            draw_text(ctx, "観察：60〜114時間 起き続ける", (hx(60) + hx(114)) / 2, AY - 45, 21, hexc("#0e1a2c"), "K", alpha=ko)
            for h in (60, 114):
                line(ctx, [(hx(h), AY - 28), (hx(h), AY - 6)], hexc("#7cc4ff")[:3] + (ko,), 3)
        kb = ease_out(lin(t, self.t_band, self.t_band + 1.2))
        if kb > 0:
            ctx.rectangle(hx(30), 220, hx(60) - hx(30), 480)
            ctx.set_source_rgba(1.0, 0.56, 0.44, 0.20 * kb); ctx.fill()
            for h in (30, 60):
                line(ctx, [(hx(h), 220), (hx(h), 700)], (1.0, 0.56, 0.44, 0.7 * kb), 2)
            draw_text(ctx, "30〜60時間", (hx(30) + hx(60)) / 2, 240, 22, WARN, "K", alpha=kb)
        RB, RM = 470, 600
        kr = ease_out(lin(t, self.t_body, self.t_body + 1.0))
        if kr > 0:
            draw_text(ctx, "身体の数値", X0 - 60, RB - 36, 24, TEXT, "K", anchor="l", alpha=kr)
            draw_text(ctx, "血液・体温・血圧", X0 + 80, RB - 36, 20, MUTED, "M", anchor="l", alpha=kr)
            kl = ease(lin(t, self.t_body + 0.6, self.t_body + 2.6))
            pts = [(hx(h), RB + math.sin(h * 0.4) * 3) for h in range(0, int(114 * kl) + 1, 2)]
            if len(pts) > 1:
                line(ctx, pts, hexc("#7cc4ff"), 6)
            if kl > 0.9:
                draw_text(ctx, "大きな変化は比較的少ない", hx(88), RB + 32, 22, hexc("#a9d6ff"), "B", alpha=lin(kl, 0.9, 1))
        km = ease_out(lin(t, self.t_band + 0.3, self.t_band + 1.2))
        if km > 0:
            draw_text(ctx, "注意・気分・記憶", X0 - 60, RM - 36, 24, TEXT, "K", anchor="l", alpha=km)
            kl = ease(lin(t, self.t_band + 0.8, self.t_band + 3.2))
            pts = []
            for h in range(0, int(114 * kl) + 1, 2):
                dropv = 0 if h < 30 else (min(h, 60) - 30) / 30 * 46 + max(0, h - 60) * 0.12
                pts.append((hx(h), RM - 4 + dropv))
            if len(pts) > 1:
                line(ctx, pts, WARN, 6)
        tags = ["不注意", "イライラ", "記憶の抜け落ち"]
        for i, tg in enumerate(tags):
            k = back_out(lin(t, self.t_symp + 0.3 + i * 1.6, self.t_symp + 0.8 + i * 1.6))
            if k > 0:
                x = hx(36) + i * 150
                tw, th = text_size(tg, 22, "K")
                rrect(ctx, x - 12, RM + 66 - 21, tw + 24, 42, 21)
                ctx.set_source_rgba(*WARN[:3], 0.9 * clamp(k)); ctx.fill()
                draw_text(ctx, tg, x + tw / 2, RM + 66, 22, hexc("#1b1210"), "K", alpha=clamp(k))
        kf = ease_out(lin(t, self.t_akira + 0.3, self.t_akira + 1.1))
        if kf > 0:
            ctx.save()
            rrect(ctx, 1000, 718, 810, 54, 14)
            ctx.set_source_rgba(0.1, 0.13, 0.2, 0.95 * kf); ctx.fill_preserve()
            ctx.set_dash([10, 8]); ctx.set_source_rgba(*COL["akira"][:3], kf); ctx.set_line_width(3); ctx.stroke()
            ctx.restore()
            draw_text(ctx, "物語のアキラ：一晩 睡眠を削っただけ（観察データとは別の話）", 1405, 745, 21, hexc("#ffc2a8"), "B", alpha=kf)
        ke = ease_out(lin(t, self.t_emph + 0.5, self.t_emph + 1.3))
        if ke > 0:
            x = 1010
            for w_ in ["注意力", "記憶をつなぎとめる力"]:
                tw, th = text_size(w_, 24, "K")
                rrect(ctx, x, 808 - 21, tw + 26, 42, 21)
                ctx.set_source_rgba(*WARN[:3], 0.95 * ke); ctx.fill()
                draw_text(ctx, w_, x + 13 + tw / 2, 808, 24, hexc("#1b1210"), "K", alpha=ke)
                x += tw + 40
            draw_text(ctx, "が身体より先に悲鳴を上げる", x, 808, 22, TEXT, "B", anchor="l", alpha=ke)


# ----------------------------------------------------------------------------- S07
class S07(Scene):
    sid = "S07"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_miho = T("隣の席")
        self.t_same = T("ミホもアキラと")
        self.t_timer = T("「三十分のタイマー」")
        self.t_cush = T("「小さなクッション」")
        self.t_read = T("そして三十分")
        self.t_ring = T("タイマーが鳴った")
        self.t_close = T("パタンと")
        self.t_akira = T("アキラから見れば")
        self.t_stretch = T("ミホは立ち上がって")
        self.t_nap = T("クッションに顔を")
        self.sfx += [(self.t_miho + 0.4, "pop", -9), (self.t_timer + 0.3, "drop", -7), (self.t_cush + 0.3, "soft_pop", -6),
                     (self.t_ring + 0.1, "ding", -5), (self.t_close + 0.05, "book_close", -4), (self.t_akira + 0.5, "question", -9),
                     (self.t_nap + 0.6, "soft_pop", -9)]

    def timer_remain(self, t):
        if t < self.t_read:
            return 30.0
        return max(0.0, 30.0 * (1 - lin(t, self.t_read + 0.5, self.t_ring + 0.1)))

    def frame(self, ctx, t):
        E = self.E
        pa = default_pose(); pm = default_pose()
        # Akira: cramming, messy
        pa["look"] = (0, 7); pa["expr"] = "tired"; pa["hr"] = (36 + math.sin(t * 6) * 6, -26); pa["hr_shape"] = "pen"
        pa["head_dy"] = 4
        if t > self.t_akira:
            pa["turn"] = 0.6; pa["look"] = (6, 0); pa["expr"] = "puzzled"; pa["hr"] = None; pa["hr_shape"] = "fist"
        # Miho
        signature("miho", pm, lin(t, self.t_miho + 0.6, self.t_miho + 2.2))
        if self.t_read < t < self.t_close + 0.2:
            pm["look"] = (0, 7); pm["expr"] = "focus"
        if t > self.t_close:
            pm["expr"] = "happy"
        ks = pulse(t, self.t_stretch + 0.2, self.t_nap + 0.2)
        if ks > 0:
            kk = min(1, ks * 2.2)
            pm["hl"] = lerp2(REST["l"], (-60, HEAD_Y - 150), kk); pm["hr"] = lerp2(REST["r"], (60, HEAD_Y - 150), kk)
            pm["expr"] = "happy"; pm["head_dy"] = -10 * kk
        if t > self.t_nap:
            pm["sleep"] = 0.5 + 0.5 * ease(lin(t, self.t_nap, self.t_nap + 1.2))
            pm["zzz"] = lin(t, self.t_nap + 1.0, self.t_nap + 1.8)
        poses = {"akira": pa, "miho": pm}
        hl_same = pulse(t, self.t_same, self.t_same + 2.6)

        def on_desk(cx):
            # Akira
            open_book(cx, AK - 8, DESK_Y + 6, w=250, h=70)
            for i in range(6):
                sticky(cx, AK - 8 + NOTE_X[i] * 1.9, DESK_Y - 64, NOTE_COLS[i % 5], 0.05 * ((i % 3) - 1), 0.85)
            for i in range(3):
                paper_ball(cx, AK + 150 + i * 30, DESK_Y + 4 - (i == 1) * 26, r=18, seed=i)
            # Miho
            if t < self.t_close:
                open_book(cx, MI, DESK_Y + 6, w=250, h=70, flip=((t - self.t_read) % 4) / 0.6 if t > self.t_read and (t - self.t_read) % 4 < 0.6 else 0)
            else:
                kc = ease_out(lin(t, self.t_close, self.t_close + 0.25))
                if kc < 1:
                    open_book(cx, MI, DESK_Y + 6, w=250 * (1 - kc), h=70)
                book(cx, MI - 180 * ease(lin(t, self.t_close + 0.6, self.t_close + 1.4)), DESK_Y + 4, w=150, thick=32, alpha=kc)
            if hl_same > 0:
                for x in (AK - 8, MI):
                    radial_glow(cx, x, DESK_Y - 40, 170, hexc("#9ee6c3"), 0.45 * hl_same)
            kt = back_out(lin(t, self.t_timer, self.t_timer + 0.5), 1.3)
            if kt > 0:
                ring = clamp(1 - abs(t - self.t_ring - 0.8) / 0.9) if t > self.t_ring - 0.1 else 0
                timer(cx, MI + 205, DESK_Y + 6 - (1 - kt) * 60, r=36, remain=self.timer_remain(t), ring=ring, t=t, alpha=clamp(kt * 2))
            kc2 = back_out(lin(t, self.t_cush, self.t_cush + 0.5), 1.3)
            if kc2 > 0:
                xx = MI + 260 - 260 * ease(lin(t, self.t_nap - 0.3, self.t_nap + 0.6))
                cushion(cx, xx, DESK_Y + 8 - (1 - kc2) * 60, w=170, h=50, alpha=clamp(kc2 * 2), squash=lin(t, self.t_nap + 0.6, self.t_nap + 1.2))

        cam_m = (1.75, MI, 560, 1090, 545)
        cam = cam_lerp(cam_focus("akira", z=1.75, sx=720, sy=545, wy=560), cam_m, lin(t, 0.0, 1.6))
        if t < self.t_miho - 0.5:
            cam = cam_lerp(cam_focus("akira", z=1.75, sx=720, sy=545, wy=560), (1.75, AK, 560, 760, 545), lin(t, 0, 1.6))
        else:
            cam = cam_lerp((1.75, AK, 560, 760, 545), cam_m, lin(t, self.t_miho - 0.5, self.t_miho + 1.0))
        E.world(ctx, cam, t, poses, on_desk=on_desk, seats=["ryo", "akira", "miho", "takuya"])
        kq = ease_out(lin(t, self.t_akira + 0.4, self.t_akira + 1.0)) * (1 - lin(t, self.t_stretch, self.t_stretch + 0.5))
        if kq > 0:
            cx_, cy_ = 1090 - 396 * 1.75 + 30, 545 + (DESK_Y - 272 - 560) * 1.75 - 170
            draw_text(ctx, "？", cx_ + 60, cy_, 72, hexc("#ffd84d"), "K", alpha=kq, stroke=6)


# ----------------------------------------------------------------------------- S08
def miho_nap_world(E, ctx, t, ks, cam_full, extra_top=None, wake=None, cards=None):
    pm = default_pose(); pm["sleep"] = 1.0; pm["zzz"] = 1.0
    pa = default_pose(); pa["look"] = (0, 7); pa["expr"] = "tired"; pa["hr"] = (36 + math.sin(t * 6) * 6, -26); pa["hr_shape"] = "pen"
    if wake is not None:
        pm.update(wake)
    poses = {"miho": pm, "akira": pa}

    def on_desk(cx):
        open_book(cx, AK - 8, DESK_Y + 6, w=250, h=70)
        for i in range(6):
            sticky(cx, AK - 8 + NOTE_X[i] * 1.9, DESK_Y - 64, NOTE_COLS[i % 5], 0.05 * ((i % 3) - 1), 0.85)
        for i in range(3):
            paper_ball(cx, AK + 150 + i * 30, DESK_Y + 4 - (i == 1) * 26, r=18, seed=i)
        book(cx, MI - 180, DESK_Y + 4, w=150, thick=32)
        timer(cx, MI + 205, DESK_Y + 6, r=36, remain=0, label="昼寝", t=t)
        if pm["sleep"] > 0.5:
            cushion(cx, MI, DESK_Y + 8, w=170, h=50, squash=1.0)
        else:
            cushion(cx, MI + 300, DESK_Y + 8, w=170, h=50)
        if cards:
            cards(cx)
    stage(E, ctx, t, ks, cam_full, split_cam("miho", z=1.35, wx_off=-40, sy=470), accent=COL["miho"], poses=poses,
          on_desk=on_desk, top=extra_top)


class S08(Scene):
    sid = "S08"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_look = T("ここで、ミホが")
        self.t_fix = T("私たちが新しく")
        self.t_short = T("ごく浅く")
        self.t_long = T("強固な記憶として")
        self.t_intf = T("しかも厄介")
        self.t_flush = T("アキラのように")
        self.t_break = T("実際、学習")
        self.t_edges = T("セッションの始めと")
        self.sfx += [(self.t_look + 0.5, "whoosh", -9), (self.t_fix + 0.5, "pop", -10), (self.t_short + 0.3, "draw", -10),
                     (self.t_long + 0.3, "draw", -10), (self.t_intf + 2.0, "thud", -9), (self.t_flush + 1.0, "whoosh_low", -9),
                     (self.t_break + 0.5, "chime_soft", -8), (self.t_edges + 0.4, "sparkle", -10)]

    def cite_alpha(self, t):
        return lin(t, 0.6, 1.2)

    def frame(self, ctx, t):
        E = self.E
        ks = lin(t, 0.0, 1.2)
        cam_full = (1.75, MI, 560, 1090, 545)
        miho_nap_world(E, ctx, t, ks, cam_full)
        kp = lin(t, 0.5, 1.5)
        E.right_panel(ctx, "記憶が「固定」されるまで", accent=COL["miho"], slide=kp)
        ctx.save(); ctx.push_group(); self.chart(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(kp)); ctx.restore()
        kf = lin(t, self.t_look + 0.3, self.t_look + 1.4)
        if 0 < kf < 1:
            k = ease(kf)
            x = lerp(490 + 245 * 1.35, 1080, k); y = lerp(470 + 140 * 1.35, 250, k) - math.sin(k * math.pi) * 120
            timer(ctx, x, y, r=36, remain=0, label="30:00")

    def chart(self, ctx, t):
        # --- row 1: information becomes memory (time scale, fixed 0..70 min)
        X0, X1 = 1080, 1790
        def mx(m):
            return X0 + (X1 - X0) * m / 70
        kt = ease_out(lin(t, self.t_look + 1.2, self.t_look + 1.8))
        if kt > 0:
            timer(ctx, 1010, 268, r=26, remain=0, label="30:00", alpha=kt)
        k0 = ease_out(lin(t, self.t_fix, self.t_fix + 1.0))
        if k0 > 0:
            draw_text(ctx, "固定にかかる時間", X0, 220, 26, TEXT, "K", anchor="l", alpha=k0)
            line(ctx, [(X0, 330), (X1, 330)], MUTED[:3] + (k0,), 4)
            for m in (0, 10, 30, 60):
                line(ctx, [(mx(m), 322), (mx(m), 338)], MUTED[:3] + (k0,), 3)
                draw_text(ctx, f"{m}分", mx(m), 356, 22, MUTED, "B", alpha=k0)
        k1 = ease(lin(t, self.t_short, self.t_short + 1.2))
        if k1 > 0:
            rrect(ctx, mx(0), 252, (mx(10) - mx(0)) * k1, 26, 13); ctx.set_source_rgba(*hexc("#9ee6c3")); ctx.fill()
            rrect(ctx, mx(5), 252, (mx(10) - mx(5)) * k1, 26, 0); ctx.set_source_rgba(1, 1, 1, 0.25); ctx.fill()
            draw_text(ctx, "浅い固定：5〜10分", mx(10) + 16, 265, 24, hexc("#9ee6c3"), "K", anchor="l", alpha=k1)
        k2 = ease(lin(t, self.t_long, self.t_long + 1.6))
        if k2 > 0:
            rrect(ctx, mx(0), 288, (mx(70) - mx(0)) * k2, 26, 13); ctx.set_source_rgba(*COL["miho"]); ctx.fill()
            draw_text(ctx, "強固な定着：1時間以上 →", mx(61), 301, 24, TEXT, "K", anchor="r", alpha=lin(k2, 0.7, 1), stroke=4, stroke_col=shade(COL["miho"], 0.5))
        # --- row 2: interference / flushing
        Y = 470
        ki = ease_out(lin(t, self.t_intf, self.t_intf + 0.8))
        if ki > 0:
            draw_text(ctx, "覚えた直後に詰め込むと…", X0 - 70, Y - 40, 26, TEXT, "K", anchor="l", alpha=ki)
            # forming memory block
            shake = math.sin(t * 40) * 5 * pulse(t, self.t_intf + 2.0, self.t_intf + 3.2)
            crack = lin(t, self.t_intf + 2.0, self.t_intf + 2.6)
            fl = ease_in(lin(t, self.t_flush + 0.8, self.t_flush + 2.2))
            bx = 1250 + shake - fl * 220; by = Y + 40 + fl * 160
            rrect(ctx, bx - 70, by - 38, 140, 76, 14)
            ctx.set_source_rgba(*COL["miho"][:3], 0.95 * ki * (1 - fl)); ctx.fill_preserve()
            ctx.set_source_rgba(*INK[:3], ki * (1 - fl)); ctx.set_line_width(3); ctx.stroke()
            draw_text(ctx, "覚えたこと", bx, by, 24, TEXT, "K", alpha=ki * (1 - fl))
            if crack > 0 and fl < 1:
                line(ctx, [(bx - 10, by - 38), (bx + 4, by - 10), (bx - 6, by + 6), (bx + 8, by + 38)], (0.1, 0.1, 0.1, crack * (1 - fl)), 4)
            # incoming loads
            for i in range(4):
                k = ease_in(lin(t, self.t_intf + 1.0 + i * 0.6, self.t_intf + 2.0 + i * 0.6))
                if self.t_flush < t:
                    k = 1
                if k > 0:
                    x = lerp(1820, 1400 + i * 90 - fl * 150, k)
                    rrect(ctx, x - 40, Y + 10, 80, 60, 10)
                    ctx.set_source_rgba(*hexc("#d9603b")[:3], 0.9); ctx.fill()
                    draw_text(ctx, "新情報", x, Y + 40, 20, TEXT, "K")
            if fl > 0.2:
                draw_text(ctx, "後の情報が前の記憶を押し流す", 1450, Y + 120, 24, WARN, "K", alpha=lin(fl, 0.2, 0.6))
        # --- row 3: study blocks with breaks (primacy / recency)
        Y3 = 690
        kb = ease_out(lin(t, self.t_break, self.t_break + 1.0))
        if kb > 0:
            draw_text(ctx, "ぶっ通し", X0 - 70, Y3 - 30, 24, MUTED, "K", anchor="l", alpha=kb)
            draw_text(ctx, "30〜40分ごとに休憩", X0 - 70, Y3 + 62, 24, hexc("#9ee6c3"), "K", anchor="l", alpha=kb)
            ke = ease_out(lin(t, self.t_edges, self.t_edges + 1.0))
            # continuous block
            x0, x1 = 1280, 1790
            rrect(ctx, x0, Y3 - 52, x1 - x0, 44, 10); ctx.set_source_rgba(*hexc("#5b6b88")[:3], kb); ctx.fill()
            # with breaks
            seg = (x1 - x0 - 3 * 24) / 4
            for i in range(4):
                sx = x0 + i * (seg + 24)
                rrect(ctx, sx, Y3 + 40, seg, 44, 10); ctx.set_source_rgba(*COL["miho"][:3], kb); ctx.fill()
                if ke > 0:
                    for ex in (sx, sx + seg - 14):
                        rrect(ctx, ex, Y3 + 40, 14, 44, 6); ctx.set_source_rgba(1, 0.95, 0.6, ke); ctx.fill()
            if ke > 0:
                for ex in (x0, x1 - 14):
                    rrect(ctx, ex, Y3 - 52, 14, 44, 6); ctx.set_source_rgba(1, 0.95, 0.6, ke); ctx.fill()
                draw_text(ctx, "■ 始めと終わりは記憶に残りやすい", 1510, Y3 + 128, 22, hexc("#fff3a0"), "B", alpha=ke)


# ----------------------------------------------------------------------------- S09
class S09(Scene):
    sid = "S09"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_study = T("ハーバード")
        self.t_comp = T("昼寝、いわゆる")
        self.t_37 = T("その結果")
        self.t_60 = T("さらに働く")
        self.t_cave = T("もちろん、これは")
        self.t_still = T("それでも、")
        self.t_back = T("目を覚ました")
        self.t_cards = T("机に並べていた")
        self.t_akira = T("さっきまで")
        self.t_gap = T("同じ参考書を使って")
        self.sfx += [(self.t_study + 0.4, "pop", -10), (self.t_37 + 0.8, "draw_down", -8), (self.t_60 + 0.8, "draw_down", -8),
                     (self.t_cave + 0.5, "stamp", -8), (self.t_back + 0.3, "whoosh", -9), (self.t_back + 1.6, "chime_soft", -8)]
        self.sfx += [(self.t_cards + 0.4 + i * 0.9, "card", -9) for i in range(5)]
        self.sfx += [(self.t_gap + 0.6, "sparkle", -9)]

    def cite_alpha(self, t):
        return lin(t, 0.6, 1.2) * (1 - lin(t, self.t_back, self.t_back + 0.8))

    def frame(self, ctx, t):
        E = self.E
        ks = 1 - lin(t, self.t_back, self.t_back + 1.4)
        wake_k = lin(t, self.t_back + 0.6, self.t_back + 1.6)
        wake = None
        if wake_k > 0:
            wake = dict(sleep=0.0 if wake_k > 0.5 else 1.0 - wake_k, zzz=0.0)
            if wake_k > 0.5:
                wake["expr"] = "calm"
                kst = pulse(t, self.t_back + 0.9, self.t_back + 2.4)
                if kst > 0:
                    wake["hl"] = lerp2(REST["l"], (-60, HEAD_Y - 150), min(1, kst * 2)); wake["hr"] = lerp2(REST["r"], (60, HEAD_Y - 150), min(1, kst * 2))
                    wake["expr"] = "happy"
                if t > self.t_cards:
                    j = int((t - self.t_cards - 0.4) / 0.9)
                    ph = ((t - self.t_cards - 0.4) % 0.9) / 0.9
                    if 0 <= j < 5:
                        cxp = -120 + j * 60
                        wake["hr"] = lerp2((cxp + 20, -40), (cxp + 40, -80), math.sin(ph * math.pi))
                    wake["look"] = (0, 7); wake["expr"] = "happy" if t > self.t_akira else "focus"
            if t > self.t_gap:
                signature("miho", wake, lin(t, self.t_gap + 2.5, self.t_gap + 4.2))

        def cards(cx):
            if t < self.t_back:
                return
            words = ["記憶", "固定", "休憩", "定着", "昼寝"]
            for j in range(5):
                k = lin(t, self.t_cards + 0.4 + j * 0.9, self.t_cards + 0.8 + j * 0.9)
                flip = -1 + 2 * ease(k)
                card(cx, MI - 120 + j * 60, DESK_Y + 8, w=52, h=74, face=words[j], flip=flip, fsize=18)

        def top(cx):
            # Akira holding his head
            pass

        cam_full = (1.75, MI - 140, 560, 1000, 545)
        miho_nap_world(E, ctx, t, ks, cam_full, wake=wake, cards=cards)
        if t > self.t_akira and ks < 0.1:
            ka = ease_out(lin(t, self.t_akira, self.t_akira + 0.6))
            draw_text(ctx, "？？", 552 + 150, 120, 56, hexc("#ffb38f"), "K", alpha=ka, stroke=5)
        kg = ease_out(lin(t, self.t_gap + 0.4, self.t_gap + 1.2))
        if kg > 0 and ks < 0.1:
            E.chip(ctx, "「定着させる隙間」", 1000 + 140 * 1.75 + 250, 120, COL["miho"], alpha=kg, size=32, anchor="c")
        kp = lin(t, 0.4, 1.4) * (1 - lin(t, self.t_back, self.t_back + 0.9))
        if kp > 0:
            E.right_panel(ctx, "昼寝の習慣と心臓病死リスク", accent=COL["miho"], slide=kp)
            ctx.save(); ctx.push_group(); self.chart(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(kp)); ctx.restore()

    def chart(self, ctx, t):
        # condition card
        kc = ease_out(lin(t, self.t_study, self.t_study + 0.9))
        if kc > 0:
            rrect(ctx, 990, 180, 830, 150, 16); ctx.set_source_rgba(0.16, 0.22, 0.33, 0.9 * kc); ctx.fill()
            # people grid icon
            for i in range(4):
                for j in range(3):
                    circle(ctx, 1030 + i * 26, 214 + j * 34, 8); ctx.set_source_rgba(*COL["miho"][:3], kc); ctx.fill()
                    rrect(ctx, 1021 + i * 26, 224 + j * 34, 18, 12, 5); ctx.fill()
            draw_text(ctx, "対象：ギリシャの成人 2万人超（心血管疾患なし）", 1150, 216, 23, TEXT, "B", anchor="l", alpha=kc)
            draw_text(ctx, "方法：数年間の追跡調査（ハーバード大の研究者ら）", 1150, 254, 23, MUTED, "B", anchor="l", alpha=kc)
            k2 = ease_out(lin(t, self.t_comp, self.t_comp + 0.8))
            draw_text(ctx, "比較：昼寝を続けた人 vs やめた人", 1150, 292, 23, hexc("#9ee6c3"), "B", anchor="l", alpha=k2)
        # bar chart: 0% baseline, downward bars
        BY = 410; SC = 3.7     # px per percent
        kb = ease_out(lin(t, self.t_37 - 0.3, self.t_37 + 0.5))
        if kb > 0:
            line(ctx, [(1040, BY), (1660, BY)], TEXT[:3] + (kb,), 4)
            draw_text(ctx, "0%", 1020, BY, 24, TEXT, "K", anchor="r", alpha=kb)
            for pct in (-20, -40, -60):
                y = BY - pct * SC
                ctx.set_dash([6, 8]); line(ctx, [(1040, y), (1660, y)], (0.6, 0.66, 0.78, 0.35 * kb), 2); ctx.set_dash([])
                draw_text(ctx, f"{pct}%", 1020, y, 22, MUTED, "B", anchor="r", alpha=kb)
        bars = [(self.t_37, 37, "-37%", "昼寝を続けた人（全体）", hexc("#7cc4ff"), 1180, False),
                (self.t_60, 60, "-60%以上", "働く男性に限ると", hexc("#9ee6c3"), 1460, True)]
        for (t0, v, lab, name, col, x, more) in bars:
            k = ease_out(lin(t, t0 + 0.6, t0 + 1.8))
            if k > 0:
                h = v * SC * k
                ctx.rectangle(x - 70, BY + 2, 140, h); ctx.set_source_rgba(*col); ctx.fill()
                if more and k > 0.95:
                    ctx.move_to(x - 34, BY + h + 2); ctx.line_to(x + 34, BY + h + 2); ctx.line_to(x, BY + h + 34); ctx.close_path()
                    ctx.set_source_rgba(*col); ctx.fill()
                draw_text(ctx, lab, x, BY + h + (58 if more else 28), 34, col, "K", alpha=lin(k, 0.6, 1))
                draw_text(ctx, name, x, BY - 28, 22, TEXT, "B", alpha=lin(k, 0.2, 0.6))
        # legend (separate)
        kl = ease_out(lin(t, self.t_37 + 1.5, self.t_37 + 2.2))
        if kl > 0:
            draw_text(ctx, "凡例：基準 0% ＝ 昼寝の習慣をやめた人 ／ 棒 ＝ 心臓病による死亡リスクの差", 1405, 728, 20, MUTED, "B", alpha=kl)
        # caveat
        kv = back_out(lin(t, self.t_cave + 0.4, self.t_cave + 1.0))
        if kv > 0:
            ctx.save(); ctx.translate(1405, 800); ctx.rotate(-0.02); ctx.scale(clamp(kv, 0, 1.2), clamp(kv, 0, 1.2))
            rrect(ctx, -400, -36, 800, 72, 14); ctx.set_source_rgba(0.12, 0.15, 0.22, 0.96); ctx.fill_preserve()
            ctx.set_source_rgba(*WARN); ctx.set_line_width(4); ctx.stroke()
            draw_text(ctx, "※特定集団の追跡調査。すべての短い仮眠に", 0, -14, 23, hexc("#ffd2c4"), "K")
            draw_text(ctx, "　同じ条件で当てはまるとは限らない", 0, 18, 23, hexc("#ffd2c4"), "K")
            ctx.restore()


SCENE_CLASSES = {"S04": S04, "S05": S05, "S06": S06, "S07": S07, "S08": S08, "S09": S09}
