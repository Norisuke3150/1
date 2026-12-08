"""Part 4 (morning light and the body clock) and Part 5 (half-awake brain, dehydration, notifications)."""
import math

import room5 as R
import ui5 as U
from common5 import (W, H, TEAL, PAPER, BRASS, INK, TEAL_D, TEAL_L, BRASS_D, MUTE, WARN, hexc, mix, clamp, lin, ease,
                     ease_out, fade, lerp, rrect, circle, fill, stroke, glow, text, text_size)
from scene5 import Part, state, walk_x, blend, dial30, step_tag, scrim

HUANG = [("①条件", "夜勤・交替勤務の女性看護師\n勤務中は明るい光、休憩時は暗さ"),
         ("②結果", "不眠や気分の落ち込みが軽減"),
         ("③当てはまる範囲", "人工光を使った交替勤務の研究\n朝の太陽光そのものの測定ではない\n光で体内時計を整える仕組みの裏付け")]
WATER = [("①条件", "若年男性8名の体温を\n28時間測定"),
         ("②結果", "体温は早朝に最も低く、起床後から\n日中へ上昇し、覚醒度と連動"),
         ("③当てはまる範囲", "小規模な測定で、朝型・夜型の\n個人差もある。基礎的な目安")]
VT = [("①条件", "体重の1〜2%程度の\n軽度な脱水"),
      ("②結果", "認知パフォーマンスが低下"),
      ("③当てはまる範囲", "睡眠中も水分は失われるため\n起床直後の水分補給がすすめられる\n低下の度合いは条件で異なる")]


def label_small(ctx, s, x, y, a, size=26):
    text(ctx, s, x, y, size, MUTE, "M", "l", a)


def temp_curve(ctx, x0, y0, w, h, a, k):
    """schematic body-temperature curve over a day (no values)."""
    if a <= 0:
        return
    rrect(ctx, x0, y0, w, h, 16); fill(ctx, hexc("#0B2522"), 0.85 * a)
    rrect(ctx, x0, y0, w, h, 16); stroke(ctx, BRASS, 1.6, a)
    U.schematic_tag(ctx, x0 + 24, y0 + 36, a)
    px0, px1, py0, py1 = x0 + 50, x0 + w - 40, y0 + 110, y0 + h - 90
    ctx.move_to(px0, py1); ctx.line_to(px1, py1); stroke(ctx, PAPER, 2, 0.7 * a)
    for lab, u in (("夜", 0.0), ("早朝", 0.3), ("日中", 0.75)):
        text(ctx, lab, lerp(px0, px1, u), py1 + 34, 30, PAPER, "B", alpha=0.85 * a)
    text(ctx, "体温", px0 - 10, py0 - 18, 30, PAPER, "B", "l", 0.85 * a)
    n = 60
    pts = []
    for i in range(n + 1):
        u = i / n
        v = 0.5 + 0.42 * math.cos(2 * math.pi * (u - 0.78))     # lowest near u≈0.28 (early morning)
        pts.append((lerp(px0, px1, u), lerp(py1 - 10, py0 + 10, v)))
    m = int(n * ease(k))
    if m >= 1:
        ctx.move_to(*pts[0])
        for p_ in pts[1:m + 1]:
            ctx.line_to(*p_)
        stroke(ctx, BRASS, 5, a)
    if k > 0.4:
        lo = min(pts, key=lambda p_: -p_[1])
        circle(ctx, lo[0], lo[1], 10); fill(ctx, WARN, a * lin(k, 0.4, 0.6))
        text(ctx, "最低", lo[0], lo[1] + 40, 28, PAPER, "B", alpha=a * lin(k, 0.4, 0.6))


class P04(Part):
    pid = "p04"
    head = "網膜からの光が「脳の時計」を朝に合わせる"
    key = "朝の光が視交叉上核に届き 体温と覚醒が立ち上がる"

    def setup(self):
        T = self.T
        self.t_key1 = T("一つ目の鍵は")
        self.t_scn = T("思考差上角")
        self.t_ret = T("網膜の神経細胞")
        self.t_sync = T("内部の時計が外の朝と同期")
        self.t_h0 = T("例えば二千十三年")
        self.t_h2 = T("不眠や気分の落ち込みが")
        self.t_w0 = T("また若年男性八名")
        self.t_w2 = T("体温は早朝に")
        self.t_w3 = T("覚精度の高さと連動")
        self.t_tsu = T("つまり暗い部屋で")
        self.t_win = T("窓辺で外の光を浴びる")

    def key_span(self):
        return self.t_tsu + 0.2, self.t1 - 0.2

    def room(self, ctx, t):
        k = ease(lin(t, self.t_win - 0.6, self.t_win + 1.6))
        edge = R.curtain_left_edge(k)
        st = state(light=lerp(0.2, 0.85, k), dawn=lerp(0.3, 1.0, k), curtain=k, duvet="off", mug_fill="empty",
                   person=dict(mode="stand", x=1120, face="r", hand_r=(edge + 4, 420), eyes="open", mood=1 if k > 0.6 else 0))
        R.draw_room(ctx, st, t, R.cam_lerp((1.15, 1080, 520), (1.0, 960, 540), lin(t, self.t_tsu, self.t_tsu + 3)))

    def panel(self, ctx, t):
        U.panel_bg(ctx, 1.0)
        if t < self.t_h0 - 0.4:
            a = 1.0
            U.icon_eye_brain(ctx, a, lin(t, self.t_key1, self.t_key1 + 1.2), lin(t, self.t_ret, self.t_ret + 1.6),
                             lin(t, self.t_scn - 0.2, self.t_scn + 0.8), lin(t, self.t_sync - 0.3, self.t_sync + 1.4), t)
            U.schematic_tag(ctx, 72, 236, ease(lin(t, self.t_key1, self.t_key1 + 0.6)))
            return
        a = ease(lin(t, self.t_h0 - 0.4, self.t_h0 + 0.3))
        if t < self.t_w0 - 0.3:
            k = [lin(t, self.t_h0, self.t_h0 + 0.6), lin(t, self.t_h2, self.t_h2 + 0.6), lin(t, self.t_h2 + 3.2, self.t_h2 + 3.8)]
            U.research_card(ctx, 80, 196, 1160, "Huang et al.（2013）", HUANG, k, a, row_h=[170, 120, 230],
                            src="原典条件にもとづく整理")
            # what differs from the everyday scene
            ka = a * ease(lin(t, self.t_h2 + 3.4, self.t_h2 + 4.2))
            x0, y0 = 1300, 330
            rrect(ctx, x0, y0, 540, 430, 18); fill(ctx, hexc("#0B2522"), 0.9 * ka)
            rrect(ctx, x0, y0, 540, 430, 18); stroke(ctx, BRASS, 1.6, ka)
            text(ctx, "研究と日常の違い", x0 + 270, y0 + 52, 36, BRASS, "serif", alpha=ka)
            for i, (lab, v1, v2) in enumerate((("光源", "人工の明るい光", "窓からの太陽光"), ("時間帯", "夜勤の勤務中", "起床直後の朝"))):
                yy = y0 + 140 + i * 140
                text(ctx, lab, x0 + 36, yy, 30, MUTE, "B", "l", ka)
                text(ctx, "研究：" + v1, x0 + 36, yy + 44, 32, PAPER, "B", "l", ka)
                text(ctx, "日常：" + v2, x0 + 36, yy + 88, 32, BRASS, "B", "l", ka)
        else:
            a = ease(lin(t, self.t_w0 - 0.3, self.t_w0 + 0.3))
            k = [lin(t, self.t_w0, self.t_w0 + 0.6), lin(t, self.t_w2, self.t_w2 + 0.6), lin(t, self.t_w3 + 1.0, self.t_w3 + 1.6)]
            U.research_card(ctx, 80, 196, 1160, "Waterhouse et al.（2012）", WATER, k, a, row_h=[170, 170, 170],
                            src="原典条件にもとづく整理")
            temp_curve(ctx, 1290, 300, 570, 470, a * ease(lin(t, self.t_w2 - 0.4, self.t_w2 + 0.2)), lin(t, self.t_w2, self.t_w2 + 3.0))

    def body(self, ctx, t):
        blend(ctx, lambda c: self.panel(c, t), lambda c: self.room(c, t), lin(t, self.t_tsu - 0.3, self.t_tsu + 0.6))


class P05(Part):
    pid = "p05"
    head = "立ち上がりかけの脳に 水分不足と通知が重なる"
    key = "軽い脱水と朝の通知が 脳の判断力を削ってしまう"

    def setup(self):
        T = self.T
        self.t_zen = T("前頭前夜の働き")
        self.t_sweat = T("さらに眠っている間に")
        self.t_vt = T("バージニア工科大学")
        self.t_12 = T("1から2パーセント")
        self.t_cog = T("認知パフォーマンスが損なわれる")
        self.t_noti = T("その立ち上がりかけの脳へ")
        self.t_q = T("見るか見ないか")
        self.t_en = T("朝から脳のエネルギー")
        self.t_back = T("冒頭の布団の中で")
        self.t_steal = T("画面の刺激に主導権")
        self.p4 = P04()

    def key_span(self):
        return self.t_en, self.t1 - 0.2

    def recall(self, ctx, t):
        st = state(light=0.08, dawn=0.15, phone="hand", phone_glow=0.9 + 0.1 * math.sin(t * 14),
                   person=dict(mode="bed", sit=0.0, hand_r=(300, 540), hold="phone", eyes="open", face="l"))
        R.draw_room(ctx, st, t, R.cam_lerp((1.0, 960, 540), (1.5, 420, 560), lin(t, self.t_back, self.t_back + 4)))
        dial30(ctx, 1500, 420, 120, 30, 1.0, 1.0)

    def panel(self, ctx, t):
        U.panel_bg(ctx, 1.0)
        if t < self.t_vt - 0.3:
            a = ease(lin(t, self.t0 + 0.4, self.t0 + 1.2))
            v = 0.1 + 0.32 * ease(lin(t, self.t0 + 1.0, self.t_zen + 2.0))
            U.meter(ctx, 600, 650, 300, v, a, "眠り", "目覚めきった状態")
            text(ctx, "前頭前野のはたらき", 600, 290, 44, PAPER, "serif", alpha=a)
            text(ctx, "立ち上がり途中", 600, 760, 40, BRASS, "B", alpha=a * ease(lin(t, self.t_zen, self.t_zen + 0.8)))
            U.schematic_tag(ctx, 72, 236, a)
            # water lost during sleep (schematic)
            k = ease(lin(t, self.t_sweat - 0.2, self.t_sweat + 0.6))
            if k > 0:
                cx, cy = 1380, 590
                lvl = 1.0 - 0.35 * ease(lin(t, self.t_sweat, self.t_sweat + 4))
                ctx.move_to(cx, cy - 210); ctx.curve_to(cx + 40, cy - 120, cx + 150, cy - 20, cx + 150, cy + 70)
                ctx.curve_to(cx + 150, cy + 160, cx + 80, cy + 220, cx, cy + 220)
                ctx.curve_to(cx - 80, cy + 220, cx - 150, cy + 160, cx - 150, cy + 70)
                ctx.curve_to(cx - 150, cy - 20, cx - 40, cy - 120, cx, cy - 210); ctx.close_path()
                ctx.save(); ctx.clip_preserve(); ctx.new_path()
                yl = lerp(cy + 220, cy - 150, lvl)
                ctx.rectangle(cx - 160, yl, 320, cy + 230 - yl); fill(ctx, hexc("#7FC1DA"), 0.8 * k)
                ctx.restore()
                ctx.move_to(cx, cy - 210); ctx.curve_to(cx + 40, cy - 120, cx + 150, cy - 20, cx + 150, cy + 70)
                ctx.curve_to(cx + 150, cy + 160, cx + 80, cy + 220, cx, cy + 220)
                ctx.curve_to(cx - 80, cy + 220, cx - 150, cy + 160, cx - 150, cy + 70)
                ctx.curve_to(cx - 150, cy - 20, cx - 40, cy - 120, cx, cy - 210); ctx.close_path()
                stroke(ctx, PAPER, 3, k)
                text(ctx, "睡眠中も呼吸や汗で\n水分がゆるやかに減る", cx, cy + 300, 36, PAPER, "B", alpha=k, spacing=8)
            return
        if t < self.t_noti - 0.3:
            a = ease(lin(t, self.t_vt - 0.3, self.t_vt + 0.3))
            k = [lin(t, self.t_vt + 0.3, self.t_vt + 0.9), lin(t, self.t_cog - 0.2, self.t_cog + 0.5),
                 lin(t, self.t_cog + 2.2, self.t_cog + 2.8)]
            U.research_card(ctx, 330, 196, 1260, "バージニア工科大学の研究", VT, k, a, row_h=[170, 120, 230],
                            src="原典条件にもとづく整理")
            return
        # notifications pile onto the half-awake brain
        a = ease(lin(t, self.t_noti - 0.3, self.t_noti + 0.4))
        U.icon_phone(ctx, 520, 600, 2.4, a)
        chips = [("見る？ 見ない？", 0.0), ("返信する？", 0.9), ("後回しにする？", 1.8), ("予定の変更", 2.6), ("新着ニュース", 3.3),
                 ("短い動画", 3.9)]
        tq = self.t_q - 0.6
        for i, (s, d) in enumerate(chips):
            k = ease_out(lin(t, tq + d, tq + d + 0.5))
            if k <= 0:
                continue
            x = lerp(520, 760 + (i % 2) * 330, k); y = lerp(600, 300 + i * 92, k)
            U.tag(ctx, s, x, y, a * k, hexc("#E9E1CF"), INK, 34)
        v = 0.55 - 0.42 * ease(lin(t, self.t_en - 0.5, self.t_en + 2.5))
        U.meter(ctx, 1560, 720, 230, v, a, "少ない", "多い", mix(BRASS, WARN, lin(t, self.t_en, self.t_en + 2)))
        text(ctx, "判断の余力", 1560, 420, 42, PAPER, "serif", alpha=a)
        U.schematic_tag(ctx, 1560, 860, a, anchor="c")

    def body(self, ctx, t):
        k_in = lin(t, self.t0 - 0.2, self.t0 + 0.7)
        k_out = lin(t, self.t_back - 0.4, self.t_back + 0.5)
        if k_in < 1:
            blend(ctx, lambda c: self.p4.room(c, t), lambda c: self.panel(c, t), k_in)
        else:
            blend(ctx, lambda c: self.panel(c, t), lambda c: self.recall(c, t), k_out)
