"""S14/S15 (Takuya: the two-page balance notebook, AI errors and three biases), S16 (four desks), S17 (closing question)."""
from base4 import *
from scenes4_b import INS, CP_R, focus_cam, finger
from props3 import _write

TOOL_TEXT = {c: SEAT_CARD[c][0] for c in ORDER}


def nb_insert(ctx, rect, fold, k_lh, k_rh, items_l, items_r, t, circle_k=0.0):
    """screen-space two-page notebook. items: [(text, k, col)]."""
    x, y, w, h = rect
    ww = lerp(w * 0.5, w, ease(fold))
    x0 = x + (w - ww) / 2
    rrect(ctx, x0 + 8, y + 12, ww, h, 18); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    rrect(ctx, x0, y, ww, h, 18); fill_stroke(ctx, hexc("#fffdf7"), INK, 5)
    for i in range(9):
        line(ctx, [(x0 + 24, y + 120 + i * 40), (x0 + ww - 24, y + 120 + i * 40)], hexc("#e3e8f0"), 2)
    if fold > 0.3:
        a = lin(fold, 0.3, 1.0)
        line(ctx, [(x + w / 2, y + 10), (x + w / 2, y + h - 10)], hexc("#7c879c")[:3] + (a,), 4)
        if k_lh > 0:
            _write(ctx, "記事とAIの主張", x + 30, y + 52, w / 2 - 50, k_lh, hexc("#a46a12"), 34, thick=True)
        if k_rh > 0:
            _write(ctx, "反する事実・別の専門資料", x + w / 2 + 24, y + 52, w / 2 - 44, k_rh, BLUE_PEN, 30, thick=True)
        for j, (txt, k, col) in enumerate(items_l):
            if k > 0:
                _write(ctx, txt, x + 34, y + 140 + j * 80, w / 2 - 60, k, col, 28)
        for j, (txt, k, col) in enumerate(items_r):
            if k > 0:
                _write(ctx, txt, x + w / 2 + 28, y + 140 + j * 80, w / 2 - 56, k, col, 28)
        if circle_k > 0:
            ctx.save(); ctx.translate(x + w * 0.75, y + h * 0.55); ctx.scale(1, 0.85)
            ctx.new_sub_path(); ctx.arc(0, 0, w / 4 - 12, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(circle_k))
            ctx.restore(); ctx.set_source_rgba(*hexc("#d8443a")); ctx.set_line_width(6); ctx.stroke()


# --------------------------------------------------------------------------------------------------- S14
class S14(Scene):
    sid = "S14"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_ai = T("話題の生成")
        self.t_refs = T("もっともらしい参考文献")
        self.t_brim = T("緑色の帽子のつば")
        self.t_open = T("大きく見開きにして")
        self.t_fold = T("中央で縦に折り目")
        self.t_left = T("そして左のページに")
        self.t_right = T("右のページに「それに")
        self.t_check = T("参考文献を一つずつ")
        self.t_none = T("存在しない論文名")
        self.t_joke = T("冗談の記事だった")
        self.t_more = T("さらに右のページに")
        self.t_cp = T("相手は「うわ")
        self.sfx += [(self.t_ai + 0.3, "soft_pop", -9), (self.t_brim + 1.2, "tick", -8), (self.t_open + 0.3, "page", -5),
                     (self.t_fold + 0.4, "paper", -6), (self.t_left + 0.4, "write", -7), (self.t_right + 0.4, "write", -7),
                     (self.t_none, "buzz", -12), (self.t_joke, "buzz", -12), (self.t_more + 0.4, "write", -7), (self.t_cp + 0.5, "sigh", -10)]

    def frame(self, ctx, t):
        E = self.E
        cam = focus_cam("takuya")
        st = state_upto(4)
        tk = st["takuya"]
        tk["mode"] = "ai" if t > self.t_ai else "off"; tk["glow"] = 0.4 if t > self.t_ai else 0.0
        fold = ease(lin(t, self.t_open, self.t_fold + 0.6))
        if t > self.t_open:
            tk.update(nb_open=max(0.05, fold), note=0.0, nb_left=lin(t, self.t_left + 0.3, self.t_left + 2.5),
                      nb_right=lin(t, self.t_right + 0.3, self.t_right + 2.5))
        p = default_pose(); p["bob"] = idle(t, "takuya"); p["expr"] = "focus"; p["look"] = (2, 7)
        signature("takuya", p, lin(t, self.t_brim + 0.3, self.t_brim + 2.3))
        if t < self.t_brim and t > self.t_ai:
            p["hr"] = (30, -30); p["hr_shape"] = "point"; p["hr_dir"] = -1.3
        if t > self.t_left:
            wk = ((t - self.t_left) * 0.4) % 1
            p["hr"] = (60 + 90 * wk, -12); p["hr_shape"] = "pen"
        if t > self.t_cp:
            p["hr"] = (150, 30); p["hl"] = (-150, 30); p["hr_shape"] = "fist"; p["expr"] = "calm"; p["look"] = (6, 0)
        poses = poses_default(); poses["takuya"] = p
        cp = dict(CP_R, mood="surprise" if False else ("confused" if t < self.t_cp else "relieved"), mouth=0.7 * pulse(t, self.t_cp, self.dur))
        story_world(E, ctx, cam, t, "takuya", poses, st, cp=cp, solo=True)
        tx, ty = world_to_screen(cam, SEAT_X["takuya"] + TAB_DX, DESK_Y - 30)
        # insert 1: the AI summary on the tablet
        k1 = ease_out(lin(t, self.t_ai, self.t_ai + 0.6)) * (1 - lin(t, self.t_open - 0.2, self.t_open + 0.3))
        if k1 > 0:
            connector(ctx, (tx, ty), (INS[0] + 30, INS[1] + INS[3] - 60), alpha=k1)
            sx, sy, sw, sh = tablet_insert(ctx, *INS, k=k1, src=(tx - 60, ty - 40, 120, 80))
            if k1 > 0.95:
                ctx.rectangle(sx, sy, sw, 50); ctx.set_source_rgba(*hexc("#7a5bd0")); ctx.fill()
                draw_text(ctx, "AIによる「このニュースの解説」", sx + 20, sy + 25, 26, hexc("#ffffff"), "K", anchor="l")
                for i in range(4):
                    line(ctx, [(sx + 24, sy + 88 + i * 36), (sx + sw - 40 - (i % 2) * 80, sy + 88 + i * 36)], hexc("#c9d1df"), 8)
                draw_text(ctx, "参考文献", sx + 24, sy + 250, 26, hexc("#7a5bd0"), "K", anchor="l")
                refs = ["[1] 論文「習慣と成果」2021", "[2] 専門誌の総説 2019", "[3] 解説記事より"]
                for i, r in enumerate(refs):
                    kr = ease_out(lin(t, self.t_refs + 0.3 * i, self.t_refs + 0.3 * i + 0.4))
                    draw_text(ctx, r, sx + 40, sy + 300 + i * 46, 26, NAVY_TXT, "B", anchor="l", alpha=kr)
                kl = ease_out(lin(t, self.t_refs + 1.6, self.t_refs + 2.0))
                label_chip(ctx, "見た目は賢そう・文献番号つき", INS[0] + INS[2] / 2, INS[1] + INS[3] + 44, hexc("#5d4a9c"), alpha=kl, size=28)
        # insert 2: the notebook (the viewer reads the two columns)
        k2 = ease_out(lin(t, self.t_open, self.t_open + 0.6))
        if k2 > 0:
            nx, ny = world_to_screen(cam, SEAT_X["takuya"] + 104, DESK_Y - 30)
            connector(ctx, (nx, ny), (INS[0] + 40, INS[1] + INS[3] - 40), alpha=k2)
            rect = (INS[0] - 20, INS[1] + 10, INS[2] + 40, INS[3] - 10)
            ctx.save(); ctx.push_group()
            il = [("記事：劇的に変わる", lin(t, self.t_left + 1.4, self.t_left + 3.0), hexc("#a46a12")),
                  ("AI：文献 [1][2][3]", lin(t, self.t_left + 3.0, self.t_left + 4.4), hexc("#a46a12"))]
            ir = [("[1] 存在しない論文", lin(t, self.t_none, self.t_none + 1.4), hexc("#d8443a")),
                  ("[2] 元は冗談記事", lin(t, self.t_joke, self.t_joke + 1.4), hexc("#d8443a")),
                  ("反対の見解も追加", lin(t, self.t_more + 0.4, self.t_more + 2.0), BLUE_PEN)]
            nb_insert(ctx, rect, fold, lin(t, self.t_left + 0.3, self.t_left + 1.4), lin(t, self.t_right + 0.3, self.t_right + 1.8), il, ir, t)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(k2); ctx.restore()
            if self.t_check < t < self.t_more:      # checking the references one by one
                kk = ease_out(lin(t, self.t_check, self.t_check + 0.4))
                label_chip(ctx, "AIの文献を1つずつ辿る", rect[0] + rect[2] / 2, rect[1] + rect[3] + 40, hexc("#3d5a86"), alpha=kk, size=28)
        say(ctx, "両方並べると、片側だけ\n見ていたのが一目で分かるね", 1250, 20, 640, t, self.t_cp, self.dur, tail=(1680, 470), size=32)


# --------------------------------------------------------------------------------------------------- S15
class S15(DiagramScene):
    sid = "S15"
    cid = "takuya"
    title = "片側だけの机から抜け出す"
    anchor_from = "タクヤの両面ノートから"
    anchor_back = "タクヤの席に戻って"
    prop_world = (1560 + 104 - 90, DESK_Y + 14 - 94, 1560 + 104 + 90, DESK_Y + 14)

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_t1 = T("ひとつ目は、生成")
        self.t_23 = T("実際、二〇二三年")
        self.t_fine = T("罰金を科される")
        self.t_25 = T("また二〇二五年")
        self.t_onion = T("元を辿ると")
        self.t_t2 = T("ふたつ目の罠が")
        self.t_b = [T("脳が手間を省く"), T("身近な仲間内"), T("そしてネットの仕組み")]
        self.t_echo = T("この三つが重なると")
        self.t_hitl = T("だからこそ")
        self.t_bal = T("情報リテラシーの教材でも")
        self.t_circ = T("右側に丸印")
        self.t_card = T("「反対の根拠も並べる」と書いた") - 0.2
        self.sfx += [(self.t_23 + 0.3, "pop", -9), (self.t_25 + 0.3, "pop", -9), (self.t_t2 + 0.3, "whoosh", -10)]
        self.sfx += [(x + 0.1, "soft_pop", -9) for x in self.t_b] + [(self.t_bal + 0.6, "chime_soft", -9), (self.t_circ + 0.2, "draw", -7),
                                                                    (self.t_card, "card", -6), (self.t_card + 0.4, "write", -8)]

    def cams(self):
        return focus_cam("takuya"), (2.8, 1560 + 104, DESK_Y - 40, 960, 520)

    def after_cam(self):
        return focus_cam("takuya")

    def draw_story(self, ctx, t, cam):
        st = state_upto(4)
        tk = st["takuya"]
        tk.update(mode="ai", nb_open=1.0, nb_left=1.0, nb_right=1.0, note=0.0)
        tk["nb_circle"] = lin(t, self.t_circ, self.t_circ + 1.0)
        tk["card"] = ease_out(lin(t, self.t_card - 0.3, self.t_card))
        tk["card_w"] = lin(t, self.t_card + 0.2, self.t_card + 2.0)
        p = default_pose(); p["bob"] = idle(t, "takuya"); p["expr"] = "focus"; p["look"] = (2, 7)
        p["hr"] = (150, 30); p["hl"] = (-150, 30)
        if self.t_circ - 0.3 < t < self.t_circ + 1.2:
            a = lin(t, self.t_circ, self.t_circ + 1.0) * 2 * math.pi
            p["hr"] = (150 + 26 * math.sin(a), -40 - 14 * math.cos(a)); p["hr_shape"] = "pen"
        if t > self.t_card + 2.4:
            p["expr"] = "smile"; p["look"] = (6, 1)
        poses = poses_default(); poses["takuya"] = p
        cp = dict(CP_R, mood="relieved") if cam[0] < 2.2 else None
        story_world(self.E, ctx, cam, t, "takuya", poses, st, cp=cp, solo=True)

    def diagram(self, ctx, t):
        y0 = 210
        kA = 1 - lin(t, self.t_bal - 0.4, self.t_bal)
        if kA > 0:
            ctx.save(); ctx.push_group()
            # trap 1 (left half): AI's plausible errors, two cases
            k1 = ease_out(lin(t, self.t_t1, self.t_t1 + 0.5))
            draw_text(ctx, "罠1：AIの「もっともらしい誤り」", 130, y0, 36, TEXT, "K", anchor="l", alpha=k1)
            ka = ease_out(lin(t, self.t_23, self.t_23 + 0.5))
            if ka > 0:
                box(ctx, 130, y0 + 50, 800, 220, hexc("#a689ff"), alpha=ka)
                draw_text(ctx, "2023年・アメリカ", 160, y0 + 92, 30, hexc("#d9ccff"), "K", anchor="l", alpha=ka)
                draw_text(ctx, "弁護士がAIの作った架空の判例を", 160, y0 + 148, 32, TEXT, "K", anchor="l", alpha=ka)
                draw_text(ctx, "書面に引用", 160, y0 + 200, 32, TEXT, "K", anchor="l", alpha=ka)
                kf = ease_out(lin(t, self.t_fine, self.t_fine + 0.4))
                label_chip(ctx, "→ 罰金", 760, y0 + 200, hexc("#a33a2f"), alpha=kf, size=32)
            kb = ease_out(lin(t, self.t_25, self.t_25 + 0.5))
            if kb > 0:
                box(ctx, 130, y0 + 300, 800, 260, hexc("#a689ff"), alpha=kb)
                draw_text(ctx, "2025年2月・検索のAI要約", 160, y0 + 342, 30, hexc("#d9ccff"), "K", anchor="l", alpha=kb)
                draw_text(ctx, "「小石を1日1つ食べるべき」と紹介", 160, y0 + 398, 32, TEXT, "K", anchor="l", alpha=kb)
                ko = ease_out(lin(t, self.t_onion, self.t_onion + 0.5))
                draw_text(ctx, "元は風刺サイト The Onion の冗談記事に", 160, y0 + 456, 27, MUTED, "B", anchor="l", alpha=ko)
                draw_text(ctx, "言及した記事 → 文脈を読めず真に受けた", 160, y0 + 500, 27, MUTED, "B", anchor="l", alpha=ko)
            # trap 2 (right half): three biases overlapping
            k2 = ease_out(lin(t, self.t_t2, self.t_t2 + 0.5))
            draw_text(ctx, "罠2：3つのバイアスが重なる", 1000, y0, 36, TEXT, "K", anchor="l", alpha=k2)
            if k2 > 0:
                draw_text(ctx, "（Ciampaglia & Menczer 2018）", 1000, y0 + 44, 24, MUTED, "B", anchor="l", alpha=k2)
            rings = [("認知", "脳が手間を省く", 1250, y0 + 250, hexc("#ff8f70")), ("社会", "仲間内の話を信じる", 1520, y0 + 250, hexc("#7cc4ff")),
                     ("アルゴリズム", "好みの情報ばかり届く", 1385, y0 + 440, hexc("#e0b13e"))]
            for (nm, sub, cx, cy, col), t0 in zip(rings, self.t_b):
                k = ease_out(lin(t, t0, t0 + 0.5))
                if k > 0:
                    circle(ctx, cx, cy, 150 * back_out(k)); ctx.set_source_rgba(*col[:3], 0.22 * k); ctx.fill_preserve()
                    ctx.set_source_rgba(*col[:3], 0.9 * k); ctx.set_line_width(5); ctx.stroke()
            for (nm, sub, cx, cy, col), t0 in zip(rings, self.t_b):
                k = ease_out(lin(t, t0, t0 + 0.5))
                if k > 0:
                    dy = -40 if cy < y0 + 300 else 40
                    dx = {1250: -40, 1520: 40, 1385: 0}[cx]
                    draw_text(ctx, nm, cx + dx, cy + dy - 18, 36, TEXT, "K", alpha=k)
                    draw_text(ctx, sub, cx + dx, cy + dy + 24, 24, MUTED, "B", alpha=k)
            ke = ease_out(lin(t, self.t_echo, self.t_echo + 0.5)) * (1 - lin(t, self.t_hitl - 0.3, self.t_hitl))
            label_chip(ctx, "重なると → 同じ意見ばかり響き合う「エコーチェンバー」", 1385, y0 + 625, hexc("#55657f"), alpha=ke, size=28)
            kh = ease_out(lin(t, self.t_hitl, self.t_hitl + 0.5))
            label_chip(ctx, "AIを使っても、最後の判断と確認は人間（ヒューマン・イン・ザ・ループ）", 960, y0 + 625, hexc("#55657f"), alpha=kh, size=28)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kA); ctx.restore()
        # the balance: both sides on the same desk
        kB = ease_out(lin(t, self.t_bal, self.t_bal + 0.6))
        if kB > 0:
            cx, cy = 960, 330
            line(ctx, [(cx, cy), (cx, cy + 330)], MUTED[:3] + (kB,), 10)
            line(ctx, [(cx - 120, cy + 330), (cx + 120, cy + 330)], MUTED[:3] + (kB,), 12)
            line(ctx, [(cx - 520, cy), (cx + 520, cy)], MUTED[:3] + (kB,), 10)
            circle(ctx, cx, cy, 16); ctx.set_source_rgba(*MUTED[:3], kB); ctx.fill()
            for sx, txt, sub, col in ((-1, "記事・AIの主張", "賛成側の根拠", hexc("#e0b13e")), (1, "反対の根拠", "複数の研究・別資料", hexc("#7cc4ff"))):
                x = cx + sx * 520
                line(ctx, [(x, cy), (x, cy + 90)], MUTED[:3] + (kB,), 4)
                box(ctx, x - 250, cy + 90, 500, 170, col, alpha=kB)
                draw_text(ctx, txt, x, cy + 148, 40, TEXT, "K", alpha=kB)
                draw_text(ctx, sub, x, cy + 208, 30, MUTED, "B", alpha=kB)
            kl = ease_out(lin(t, self.t_bal + 3.0, self.t_bal + 3.5))
            label_chip(ctx, "1つの記事・1つの研究で決めず、同じ机に並べて比べる", 960, 760, hexc("#8a6a1c"), alpha=kl, size=32)


# --------------------------------------------------------------------------------------------------- tiles (S16 / S17)
def tool_icon(ctx, cid, x, y, s):
    """the tool each seat ended with, drawn big (screen space, centre x,y)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if cid == "ryo":
        tablet(ctx, -10, 42, mode="article", stopped=1.0)
        one_line_card(ctx, 46, -8, "ryo", rot=0.08, size=10, w=74)
    elif cid == "akira":
        stamp(ctx, -50, 40, face_down=1.0, s=1.1)
        one_line_card(ctx, 30, 40, "akira", size=10, w=96)
    elif cid == "miho":
        tablet(ctx, 0, 42, mode="tabs", tabs_k=1.0)
    else:
        open_notebook(ctx, 0, 46, w=150, h=84, k_left=1, k_right=1, circle_k=1.0)
    ctx.restore()


def tile(ctx, cid, x, y, w, h, k, lit, size=34, icon_s=1.8):
    if k <= 0:
        return
    col = COL[cid]
    ctx.save(); ctx.push_group()
    if lit > 0:
        radial_glow(ctx, x + w / 2, y + h / 2, w * 0.8, col, 0.5 * lit)
    rrect(ctx, x, y, w, h, 24); ctx.set_source_rgba(*shade(PANEL, 1.15)[:3], 0.96); ctx.fill_preserve()
    ctx.set_source_rgba(*col[:3], 0.5 + 0.5 * lit); ctx.set_line_width(4 + 3 * lit); ctx.stroke()
    draw_text(ctx, CHAR[cid]["name"], x + 26, y + 32, 26, shade(col, 1.3), "K", anchor="l")
    tool_icon(ctx, cid, x + w / 2, y + h * 0.42, icon_s)
    rrect(ctx, x + 14, y + h - 74, w - 28, 60, 16); ctx.set_source_rgba(*col[:3], 0.95); ctx.fill()
    draw_text(ctx, TOOL_TEXT[cid], x + w / 2, y + h - 44, size, TEXT, "K", stroke=3, stroke_col=shade(col, 0.4))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(k * (0.55 + 0.45 * max(lit, 0.0) if lit < 1 else 1)); ctx.restore()


WIDE_OUT = (0.86, 960, 560, 860, 520)


# --------------------------------------------------------------------------------------------------- S16
class S16(Scene):
    sid = "S16"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_now = T("けれど、机の上に")
        self.t_c = [T("一番左、眼鏡"), T("左から二番目、鉢巻"), T("三番目、髪留め"), T("そして一番右、帽子")]
        self.t_cp = T("こうして四つの机を")
        self.t_peek = T("いまは四人の机を順番に")
        self.t_calm = T("落ち着いて話を聞く")
        self.t_end = T("何か特別な専門資格")
        self.sfx += [(self.t_now + 0.2, "whoosh_low", -9)] + [(x + 0.2, "pop", -7) for x in self.t_c] + [(self.t_calm, "chime_soft", -8)]

    def frame(self, ctx, t):
        E = self.E
        then = t < self.t_now
        st = state_upto(1 if then else 5)
        if then:
            st["akira"]["push"] = 1.0
        poses = poses_default()
        act = None
        for j in range(4):
            if self.t_c[j] <= t < (self.t_c[j + 1] if j < 3 else self.t_cp):
                act = j
        for i, c in enumerate(ORDER):
            p = poses[c]; p["bob"] = idle(t, c)
            if not then:
                p["expr"] = "calm"
                p["hr"] = (150, 30); p["hl"] = (-150, 30)
            if act == i:
                p["expr"] = "smile"
        # the counterpart walks along the desks after the four tools are shown
        walk = ease(lin(t, self.t_cp, self.t_peek + 4.0))
        cx_cp = lerp(1760, 1700, walk)
        cam = WIDE_OUT

        def behind(cx):
            if act is not None:
                c = ORDER[act]
                radial_glow(cx, SEAT_X[c], 430, 300, COL[c], 0.35)

        E.world(ctx, cam, t, poses=poses, behind=behind, on_desk=lambda cx: draw_desks(cx, st, t), plates=0.0)
        ctx.save(); apply_cam(ctx, cam)
        for j, c in enumerate(ORDER):
            seat_plate(ctx, c, 1.0 if not then else 0.0, y=DESK_Y + 64)
        ctx.restore()
        # tiles over the desk fronts, lit left to right
        if not then:
            for j, c in enumerate(ORDER):
                k = ease_out(lin(t, self.t_c[j], self.t_c[j] + 0.5))
                lit = 1.0 if act == j else (0.6 if t > self.t_end else 0.0)
                x, _ = world_to_screen(cam, SEAT_X[c], 0)
                tile(ctx, c, x - 170, 616, 340, 230, k, lit, size=26, icon_s=1.35)
        # the counterpart from the opening (bottom right, outside the desk row)
        mood = "confused" if then else ("calm" if t < self.t_calm else "relieved")
        lean = 1.0 if then else -0.8 * walk
        counterpart(ctx, cx_cp, 1000, s=1.05, mood=mood, lean=lean, t=t)
        if then:
            E.chip(ctx, "はじまり：同じ速報チラシ、同じ4点", 960, 262, hexc("#3d4f6e"), alpha=ease_out(lin(t, 0.2, 0.6)), size=36, anchor="c")
        else:
            k = ease_out(lin(t, self.t_now, self.t_now + 0.4)) * (1 - lin(t, self.t_c[0] - 0.3, self.t_c[0]))
            E.chip(ctx, "いま、机の上に残ったもの", 960, 262, hexc("#3d4f6e"), alpha=k, size=36, anchor="c")


# --------------------------------------------------------------------------------------------------- S17
class S17(Scene):
    sid = "S17"
    SAY_ORDER = ["akira", "ryo", "miho", "takuya"]

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_list = [T("まず一呼吸置くこと"), T("誰のデータかを見ること"), T("外から裏を取ること"), T("そして反対の根拠")]
        self.t_tom = T("明日、思わず")
        self.t_q = T("あなたの机の上で")
        self.t_hold = self.pb + self.adur + 0.3
        self.sfx += [(x + 0.1, "soft_pop", -9) for x in self.t_list] + [(self.t_q + 0.3, "chime_soft", -10)]

    def frame(self, ctx, t):
        E = self.E
        tt = min(t, self.t_hold)                      # everything stands still during the silent hold
        st = state_upto(5)
        poses = poses_default()
        face = ease(lin(tt, self.t_tom, self.t_tom + 1.2))
        for c in ORDER:
            p = poses[c]
            p["bob"] = idle(tt, c) if t < self.t_hold else 1e-6
            p["expr"] = "calm"; p["look"] = (0, 0)
            p["hr"] = (150, 30); p["hl"] = (-150, 30)
            if t >= self.t_hold:
                p["blink"] = 1.0
        dark = 0.35 + 0.3 * face
        E.world(ctx, CAM_FULL, tt, poses=poses, on_desk=lambda cx: draw_desks(cx, st, tt), plates=0.0,
                tint=(0.02, 0.04, 0.1, dark))
        for j, c in enumerate(ORDER):
            i = self.SAY_ORDER.index(c)
            k = 1.0
            lit = pulse(tt, self.t_list[i] - 0.1, self.t_list[i] + 3.2) if tt < self.t_q else 0.7
            x = 960 + (j - 1.5) * 462
            tile(ctx, c, x - 222, 530, 444, 345, k, lit, size=38, icon_s=2.1)
SCENES = {"S14": S14, "S15": S15, "S16": S16, "S17": S17}
