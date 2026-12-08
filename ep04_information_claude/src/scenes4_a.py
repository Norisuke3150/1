"""S01 (hook: same four items, one stamp), S02 (who sits where), S05 (Akira: 'where is the source?'), S06 (System 1/2 diagram)."""
from base4 import *

HC_AKIRA = (1.9, 772, 600, 700, 520)          # Akira + desk + counterpart on the right
CP_AKIRA = dict(x=1600, y=880, s=1.45)
ACC = {"ryo": "丸眼鏡", "akira": "白い鉢巻", "miho": "黄色の髪留め", "takuya": "緑色の帽子"}


# --------------------------------------------------------------------------------------------------- S01
class S01(Scene):
    sid = "S01"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_same = [T("同じ日の朝"), T("同じ画面に"), T("まったく同じ一本")]
        self.t_four = T("いま、画面に")
        self.t_items = [T("「この習慣だけで"), T("一台のタブレット"), T("白いノートと鉛筆"), T("相手に記事を渡す")]
        self.t_ding = T("画面に通知音") + 0.6
        self.t_one = T("左から二番目の席")
        self.t_grab = T("慌てて赤い共有") + 0.3
        self.t_press = T("ポンと赤い印") + 0.2
        self.t_push = T("ぐっと差し出した")
        self.t_say = T("「これ、すごい")
        self.t_react = T("そう言われた相手は")
        self.t_pull = T("眉をひそめて")
        self.sfx += [(self.t_items[0] + 0.1, "paper", -6), (self.t_items[1] + 0.1, "card", -6), (self.t_items[2] + 0.1, "page", -8),
                     (self.t_items[3] + 0.6, "clink", -9), (self.t_ding, "ding", -4), (self.t_grab + 0.2, "tighten", -8),
                     (self.t_press, "stamp", -2), (self.t_push + 0.2, "whoosh", -8), (self.t_pull + 0.3, "question", -9)]

    def state(self, t):
        st = blank_state()
        for c in ORDER:
            for key, t0 in zip(("flyer", "tablet", "note", "stamp"), self.t_items):
                st[c][key] = ease_out(lin(t, t0, t0 + 0.4))
            st[c]["glow"] = pulse(t, self.t_ding - 0.1, self.t_ding + 2.2) if t < self.t_grab else 0.0
            st[c]["mode"] = "article" if self.t_ding < t < self.t_ding + 2.2 else "off"
        a = st["akira"]
        g = ease(lin(t, self.t_grab, self.t_grab + 0.5))           # lift
        pr = ease(lin(t, self.t_grab + 0.5, self.t_press - 0.1))    # move over the flyer
        a["stamp_pos"] = pr
        a["stamp_lift"] = 34 * g * (1 - ease(lin(t, self.t_press - 0.12, self.t_press))) + 30 * ease(lin(t, self.t_press + 0.15, self.t_press + 0.5))
        if t > self.t_press + 0.5:
            back = ease(lin(t, self.t_press + 0.5, self.t_push - 0.2))
            a["stamp_pos"] = 1 - back
            a["stamp_lift"] = 30 * (1 - back)
        a["mark"] = lin(t, self.t_press, self.t_press + 0.25)
        a["push"] = ease(lin(t, self.t_push, self.t_push + 0.5))
        return st

    def cam(self, t):
        return cam_path(t, [(self.t_grab - 0.6, self.t_grab + 0.9, HC_AKIRA)])

    def frame(self, ctx, t):
        E = self.E
        st = self.state(t)
        poses = poses_default()
        for i, c in enumerate(ORDER):
            p = poses[c]; p["bob"] = idle(t, c)
            if self.t_ding < t:
                p["look"] = (0, 6)
            if c != "akira" and self.t_ding + 0.4 < t < self.t_grab:
                p["hl"] = (-20, -26)          # reaching toward the tablet, still reading
        a = poses["akira"]
        if t > self.t_grab - 0.2:
            a["expr"] = "determined"; a["look"] = (2, 6)
            k = ease(lin(t, self.t_grab - 0.2, self.t_grab + 0.2))
            sa = st["akira"]
            if t < self.t_push:
                sx, sy = stamp_xy(0, sa)
                a["hl"] = lerp2(REST["l"], (sx - 2, sy - DESK_Y - sa["stamp_lift"] - 62), k)
            else:
                kp = ease(lin(t, self.t_push, self.t_push + 0.5))
                a["hl"] = lerp2((-184, -54), (-60, 40), kp); a["hr"] = lerp2(REST["r"], (196, 44), kp)
                a["lean"] = -0.6 * kp; a["look"] = (6, 2)
        cam = self.cam(t)
        zoom = lin(cam[0], 1.0, 1.9)
        cp = None
        if zoom > 0.5:
            pull = ease(lin(t, self.t_pull, self.t_pull + 0.8))
            cp = dict(CP_AKIRA, x=CP_AKIRA["x"] + 70 * pull, alpha=lin(zoom, 0.5, 1.0), mood="confused" if t > self.t_react else "neutral",
                      lean=1.3 * pull, mouth=0.0)

        def on_extra(cx):
            if pulse(t, self.t_press - 0.05, self.t_press + 0.5) > 0:
                fx = SEAT_X["akira"] + FLYER_DX + 34
                sparkle(cx, fx, DESK_Y - 34, 30 * pulse(t, self.t_press - 0.05, self.t_press + 0.5), 0.9, col=hexc("#ff8f70"))

        def top(cx):
            if t > self.t_pull:
                tension(cx, 1010, 520, 0.7 * pulse(t, self.t_pull, self.dur + 2), t)

        if zoom <= 0.5:
            def behind(cx):
                k = pulse(t, self.t_one - 0.2, self.t_grab + 0.6)
                if k > 0:
                    radial_glow(cx, SEAT_X["akira"], 430, 300, COL["akira"], 0.35 * k)
            E.world(ctx, cam, t, poses=poses, behind=behind, on_desk=lambda cx: draw_desks(cx, st, t), plates=0.0)
        else:
            story_world(E, ctx, cam, t, "akira", poses, st, cp=cp, on_extra=on_extra, top_extra=top)
        # the common condition, named one item at a time (top centre, above the heads)
        ka = 1 - lin(t, self.t_four - 0.4, self.t_four)
        for j, txt in enumerate(["同じ朝", "同じ画面", "同じ1本のニュース"]):
            k = ease_out(lin(t, self.t_same[j], self.t_same[j] + 0.35)) * ka
            if k > 0:
                E.chip(ctx, txt, 560 + j * 400, 262, hexc("#3d4f6e"), alpha=k, size=40, anchor="c")
        names = ["速報チラシ", "タブレット", "ノートと鉛筆", "共有スタンプ"]
        kb = 1 - lin(t, self.t_ding - 0.5, self.t_ding - 0.2)
        for j, txt in enumerate(names):
            k = ease_out(lin(t, self.t_items[j], self.t_items[j] + 0.35)) * kb
            if k > 0:
                E.chip(ctx, txt, 330 + j * 420, 262, [hexc("#9a3b33"), hexc("#3d5a86"), hexc("#55657f"), hexc("#8a3a2c")][j],
                       alpha=k, size=36, anchor="c")
        kx = ease_out(lin(t, self.t_ding - 2.6, self.t_ding - 2.3)) * (1 - lin(t, self.t_ding - 0.4, self.t_ding - 0.1))
        if kx > 0:
            E.chip(ctx, "4つの机に、まったく同じ4点", 960, 262, hexc("#2c3d5a"), alpha=kx, size=40, anchor="c")
        if zoom > 0.5:
            say(ctx, "これ、すごい発見だから\nすぐ共有しよう", 820, 90, 440, t, self.t_say, self.t_react + 1.2, tail=(760, 250))


# --------------------------------------------------------------------------------------------------- S02
class S02(Scene):
    sid = "S02"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_c = [T("一番左は"), T("左から二番目は"), T("三番目は"), T("そして一番右は")]
        self.t_same = T("同じ速報ニュースを前に")
        self.t_diff = T("このあと机の上で")
        self.sfx += [(tc + 0.15, "pop", -8) for tc in self.t_c] + [(self.t_same + 0.3, "chime_soft", -8)]

    def frame(self, ctx, t):
        E = self.E
        st = state_upto(1)
        poses = poses_default()
        act = None
        for j in range(4):
            if self.t_c[j] <= t < (self.t_c[j + 1] if j < 3 else self.t_same):
                act = j
        for i, c in enumerate(ORDER):
            p = poses[c]; p["bob"] = idle(t, c)
            signature(c, p, lin(t, self.t_c[i] + 1.2, self.t_c[i] + 3.4))
            if act is not None and act != i:
                p["turn"] = clamp((act - i) * 0.5, -1, 1); p["look"] = (clamp((act - i) * 4, -6, 6), 0)
            if t > self.t_diff:                      # each one looks at what they will reach for
                p["look"] = ({"ryo": 0, "akira": -3, "miho": 0, "takuya": 4}[c], 7)
        glow = {}
        for j, c in enumerate(ORDER):
            glow[c] = pulse(t, self.t_c[j] - 0.1, (self.t_c[j + 1] if j < 3 else self.t_same) + 0.1) * 0.8
            if t > self.t_same:
                glow[c] = 0.45 * ease(lin(t, self.t_same, self.t_same + 0.8))
        tool = {"ryo": "tablet", "akira": None, "miho": "tablet", "takuya": "note"}
        if t > self.t_diff:
            k = pulse(t, self.t_diff, self.dur + 3)
            for c in ("ryo", "miho"):
                st[c]["glow"] = 0.5 * k
            st["takuya"]["flyer_glow"] = 0.0

        def behind(cx):
            for c in ORDER:
                if glow[c] > 0:
                    radial_glow(cx, SEAT_X[c], 420, 300, COL[c], 0.32 * min(1, glow[c] * 2))

        def on_desk(cx):
            draw_desks(cx, st, t)
            if t > self.t_diff:     # Takuya's notebook catches the light (where he will go next)
                k = 0.5 * pulse(t, self.t_diff, self.dur + 3)
                radial_glow(cx, SEAT_X["takuya"] + NOTE_DX, DESK_Y - 30, 90, hexc("#ffd84d"), k)

        E.world(ctx, CAM_FULL, t, poses=poses, behind=behind, on_desk=on_desk, plates=0.0)
        ctx.save(); apply_cam(ctx, CAM_FULL)
        for j, c in enumerate(ORDER):
            seat_plate(ctx, c, ease_out(lin(t, self.t_c[j] + 0.3, self.t_c[j] + 0.8)))
            ka = pulse(t, self.t_c[j] + 0.6, (self.t_c[j + 1] if j < 3 else self.t_same) + 0.2)
            if ka > 0:
                label_chip(ctx, ACC[c], SEAT_X[c], 300, shade(COL[c], 0.75), alpha=min(1, ka * 3), size=30)
        ctx.restore()


# --------------------------------------------------------------------------------------------------- S05
class S05(Scene):
    sid = "S05"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_head = T("見出しが躍って")
        self.t_right = T("「やっぱり自分の")
        self.t_press = T("赤い共有スタンプを押し") + 0.4
        self.t_say = T("「これ、絶対に")
        self.t_tilt = T("首をかしげて")
        self.t_q = T("「ちょっと待って")
        self.t_memo = T("本当に確かめたの") + 0.3
        self.t_color = T("するとアキラの顔色")
        self.t_back = T("「いや、ここに")
        self.t_tap = T("太字部分だけを")
        self.t_silence = T("こうして、お互いに")
        taps = [self.t_tap + 1.0 + 0.45 * i for i in range(3)]
        self.taps = taps
        self.sfx += [(self.t_press, "stamp", -5), (self.t_say + 0.2, "whoosh", -10), (self.t_q, "question", -8),
                     (self.t_memo + 0.1, "card", -6)] + [(x, "thud", -6) for x in taps] + [(self.t_silence + 0.6, "fade_down", -9)]

    def cam(self, t):
        F = HC_AKIRA
        H = (2.7, 916, 640, 760, 470)           # flyer headline close-up
        return cam_path(t, [(self.t_head - 0.2, self.t_head + 1.0, H), (self.t_right + 1.2, self.t_right + 2.2, F)], start=F)

    def frame(self, ctx, t):
        E = self.E
        cam = self.cam(t)
        st = state_upto(1)
        a = st["akira"]
        a["push"] = 1.0
        a["tap"] = max([pulse(t, x - 0.05, x + 0.3) for x in self.taps] + [0.0])
        a["qmemo"] = ease_out(lin(t, self.t_memo, self.t_memo + 0.4))
        a["flyer_glow"] = 0.6 * pulse(t, self.t_head, self.t_right + 1.5)
        p = default_pose(); p["bob"] = idle(t, "akira"); p["expr"] = "happy" if t < self.t_q else "determined"; p["look"] = (6, 2)
        if t < self.t_right + 1.2:
            p["look"] = (-2, 7)
        p["hl"] = (-60, 40); p["hr"] = (196, 44)
        if self.t_say - 0.2 < t < self.t_tilt:
            k = pulse(t, self.t_say - 0.2, self.t_tilt)
            p["hr"] = lerp2((196, 44), (200, 66), k); p["lean"] = -0.5 * k
        if t > self.t_color:
            p["expr"] = "worried" if t < self.t_back else "determined"
        if t > self.t_tap:
            k = ease(lin(t, self.t_tap, self.t_tap + 0.5))
            bob = max([pulse(t, x - 0.2, x + 0.1) for x in self.taps] + [0.0])
            p["hr"] = lerp2((196, 44), (112, -34 - 26 * bob), k); p["hr_shape"] = "point"; p["hr_dir"] = math.pi / 2 + 0.3
            p["look"] = (-3, 7)
        if t > self.t_silence + 1.0:
            p["expr"] = "worried"; p["sweat"] = lin(t, self.t_silence + 1, self.t_silence + 2)
        poses = poses_default(); poses["akira"] = p
        cp = dict(CP_AKIRA, alpha=lin(cam[0], 1.8, 1.9) if cam[0] < 1.9 else 1.0)
        cp["mood"] = "confused" if t > self.t_tilt else "neutral"
        cp["mouth"] = 0.6 * pulse(t, self.t_q, self.t_memo)
        if t > self.t_tap:
            cp["mood"] = "guard"; cp["arms"] = 1.0 if t > self.t_silence else 0.0
        if cam[0] > 2.0:
            cp = None

        def top(cx):
            if t > self.t_silence:
                tension(cx, 1010, 520, 0.6 * lin(t, self.t_silence, self.t_silence + 1), t)

        story_world(E, ctx, cam, t, "akira", poses, st, cp=cp, top_extra=top,
                    tint=(0.25, 0.4, 0.8, 0.12 * lin(t, self.t_silence, self.t_silence + 2)) if t > self.t_silence else None)
        if cam[0] > 2.0:
            k = pulse(t, self.t_head + 0.4, self.t_right + 1.2)
            label_chip(ctx, "以前から信じていた健康法を後押しする見出し", 960, 140, hexc("#8a3a2c"), alpha=min(1, 3 * k), size=32)
        say(ctx, "これ、絶対に\n試すべきだよ", 380, 70, 340, t, self.t_say, self.t_tilt + 0.6, tail=(560, 230))
        say(ctx, "元の研究は\nどこに載っているの？", 1260, 70, 420, t, self.t_q, self.t_color + 0.5, tail=(1520, 250))
        say(ctx, "ここに見出しと\nグラフが出てるじゃないか", 340, 70, 460, t, self.t_back, self.t_silence, tail=(560, 230))
        if t > self.t_memo:      # where the question memo landed (label above, never over the hand)
            k = ease_out(lin(t, self.t_memo, self.t_memo + 0.4)) * (1 - lin(t, self.t_back - 0.3, self.t_back))
            if k > 0:
                x, y = world_to_screen(cam, *QMEMO_AT(SEAT_X["akira"]))
                label_chip(ctx, "相手からの疑問メモ", x, y + 70, hexc("#4a5674"), alpha=k, size=26)


# --------------------------------------------------------------------------------------------------- S06
class S06(DiagramScene):
    sid = "S06"
    cid = "akira"
    title = "なぜ「信じたい話」ほど疑えないのか"
    anchor_from = "アキラが押した速報チラシから"
    anchor_back = "アキラの席に戻って"
    prop_world = (843, DESK_Y - 62, 989, DESK_Y + 58)

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_s1 = T("ひとつ目が")
        self.t_s2 = T("ふたつ目が")
        self.t_10 = T("わずか十秒")
        self.t_emo = T("さらに、ソーシャル")
        self.t_conf = T("そして厄介なのが")
        self.t_back_fx = T("「バックファイア効果」")
        self.t_over = T("しかもメディア研究")
        self.t_attn = T("また、現代のニュース")
        self.t_switch = T("つまり、見出しを")
        self.t_flip = T("裏向きに伏せました") - 0.6
        self.t_write = T("「まず一呼吸置く」と") - 0.2
        self.t_up = T("すると、向かいの相手")
        self.t_say = T("「じゃあ、一緒")
        self.sfx += [(self.t_s1 + 0.2, "pop", -8), (self.t_s2 + 0.2, "pop", -8), (self.t_10, "tick", -6), (self.t_conf + 0.3, "soft_pop", -8),
                     (self.t_back_fx, "buzz", -12), (self.t_switch + 1.0, "switch", -6), (self.t_flip + 0.4, "thud", -6),
                     (self.t_write, "write", -6), (self.t_up + 0.5, "chime_soft", -9)]

    def cams(self):
        return HC_AKIRA, (2.6, 916, 640, 760, 470)

    def after_cam(self):
        return HC_AKIRA

    def draw_story(self, ctx, t, cam):
        E = self.E
        st = state_upto(1)
        a = st["akira"]
        a["push"] = 1.0 - ease(lin(t, self.t_back, self.t_back + 1.0))
        a["qmemo"] = 1.0
        fd = ease(lin(t, self.t_flip, self.t_flip + 0.8))
        a["face_down"] = fd
        a["card"] = ease_out(lin(t, self.t_write - 0.4, self.t_write))
        a["card_w"] = lin(t, self.t_write, self.t_write + 2.2)
        a["note"] = 1 - a["card"]
        p = default_pose(); p["bob"] = idle(t, "akira"); p["expr"] = "worried"; p["look"] = (0, 6)
        p["hl"] = (-60, 30); p["hr"] = (40, 30)
        if t > self.t_write + 2.4:
            p["hr"] = (0, 60); p["hl"] = (-100, 50)
        if t > self.t_back:
            p["expr"] = "calm"
            if self.t_flip - 0.4 < t < self.t_write - 0.4:
                k = pulse(t, self.t_flip - 0.4, self.t_write - 0.4)
                p["hl"] = lerp2((-60, 30), (STAMP_DX, -60), min(1, k * 1.5))
            if self.t_write - 0.4 < t < self.t_write + 2.4:
                wk = lin(t, self.t_write, self.t_write + 2.2)
                p["hr"] = (NOTE_DX - 60 + 110 * wk, -14); p["hr_shape"] = "pen"
            if t > self.t_up:
                p["look"] = (6, 0); p["expr"] = "smile"
        poses = poses_default(); poses["akira"] = p
        cp = None
        if cam[0] < 2.0:
            cp = dict(CP_AKIRA, mood="guard" if t < self.t_up else "calm", arms=1.0 if t < self.t_up else 0.0,
                      lean=0.9 * (1 - ease(lin(t, self.t_up, self.t_up + 1.0))))
        story_world(E, ctx, cam, t, "akira", poses, st, cp=cp)
        say(ctx, "じゃあ、一緒に\n中身を見てみようか", 1240, 70, 420, t, self.t_say, self.dur, tail=(1520, 250))

    def diagram(self, ctx, t):
        x0, y0 = 100, 180
        akc = COL["akira"]
        # two white frames: System 1 (fast) / System 2 (slow)
        fr = [(x0, y0, 820, 300), (x0 + 880, y0, 820, 300)]
        for i, (fx, fy, fw, fh) in enumerate(fr):
            rrect(ctx, fx, fy, fw, fh, 22); ctx.set_source_rgba(0.96, 0.97, 0.99, 0.12); ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(3); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])
        k1 = ease_out(lin(t, self.t_s1, self.t_s1 + 0.5))
        if k1 > 0:
            box(ctx, *fr[0], hexc("#ff8f70"), alpha=k1)
            draw_text(ctx, "システム1", fr[0][0] + 40, fr[0][1] + 60, 52, TEXT, "K", anchor="l", alpha=k1)
            draw_text(ctx, "直感・感情で、素早く即断", fr[0][0] + 40, fr[0][1] + 140, 38, hexc("#ffd2c4"), "K", anchor="l", alpha=k1)
            draw_text(ctx, "頭をほとんど使わない", fr[0][0] + 40, fr[0][1] + 200, 32, MUTED, "B", anchor="l", alpha=k1)
        k2 = ease_out(lin(t, self.t_s2, self.t_s2 + 0.5))
        if k2 > 0:
            box(ctx, *fr[1], hexc("#7cc4ff"), alpha=k2)
            draw_text(ctx, "システム2", fr[1][0] + 40, fr[1][1] + 60, 52, TEXT, "K", anchor="l", alpha=k2)
            draw_text(ctx, "論理で、時間をかけて確かめる", fr[1][0] + 40, fr[1][1] + 140, 38, hexc("#cfe8ff"), "K", anchor="l", alpha=k2)
            draw_text(ctx, "エネルギーを使う", fr[1][0] + 40, fr[1][1] + 200, 32, MUTED, "B", anchor="l", alpha=k2)
        # 10 s badge on System 1 (label comes after the voice names the number)
        k3 = ease_out(lin(t, self.t_10, self.t_10 + 0.4))
        if k3 > 0:
            cx, cy = fr[0][0] + 700, fr[0][1] + 150
            circle(ctx, cx, cy, 78 * back_out(k3)); fill_stroke(ctx, hexc("#d9603b"), INK, 4)
            draw_text(ctx, "10秒", cx, cy, 44, TEXT, "K", alpha=k3)
            kl = ease_out(lin(t, self.t_10 + 0.9, self.t_10 + 1.3))
            draw_text(ctx, "ページを開いてから価値を即断するまでの目安（Nielsen 2011）", fr[0][0], fr[0][1] + 340, 27, MUTED, "B",
                      anchor="l", alpha=kl)
        k4 = ease_out(lin(t, self.t_emo, self.t_emo + 0.5))
        if k4 > 0:
            draw_text(ctx, "怒り・恐怖・驚きを揺さぶる偽情報 → 事実より速く広がりやすい（Vosoughi et al. 2018）", x0, y0 + 390, 27,
                      MUTED, "B", anchor="l", alpha=k4)
        # confirmation bias -> backfire (built under System 1)
        y2 = y0 + 450
        kc = ease_out(lin(t, self.t_conf, self.t_conf + 0.5))
        if kc > 0:
            box(ctx, x0, y2, 520, 150, akc, alpha=kc)
            draw_text(ctx, "確証バイアス", x0 + 260, y2 + 50, 42, TEXT, "K", alpha=kc)
            draw_text(ctx, "信じたい話だけを拾う", x0 + 260, y2 + 108, 30, hexc("#ffd2c4"), "B", alpha=kc)
        kq = ease_out(lin(t, self.t_back_fx - 4.5, self.t_back_fx - 4.0))
        if kq > 0:
            arrow(ctx, x0 + 540, y2 + 75, x0 + 640, y2 + 75, MUTED, alpha=kq)
            q_mark(ctx, x0 + 690, y2 + 75, s=1.4, alpha=kq)
            draw_text(ctx, "矛盾する疑問", x0 + 690, y2 + 140, 26, MUTED, "B", alpha=kq)
        kb = ease_out(lin(t, self.t_back_fx, self.t_back_fx + 0.5))
        if kb > 0:
            arrow(ctx, x0 + 750, y2 + 75, x0 + 860, y2 + 75, hexc("#ff8f70"), alpha=kb)
            box(ctx, x0 + 880, y2, 560, 150, hexc("#ff8f70"), alpha=kb)
            draw_text(ctx, "バックファイア効果", x0 + 1160, y2 + 50, 40, TEXT, "K", alpha=kb)
            draw_text(ctx, "かえって思い込みにしがみつく（Wills 2017）", x0 + 1160, y2 + 108, 27, hexc("#ffd2c4"), "B", alpha=kb)
        ko = ease_out(lin(t, self.t_over, self.t_over + 0.5)) * (1 - lin(t, self.t_attn - 0.3, self.t_attn))
        if ko > 0:
            label_chip(ctx, "「他の人は騙されても、自分は見抜ける」と思いやすい", 960, y2 + 205, hexc("#55657f"), alpha=ko, size=30)
        ka = ease_out(lin(t, self.t_attn, self.t_attn + 0.5)) * (1 - lin(t, self.t_switch - 0.3, self.t_switch))
        if ka > 0:
            label_chip(ctx, "注目を集める見出し → 対策なしなら、システム1のまま反応し続ける", 960, y2 + 205, hexc("#55657f"), alpha=ka, size=30)
        ks = ease_out(lin(t, self.t_switch + 0.8, self.t_switch + 1.3))
        if ks > 0:
            # the switch: stop signal between the two frames
            cx, cy = x0 + 850, y0 + 150
            circle(ctx, cx, cy, 52); fill_stroke(ctx, hexc("#f8fafc"), akc, 6)
            draw_text(ctx, "止", cx, cy, 44, akc, "K", alpha=ks)
            label_chip(ctx, "手を止める合図 → システム2へ切り替える", 960, y2 + 205, akc, alpha=ks, size=32)
