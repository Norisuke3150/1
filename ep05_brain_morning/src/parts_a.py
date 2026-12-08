"""OP stand-in (0–6 s), Part 1 (cold open in the bedroom), Part 2 (the one action), Part 3 (surveys)."""
import math

import room5 as R
import ui5 as U
from common5 import (W, H, TEAL, PAPER, BRASS, INK, INK2, TEAL_D, TEAL_L, BRASS_D, MUTE, WARN, hexc, mix, clamp, lin,
                     ease, ease_out, fade, lerp, rrect, circle, fill, stroke, glow, text, text_size, OP_DUR)
from scene5 import Part, state, walk_x, blend, dial30, step_tag, scrim


# ------------------------------------------------------------------ OP stand-in
def op_frame(ctx, t):
    """Stand-in for 脳科学_第5講_新OP_6秒.mp4 (not supplied): left the question, right-top 05 / 100. Video only."""
    U.panel_bg(ctx, 1.0)
    a = ease(lin(t, 0.2, 1.0))
    text(ctx, "目が覚めて、\nまず何をする？", 150, 540 - 10 * (1 - a), 104, PAPER, "serif", "l", a, spacing=36)
    U.tick_rule(ctx, 150, 900, 720, a, lin(t, 0.6, 2.0))
    text(ctx, "朝の最初の三十分で、一日を味方につける脳科学", 150, 790, 34, BRASS, "serif", "l", ease(lin(t, 1.2, 2.2)))
    # right: a large dial whose needle rises like the morning
    cx, cy, r = 1420, 600, 250
    for i in range(61):
        ang = math.pi + i * math.pi / 60
        r1 = r - (26 if i % 10 == 0 else 14 if i % 5 == 0 else 8)
        ctx.move_to(cx + r * math.cos(ang), cy + r * math.sin(ang)); ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
        stroke(ctx, PAPER, 2.2 if i % 10 == 0 else 1.2, 0.85 * a)
    ctx.arc(cx, cy, r + 14, math.pi, 2 * math.pi); stroke(ctx, BRASS, 2.4, a)
    v = 0.08 + 0.42 * ease(lin(t, 0.8, 5.0))
    ang = math.pi + v * math.pi
    glow(ctx, cx, cy - 40, 320, hexc("#FFE2A6"), 0.10 * ease(lin(t, 1.0, 5.0)))
    ctx.move_to(cx, cy); ctx.line_to(cx + (r - 40) * math.cos(ang), cy + (r - 40) * math.sin(ang)); stroke(ctx, BRASS, 7, a)
    circle(ctx, cx, cy, 16); fill(ctx, BRASS, a)
    U.chrome(ctx, a)


# ------------------------------------------------------------------ Part 1
class P01(Part):
    pid = "p01"
    head = "起き抜けの三十分が 一日の調子を決める"
    key = "布団の中の三十分で 朝の余裕が消えていく"

    def setup(self):
        T = self.T
        self.t_stop = T("枕元のスマートフォンを止め") + 0.6
        self.t_look = T("布団の中で画面を覗き込む")
        self.t_scroll = T("気づけば")
        self.t_30 = T("3十分が過ぎています", "end")
        self.t_jump = T("慌てて飛び起きて")
        self.t_face = T("顔を洗い")
        self.t_mug = T("テーブルのマグカップへ手を伸ばしても")
        self.t_yoyu = T("朝の余裕はすでに")
        self.t_why = T("なぜ起き抜けの")

    def head_span(self):
        return self.t0 + 0.6, self.t1 + 0.4

    def key_span(self):
        return self.t_yoyu, self.t1 - 0.2

    def minutes(self, t):
        return 30 * ease(lin(t, self.t_scroll, self.t_30))

    def room_state(self, t):
        sit = ease(lin(t, self.t_jump, self.t_jump + 0.5))
        st = state(light=0.10, dawn=0.18, phone="pillow")
        ring = 1.0 if t < self.t_stop else 0.0
        if t < self.t_jump + 0.7:
            lying = dict(mode="bed", sit=sit, eyes="sleepy" if t < self.t_look else "open", face="l")
            if t < self.t_stop - 0.9:
                st["phone_glow"] = 0.6 + 0.4 * (math.sin(t * 9) > 0)
                lying["hand_r"] = (lerp(430, 330, ease(lin(t, self.t0, self.t0 + 1.2))), 620)
            else:
                st["phone"] = "hand"; st["phone_glow"] = 1.0 if t > self.t_stop else 0.7
                k = ease(lin(t, self.t_stop - 0.9, self.t_stop - 0.2))
                lying["hand_r"] = (lerp(330, 300, k), lerp(600, 540, k))
                lying["hold"] = "phone"
                if t > self.t_scroll:     # thumb scrolling: tiny jitter of the glow
                    st["phone_glow"] = 0.85 + 0.15 * math.sin(t * 14)
                if t > self.t_jump:
                    lying["hand_r"] = (380, 600); lying["hold"] = "phone"
            st["person"] = lying
            st["duvet"] = "full" if sit < 0.4 else "waist"
            st["_ring"] = ring
            return st
        # up and hurrying to the table
        st["phone"] = "pillow"; st["phone_glow"] = 0.0; st["duvet"] = "off"
        x, phs = walk_x(t, self.t_jump + 0.9, self.t_mug - 0.2, 780, 1540)
        p = dict(mode="stand", x=x, face="r", walk=None if phs is None else phs * 1.6, eyes="sleepy", mood=-1)
        if t > self.t_mug - 0.2:
            k = ease(lin(t, self.t_mug - 0.2, self.t_mug + 0.8))
            p["hand_r"] = (lerp(1560, 1604, k), lerp(700, 652, k))
        st["person"] = p
        st["mug_fill"] = "empty"
        return st

    def cam(self, t):
        bed = (1.55, 380, 560)
        keys = [(self.t0, self.t0 + 0.01, (1.0, 960, 540)), (self.t_look - 0.5, self.t_look + 1.6, bed),
                (self.t_jump - 0.2, self.t_jump + 0.7, R.CAM_FULL), (self.t_why, self.t_why + 3.0, (1.28, 1260, 600))]
        return R.cam_path(t, keys)

    def body(self, ctx, t):
        st = self.room_state(t)
        cam = self.cam(t)
        R.draw_room(ctx, st, t, cam)
        # phone alarm before it is stopped: small vibration marks in screen space
        if st.get("_ring", 0) > 0 and t < self.t_stop:
            z, cx, cy = cam
            sx, sy = (318 - cx) * z + W / 2, (592 - cy) * z + H / 2
            for k in range(3):
                ctx.arc(sx, sy, 40 + 16 * k + 6 * math.sin(t * 18), -0.6, 0.6); stroke(ctx, PAPER, 3, 0.6 - 0.15 * k)
                ctx.new_path()
        # the story's minutes: an instrument dial on the right wall
        a = fade(t, self.t_scroll - 0.3, self.t_why + 0.8, 0.5)
        warn = ease(lin(t, self.t_30 - 1.0, self.t_30))
        k = ease(lin(t, self.t_jump, self.t_jump + 1.0))
        dial30(ctx, lerp(1500, 560, k), lerp(420, 330, k), lerp(120, 104, k), self.minutes(t), a, warn)

    def overlay(self, ctx, t):
        # cut from the OP: the first frames of the bedroom rise out of black for 0.25 s (no hold)
        if t < self.t0 + 0.25:
            scrim(ctx, 1 - (t - self.t0) / 0.25, hexc("#050F10"))


# ------------------------------------------------------------------ Part 2
class P02(Part):
    pid = "p02"
    head = "まず変えるのは「カーテン」と「マグカップ」"
    key = "布団を出て光を浴び マグカップの水を一口飲む"

    def setup(self):
        T = self.T
        self.t_futon = T("布団から出て")
        self.t_tsuchi = T("通知を開く前に")
        self.t_curt = T("窓のカーテンを端まで引き")
        self.t_mug = T("前夜のうちに")
        self.t_sip = T("マグカップの水を一口飲む")
        self.t_today = T("今日はそのための")

    def key_span(self):
        return self.t_today - 0.2, self.t1 - 0.2

    def body(self, ctx, t):
        k_panel = lin(t, self.t0 + 0.2, self.t0 + 1.1)

        def room(c):
            st = state(light=0.12, dawn=0.2, duvet="off", mug_fill="empty", person=None)
            R.draw_room(c, st, t, R.cam_lerp(R.CAM_FULL, (1.25, 1200, 540), lin(t, self.t0 - 0.5, self.t0 + 1.1)))

        def panel(c):
            U.panel_bg(c, 1.0)
            # the two instrument icons, nothing else
            base = 0.35 * ease(lin(t, self.t0 + 1.15, self.t0 + 1.8))     # only after the room has gone: one mug on screen
            a1 = max(base, ease(lin(t, max(self.t_tsuchi - 0.3, self.t0 + 1.15), self.t_tsuchi + 0.5)))
            a2 = max(base, ease(lin(t, self.t_mug - 0.2, self.t_mug + 0.6)))
            for (cx, a, lit) in ((620, a1, lin(t, self.t_curt, self.t_curt + 1.2)), (1300, a2, lin(t, self.t_sip, self.t_sip + 0.8))):
                U.icon_frame(c, cx, 460, 190, a, lit)
            U.icon_curtain(c, 620, 460, 1.0, a1, ease(lin(t, self.t_curt, self.t_curt + 1.6)))
            lvl = 1.0 - 0.3 * ease(lin(t, self.t_sip + 0.4, self.t_sip + 1.4))
            U.icon_mug(c, 1300, 470, 1.15, a2, lvl)
            text(c, "①", 430, 270, 54, BRASS, "serif", alpha=a1)
            text(c, "②", 1110, 270, 54, BRASS, "serif", alpha=a2)
            text(c, "通知を開く前に\nカーテンを端まで", 620, 745, 44, PAPER, "B", alpha=a1, spacing=10)
            text(c, "前夜に置いた\nマグカップの水", 1300, 745, 44, PAPER, "B", alpha=a2, spacing=10)
            U.arrow(c, 850, 460, 1070, 460, BRASS, 4, a2, 18, ease(lin(t, self.t_mug, self.t_mug + 0.8)))

        blend(ctx, room, panel, k_panel)


# ------------------------------------------------------------------ Part 3
class P03(Part):
    pid = "p03"
    head = "睡眠と画面時間をめぐる実態"
    key = "睡眠不足と長時間の画面利用が 朝を重くする"

    def setup(self):
        T = self.T
        self.t_cc = T("クリーブランドクリニック")
        self.t_40 = T("ほぼ四十パーセント")
        self.t_ni = T("またニール線")
        self.t_88 = T("1日平均で")
        self.t_ps = T("さらに心理学の専門書")
        self.t_6h = T("6時間未満")
        self.t_end = T("睡眠不足のまま")

    def key_span(self):
        return self.t_end - 0.2, self.t1 - 0.2

    def screen(self, t):
        if t < self.t_ni - 0.3:
            return 1, lin(t, self.t_cc - 0.6, self.t_cc + 0.2)
        if t < self.t_ps - 0.3:
            return 2, lin(t, self.t_ni - 0.3, self.t_ni + 0.4)
        return 3, lin(t, self.t_ps - 0.3, self.t_ps + 0.4)

    def facts(self, ctx, x, y, rows, a):
        for i, (lab, val) in enumerate(rows):
            yy = y + i * 112
            U.tag(ctx, lab, x, yy, a, TEAL, PAPER, 32)
            text(ctx, val, x + 150, yy, 46, PAPER, "B", "l", a)

    def body(self, ctx, t):
        U.panel_bg(ctx, 1.0)
        a0 = ease(lin(t, self.t0 + 0.1, self.t0 + 0.8))
        if t < self.t_cc - 0.6:
            text(ctx, "アメリカの研究機関・大学教材で整理された実態", 960, 540, 44, PAPER, "serif", alpha=a0 * (1 - lin(t, self.t_cc - 1.2, self.t_cc - 0.6)))
            return
        n, k = self.screen(t)
        a = ease(k)
        text(ctx, f"調査 {n} / 3", 140, 250, 30, BRASS, "B", "l", a)
        if n == 1:
            U.dial_ring(ctx, 560, 600, 210, 0.40, a, lin(t, self.t_40 - 0.2, self.t_40 + 1.2))
            text(ctx, "ほぼ\n40%", 560, 600, 76, PAPER, "serif", alpha=a * ease(lin(t, self.t_40, self.t_40 + 0.6)), spacing=4)
            text(ctx, "円全体＝成人", 560, 900, 30, MUTE, "M", alpha=a)
            self.facts(ctx, 960, 420, [("対象", "成人"), ("指標", "十分な睡眠を取るのに苦労"),
                                       ("値", "ほぼ40%")], a)
            text(ctx, "出典：クリーブランドクリニックが紹介する調査（引用）", 960, 790, 30, MUTE, "M", "l", a)
        elif n == 2:
            U.clock24(ctx, 560, 600, 200, 8.8, a, lin(t, self.t_88, self.t_88 + 1.6))
            text(ctx, "約\n8.8時間", 560, 600, 62, PAPER, "serif", alpha=a * ease(lin(t, self.t_88 + 0.4, self.t_88 + 1.0)), spacing=4)
            text(ctx, "円全体＝1日24時間", 560, 930, 30, MUTE, "M", alpha=a)
            self.facts(ctx, 960, 420, [("対象", "成人"), ("指標", "1日の平均画面時間"), ("値", "約8.8時間")], a)
            text(ctx, "出典：ニールセン等の調査をまとめた報告", 960, 790, 30, MUTE, "M", "l", a)
        else:
            # condition only: a night's sleep below 6 hours (no outcome magnitude is drawn)
            x0, x1, yb = 220, 860, 600
            for hh in range(0, 10):
                x = lerp(x0, x1, hh / 9)
                ctx.move_to(x, yb + 40); ctx.line_to(x, yb + 58); stroke(ctx, PAPER, 2, 0.8 * a)
                text(ctx, f"{hh}", x, yb + 84, 26, PAPER, "M", alpha=0.8 * a)
            text(ctx, "一晩の睡眠（時間）", (x0 + x1) / 2, yb + 132, 28, MUTE, "M", alpha=a)
            k6 = ease(lin(t, self.t_6h - 0.2, self.t_6h + 1.0))
            x6 = lerp(x0, x1, 6 / 9)
            rrect(ctx, x0, yb - 30, (x6 - x0) * k6, 60, 10); fill(ctx, BRASS, 0.85 * a)
            ctx.move_to(x6, yb - 70); ctx.line_to(x6, yb + 60); stroke(ctx, WARN, 4, a * k6)
            text(ctx, "6時間未満", x6, yb - 100, 38, PAPER, "B", alpha=a * k6)
            self.facts(ctx, 960, 420, [("条件", "一晩の睡眠が6時間未満"), ("指摘", "翌日の明晰な思考力に影響"),
                                       ("範囲", "影響の大きさは示さない")], a)
            text(ctx, "出典：心理学の専門書（1晩だけでも影響が出るとの指摘）", 960, 790, 30, MUTE, "M", "l", a)
        # carry-over: the end of the part dims the screen toward the takeaway line
        scrim(ctx, 0.35 * ease(lin(t, self.t_end - 0.2, self.t_end + 0.8)))
