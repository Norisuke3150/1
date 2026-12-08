"""S08/S09 (Ryo: vertical reading, denominators) and S11/S12 (Miho: lateral reading, SIFT)."""
from base4 import *

INS = (700, 140, 720, 520)                       # tablet close-up insert (screen)
CP_R = dict(x=1700, y=890, s=1.3)
ART_W = 600


def focus_cam(cid):
    return (1.9, SEAT_X[cid], 600, 360, 520)


# ----------------------------------------------------------------------------- article page (content coords, width 600)
ART = {"url": (0, 0, 600, 56), "head": (0, 70, 600, 190), "key": (20, 470, 560, 70), "foot": (20, 680, 560, 46)}


def article_content(ctx, hl_url=0.0, hl_key=0.0, redline=0.0, hl_foot=0.0):
    ctx.rectangle(0, 0, ART_W, 1000); ctx.set_source_rgba(*hexc("#ffffff")); ctx.fill()
    # address bar
    rrect(ctx, 14, 10, 572, 38, 19); ctx.set_source_rgba(*hexc("#e6ebf3")); ctx.fill()
    if hl_url > 0:
        rrect(ctx, 10, 6, 580, 46, 23); ctx.set_source_rgba(1, 0.8, 0.2, hl_url); ctx.set_line_width(5); ctx.stroke()
    rrect(ctx, 30, 22, 12, 14, 3); ctx.set_source_rgba(*hexc("#4fa37a")); ctx.fill()
    draw_text(ctx, "healthy-habit-news.org/report", 52, 29, 21, hexc("#2c3d5a"), "B", anchor="l")
    # logo + headline
    circle(ctx, 40, 86, 15); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
    draw_text(ctx, "Healthy Habit News", 64, 86, 20, hexc("#3f7fc4"), "K", anchor="l")
    rrect(ctx, 20, 112, 64, 26, 5); ctx.set_source_rgba(*hexc("#d8443a")); ctx.fill()
    draw_text(ctx, "速報", 52, 125, 17, hexc("#ffffff"), "K")
    draw_text(ctx, "この習慣だけで\n結果が劇的に変わる", 20, 190, 38, hexc("#1c2333"), "K", anchor="l", spacing=6)
    # tidy graph
    rrect(ctx, 20, 262, 560, 180, 10); ctx.set_source_rgba(*hexc("#f2f6fb")); ctx.fill()
    for i, bh in enumerate((50, 80, 112, 146)):
        rrect(ctx, 70 + i * 120, 426 - bh, 70, bh, 6); ctx.set_source_rgba(*hexc("#3f7fc4")); ctx.fill()
    # key sentence
    x, y, w, h = ART["key"]
    if hl_key > 0:
        rrect(ctx, x - 6, y - 6, w + 12, h + 12, 10); ctx.set_source_rgba(1, 0.85, 0.25, 0.45 * hl_key); ctx.fill()
    draw_text(ctx, "研究の96%が効果を支持", x + 10, y + h / 2, 38, hexc("#1c2333"), "K", anchor="l")
    if redline > 0:
        line(ctx, [(x + 10, y + h - 4), (x + 10 + 440 * clamp(redline), y + h - 4)], hexc("#d8443a"), 6)
    for i in range(6):
        line(ctx, [(20, 572 + i * 18), (560 - (i % 3) * 40, 572 + i * 18)], hexc("#c9d1df"), 6)
    # small note at the bottom (where the original study is named)
    x, y, w, h = ART["foot"]
    if hl_foot > 0:
        rrect(ctx, x - 6, y - 6, w + 12, h + 12, 8); ctx.set_source_rgba(0.3, 0.8, 0.5, 0.45 * hl_foot); ctx.fill()
    draw_text(ctx, "※元の研究：特定の患者さんを対象とした研究", x + 6, y + h / 2, 19, hexc("#6b7a93"), "B", anchor="l")
    for i in range(10):
        line(ctx, [(20, 750 + i * 22), (560 - (i % 4) * 30, 750 + i * 22)], hexc("#c9d1df"), 6)


def view(ctx, rect, s, vx, vy, draw):
    sx, sy, sw, sh = rect
    ctx.save(); rrect(ctx, sx, sy, sw, sh, 12); ctx.clip()
    ctx.translate(sx, sy); ctx.scale(s, s); ctx.translate(-vx, -vy)
    draw(ctx)
    ctx.restore()


def view_params(rect, scroll, target=None, zk=0.0, zoom=1.8):
    sx, sy, sw, sh = rect
    s0 = sw / ART_W
    vx0, vy0 = 0.0, scroll
    if target is None or zk <= 0:
        return s0, vx0, vy0
    tx, ty, tw, th = target
    s1 = s0 * zoom
    vx1 = tx + tw / 2 - sw / 2 / s1
    vy1 = ty + th / 2 - sh / 2 / s1
    k = ease(zk)
    s = s0 * (s1 / s0) ** k
    return s, lerp(vx0, vx1, k), lerp(vy0, vy1, k)


def finger(ctx, x, y, alpha=1.0, press=0.0):
    """screen-space fingertip icon."""
    if alpha <= 0:
        return
    ctx.save(); ctx.translate(x, y); ctx.push_group()
    if press > 0:
        circle(ctx, 0, 0, 26 + 14 * press); ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - press)); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, -16, 0, 32, 90, 16); fill_stroke(ctx, SKIN, INK, 4)
    ellipse(ctx, 0, 10, 10, 8); ctx.set_source_rgba(*hexc("#f7e3d2")); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()


# --------------------------------------------------------------------------------------------------- S08
class S08(Scene):
    sid = "S08"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_glass = T("眼鏡のブリッジを軽く")
        self.t_take = T("タブレット端末を手に取り")
        self.t_scroll = T("リョウは同じページを")
        self.t_org = T("「ドット・オルグ」")
        self.t_typo = T("誤字脱字もなく")
        self.t_design = T("デザインも洗練")
        self.t_96 = T("研究の九十六パーセント")
        self.t_ok = T("「よし、見た目")
        self.t_show = T("リョウが自信を持って")
        self.t_q = T("「なるほど。")
        self.t_stop = T("リョウの指が")
        self.sfx += [(self.t_glass + 1.4, "tick", -8), (self.t_take + 0.3, "whoosh", -10), (self.t_org + 0.2, "soft_pop", -9),
                     (self.t_96 + 0.6, "draw", -7), (self.t_q, "question", -8), (self.t_stop + 0.5, "buzz", -12)]
        for i in range(6):
            self.sfx.append((self.t_scroll + 0.6 + i * 1.1, "page", -12))

    def scroll(self, t):
        # repeated vertical swipes over the same page
        a, b = self.t_scroll, self.t_org
        if t < a:
            return 0.0
        if t < b:
            ph = (t - a) / 2.2
            return 260 + 240 * math.sin(ph * 2 * math.pi - math.pi / 2)
        return 20.0

    def frame(self, ctx, t):
        E = self.E
        cam = focus_cam("ryo")
        st = state_upto(2)
        r = st["ryo"]
        r["mode"] = "article" if t > self.t_take else "off"
        r["glow"] = 0.5 if t > self.t_take else 0.0
        r["redline"] = lin(t, self.t_96 + 0.6, self.t_96 + 1.6)
        stop = t > self.t_stop + 0.3
        p = default_pose(); p["bob"] = idle(t, "ryo"); p["expr"] = "focus"; p["look"] = (2, 7)
        signature("ryo", p, lin(t, self.t_glass + 0.3, self.t_glass + 2.3))
        if t > self.t_take:
            sw = math.sin((t - self.t_scroll) / 2.2 * 2 * math.pi) if self.t_scroll < t < self.t_org else 0.0
            p["hr"] = (34, -34 + 12 * sw); p["hr_shape"] = "point"; p["hr_dir"] = -1.3
            p["hl"] = (-40, -10)
        if t > self.t_ok:
            p["expr"] = "happy"; p["look"] = (6, 0)
        if t > self.t_q:
            p["expr"] = "neutral"
        if stop:
            p["expr"] = "surprise"; p["sweat"] = lin(t, self.t_stop + 0.5, self.t_stop + 1.2); p["look"] = (2, 6)
        poses = poses_default(); poses["ryo"] = p
        cp = dict(CP_R, mood="neutral", mouth=0.6 * pulse(t, self.t_q, self.t_stop))
        if t > self.t_q:
            cp["mood"] = "confused"
        story_world(E, ctx, cam, t, "ryo", poses, st, cp=cp, solo=True)
        # tablet close-up insert: the page the viewer reads
        k = ease_out(lin(t, self.t_take, self.t_take + 0.6))
        if k > 0:
            tx, ty = world_to_screen(cam, SEAT_X["ryo"] + TAB_DX, DESK_Y - 30)
            connector(ctx, (tx, ty), (INS[0] + 30, INS[1] + INS[3] - 60), alpha=k)
            rect = tablet_insert(ctx, *INS, k=k, src=(tx - 60, ty - 40, 120, 80))
            if k > 0.95:
                zk_url = pulse(t, self.t_org - 0.2, self.t_96 - 0.4) if t < self.t_96 else 0.0
                zk_key = ease(lin(t, self.t_96 - 0.3, self.t_96 + 0.6)) * (1 - ease(lin(t, self.t_show, self.t_show + 0.8)) * 0.4)
                tgt, zk = (ART["url"], min(1, zk_url * 2)) if zk_url > 0 else (ART["key"], zk_key)
                s, vx, vy = view_params(rect, self.scroll(t), tgt, zk, zoom=1.12 if tgt is ART["url"] else 1.22)
                view(ctx, rect, s, vx, vy, lambda c: article_content(c, hl_url=min(1, zk_url * 2), hl_key=zk_key,
                                                                     redline=lin(t, self.t_96 + 0.6, self.t_96 + 1.6)))
                # the swiping finger (it freezes when the question lands)
                if self.t_scroll < t:
                    sw = math.sin((t - self.t_scroll) / 2.2 * 2 * math.pi) if t < self.t_org else 0.0
                    fy = rect[1] + rect[3] * 0.55 + 90 * sw
                    finger(ctx, rect[0] + rect[2] - 90, fy, alpha=1.0 if t < self.t_org + 0.3 or stop else 0.0)
                if stop:
                    ks = ease_out(lin(t, self.t_stop + 0.3, self.t_stop + 0.6))
                    label_chip(ctx, "指が止まる", rect[0] + rect[2] - 90, rect[1] + rect[3] * 0.55 - 40, hexc("#55657f"), alpha=ks, size=28)
            # labels after the voice names them (outside the page, under the insert)
            ly = INS[1] + INS[3] + 44
            labs = [(self.t_org + 0.8, self.t_96 - 0.4, "整った .org のアドレス"), (self.t_typo + 0.6, self.t_96 - 0.4, "誤字なし"),
                    (self.t_design + 0.6, self.t_96 - 0.4, "洗練されたデザイン")]
            xs = [INS[0] + 170, INS[0] + 400, INS[0] + 590]
            for (a, b, txt), x in zip(labs, xs):
                ka = ease_out(lin(t, a, a + 0.3)) * (1 - lin(t, b - 0.3, b))
                label_chip(ctx, txt, x, ly, hexc("#3d5a86"), alpha=ka, size=26)
            kq = ease_out(lin(t, self.t_q + 3.0, self.t_q + 3.4))
            label_chip(ctx, "何の中の96%？（母数がない）", INS[0] + INS[2] / 2, ly, hexc("#8a3a2c"), alpha=kq, size=28)
        say(ctx, "見た目も数字も\n完璧だ", 440, 12, 300, t, self.t_ok, self.t_q, tail=(420, 170))
        say(ctx, "その96%って\n何の割合？\n他のサイトは？", 1480, 40, 380, t, self.t_q, self.dur, tail=(1660, 470), size=34)


# --------------------------------------------------------------------------------------------------- S09
class S09(DiagramScene):
    sid = "S09"
    cid = "ryo"
    title = "その数字は「何の中の何%」か"
    anchor_from = "リョウのタブレット画面から"
    anchor_back = "リョウの席に戻って"
    prop_world = (372 + TAB_DX - 62, DESK_Y + 12 - 84, 372 + TAB_DX + 62, DESK_Y + 12)

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_old = [T("かつては"), T("あるいは誤字"), T("グラフが整って")]
        self.t_now = T("しかし現在では")
        self.t_vert = T("「垂直読み」")
        self.t_den = T("さらに注意が必要")
        self.t_n1 = T("通常の心理学の論文では")
        self.t_96 = T("九十六パーセントが")
        self.t_n2 = T("「登録レポート」")
        self.t_44 = T("四十四パーセント")
        self.t_so = T("つまり、うまくいった")
        self.t_harv = T("また、ハーバード")
        self.t_50 = T("五十パーセントが")
        self.t_03 = T("二〇〇三年のフォーブス")
        self.t_18 = T("二〇一八年のギャラップ")
        self.t_five = T("情報評価の現場では")
        self.t_q5 = [T("「いつ書かれたか」"), T("「自分の問いに"), T("「書いた人は"), T("「根拠や出典"), T("「どんな目的")]
        self.t_stopf = T("指を止め")
        self.t_stick = T("「誰のデータかを見る」と") - 0.2
        self.sfx += [(x + 0.1, "pop", -10) for x in self.t_old] + [(self.t_now + 0.3, "buzz", -12), (self.t_n1 + 0.3, "whoosh", -10),
                     (self.t_96, "sparkle", -10), (self.t_n2 + 0.3, "whoosh", -10), (self.t_44, "sparkle", -10), (self.t_50, "soft_pop", -9),
                     (self.t_stopf + 0.4, "tick", -8), (self.t_stick, "card", -6), (self.t_stick + 0.4, "write", -8)]
        self.sfx += [(x + 0.1, "pop", -11) for x in self.t_q5]

    def cams(self):
        return focus_cam("ryo"), (3.0, 372 + TAB_DX, DESK_Y - 40, 960, 520)

    def after_cam(self):
        return focus_cam("ryo")

    def draw_story(self, ctx, t, cam):
        st = state_upto(2)
        r = st["ryo"]
        r["mode"] = "article"; r["glow"] = 0.4
        r["redline"] = 1.0 - lin(t, self.t_stopf, self.t_stopf + 0.8)
        r["stopped"] = lin(t, self.t_stopf, self.t_stopf + 0.5)
        r["card"] = ease_out(lin(t, self.t_stick - 0.3, self.t_stick))
        r["card_w"] = lin(t, self.t_stick + 0.2, self.t_stick + 2.0)
        p = default_pose(); p["bob"] = idle(t, "ryo"); p["expr"] = "puzzled"; p["look"] = (2, 7)
        p["hr"] = (34, -34); p["hr_shape"] = "point"; p["hr_dir"] = -1.3; p["hl"] = (-40, -10)
        if t > self.t_back:
            p["expr"] = "calm"
            if t > self.t_stopf:
                p["hr"] = lerp2((34, -34), (60, -10), ease(lin(t, self.t_stopf, self.t_stopf + 0.5))); p["hr_shape"] = "fist"
            if self.t_stick - 0.3 < t < self.t_stick + 2.2:
                p["hr"] = (70 + 30 * lin(t, self.t_stick, self.t_stick + 2.0), -44)
            if t > self.t_stick + 2.4:
                p["hr"] = (150, 30); p["hl"] = (-150, 30); p["expr"] = "smile"
        poses = poses_default(); poses["ryo"] = p
        cp = dict(CP_R, mood="confused" if t < self.t_stick + 1 else "calm") if cam[0] < 2.2 else None
        story_world(self.E, ctx, cam, t, "ryo", poses, st, cp=cp, solo=True)

    # ---------------------------------------------------------------------- diagram
    def band(self, ctx, y, label, pct, k_full, k_fill, col, val_text, unit):
        """population band: a small tag grows to full width (=100% of that population), then the share fills."""
        x0, x1 = 180, 1740
        w = lerp(300, x1 - x0, ease(k_full))
        rrect(ctx, x0, y, w, 92, 14); ctx.set_source_rgba(0.85, 0.89, 0.95, 0.16); ctx.fill_preserve()
        ctx.set_source_rgba(0.85, 0.89, 0.95, 0.8); ctx.set_line_width(3); ctx.stroke()
        draw_text(ctx, label, x0 + 18, y - 26, 30, TEXT, "K", anchor="l")
        if k_full > 0.95:
            draw_text(ctx, "この集まり全体＝100%", x1, y - 26, 24, MUTED, "B", anchor="r")
        if k_fill > 0:
            fw = (x1 - x0) * pct / 100 * ease_out(k_fill)
            rrect(ctx, x0, y, fw, 92, 14); ctx.set_source_rgba(*col[:3], 0.95); ctx.fill()
            draw_text(ctx, val_text, x0 + 26, y + 46, 40, TEXT, "K", anchor="l", alpha=lin(k_fill, 0.6, 1), stroke=4, stroke_col=shade(col, 0.4))
            if pct > 70:
                draw_text(ctx, unit, x0 + fw - 20, y + 46, 26, TEXT, "K", anchor="r", alpha=lin(k_fill, 0.6, 1))
            else:
                draw_text(ctx, unit, x0 + fw + 18, y + 46, 26, MUTED, "B", anchor="l", alpha=lin(k_fill, 0.6, 1))

    def diagram(self, ctx, t):
        rb = COL["ryo"]
        # A. what used to count as a trust mark
        kA = 1 - lin(t, self.t_den - 0.4, self.t_den)
        if kA > 0:
            ctx.save(); ctx.push_group()
            draw_text(ctx, "かつての「信頼の目印」", 160, 216, 36, TEXT, "K", anchor="l")
            for i, (txt, t0) in enumerate(zip([".org / .gov のドメイン", "誤字脱字がない", "整ったグラフ・デザイン"], self.t_old)):
                k = ease_out(lin(t, t0, t0 + 0.4))
                if k > 0:
                    box(ctx, 160, 250 + i * 120, 640, 96, rb, alpha=k)
                    draw_text(ctx, txt, 190, 298 + i * 120, 36, TEXT, "K", anchor="l", alpha=k)
                    ink_mark(ctx, 750, 298 + i * 120, False, alpha=lin(t, self.t_now + 0.3 + 0.3 * i, self.t_now + 0.6 + 0.3 * i), s=1.6)
            kn = ease_out(lin(t, self.t_now + 0.6, self.t_now + 1.1))
            if kn > 0:
                arrow(ctx, 830, 420, 930, 420, MUTED, alpha=kn)
                box(ctx, 960, 330, 760, 180, hexc("#ff8f70"), alpha=kn)
                draw_text(ctx, "いまは誤情報も", 1340, 385, 38, TEXT, "K", alpha=kn)
                draw_text(ctx, "同じ見た目で作れる", 1340, 450, 38, hexc("#ffd2c4"), "K", alpha=kn)
            kv = ease_out(lin(t, self.t_vert, self.t_vert + 0.5))
            if kv > 0:
                rrect(ctx, 990, 560, 130, 200, 10); fill_stroke(ctx, hexc("#f4f7fc"), INK, 3)
                for j in range(6):
                    line(ctx, [(1008, 590 + j * 28), (1100 - (j % 2) * 20, 590 + j * 28)], hexc("#b8c2d6"), 5)
                arrow(ctx, 1150, 570, 1150, 750, rb, alpha=kv, lw=8)
                draw_text(ctx, "垂直読み", 1190, 620, 40, TEXT, "K", anchor="l", alpha=kv)
                draw_text(ctx, "1ページの中だけを縦に読む", 1190, 680, 30, MUTED, "B", anchor="l", alpha=kv)
                draw_text(ctx, "→ 見た目では見抜けない", 1190, 730, 30, hexc("#ffd2c4"), "B", anchor="l", alpha=kv)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kA); ctx.restore()
        # B. denominators: each population becomes the full width first, then the share fills it
        kB = lin(t, self.t_den, self.t_den + 0.4) * (1 - lin(t, self.t_harv - 0.4, self.t_harv))
        if kB > 0:
            ctx.save(); ctx.push_group()
            draw_text(ctx, "「何の割合か」＝ 母数（分母）を確かめる", 160, 216, 38, TEXT, "K", anchor="l")
            self.band(ctx, 330, "母数：通常の心理学論文", 96, lin(t, self.t_n1, self.t_n1 + 1.0), lin(t, self.t_96, self.t_96 + 1.0),
                      hexc("#3f7fc4"), "96%", "が仮説通りの結果")
            if t > self.t_n2:
                self.band(ctx, 540, "母数：事前登録レポート（研究前に計画と仮説を登録）", 44, lin(t, self.t_n2, self.t_n2 + 1.0),
                          lin(t, self.t_44, self.t_44 + 1.0), hexc("#4fa37a"), "44%", "が仮説通りの結果")
            ks = ease_out(lin(t, self.t_so, self.t_so + 0.5))
            if ks > 0:
                label_chip(ctx, "うまくいった研究ほど世に出やすい → 分母が変われば割合も変わる", 960, 720, hexc("#55657f"), alpha=ks, size=30)
            draw_text(ctx, "単位：それぞれの論文群に対する割合（Scheel et al. 2021）", 1760, 790, 22, MUTED, "B", anchor="r",
                      alpha=lin(t, self.t_96, self.t_96 + 1))
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kB); ctx.restore()
        # C. base-rate neglect
        kC = lin(t, self.t_harv, self.t_harv + 0.4) * (1 - lin(t, self.t_03 - 0.4, self.t_03))
        if kC > 0:
            ctx.save(); ctx.push_group()
            draw_text(ctx, "基準率の錯誤：元の発生率（土台の数字）を見落とす", 160, 216, 38, TEXT, "K", anchor="l")
            self.band(ctx, 360, "母数：実験に参加した医師（ハーバード大学医学部）", 50, lin(t, self.t_harv + 0.6, self.t_harv + 1.6),
                      lin(t, self.t_50, self.t_50 + 1.0), hexc("#d9603b"), "50%", "が確率を誤って判断")
            draw_text(ctx, "単位：参加した医師に対する割合（Casscells et al. 1978）", 1760, 560, 22, MUTED, "B", anchor="r",
                      alpha=lin(t, self.t_50, self.t_50 + 1))
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kC); ctx.restore()
        # D. two surveys, two different questions: shown side by side, not as one trend
        kD = lin(t, self.t_03, self.t_03 + 0.4) * (1 - lin(t, self.t_five - 0.4, self.t_five))
        if kD > 0:
            ctx.save(); ctx.push_group()
            draw_text(ctx, "別々の調査（質問も回答者も違う）", 160, 216, 38, TEXT, "K", anchor="l")
            for j, (t0, yr, q, pct, who, col) in enumerate([
                    (self.t_03, "2003年", "ネット情報を正確だと考える", 53, "アメリカ人（Forbes 2003）", hexc("#7cc4ff")),
                    (self.t_18, "2018年", "従来の報道に偏り・不正確さを感じる", 62, "調査回答者（Gallup 2018）", hexc("#ffb36b"))]):
                k = ease_out(lin(t, t0 + 0.3, t0 + 1.2))
                if k <= 0:
                    continue
                x0 = 160 + j * 840
                draw_text(ctx, f"{yr}：{q}", x0, 300, 30, TEXT, "K", anchor="l", alpha=k)
                rrect(ctx, x0, 340, 760, 80, 12); ctx.set_source_rgba(0.85, 0.89, 0.95, 0.16 * k); ctx.fill_preserve()
                ctx.set_source_rgba(0.85, 0.89, 0.95, 0.8 * k); ctx.set_line_width(3); ctx.stroke()
                rrect(ctx, x0, 340, 760 * pct / 100 * k, 80, 12); ctx.set_source_rgba(*col[:3], 0.95); ctx.fill()
                draw_text(ctx, ("約" if j == 0 else "") + f"{pct}%", x0 + 24, 380, 40, TEXT, "K", anchor="l", alpha=k, stroke=4, stroke_col=INK)
                draw_text(ctx, "母数：" + who, x0, 460, 26, MUTED, "B", anchor="l", alpha=k)
            kx = ease_out(lin(t, self.t_18 + 3.0, self.t_18 + 3.5))
            label_chip(ctx, "質問も母数も別 → 1本の変化としては比べない", 960, 590, hexc("#55657f"), alpha=kx, size=32)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(kD); ctx.restore()
        # E. the five checks
        kE = lin(t, self.t_five, self.t_five + 0.4)
        if kE > 0:
            draw_text(ctx, "見た目に頼らない5つの視点", 160, 216, 38, TEXT, "K", anchor="l", alpha=kE)
            for j, (txt, t0) in enumerate(zip(["いつ書かれた？", "自分の問いに合う？", "書いた人は専門家？", "根拠・出典はある？", "何の目的で？"],
                                              self.t_q5)):
                k = ease_out(lin(t, t0, t0 + 0.4))
                if k > 0:
                    x = 200 + (j % 3) * 540; y = 300 + (j // 3) * 200
                    box(ctx, x, y, 480, 140, rb, alpha=k)
                    draw_text(ctx, txt, x + 240, y + 70, 40, TEXT, "K", alpha=k)


# --------------------------------------------------------------------------------------------------- S11
class S11(Scene):
    sid = "S11"

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_clip = T("黄色の髪留めを片手で")
        self.t_look = T("ミホは記事の見出しに目を留め")
        self.t_plus = T("「プラス」ボタン")
        self.t_org = T("記事を書いた団体名")
        self.t_trace = T("元の研究タイトルを辿って")
        self.t_paper = T("元の論文そのもの")
        self.t_min = T("数分後、ミホ")
        self.t_say = T("「この記事、見た目は")
        self.t_cp = T("それを聞いた相手")
        self.t_nod = T("大きく頷いた")
        self.sfx += [(self.t_clip + 1.0, "tick", -8), (self.t_look + 0.2, "whoosh", -10), (self.t_plus + 0.4, "pop", -5),
                     (self.t_plus + 0.7, "whoosh", -9), (self.t_org + 0.4, "card", -9), (self.t_paper + 0.2, "page", -8),
                     (self.t_min, "soft_pop", -9), (self.t_nod, "chime_soft", -8)]

    def frame(self, ctx, t):
        E = self.E
        cam = focus_cam("miho")
        st = state_upto(3)
        m = st["miho"]
        kt = ease(lin(t, self.t_plus + 0.4, self.t_plus + 1.2))
        m["mode"] = "tabs" if t > self.t_plus + 0.4 else ("article" if t > self.t_look else "off")
        m["tabs"] = kt; m["glow"] = 0.4 if t > self.t_look else 0.0
        p = default_pose(); p["bob"] = idle(t, "miho"); p["expr"] = "calm"; p["look"] = (2, 7)
        signature("miho", p, lin(t, self.t_clip + 0.3, self.t_clip + 2.3))
        if t > self.t_look:
            p["hr"] = (50, -40); p["hr_shape"] = "point"; p["hr_dir"] = -1.4
        if t > self.t_min:
            p["look"] = (6, 0); p["expr"] = "smile"
            p["hr"] = (80, 10); p["hl"] = (-30, 10)
        poses = poses_default(); poses["miho"] = p
        nod = math.sin((t - self.t_nod) * 7) * 0.5 if self.t_nod < t < self.t_nod + 1.2 else 0.0
        cp = dict(CP_R, mood="neutral" if t < self.t_cp else "relieved", mouth=0.6 * pulse(t, self.t_cp, self.t_nod), lean=-0.3 * nod)
        story_world(E, ctx, cam, t, "miho", poses, st, cp=cp, solo=True,
                    behind=(lambda cx: radial_glow(cx, SEAT_X["miho"], 440, 330, COL["miho"], 0.35 * lin(t, self.t_nod, self.t_nod + 1)))
                    if t > self.t_nod else None)
        k = ease_out(lin(t, self.t_look, self.t_look + 0.6))
        if k > 0:
            tx, ty = world_to_screen(cam, SEAT_X["miho"] + TAB_DX, DESK_Y - 30)
            connector(ctx, (tx, ty), (INS[0] + 30, INS[1] + INS[3] - 60), alpha=k)
            rect = tablet_insert(ctx, *INS, k=k, src=(tx - 60, ty - 40, 120, 80))
            if k > 0.95:
                sx, sy, sw, sh = rect
                # tab strip with the "+" button
                ctx.rectangle(sx, sy, sw, 44); ctx.set_source_rgba(*hexc("#dfe6f1")); ctx.fill()
                rrect(ctx, sx + 8, sy + 6, 200, 38, 8); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
                draw_text(ctx, "速報記事", sx + 108, sy + 25, 22, NAVY_TXT, "K")
                bx, by = sx + (226 if kt <= 0 else 440), sy + 25
                if kt > 0:
                    rrect(ctx, sx + 220, sy + 6, 200, 38, 8); ctx.set_source_rgba(*hexc("#e0f3e8")); ctx.fill()
                    draw_text(ctx, "新しいタブ", sx + 320, sy + 25, 22, hexc("#2f7a55"), "K")
                circle(ctx, bx + 18, by, 16); ctx.set_source_rgba(*hexc("#4fa37a")); ctx.fill()
                draw_text(ctx, "＋", bx + 18, by, 24, hexc("#ffffff"), "K")
                body = (sx, sy + 44, sw, sh - 44)
                half = lerp(sw, sw / 2 - 4, kt)
                left = (sx, sy + 44, half, sh - 44)
                s, vx, vy = view_params(left, 0, ART["head"], 0.0)
                hl_foot = ease(lin(t, self.t_trace, self.t_trace + 0.6)) * (1 - lin(t, self.t_paper + 1.0, self.t_paper + 1.5))
                if hl_foot > 0:
                    s, vx, vy = view_params(left, 0, ART["foot"], hl_foot, zoom=1.4)
                view(ctx, left, s, vx, vy, lambda c: article_content(c, hl_foot=hl_foot))
                if kt > 0:
                    rx = sx + sw - (sw / 2 - 4) * kt
                    right = (rx + 4, sy + 44, sw / 2 - 4, sh - 44)
                    self.right_tab(ctx, right, t)
                    line(ctx, [(rx, sy + 44), (rx, sy + sh)], hexc("#7c879c"), 3)
                fp = pulse(t, self.t_plus + 0.1, self.t_plus + 0.6)
                if self.t_plus - 0.6 < t < self.t_plus + 0.9:
                    finger(ctx, sx + 244, sy + 25, alpha=1.0, press=fp)
            ly = INS[1] + INS[3] + 44
            ka = ease_out(lin(t, self.t_plus + 1.2, self.t_plus + 1.6)) * (1 - lin(t, self.t_min - 0.4, self.t_min))
            label_chip(ctx, "ページの外へ：別タブを横に開く", INS[0] + INS[2] / 2, ly, hexc("#2f7a55"), alpha=ka, size=28)
        tk = pulse(t, self.t_min - 0.1, self.t_min + 2.2)
        if tk > 0:
            E.chip(ctx, "数分後", 960, 60, hexc("#3d4f6e"), alpha=min(1, tk * 3), size=26, anchor="c")
        say(ctx, "元の研究は特定の患者さん\nだけを調べたものでした", 420, 8, 500, t, self.t_say, self.t_cp + 0.5, tail=(420, 170), size=32)
        say(ctx, "本当だ、\n切り取り方が違うね", 1440, 40, 420, t, self.t_cp, self.dur, tail=(1660, 470))

    def right_tab(self, ctx, r, t):
        x, y, w, h = r
        ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
        ctx.rectangle(x, y, w, h); ctx.set_source_rgba(*hexc("#f7fbf8")); ctx.fill()
        k1 = ease_out(lin(t, self.t_org, self.t_org + 0.5)) * (1 - lin(t, self.t_paper - 0.2, self.t_paper + 0.2))
        if k1 > 0:
            rrect(ctx, x + 14, y + 16, w - 28, 44, 22); ctx.set_source_rgba(0.88, 0.92, 0.97, k1); ctx.fill()
            draw_text(ctx, "発信元を検索", x + 34, y + 38, 22, hexc("#2f7a55"), "K", anchor="l", alpha=k1)
            for j, txt in enumerate(["運営している団体は？", "他のサイトでの評判", "記事の書き手"]):
                kk = ease_out(lin(t, self.t_org + 0.6 + 0.5 * j, self.t_org + 1.0 + 0.5 * j)) * k1
                draw_text(ctx, txt, x + 24, y + 100 + j * 64, 24, NAVY_TXT, "K", anchor="l", alpha=kk)
                line(ctx, [(x + 24, y + 128 + j * 64), (x + w - 40, y + 128 + j * 64)], hexc("#c9d1df")[:3] + (kk,), 4)
        k2 = ease_out(lin(t, self.t_paper, self.t_paper + 0.5))
        if k2 > 0:
            draw_text(ctx, "元の論文", x + 24, y + 40, 26, hexc("#2f7a55"), "K", anchor="l", alpha=k2)
            rrect(ctx, x + 18, y + 80, w - 36, 92, 10); ctx.set_source_rgba(0.3, 0.8, 0.5, 0.25 * k2); ctx.fill()
            draw_text(ctx, "対象：特定の患者さん", x + 32, y + 126, 28, NAVY_TXT, "K", anchor="l", alpha=k2)
            kk = ease_out(lin(t, self.t_min + 0.6, self.t_min + 1.2))
            draw_text(ctx, "一般的な習慣の\n研究ではない", x + 32, y + 250, 28, hexc("#a33a2f"), "K", anchor="l", alpha=kk)
            for j in range(3):
                line(ctx, [(x + 24, y + 330 + j * 22), (x + w - 50, y + 330 + j * 22)], hexc("#c9d1df")[:3] + (k2,), 5)
        ctx.restore()


# --------------------------------------------------------------------------------------------------- S12
SIFT = [("S", "Stop", "止まる", "驚いたら、まず止まる"), ("I", "Investigate", "発信元を調べる", "別タブで評判を見る"),
        ("F", "Find", "別の報道を探す", "他はどう報じてる？"), ("T", "Trace", "元を辿る", "元の研究まで遡る")]


class S12(DiagramScene):
    sid = "S12"
    cid = "miho"
    title = "SIFT：ページの外から確かめる4つの手"
    anchor_from = "ミホが横に開いた"
    anchor_back = "ミホの席に戻って"
    prop_world = (1168 + TAB_DX - 62, DESK_Y + 12 - 84, 1168 + TAB_DX + 62, DESK_Y + 12)

    def __init__(self, E):
        super().__init__(E)
        T = self.T
        self.t_cf = T("ワシントン大学")
        self.t_steps = [T("第一に"), T("第二に"), T("第三に"), T("そして第四に")]
        self.t_sw = T("シュワルツェネッガー")
        self.t_deep = T("さらに、偽ニュース")
        self.t_lat = T("ひとつのページを最初から")
        self.t_write = T("メモに「外から裏を取る」") + 0.6
        self.sfx += [(x + 0.2, "pop", -7) for x in self.t_steps] + [(self.t_lat + 0.4, "whoosh", -10), (self.t_write, "write", -7)]

    def cams(self):
        return focus_cam("miho"), (3.0, 1168 + TAB_DX, DESK_Y - 40, 960, 520)

    def after_cam(self):
        return focus_cam("miho")

    def draw_story(self, ctx, t, cam):
        st = state_upto(3)
        m = st["miho"]
        m.update(mode="tabs", tabs=1.0, glow=0.35)
        m["card"] = ease_out(lin(t, self.t_write - 0.4, self.t_write))
        m["card_w"] = lin(t, self.t_write, self.t_write + 2.0)
        m["note"] = 1 - m["card"]
        p = default_pose(); p["bob"] = idle(t, "miho"); p["expr"] = "calm"; p["look"] = (2, 7)
        if self.t_write - 0.4 < t < self.t_write + 2.2:
            p["hr"] = (NOTE_DX - 70 + 100 * lin(t, self.t_write, self.t_write + 2.0), -14); p["hr_shape"] = "pen"
        elif t > self.t_write + 2.2:
            p["hr"] = (-10, 60); p["hl"] = (-110, 50); p["expr"] = "smile"; p["look"] = (5, 1)
        poses = poses_default(); poses["miho"] = p
        cp = dict(CP_R, mood="calm") if cam[0] < 2.2 else None
        story_world(self.E, ctx, cam, t, "miho", poses, st, cp=cp, solo=True)

    def diagram(self, ctx, t):
        g = COL["miho"]
        kc = ease_out(lin(t, self.t_cf, self.t_cf + 0.5))
        draw_text(ctx, "考案：マイク・コールフィールド（ワシントン大学）", 160, 196, 28, MUTED, "B", anchor="l", alpha=kc)
        for j, (L, en, jp, say_) in enumerate(SIFT):
            x, y, w, h = 120 + j * 424, 250, 400, 380
            rrect(ctx, x, y, w, h, 22); ctx.set_source_rgba(0.96, 0.97, 0.99, 0.10); ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(3); ctx.set_dash([10, 8]); ctx.stroke(); ctx.set_dash([])
            k = ease_out(lin(t, self.t_steps[j], self.t_steps[j] + 0.5))
            if k <= 0:
                continue
            box(ctx, x, y, w, h, g, alpha=k)
            draw_text(ctx, L, x + 74, y + 84, 112, hexc("#bff0d4"), "K", alpha=k)
            draw_text(ctx, en, x + 140, y + 84, 32, MUTED, "B", anchor="l", alpha=k)
            draw_text(ctx, jp, x + w / 2, y + 196, 46, TEXT, "K", alpha=k)
            kq = ease_out(lin(t, self.t_steps[j] + 1.0, self.t_steps[j] + 1.4))
            rrect(ctx, x + 16, y + 254, w - 32, 100, 14); ctx.set_source_rgba(1, 1, 1, 0.92 * kq); ctx.fill()
            draw_text(ctx, "ミホ：", x + w / 2, y + 280, 22, hexc("#2f7a55"), "K", alpha=kq)
            draw_text(ctx, say_, x + w / 2, y + 318, 30, NAVY_TXT, "K", alpha=kq)
            if j == 1:
                draw_text(ctx, "＝ 水平読み", x + w / 2, y + h + 32, 32, hexc("#bff0d4"), "K", alpha=kq)
        # below the four frames
        y0 = 690
        ka = ease_out(lin(t, self.t_sw, self.t_sw + 0.5)) * (1 - lin(t, self.t_deep - 0.3, self.t_deep))
        label_chip(ctx, "「批判的に見るのが大切」と分かっていても、実際に手間をかけて確かめる人は限られる", 960, y0 + 40,
                   hexc("#55657f"), alpha=ka, size=28)
        kb = ease_out(lin(t, self.t_deep, self.t_deep + 0.5)) * (1 - lin(t, self.t_lat - 0.3, self.t_lat))
        label_chip(ctx, "読んだ内容を深く考える姿勢がある人ほど、誤りに気づいた後で適切に動きやすい", 960, y0 + 40,
                   hexc("#55657f"), alpha=kb, size=28)
        kl = ease_out(lin(t, self.t_lat, self.t_lat + 0.5))
        if kl > 0:
            box(ctx, 220, y0, 680, 160, hexc("#7c879c"), alpha=kl)
            draw_text(ctx, "垂直読み：1ページを最初から最後まで", 560, y0 + 55, 30, TEXT, "K", alpha=kl)
            draw_text(ctx, "時間がかかり、外の評価が見えない", 560, y0 + 110, 26, MUTED, "B", alpha=kl)
            box(ctx, 1020, y0, 680, 160, g, alpha=kl)
            draw_text(ctx, "水平読み：タブを1つ開いて外から", 1360, y0 + 55, 30, TEXT, "K", alpha=kl)
            draw_text(ctx, "はるかに短時間で正体が見える", 1360, y0 + 110, 26, hexc("#bff0d4"), "B", alpha=kl)
            arrow(ctx, 910, y0 + 80, 1010, y0 + 80, g, alpha=kl)


SCENES = {"S08": S08, "S09": S09, "S11": S11, "S12": S12}
