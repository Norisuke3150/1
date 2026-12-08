"""Part 10①–③: tonight's three places, the next morning in one picture + the question, the 第6講 preview."""
import math

import room5 as R
import ui5 as U
from common5 import (W, H, TEAL, PAPER, BRASS, INK, TEAL_D, TEAL_L, BRASS_D, MUTE, WARN, hexc, mix, clamp, lin, ease,
                     ease_out, fade, lerp, rrect, circle, fill, stroke, poly, glow, text, text_size, END, VOICE_END)
from scene5 import Part, state, walk_x, blend, step_tag, scrim
from parts_d import drink
import room5


def arc_move(k, p0, p1, lift=220):
    return lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) - lift * math.sin(math.pi * k)


class P10A(Part):
    pid = "p10_a"
    head = "今夜整える三か所"
    key = "ベッド周り・窓辺・テーブルの 三か所を整える"

    def setup(self):
        T = self.T
        self.t1_ = T("一つ目はベッドの周り")
        self.t2_ = T("二つ目は窓辺")
        self.t3_ = T("三つ目はテーブルの上")

    def key_span(self):
        return self.t3_ + 3.2, self.t1 - 0.2

    def body(self, ctx, t):
        st = state(light=0.3, dawn=0.0, night=0.9, ceiling=0.6, duvet="full", mug="none")
        k1 = ease(lin(t, self.t1_ + 1.2, self.t1_ + 2.6))
        k3 = ease(lin(t, self.t3_ + 1.0, self.t3_ + 1.8))
        # clock and phone: from the nightstand to the sill
        if k1 <= 0:
            st["alarm"] = "night"; st["phone"] = "night"
        elif k1 < 1:
            st["alarm"] = None; st["phone"] = None
            ax, ay = arc_move(k1, (746, 694), R.ALARM_SILL)
            px, py = arc_move(k1, (790, 690), (1118, 586), 180)

            def mv(c, s_, tt, ax=ax, ay=ay, px=px, py=py, k1=k1):
                R.draw_alarm(c, ax, ay, lerp(0.9, 1.0, k1), 0, tt, 0.8)
                R.draw_phone(c, px, py, 1.0, 0.0, k1 > 0.5, lerp(-1.45, -1.5708, k1))
            st["extra"] = mv
        else:
            st["phone"] = "sill"
        prev_extra = st.get("extra")
        kb = ease(lin(t, self.t2_ + 1.2, self.t2_ + 2.4))

        def books(c, s_, tt):
            if prev_extra:
                prev_extra(c, s_, tt)
            if kb < 1:      # a pile in front of the window slides away
                x = lerp(1120, 1560, kb); a = 1 - kb
                for i, (w, col) in enumerate(((120, BRASS_D), (104, TEAL_D), (126, hexc("#6E5A44")))):
                    rrect(c, x - w / 2, 792 - 26 * (i + 1), w, 24, 4); fill(c, col, a)
        st["extra"] = books
        if k3 > 0:
            st["mug"] = "table"; st["mug_fill"] = "water"
        R.draw_room(ctx, st, t, R.CAM_FULL)
        if k3 > 0 and k3 < 1:
            # the mug fades in on its spot (only one mug exists)
            pass
        marks = [(1060, 560, 90, self.t1_ + 2.6), (1180, 720, 120, self.t2_ + 2.4), (1610, 655, 70, self.t3_ + 1.8)]
        for (x, y, r, tm) in marks:
            U.ring_mark(ctx, x, y, r, lin(t, tm, tm + 0.6), BRASS, 1.0)
            U.check_mark(ctx, x + r * 0.75, y - r * 0.75, 44, lin(t, tm + 0.5, tm + 1.0), BRASS)
        labels = [("① ベッド周り：目覚ましは立って止める位置へ", self.t1_), ("② 窓辺：カーテンの周りを空ける", self.t2_),
                  ("③ テーブル：水のマグカップを一つ", self.t3_)]
        for i, (s, ta) in enumerate(labels):
            step_tag(ctx, s, 72, 168 + i * 82, ease(lin(t, ta - 0.1, ta + 0.5)), 34)


class P10B(Part):
    pid = "p10_b"
    head = "翌朝の窓辺とマグカップ"
    key = ""          # the closing question is shown once, as the centre card (not repeated at the bottom)

    def setup(self):
        T = self.T
        self.t_wake = T("翌朝目が覚めたあなたは")
        self.t_curt = T("窓のカーテンを端まで引きます")
        self.t_light = T("差し込む朝の光の中で")
        self.t_sip = T("まずは水を一口飲む")
        self.t_warm = T("その後で注いだ温かい")
        self.t_diff = T("昨日までとは違う")
        self.t_q = T("明日の朝あなたが")
        self.t_up = self.t_wake + 0.5
        self.t_stand = self.t_wake + 1.4
        self.t_atc = self.t_curt
        self.t_c0, self.t_c1 = self.t_curt + 0.3, self.t_curt + 1.9
        self.t_at_table = self.t_light + 1.4
        self.sfx = [("curtain", self.t_c0 + 0.05), ("cup_down", self.t_sip + 2.6)]

    def body(self, ctx, t):
        kc = ease(lin(t, self.t_c0, self.t_c1))
        st = state(light=lerp(0.14, 0.95, kc), dawn=lerp(0.24, 1.0, kc), curtain=kc, phone="sill", mug_fill="water")
        edge = R.curtain_left_edge(kc)
        if t < self.t_stand:
            st["person"] = dict(mode="bed", sit=ease(lin(t, self.t_up - 0.2, self.t_up + 0.4)), face="r",
                                eyes="closed" if t < self.t_wake else "open")
            st["duvet"] = "full" if t < self.t_up else "waist"
        else:
            st["duvet"] = "off"
            p = dict(mode="stand", face="r", eyes="open", mood=1 if kc > 0.6 else 0)
            x0c = R.curtain_left_edge(0) - 72
            if t < self.t_light - 0.2:
                x, wp = walk_x(t, self.t_stand, self.t_atc, 760, x0c)
                if t >= self.t_c0:
                    x = edge - 72; wp = None
                p.update(x=x, walk=wp)
                kh = ease(lin(t, self.t_c0 - 0.8, self.t_c0))
                p["hand_r"] = (lerp(x + 20, edge + 6, kh), lerp(700, 548, kh))
            else:
                x, wp = walk_x(t, self.t_light - 0.2, self.t_at_table, R.curtain_left_edge(1) - 72, 1556)
                p.update(x=x, walk=wp)
                drink(st, p, t, self.t_at_table, self.t_sip + 0.2, self.t_sip + 2.2)
                if t > self.t_sip + 3.0:      # one step back to watch the steam: it rises clear of the face
                    xb, wb = walk_x(t, self.t_sip + 3.0, self.t_sip + 3.9, 1556, 1478)
                    p.update(x=xb, walk=wb, hand_r=None)
                if t > self.t_warm:
                    kw = ease(lin(t, self.t_warm, self.t_warm + 1.2))
                    st["mug_fill"] = "warm"; st["mug_level"] = lerp(0.75, 1.0, kw)
                    st["steam"] = ease(lin(t, self.t_warm + 0.6, self.t_warm + 1.8))
            st["person"] = p
        cam = R.cam_path(t, [(self.t0, self.t_wake, (1.08, 900, 560)), (self.t_wake + 0.2, self.t_stand, R.CAM_FULL),
                             (self.t_light, self.t_at_table + 0.6, (1.3, 1330, 600)),
                             (self.t_q - 1.0, self.t_q + 0.6, (1.22, 1420, 590))])
        R.draw_room(ctx, st, t, cam)
        # the closing question: one centre card, kept clear of the face, hand and cup on the right
        a = ease(lin(t, self.t_q - 0.2, self.t_q + 0.6))
        if a > 0:
            U.card(ctx, 90, 300, 900, 420, a)
            text(ctx, "明日の朝、あなたが\n布団から出て最初に触る小物は、\n何にしますか。", 540, 510, 50, INK, "serif", alpha=a, spacing=26)


class P10C(Part):
    pid = "p10_c"
    head = "第六講予告"

    def setup(self):
        T = self.T
        self.t_mug = T("朝のマグカップを飲み干した")
        self.t_note = T("閉じたままのノート")
        self.t_why = T("なぜ重い仕事ほど")

    def head_span(self):
        return self.t0 + 0.25, END - 1.0

    def body(self, ctx, t):
        st = state(light=0.95, dawn=1.0, curtain=1.0, phone="sill", mug_fill="empty", note=1.0)
        kf = ease(lin(t, self.t_note - 0.2, self.t_note + 1.4))

        def hand(c, s_, tt):
            if kf <= 0:
                return
            fx, fy = lerp(1960, 1744, kf), lerp(560, 672, kf)
            c.move_to(2100, 520); c.line_to(fx + 40, fy - 20); stroke(c, room5.PJ, 22)
            circle(c, fx + 22, fy - 10, 15); fill(c, room5.SKIN)
            c.move_to(fx + 14, fy - 8); c.line_to(fx - 6, fy + 2); stroke(c, room5.SKIN, 9)
        st["extra"] = hand
        cam = R.cam_path(t, [(self.t0, self.t0 + 2.5, (2.3, 1640, 610))], start=(1.3, 1500, 600))
        R.draw_room(ctx, st, t, cam)
        a = ease(lin(t, self.t0 + 0.8, self.t0 + 1.6))
        if a > 0:
            U.card(ctx, 90, 250, 860, 330, a)
            text(ctx, "次回のテーマ", 520, 320, 34, BRASS_D, "B", alpha=a)
            text(ctx, "先延ばしを断ち、\n最初の五分に手をつける脳科学", 520, 450, 50, INK, "serif", alpha=a, spacing=22)

    def overlay(self, ctx, t):
        k = lin(t, END - 1.0, END)
        if k > 0:
            scrim(ctx, ease(k), hexc("#050F10"))
