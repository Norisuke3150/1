"""S08 (Ryo: short text and the row of '?'), S09 (text-only vs voice/face, the illusion of being understood)."""
from base3 import *

PH_W, PH_H, PH_DY = 118, 184, -96          # held phone (world), centre relative to the seat / desk line
SENT = "通知確認。\n至急、元の\n案に戻して\nおいて。"
TYPED = "通知確認。至急、元の案に戻しておいて。"
REPLIES = ["？？", "怒って\nいるんですか？", "どこをどう\n戻せば？", "なぜ急に\nその言い方？"]


def held_phone(cx, t, typed_k=0.0, sent_k=0.0, reply_ks=(), alpha=1.0, glow=0.0):
    msgs = []
    if sent_k > 0:
        msgs.append((SENT, "me", sent_k))
    for txt, k in zip(REPLIES, reply_ks):
        if k > 0:
            msgs.append((txt, "them", k))
    while len(msgs) > 3:            # the screen scrolls: keep the newest three
        msgs.pop(0)
    typed = ""
    if 0 < typed_k and sent_k <= 0:
        n = int(len(TYPED) * typed_k)
        typed = TYPED[max(0, n - 7):n]
    x, y = SEAT_X["ryo"], DESK_Y + PH_DY
    if glow > 0:
        radial_glow(cx, x, y, 150, hexc("#9fd0ff"), 0.35 * glow)
    phone(cx, x, y, w=PH_W, h=PH_H, msgs=msgs, typed=typed, t=t, alpha=alpha)


Q_OFF = [(-150, -90), (150, -60), (-165, 40), (165, 70)]


def q_marks(ctx, cam, ks, t):
    """'?' around the held phone, in world positions (never over a face or the screen)."""
    for i, k in enumerate(ks):
        if k > 0:
            dx, dy = Q_OFF[i]
            x, y = world_to_screen(cam, SEAT_X["ryo"] + dx, DESK_Y + PH_DY + dy)
            q_mark(ctx, x, y, s=cam[0] * (0.75 + 0.08 * math.sin(t * 3 + i)), alpha=min(1, k))


def ryo_hold(p, k=1.0, tap=0.0):
    p["hl"] = lerp2(REST["l"], (-56, PH_DY + PH_H / 2 + 2), k)
    p["hr"] = lerp2(REST["r"], (56 - 10 * tap, PH_DY + PH_H / 2 + 2 - 14 * tap), k)


class S08(Scene):
    sid = "S08"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_ryo = T("リョウはアキラのように")
        self.t_read = T("変更通知書を読んだ")
        self.t_glass = T("眼鏡のブリッジ")
        self.t_reach = T("スマートフォンに手")
        self.t_tap = T("親指で画面")
        self.t_type = T("「通知確認")
        self.t_sent = T("リョウにしてみれば") - 0.6
        self.t_buzz = T("ところが、送信") + 2.5
        self.t_r = [T("そこには「？」") + 0.4, T("「怒っている"), T("「どこをどう"), T("「なぜ急に")]
        self.t_wow = T("リョウは思わず")
        self.sfx += [(1.2, "chime_soft", -10), (self.t_glass + 0.3, "tighten", -9), (self.t_reach + 0.6, "card", -8)]
        self.sfx += [(self.t_type + i * 0.35, "pop", -14) for i in range(12)]
        self.sfx += [(self.t_sent, "send", -6), (self.t_buzz, "buzz", -8)] + [(tr, "question", -8) for tr in self.t_r]
        self.sfx += [(self.t_wow + 0.2, "whoosh_low", -9)]

    def cam(self, t):
        F = focus("ryo")
        P = hand_cam("ryo", dy=PH_DY - DESK_Y + DESK_Y - 0, z=2.4, sx=960, sy=440)
        P = (2.4, SEAT_X["ryo"], DESK_Y + PH_DY, 960, 440)
        M = (1.9, SEAT_X["ryo"] + 30, 560, 900, 470)
        return cam_path(t, [(self.t_ryo - 0.5, self.t_ryo + 1.5, F),
                            (self.t_tap - 0.5, self.t_tap + 1.0, P),
                            (self.t_sent + 1.6, self.t_sent + 3.0, M),
                            (self.t_r[0] - 1.6, self.t_r[0] - 0.4, P),
                            (self.t_wow, self.t_wow + 1.4, M)], start=CAM_FULL)

    def frame(self, ctx, t):
        E = self.E
        cam = self.cam(t)
        st = state_upto(2)
        hold = ease(lin(t, self.t_reach + 0.3, self.t_reach + 1.1))
        st["ryo"]["phone"] = "flat"; st["ryo"]["phone_k"] = 1 - hold if hold < 1 else 0.0
        poses = poses_default()
        p = poses["ryo"]; p["bob"] = idle(t, "ryo"); p["expr"] = "calm"
        if self.t_read < t:
            p["look"] = (0, 6)
        signature("ryo", p, lin(t, self.t_glass, self.t_glass + 2.0))
        if hold > 0:
            tap = abs(math.sin((t - self.t_type) * 9)) if self.t_type < t < self.t_sent else 0.0
            ryo_hold(p, hold, tap)
            p["look"] = (0, 5)
        if t > self.t_sent:
            p["expr"] = "focus" if t < self.t_buzz else "neutral"
        if t > self.t_wow:
            p["expr"] = "surprise"; p["look"] = (0, 4)
        rk = [ease_out(lin(t, tr, tr + 0.35)) for tr in self.t_r]
        akira_glow = pulse(t, 0.8, self.t_ryo + 0.4)

        def on_desk(cx):
            if akira_glow > 0:
                radial_glow(cx, SEAT_X["akira"], DESK_Y - 30, 220, COL["akira"], 0.5 * akira_glow)
            draw_desks(cx, st, t)
            if hold > 0:
                held_phone(cx, t, typed_k=lin(t, self.t_type, self.t_sent - 0.3), sent_k=lin(t, self.t_sent, self.t_sent + 0.4),
                           reply_ks=rk, alpha=hold, glow=pulse(t, self.t_buzz, self.t_buzz + 1.2))

        E.world(ctx, cam, t, poses=poses, on_desk=on_desk, plates=1.0)
        # what changed since the last wide shot (Akira's desk), named once
        kc = ease_out(lin(t, 0.9, 1.3)) * (1 - lin(t, self.t_ryo, self.t_ryo + 0.4))
        if kc > 0:
            label_chip(ctx, "アキラの机：赤字カードは脇へ、「私」メモへ", 960, 262, shade(COL["akira"], 0.7), alpha=kc, size=32)
        # question marks pop around the phone (never on the screen itself)
        q_marks(ctx, cam, rk, t)


# --------------------------------------------------------------------------------------------------- S09
class S09(DiagramScene):
    sid = "S09"
    cid = "ryo"
    title = "文字だけの連絡と「伝わった錯覚」"
    anchor_from = "リョウのスマートフォンから"
    anchor_back = "リョウの席に戻って"
    prop_world = (SEAT_X["ryo"] - PH_W / 2, DESK_Y + PH_DY - PH_H / 2, SEAT_X["ryo"] + PH_W / 2, DESK_Y + PH_DY + PH_H / 2)

    def __init__(self, E):
        self.prop_cam = (2.4, SEAT_X["ryo"], DESK_Y + PH_DY, 960, 440)
        super().__init__(E)
        T = self.T
        self.t_cols = T("対人コミュニケーションの教材でも")
        self.t_voice = T("声で話すときは")
        self.t_text = T("ところが、メールや")
        self.t_face = T("受け手の画面には")
        self.t_mis = T("そのため、送り手が")
        self.t_why = T("ジャーナリストの")
        self.t_bg = T("人はそれぞれ")
        self.t_biz = T("ビジネスコミュニケーション")
        self.t_m1 = T("たとえば「マニュアル")
        self.t_m2 = T("「問題を見つける")
        self.t_kiss = T("また、対人スキル")
        self.t_call = T("そして何より")
        self.t_down = T("スマートフォンをそっと") + 0.3
        self.t_memo = T("直接相手と")
        self.sfx += [(self.t_down + 0.5, "thud", -9), (self.t_memo + 0.2, "paper", -7)]

    def after_cam(self):
        return (1.9, SEAT_X["ryo"] + 30, 560, 900, 470)

    def draw_story(self, ctx, t, cam):
        st = state_upto(2)
        down = ease(lin(t, self.t_down, self.t_down + 0.8))
        memo = ease_out(lin(t, self.t_memo, self.t_memo + 0.6))
        st["ryo"].update(phone="down" if down >= 1 else "none", phone_k=1.0, face_memo=memo, card=1 - memo)
        poses = poses_default()
        p = poses["ryo"]; p["bob"] = idle(t, "ryo")
        p["expr"] = "surprise" if t < self.t_from else ("puzzled" if t < self.t_close else "calm")
        p["look"] = (0, 5)
        if down < 1:
            ryo_hold(p, 1.0 - 0.0)
            if t > self.t_down:   # lowering the phone onto the desk, face down
                p["hl"] = lerp2(p["hl"], (40, -16), down); p["hr"] = lerp2(p["hr"], (90, -16), down)
        else:
            p["hr"] = (82, -8)
            if memo > 0:
                p["hl"] = lerp2((-60, -20), (-150, -18), memo)
        if t > self.t_memo + 0.8:
            p["look"] = (6, 0); p["expr"] = "calm"

        def on_desk(cx):
            draw_desks(cx, st, t)
            if down < 1:
                x, y = SEAT_X["ryo"], DESK_Y + PH_DY
                if down <= 0:
                    held_phone(cx, t, sent_k=1, reply_ks=(1, 1, 1, 1))
                else:     # flips over and goes down
                    ctx_ = cx
                    ctx_.save(); ctx_.translate(lerp(x, x + 58, down), lerp(y, DESK_Y - 20, down))
                    ctx_.scale(max(0.05, abs(math.cos(down * math.pi))), lerp(1, 0.45, down))
                    ctx_.translate(-x, -y)
                    if down < 0.5:
                        held_phone(ctx_, t, sent_k=1, reply_ks=(1, 1, 1, 1))
                    else:
                        rrect(ctx_, x - PH_W / 2, y - PH_H / 2, PH_W, PH_H, 14); fill_stroke(ctx_, hexc("#39404f"), INK, 4)
                    ctx_.restore()

        self.E.world(ctx, cam, t, poses=poses, on_desk=on_desk, plates=0.0)
        if t > self.t_memo + 0.4:       # result: the memo says "talk directly"; the '?' are gone
            pass
        else:
            k = (1 - lin(t, self.t_from, self.t_from + 0.5)) + lin(t, self.t_close + 0.9, self.t_close + 1.5) * (1 - down)
            q_marks(ctx, cam, [k] * 4, t)

    def diagram(self, ctx, t):
        X0, X1 = 110, 1810
        research_box(ctx, X0, 172, X1 - X0, self.sc["research_box"], alpha=ease_out(lin(t, self.t_open + 0.5, self.t_open + 1.0)), size=21)
        y0, h = 322, 262
        cw = (X1 - X0 - 60) / 2
        kc = ease_out(lin(t, self.t_cols, self.t_cols + 0.5))
        if kc <= 0:
            return
        L, R = X0, X0 + cw + 60
        box(ctx, L, y0, cw, h, COL["ryo"], kc); box(ctx, R, y0, cw, h, COL["miho"], kc)
        draw_text(ctx, "文字だけ（メール・短文）", L + cw / 2, y0 + 38, 38, TEXT, "K", alpha=kc)
        draw_text(ctx, "声・対面", R + cw / 2, y0 + 38, 38, TEXT, "K", alpha=kc)
        draw_text(ctx, "vs", X0 + cw + 30, y0 + h / 2, 34, TEXT, "K", alpha=kc)
        rows_r = [("言葉", True), ("声の質（速さ・高さ・大きさ）", True), ("表情・しぐさ（対面）", True)]
        rows_l = [("言葉（語数が減り、省略される）", True), ("声のトーン", False), ("表情", False)]
        kr = ease_out(lin(t, self.t_voice, self.t_voice + 0.5))
        for i, (nm, ok) in enumerate(rows_r):
            if kr > 0:
                ink_mark(ctx, R + 60, y0 + 100 + i * 52, ok, kr)
                draw_text(ctx, nm, R + 96, y0 + 100 + i * 52, 30, TEXT, "K", anchor="l", alpha=kr)
        for i, (nm, ok) in enumerate(rows_l):
            kl = ease_out(lin(t, self.t_text if i == 0 else self.t_face, (self.t_text if i == 0 else self.t_face) + 0.5))
            if kl > 0:
                ink_mark(ctx, L + 60, y0 + 100 + i * 52, ok, kl)
                draw_text(ctx, nm, L + 96, y0 + 100 + i * 52, 30, TEXT if ok else hexc("#ffb3a8"), "K", anchor="l", alpha=kl)
        # bottom row: one idea at a time
        yb, hb = 604, 236
        k1 = panel_in(t, self.t_mis, self.t_why, 0.4)
        k2 = panel_in(t, self.t_why, self.t_biz, 0.4)
        k3 = panel_in(t, self.t_biz, self.t_kiss, 0.4)
        k4 = panel_in(t, self.t_kiss, self.t_close + 0.2, 0.4)
        if k1 > 0:
            box(ctx, X0, yb, X1 - X0, hb, WARN, k1)
            draw_text(ctx, "同じ一文でも…", X0 + 30, yb + 40, 28, MUTED, "K", anchor="l", alpha=k1)
            draw_text(ctx, "送り手：「ただ急いでいるだけ」", X0 + 60, yb + 112, 40, TEXT, "K", anchor="l", alpha=k1)
            arrow(ctx, X0 + 760, yb + 112, X0 + 880, yb + 112, WARN, k1)
            draw_text(ctx, "受け手：「冷たく怒っている」", X0 + 910, yb + 112, 40, hexc("#ffb3a8"), "K", anchor="l", alpha=k1)
            draw_text(ctx, "声も表情も届かないので、受け手が空白を想像で埋める", X0 + (X1 - X0) / 2, yb + 190, 30, MUTED, "B", alpha=k1)
        if k2 > 0:
            box(ctx, X0, yb, X1 - X0, hb, COL["ryo"], k2)
            draw_text(ctx, "ジャーナリスト　ウィリアム・ホワイト（1950年の論文）", X0 + 30, yb + 40, 28, MUTED, "K", anchor="l", alpha=k2)
            draw_text(ctx, "「コミュニケーションの最大の敵は、", X0 + 70, yb + 108, 46, TEXT, "K", anchor="l", alpha=k2)
            draw_text(ctx, "　伝わったという錯覚である」", X0 + 70, yb + 172, 46, TEXT, "K", anchor="l", alpha=k2)
            kb = ease_out(lin(t, self.t_bg, self.t_bg + 0.4)) * k2
            if kb > 0:
                label_chip(ctx, "経験・立場・価値観・事前知識で", X1 - 300, yb + 108, hexc("#3d4f6e"), alpha=kb, size=26)
                label_chip(ctx, "受け取り方は人それぞれ", X1 - 300, yb + 168, hexc("#3d4f6e"), alpha=kb, size=26)
        if k3 > 0:
            cw2 = (X1 - X0 - 40) / 2
            for j, (head, body, col, t0) in enumerate([("突き放す文面", "「マニュアルを読んでいないのが\n　明らかですね」", WARN, self.t_m1),
                                                      ("提案する文面", "「問題を見つけるために、一緒に\n　マニュアルを確認しましょう」", COL["miho"], self.t_m2)]):
                kk = ease_out(lin(t, t0, t0 + 0.4)) * k3
                if kk > 0:
                    bx = X0 + j * (cw2 + 40)
                    box(ctx, bx, yb, cw2, hb, col, kk)
                    draw_text(ctx, head, bx + cw2 / 2, yb + 42, 34, TEXT, "K", alpha=kk)
                    text_lines(ctx, body, bx + 40, yb + 110, 32, TEXT, "K", alpha=kk, anchor="l", gap=16)
        if k4 > 0:
            box(ctx, X0, yb, X1 - X0, hb, COL["miho"], k4)
            draw_text(ctx, "キスの原則：できるだけシンプルに伝える", X0 + 40, yb + 60, 38, TEXT, "K", anchor="l", alpha=k4)
            kq = ease_out(lin(t, self.t_call, self.t_call + 0.4)) * k4
            if kq > 0:
                draw_text(ctx, "繊細な話題・怒りや動揺があるとき", X0 + 40, yb + 140, 34, hexc("#ffd8a8"), "K", anchor="l", alpha=kq)
                arrow(ctx, X0 + 640, yb + 140, X0 + 740, yb + 140, TEXT, kq)
                draw_text(ctx, "落ち着いてから電話・対面で", X0 + 770, yb + 140, 40, TEXT, "K", anchor="l", alpha=kq)
                draw_text(ctx, "（メールやSNSで済ませない）", X0 + 770, yb + 196, 26, MUTED, "B", anchor="l", alpha=kq)


SCENES_C = {"S08": S08, "S09": S09}
