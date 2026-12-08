"""Part 7 (the first 30 minutes: light → water → a 2-minute move), Part 8 (the night before), Part 9 (snags)."""
import math

import room5 as R
import ui5 as U
from common5 import (W, H, TEAL, PAPER, BRASS, INK, TEAL_D, TEAL_L, BRASS_D, MUTE, WARN, hexc, mix, clamp, lin, ease,
                     ease_out, fade, lerp, rrect, circle, fill, stroke, poly, glow, text, text_size)
from scene5 import Part, state, walk_x, blend, step_tag, scrim


def drink(st, p, t, t_reach, t_sip, t_down, level0=1.0):
    """standing at the table (x≈1556): reach the mug, one sip, put it back. Mutates st / p."""
    k = ease(lin(t, t_reach, t_sip - 0.1))
    kd = ease(lin(t, t_sip - 0.1, t_sip + 0.7))
    kb = ease(lin(t, t_down - 0.4, t_down + 0.5))
    if t < t_reach:
        return
    if kb >= 1:
        st["mug"] = "table"; st["mug_level"] = level0 - 0.25
        u = lin(t, t_down + 0.5, t_down + 1.2)
        p["hand_r"] = (lerp(1606, 1590, u), lerp(640, 700, u))
    elif t < t_sip - 0.1:
        st["mug"] = "table" if k < 0.45 else "hand"
        p["hand_r"] = (lerp(1570, 1618, k), lerp(700, 640, k))
        st["mug_level"] = level0
    else:
        st["mug"] = "hand"
        hx = lerp(1618, 1636, kd) if kb <= 0 else lerp(1636, 1618, kb)
        hy = lerp(640, 566, kd) if kb <= 0 else lerp(566, 662, kb)
        p["hand_r"] = (hx, hy)
        st["mug_tilt"] = -0.7 * kd * (1 - kb)
        st["mug_level"] = level0 - 0.25 * ease(lin(t, t_sip + 0.7, t_sip + 1.6))
        p["eyes"] = "closed" if (kd > 0.9 and kb < 0.2) else "open"


# ------------------------------------------------------------------ Part 7
class P07(Part):
    pid = "p07"
    head = "光・水分・二分以内の動きで脳を起こす"
    key = "水分を補ってから 小さな動きと温かい一杯へ繋ぐ"

    def setup(self):
        T = self.T
        self.t_light = T("まずは窓辺で光")
        self.t_water = T("続いてマグカップ1杯の水")
        self.t_move = T("その後で取り入れたいのが")
        self.t_2m = T("2分以内")
        self.t_ex1 = T("例えば歯を磨いた後")
        self.t_ex2 = T("あるいはお湯を沸かして")
        self.t_caf = T("なお眠気ざましに")
        self.t_ad = T("カフェインは")
        self.t_hyd = T("まずは水で体を潤した後に")
        self.t_warm = T("温かい飲み物を注いで")

    def key_span(self):
        return self.t_hyd, self.t1 - 0.2

    def body(self, ctx, t):
        U.panel_bg(ctx, 1.0)
        a0 = ease(lin(t, self.t0 + 0.2, self.t0 + 1.0))
        # the 0–30 minute scale (order, not clock times)
        x0, x1, yl = 200, 1720, 600
        U.tick_rule(ctx, x0, x1, yl, a0, lin(t, self.t0 + 0.3, self.t0 + 2.0), PAPER)
        text(ctx, "起床", x0, yl + 40, 30, PAPER, "B", alpha=a0)
        text(ctx, "30分", x1, yl + 40, 30, PAPER, "B", alpha=a0)
        text(ctx, "順番の目安（時刻は決めない）", (x0 + x1) / 2, yl + 40, 28, MUTE, "M", alpha=a0)
        stations = [(420, self.t_light, "① 窓辺で光"), (860, self.t_water, "② マグカップの水"), (1320, self.t_move, "③ 2分以内の動き")]
        for i, (cx, ta, lab) in enumerate(stations):
            a = ease(lin(t, ta - 0.3, ta + 0.5))
            if a <= 0:
                continue
            U.icon_frame(ctx, cx, 380, 128, a, lin(t, ta, ta + 1.0))
            if i == 0:
                U.icon_curtain(ctx, cx, 380, 0.78, a, ease(lin(t, ta, ta + 1.4)))
            elif i == 1:
                warm = t >= self.t_warm + 0.3
                lvl = 0.8 if not warm else 0.8 * ease(lin(t, self.t_warm + 0.3, self.t_warm + 1.3))
                if not warm:
                    lvl = 0.8 - 0.25 * ease(lin(t, self.t_water + 1.6, self.t_water + 2.6))
                U.icon_mug(ctx, cx + 8, 390, 0.95, a, lvl, warm, ease(lin(t, self.t_warm + 0.8, self.t_warm + 1.8)), t)
            else:
                kind = "squat" if t < self.t_ex2 else "stretch"
                U.icon_person_move(ctx, cx, 380, 1.05, a, t, kind)
            ctx.move_to(cx, 508); ctx.line_to(cx, yl); stroke(ctx, BRASS, 2, a)
            circle(ctx, cx, yl, 9); fill(ctx, BRASS, a)
            text(ctx, lab, cx, 545, 38, PAPER, "B", alpha=a)
        U.tag(ctx, "2分以内", 1500, 270, ease(lin(t, self.t_2m - 0.2, self.t_2m + 0.4)) * fade(t, self.t_2m - 0.2, self.t1 + 1), BRASS, INK, 34)
        # examples for ③ (one box), then the caffeine note takes the same place
        ae = fade(t, self.t_ex1 - 0.3, self.t_caf - 0.2, 0.4)
        if ae > 0:
            rrect(ctx, 960, 700, 820, 150, 18); fill(ctx, hexc("#0B2522"), 0.9 * ae)
            rrect(ctx, 960, 700, 820, 150, 18); stroke(ctx, BRASS, 1.5, ae)
            text(ctx, "歯みがきの後に\nスクワット10回", 1160, 775, 36, PAPER, "B", alpha=ae, spacing=6)
            text(ctx, "お湯を沸かす間に\n背中を伸ばす", 1580, 775, 36, PAPER, "B",
                 alpha=ae * ease(lin(t, self.t_ex2 - 0.2, self.t_ex2 + 0.4)), spacing=6)
        ac = fade(t, self.t_caf - 0.2, self.t1 + 1, 0.4)
        if ac > 0:
            rrect(ctx, 960, 690, 860, 170, 18); fill(ctx, hexc("#0B2522"), 0.9 * ac)
            rrect(ctx, 960, 690, 860, 170, 18); stroke(ctx, MUTE, 1.5, ac)
            text(ctx, "注　カフェインは、眠気を促すアデノシンの\n受容体をブロックして覚醒を助けるとされる", 990, 755, 32, PAPER, "M", "l",
                 ac * ease(lin(t, self.t_ad - 0.3, self.t_ad + 0.4)), spacing=8)
            text(ctx, "Porkka-Heiskanen（2011）の解説より", 990, 830, 26, MUTE, "M", "l", ac * ease(lin(t, self.t_ad, self.t_ad + 0.6)))
        # warm cup after the water: a dashed return arc to the same mug
        kw = ease(lin(t, self.t_warm - 0.2, self.t_warm + 0.8))
        if kw > 0:
            ctx.set_dash([10, 10])
            ctx.move_to(1320, 250); ctx.curve_to(1200, 150, 980, 150, 900, 240); stroke(ctx, BRASS, 3, kw)
            ctx.set_dash([])
            text(ctx, "あとで温かい一杯", 1110, 160, 32, BRASS, "B", alpha=kw)
        if t < self.t_light - 0.3:
            text(ctx, "最初の三十分の順番", 960, 380, 52, PAPER, "serif", alpha=a0 * (1 - lin(t, self.t_light - 0.8, self.t_light - 0.3)))


# ------------------------------------------------------------------ Part 8
def washbasin(ctx, t, a, k_brush, k_sense):
    """fine-line stick figure at a washbasin; attention on the touch of the brush."""
    if a <= 0:
        return
    # mirror + basin
    rrect(ctx, 820, 250, 420, 260, 20); stroke(ctx, PAPER, 3, 0.7 * a)
    ctx.save(); ctx.translate(1030, 640); ctx.scale(1, 0.35); circle(ctx, 0, 0, 230); ctx.restore(); stroke(ctx, PAPER, 3, a)
    ctx.move_to(800, 640); ctx.line_to(820, 840); ctx.line_to(1240, 840); ctx.line_to(1260, 640); stroke(ctx, PAPER, 3, a)
    ctx.move_to(1030, 590); ctx.line_to(1030, 540); ctx.line_to(1090, 540); stroke(ctx, BRASS, 5, a)
    # figure
    hx, hy = 660, 420
    circle(ctx, hx, hy, 44); stroke(ctx, PAPER, 4, a)
    poly(ctx, [(hx, hy + 44), (hx, hy + 250)]); stroke(ctx, PAPER, 4, a)
    poly(ctx, [(hx, hy + 250), (hx - 40, hy + 430)]); stroke(ctx, PAPER, 4, a)
    poly(ctx, [(hx, hy + 250), (hx + 40, hy + 430)]); stroke(ctx, PAPER, 4, a)
    poly(ctx, [(hx, hy + 90), (hx - 50, hy + 190)]); stroke(ctx, PAPER, 4, a)
    # brushing arm: slow strokes
    wob = 10 * math.sin(t * 5) * k_brush
    hand = (hx + 60, hy + 18 + wob)
    poly(ctx, [(hx, hy + 90), (hx + 70, hy + 120), hand]); stroke(ctx, PAPER, 4, a)
    ctx.move_to(hand[0], hand[1]); ctx.line_to(hx + 30, hy + 14 + wob); stroke(ctx, BRASS, 6, a * k_brush)
    if k_sense > 0:
        for i in range(3):
            r = 30 + ((t * 30 + i * 26) % 80)
            ctx.arc(hand[0], hand[1], r, 0, 2 * math.pi); stroke(ctx, BRASS, 2, a * k_sense * (1 - (r - 30) / 80))
        text(ctx, "いま手に触れている感覚へ", 660, 950 - 70, 40, BRASS, "B", alpha=a * k_sense)


class P08(Part):
    pid = "p08"
    head = "前夜のひと手間で 朝の迷いを消す"
    key = "前夜に定位置を決めておけば 朝は迷わず動ける"

    def setup(self):
        T = self.T
        self.t_brain = T("置き抜けの脳は")
        self.t_biz = T("ビジネスや時間管理")
        self.t_cloth = T("翌朝に着る服")
        self.t_stu = T("また学生向けの")
        self.t_brush = T("歯磨きや洗顔")
        self.t_mug = T("前夜のうちにマグカップを")
        self.t_bundle = T("着替えをひとまとめ")
        self.t_morn = T("朝の三十分は驚くほど")

    def key_span(self):
        return self.t_mug + 0.3, self.t1 - 0.2

    def search_room(self, ctx, t):
        st = state(light=0.32, dawn=0.45, duvet="off", mug="none",
                   person=dict(mode="stand", x=1640, face="r" if math.sin(t * 1.4) > 0 else "l", eyes="open", mood=-1))
        R.draw_room(ctx, st, t, R.CAM_FULL)
        a = ease(lin(t, self.t_brain, self.t_brain + 0.6))
        U.tag(ctx, "どの服を着る？", 1320, 330, a, hexc("#E9E1CF"), INK, 36)
        U.tag(ctx, "マグカップはどこ？", 1240, 420, a * ease(lin(t, self.t_brain + 1.2, self.t_brain + 1.8)), hexc("#E9E1CF"), INK, 36)

    def night_room(self, ctx, t):
        km = ease(lin(t, self.t_morn - 0.3, self.t_morn + 1.6))
        st = state(light=lerp(0.25, 0.55, km), dawn=lerp(0.0, 0.8, km), night=1 - km, ceiling=0.75 * (1 - km), duvet="off",
                   clothes=ease(lin(t, self.t_cloth, self.t_cloth + 0.8)), mug="none")
        if t >= self.t_mug - 0.6:
            # placing the mug on its fixed spot
            k = ease(lin(t, self.t_mug - 0.2, self.t_mug + 1.0))
            st["mug"] = "hand" if k < 1 else "table"
            p = dict(mode="stand", x=1556, face="r", eyes="open", mood=1)
            p["hand_r"] = (lerp(1580, 1618, k), lerp(600, 662, k)) if k < 1 else (lerp(1618, 1580, lin(t, self.t_mug + 1.0, self.t_mug + 1.6)), lerp(662, 700, lin(t, self.t_mug + 1.0, self.t_mug + 1.6)))
            st["person"] = p if km < 0.5 else None
        R.draw_room(ctx, st, t, R.CAM_FULL)
        if t >= self.t_mug:
            U.ring_mark(ctx, 1610, 655, 62, lin(t, self.t_mug + 1.0, self.t_mug + 1.6), BRASS, 1 - km)
            text(ctx, "定位置", 1700, 610, 34, BRASS, "B", alpha=ease(lin(t, self.t_mug + 1.2, self.t_mug + 1.8)) * (1 - km))
        if t >= self.t_bundle:
            U.ring_mark(ctx, 1852, 700, 74, lin(t, self.t_bundle, self.t_bundle + 0.6), BRASS, 1 - km)
            text(ctx, "ひとまとめ", 1800, 590, 34, BRASS, "B", "r", ease(lin(t, self.t_bundle + 0.2, self.t_bundle + 0.8)) * (1 - km))
        step_tag(ctx, "出典の種類：ビジネス・時間管理のテキスト", 72, 168, fade(t, self.t_biz, self.t_stu - 0.3, 0.4), 32)

    def wash_panel(self, ctx, t):
        U.panel_bg(ctx, 1.0)
        a = ease(lin(t, self.t_stu - 0.3, self.t_stu + 0.4))
        washbasin(ctx, t, a, ease(lin(t, self.t_brush - 0.3, self.t_brush + 0.4)), ease(lin(t, self.t_brush + 1.5, self.t_brush + 2.3)))
        step_tag(ctx, "出典の種類：学生向けの実践ガイド", 72, 168, a, 32)
        text(ctx, "急がず、ゆっくり", 1400, 760, 40, PAPER, "B", "l", a * ease(lin(t, self.t_brush + 3.0, self.t_brush + 3.6)))

    def body(self, ctx, t):
        if t < self.t_biz + 0.3:
            blend(ctx, lambda c: self.search_room(c, t), lambda c: self.night_room(c, t), lin(t, self.t_biz - 0.4, self.t_biz + 0.3))
        elif t < self.t_mug + 0.3:
            k = max(lin(t, self.t_stu - 0.4, self.t_stu + 0.3) * (t < self.t_mug - 1), 1 - lin(t, self.t_mug - 0.7, self.t_mug + 0.1) if t >= self.t_mug - 1 else 0)
            if t < self.t_stu - 0.4:
                self.night_room(ctx, t)
            else:
                blend(ctx, lambda c: self.night_room(c, t), lambda c: self.wash_panel(c, t), k)
        else:
            self.night_room(ctx, t)


# ------------------------------------------------------------------ Part 9
class P09(Part):
    pid = "p09"
    head = "スヌーズ連打と暗い朝への備え"
    key = "暗い朝は部屋の明かりを使い 最低ラインで繋ぐ"

    def setup(self):
        T = self.T
        self.t_s1 = T("一つ目のつまずき")
        self.t_lie = T("ベッドに横になったまま")
        self.t_move = T("一度立ち上がらなければ")
        self.t_s2 = T("二つ目のつまずき")
        self.t_psy = T("心理学の教科書でも")
        self.t_ceil = T("暗い朝はまず部屋の天井の照明")
        self.t_face = T("顔を洗って水を一杯")
        self.t_s3 = T("どうしても起きられない日は")
        self.t_10 = T("カーテンの端を10センチ")
        self.t_sip = T("水を一口飲むを最低ライン")
        self.t_self = T("自分を責めずに")
        self.snoozes = [self.t_s1 + 1.2, self.t_s1 + 3.6, self.t_lie + 0.4]
        self.sfx = [("beep_stop", s + 0.25) for s in self.snoozes]

    def key_span(self):
        return self.t_self - 0.2, self.t1 - 0.2

    def snooze_room(self, ctx, t):
        st = state(light=0.14, dawn=0.24, phone="pillow")
        p = dict(mode="bed", sit=0.0, face="l", eyes="closed")
        n = sum(1 for s in self.snoozes if t >= s + 0.25)
        ringing = any(s - 1.0 <= t < s + 0.25 for s in self.snoozes)
        k = max([fade(t, s - 0.5, s + 0.6, 0.25) for s in self.snoozes] + [0])
        p["hand_r"] = (lerp(430, 326, k), lerp(620, 600, k))
        if ringing:
            st["phone_glow"] = 0.6 + 0.4 * (math.sin(t * 9) > 0)
        if t >= self.t_move:
            km = ease(lin(t, self.t_move + 0.4, self.t_move + 1.8))
            p["hand_r"] = None
            if km >= 1:
                st["phone"] = "sill"
            else:
                st["phone"] = None
                x = lerp(318, 1118, km); y = lerp(592, 586, km) - 260 * math.sin(math.pi * km)
                st["extra"] = lambda c, s_, tt, x=x, y=y, km=km: R.draw_phone(c, x, y, 1.0, 0.0, km > 0.5, lerp(-1.45, -1.5708, km))
        st["person"] = p
        R.draw_room(ctx, st, t, R.CAM_FULL)
        if n:
            step_tag(ctx, f"スヌーズ ×{n}", 72, 168, fade(t, self.snoozes[0], self.t_move, 0.3), 36)
        a = fade(t, self.t_move + 0.2, self.t_s2 - 0.2, 0.3)
        step_tag(ctx, "① 立たないと止められない位置へ", 72, 168, a, 36)
        U.ring_mark(ctx, 1118, 584, 46, lin(t, self.t_move + 1.8, self.t_move + 2.4), BRASS, a)

    def dark_room(self, ctx, t):
        kc = ease(lin(t, self.t_ceil + 0.3, self.t_ceil + 1.3))
        st = state(light=lerp(0.22, 0.8, kc), dawn=0.35, cloudy=1.0, curtain=1.0, ceiling=kc, duvet="off", phone="sill")
        x, wp = walk_x(t, self.t_face, self.t_face + 1.2, 1200, 1556)
        p = dict(mode="stand", x=x, walk=wp, face="r" if t >= self.t_face else "l", eyes="open", mood=0 if kc < 0.5 else 1)
        drink(st, p, t, self.t_face + 1.2, self.t_face + 1.9, self.t_face + 3.4)
        st["person"] = p
        R.draw_room(ctx, st, t, R.CAM_FULL)
        step_tag(ctx, "② 光が弱い朝", 72, 168, fade(t, self.t_s2, self.t_ceil, 0.3), 36)
        step_tag(ctx, "出典の種類：心理学の教科書（室内の明るい照明で補う）", 72, 250, fade(t, self.t_psy, self.t_s3 - 0.2, 0.3), 30)
        step_tag(ctx, "② 天井の照明をしっかりつける", 72, 168, fade(t, self.t_ceil, self.t_s3 - 0.2, 0.3), 36)

    def minimum_room(self, ctx, t):
        ko = ease(lin(t, self.t_10 + 0.2, self.t_10 + 1.2)) * 0.075
        st = state(light=0.22 + 0.6 * ko, dawn=0.6, curtain=ko, duvet="off", phone="sill")
        edge = R.curtain_left_edge(ko)
        if t < self.t_10 + 1.6:
            p = dict(mode="stand", x=edge - 72, face="r", eyes="sleepy")
            kh = ease(lin(t, self.t_10 - 0.6, self.t_10 + 0.1))
            p["hand_r"] = (lerp(edge - 50, edge + 6, kh), lerp(700, 548, kh))
        else:
            x, wp = walk_x(t, self.t_10 + 1.6, self.t_sip + 0.2, R.curtain_left_edge(0.075) - 72, 1556)
            p = dict(mode="stand", x=x, walk=wp, face="r", eyes="sleepy")
            drink(st, p, t, self.t_sip + 0.2, self.t_sip + 0.9, self.t_sip + 2.4)
        st["person"] = p
        cam = R.cam_path(t, [(self.t_s3 + 0.4, self.t_10 - 0.3, (1.8, 1010, 470)), (self.t_10 + 1.5, self.t_sip + 0.4, (1.7, 1560, 600)),
                             (self.t_self, self.t_self + 1.5, R.CAM_FULL)])
        R.draw_room(ctx, st, t, cam)
        # the 10 cm opening, measured on screen
        a = fade(t, self.t_10 + 0.6, self.t_10 + 2.0, 0.3)
        if a > 0:
            z, cx, cy = cam
            sx0 = (R.WIN["x0"] - cx) * z + W / 2; sx1 = (edge - cx) * z + W / 2; sy = (300 - cy) * z + H / 2
            ctx.move_to(sx0, sy); ctx.line_to(sx1, sy); stroke(ctx, BRASS, 4, a)
            for xx in (sx0, sx1):
                ctx.move_to(xx, sy - 16); ctx.line_to(xx, sy + 16); stroke(ctx, BRASS, 4, a)
            text(ctx, "10cm", (sx0 + sx1) / 2, sy - 40, 40, PAPER, "B", alpha=a)
        step_tag(ctx, "③ 最低ライン：カーテン10cm＋水一口", 72, 168, fade(t, self.t_10 - 0.3, self.t_self + 2.5, 0.3), 36)

    def body(self, ctx, t):
        if t < self.t_s2 + 0.4:
            blend(ctx, lambda c: self.snooze_room(c, t), lambda c: self.dark_room(c, t), lin(t, self.t_s2 - 0.4, self.t_s2 + 0.4))
        else:
            blend(ctx, lambda c: self.dark_room(c, t), lambda c: self.minimum_room(c, t), lin(t, self.t_s3 - 0.4, self.t_s3 + 0.4))
