"""Part 6: rewrite the first move after waking — one bedroom, full screen, no split.
Before (phone in bed) → rewind → the two changed conditions (night) → hand close-ups
① stop the alarm away from the bed  ② pull the curtain to the edge  ③ one sip of water from the mug → After → Wood card."""
import math

import room5 as R
import ui5 as U
from common5 import (W, H, TEAL, PAPER, BRASS, INK, TEAL_D, TEAL_L, BRASS_D, MUTE, WARN, hexc, mix, clamp, lin, ease,
                     ease_out, fade, lerp, rrect, circle, fill, stroke, glow, text, text_size)
from scene5 import Part, state, walk_x, blend, dial30, step_tag, scrim, rewind_fx

WOOD = [("①条件", "参加者が行動日記に記録した\n日常の行動"),
        ("②結果", "ほぼ毎日・同じ場所で行われた\n行動の割合：平均 約43%"),
        ("③当てはまる範囲", "自己報告の日記にもとづく平均\n朝の動線を変えた効果を\n直接測ったものではない")]

X_ALARM, X_TABLE = 905, 1556
CURT_DX = 72          # the person stands this far left of the curtain's leading edge: the arm never crosses the face


class P06(Part):
    pid = "p06"
    head = "「布団から出てすぐ」の動線を書き換える"
    key = "スマホを遠くへ置き 起きてすぐ光と水へ繋ぐ"

    def setup(self):
        T = self.T
        self.t_same = T("ベッドも窓も")
        self.t_before = T("最初の一度は布団の中で")
        self.t_rw0 = T("ここで分かれ道まで") + 0.4
        self.t_rw1 = self.t_rw0 + 1.9
        self.t_cond = T("帰える条件は")
        self.t_night = T("前の晩のうちに")
        self.t_cup = T("テーブルの上に殻のマグカップ")
        self.t_ring = T("翌朝目覚ましを止めるために")
        self.t_up = self.t_ring + 0.5
        self.t_stand = self.t_ring + 1.1
        self.t_at_alarm = T("ベッドから出た足で") - 0.1
        self.t_stop = self.t_at_alarm + 0.55
        self.t_madobe = T("そのまま窓辺へ歩き")
        self.t_curt = T("カーテンを端まで引いて") + 0.15
        self.t_curt1 = self.t_curt + 1.5
        self.t_go_table = T("そしてテーブルのマグカップ")
        self.t_at_table = self.t_go_table + 1.8
        self.t_sip = T("まず水を一口飲む")
        self.t_down = self.t_sip + 2.0
        self.t_wood = T("ウェンディーウッド")
        self.t_43 = T("約43")
        self.t_back = T("布団から出た直後の")
        # sound cues (mixed by audio5): kept short and quiet, placed off word onsets where possible
        self.sfx = [("beep_stop", self.t_stop), ("curtain", self.t_curt + 0.05), ("cup_down", self.t_down + 0.55)]

    def key_span(self):
        return self.t_back, self.t1 - 0.2

    # ---------------------------------------------------------------- states
    def night_k(self, t):
        return min(ease(lin(t, self.t_night - 0.3, self.t_night + 0.6)), 1 - ease(lin(t, self.t_ring - 0.8, self.t_ring)))

    def bed_state(self, t):
        """Before / rewind / night: the person in bed."""
        nk = self.night_k(t)
        st = state(light=0.16 - 0.08 * nk, dawn=0.26 * (1 - nk), night=0.7 * nk, phone="pillow")
        p = dict(mode="bed", sit=0.0, face="l", eyes="closed" if nk > 0.2 else "sleepy")
        # Before: the hand goes to the phone on the pillow and holds it up
        if self.t_before <= t < self.t_rw1:
            u = t if t < self.t_rw0 else self.t_rw0 - (t - self.t_rw0) * (self.t_rw0 - self.t_before) / (self.t_rw1 - self.t_rw0)
            k = ease(lin(u, self.t_before + 0.2, self.t_before + 1.4))
            if k > 0.5:
                st["phone"] = "hand"; p["hold"] = "phone"; st["phone_glow"] = 1.0
                p["hand_r"] = (lerp(330, 300, (k - 0.5) * 2), lerp(600, 540, (k - 0.5) * 2))
                p["eyes"] = "open"
            else:
                p["hand_r"] = (lerp(430, 330, k * 2), 620)
        else:
            p["hand_r"] = None
        st["person"] = p
        # the two conditions change during the night
        if t >= self.t_night:
            kph = ease(lin(t, self.t_night + 0.6, self.t_night + 2.0))
            if kph >= 1:
                st["phone"] = "sill"
            else:
                st["phone"] = None
                x = lerp(318, 1118, kph); y = lerp(592, 586, kph) - 260 * math.sin(math.pi * kph)

                def moving(ctx, st_, tt, x=x, y=y, kph=kph):
                    R.draw_phone(ctx, x, y, 1.0, 0.0, kph > 0.5, lerp(-1.45, -1.5708, kph))
                st["extra"] = moving
        st["mug_fill"] = "water" if t >= self.t_cup + 1.4 else "empty"
        return st

    def morning_state(self, t):
        """from the alarm on: get up, stop the alarm on the sill, open the curtain, drink."""
        kc = ease(lin(t, self.t_curt, self.t_curt1))
        st = state(light=lerp(0.2, 0.92, kc), dawn=lerp(0.32, 1.0, kc), curtain=kc, phone="sill", mug_fill="water")
        st["alarm_ring"] = 1.0 if t < self.t_stop else 0.0
        if t < self.t_stand:
            st["person"] = dict(mode="bed", sit=ease(lin(t, self.t_up - 0.2, self.t_up + 0.4)), face="r", eyes="open")
            st["duvet"] = "full" if t < self.t_up else "waist"
            return st
        st["duvet"] = "off"
        p = dict(mode="stand", face="r", eyes="open")
        if t < self.t_madobe:
            x, wp = walk_x(t, self.t_stand, self.t_at_alarm, 760, X_ALARM)
            p.update(x=x, walk=wp)
            if t > self.t_at_alarm - 0.3:
                k = ease(lin(t, self.t_at_alarm - 0.3, self.t_stop))
                p["hand_r"] = (lerp(X_ALARM + 40, 1000, k), lerp(700, 556, k))
                if t > self.t_stop + 0.3:
                    p["hand_r"] = (lerp(1000, X_ALARM + 30, lin(t, self.t_stop + 0.3, self.t_stop + 0.8)),
                                   lerp(556, 700, lin(t, self.t_stop + 0.3, self.t_stop + 0.8)))
        elif t < self.t_go_table:
            edge = R.curtain_left_edge(kc)
            x0c = R.curtain_left_edge(0) - CURT_DX
            x, wp = walk_x(t, self.t_madobe, self.t_curt - 0.2, X_ALARM, x0c)
            if t >= self.t_curt - 0.2:
                x = edge - CURT_DX; wp = None
            p.update(x=x, walk=wp)
            kh = ease(lin(t, self.t_curt - 0.9, self.t_curt - 0.1))
            p["hand_r"] = (lerp(x + 20, edge + 6, kh), lerp(700, 548, kh))
            p["mood"] = 1 if kc > 0.7 else 0
        else:
            x, wp = walk_x(t, self.t_go_table, self.t_at_table, R.curtain_left_edge(1) - CURT_DX, X_TABLE)
            p.update(x=x, walk=wp, mood=1)
            if t >= self.t_at_table - 0.2:
                k = ease(lin(t, self.t_at_table - 0.2, self.t_sip - 0.1))        # reach and lift
                kd = ease(lin(t, self.t_sip - 0.1, self.t_sip + 0.7))           # to the mouth
                kb = ease(lin(t, self.t_down - 0.4, self.t_down + 0.5))          # back down onto the table
                if kb >= 1:
                    st["mug"] = "table"; st["mug_level"] = 0.75
                    p["hand_r"] = (lerp(1606, 1590, lin(t, self.t_down + 0.5, self.t_down + 1.2)),
                                   lerp(640, 690, lin(t, self.t_down + 0.5, self.t_down + 1.2)))
                elif k < 1 and t < self.t_sip - 0.1:
                    st["mug"] = "table" if k < 0.45 else "hand"
                    p["hand_r"] = (lerp(1570, 1618, k), lerp(700, 640, k))
                else:
                    st["mug"] = "hand"
                    hx = lerp(1618, 1636, kd) if kb <= 0 else lerp(1636, 1618, kb)
                    hy = lerp(640, 566, kd) if kb <= 0 else lerp(566, 662, kb)
                    p["hand_r"] = (hx, hy)
                    st["mug_tilt"] = -0.7 * kd * (1 - kb)
                    st["mug_level"] = 1.0 - 0.25 * ease(lin(t, self.t_sip + 0.7, self.t_sip + 1.6))
                    p["eyes"] = "closed" if (kd > 0.9 and kb < 0.2) else "open"
        st["person"] = p
        return st

    def cam(self, t):
        keys = [(self.t_at_alarm - 1.0, self.t_at_alarm - 0.1, (2.2, 1020, 520)),
                (self.t_madobe + 0.2, self.t_curt - 0.3, (1.6, 1120, 470)),
                (self.t_go_table + 0.1, self.t_go_table + 1.2, (1.15, 1320, 560)),
                (self.t_at_table - 0.3, self.t_sip - 0.2, (2.2, 1585, 580)),
                (self.t_down + 1.0, self.t_down + 1.9, (1.0, 960, 540))]
        return R.cam_path(t, keys)

    # ---------------------------------------------------------------- drawing
    def room(self, ctx, t):
        if t < self.t_ring - 0.4:
            st = self.bed_state(t); cam = R.CAM_FULL
        else:
            st = self.morning_state(t); cam = self.cam(t)
        R.draw_room(ctx, st, t, cam)
        self.room_marks(ctx, t, cam)

    def room_marks(self, ctx, t, cam):
        # "same bed, window, table": fixed-coordinate markers (fine brass ticks, no text over the person)
        a = fade(t, self.t_same - 0.2, self.t_same + 3.4, 0.4)
        if a > 0:
            for (x0, x1, y, lab) in ((90, 690, 890, "ベッド"), (990, 1370, 640, "窓"), (1490, 1780, 900, "テーブル")):
                U.tick_rule(ctx, x0, x1, y, a, lin(t, self.t_same, self.t_same + 0.8))
                text(ctx, lab, (x0 + x1) / 2, y + 36, 34, PAPER, "B", alpha=a)
        # Before label, conditions, step tags (all under the heading, top-left; never on the hands)
        step_tag(ctx, "Before：布団の中でスマホへ", 72, 168, fade(t, self.t_before, self.t_rw0, 0.3))
        a = fade(t, self.t_cond - 0.1, self.t_ring - 0.3, 0.4)
        if a > 0:
            step_tag(ctx, "変える条件は2つだけ", 72, 168, a)
            step_tag(ctx, "① スマホの置き場所", 72, 250, a * ease(lin(t, self.t_cond + 0.9, self.t_cond + 1.5)))
            step_tag(ctx, "② 朝最初に触る小物", 72, 332, a * ease(lin(t, self.t_cond + 2.0, self.t_cond + 2.6)))
        # night: the changed places get a brass ring
        if self.t_night + 1.8 < t < self.t_ring:
            U.ring_mark(ctx, 1118, 584, 46, lin(t, self.t_night + 1.8, self.t_night + 2.4), BRASS, fade(t, self.t_night + 1.8, self.t_ring - 0.5))
            step_tag(ctx, "スマホはベッドから離れた窓辺へ", 930, 650, fade(t, self.t_night + 1.9, self.t_ring - 0.5), 32)
        if self.t_cup < t < self.t_ring:
            U.ring_mark(ctx, 1610, 655, 62, lin(t, self.t_cup, self.t_cup + 0.6), BRASS, fade(t, self.t_cup, self.t_ring - 0.5))
            a2 = fade(t, self.t_cup + 1.4, self.t_ring - 0.5)
            step_tag(ctx, "空ではなく水を入れて", 1300, 470, a2, 32)
        steps = [("① 目覚ましはベッドの外で止める", self.t_at_alarm - 0.6, self.t_madobe + 0.4),
                 ("② カーテンを端まで引く", self.t_madobe + 0.4, self.t_go_table + 0.6),
                 ("③ マグカップの水を一口", self.t_at_table - 0.4, self.t_down + 1.0)]
        for s, a0, a1 in steps:
            step_tag(ctx, s, 72, 168, fade(t, a0, a1, 0.3), 38)
        step_tag(ctx, "After：光と水へ", 72, 168, fade(t, self.t_down + 1.2, self.t_wood + 0.2, 0.3), 38)

    def wood_panel(self, ctx, t):
        U.panel_bg(ctx, 1.0)
        a = ease(lin(t, self.t_wood - 0.3, self.t_wood + 0.4))
        k = [lin(t, self.t_wood + 0.6, self.t_wood + 1.2), lin(t, self.t_43 - 0.2, self.t_43 + 0.5), lin(t, self.t_43 + 1.6, self.t_43 + 2.2)]
        U.research_card(ctx, 70, 196, 1170, "ウェンディ・ウッド氏らの研究（行動日記）", WOOD, k, a, row_h=[170, 170, 230],
                        src="原典条件にもとづく整理")
        U.dial_ring(ctx, 1580, 560, 190, 0.43, a, lin(t, self.t_43 - 0.2, self.t_43 + 1.2))
        text(ctx, "約43%", 1580, 560, 72, PAPER, "serif", alpha=a * ease(lin(t, self.t_43, self.t_43 + 0.5)))
        text(ctx, "円全体＝日記に記録された\n日常の行動", 1580, 850, 30, MUTE, "M", alpha=a, spacing=6)

    def body(self, ctx, t):
        if t < self.t_wood - 0.4:
            self.room(ctx, t)
        elif t < self.t_back - 0.4:
            blend(ctx, lambda c: self.room(c, t), lambda c: self.wood_panel(c, t), lin(t, self.t_wood - 0.4, self.t_wood + 0.4))
        else:
            blend(ctx, lambda c: self.wood_panel(c, t), lambda c: self.room(c, t), lin(t, self.t_back - 0.4, self.t_back + 0.4))

    def overlay(self, ctx, t):
        if self.t_rw0 <= t < self.t_rw1:
            rewind_fx(ctx, lin(t, self.t_rw0, self.t_rw1), t, fade(t, self.t_rw0, self.t_rw1, 0.25))
