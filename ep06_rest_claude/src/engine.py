"""Frame composition: world rendering, layouts (center / focus / split), subtitles, citation, panels, render loop."""
import os, subprocess, math, json, sys
import numpy as np
import cairo
from common import *
from room import Layers, paint_layer, apply_cam, CAM_FULL, cam_focus, cam_lerp, draw_lamp, LAMP_X, DESK_Y, clock_hands, nameplates
from chars import Character, default_pose, signature, idle, REST, HEAD_Y

LEFT_BOX = (60, 96, 830, 764)         # x 60..890, y 96..860   (ep03 zones: left stage x60-880)
RIGHT_BOX = (920, 96, 940, 764)       # x 920..1860
FULL_BOX = (60, 96, 1800, 764)        # full-width diagram panel
SUB_BOX = (160, 890, 1600, 150)       # y 890..1040
DEFAULT_PB = 0.0

# subtitle chunk k (k>=1) starts where the narration reaches this phrase
SUB_ANCHORS = {
    "S01": ["それなのに、見出し", "いま、画面に", "ところが、画面に通知音", "そして、チラシの隅", "「これ、すごい"],
    "S02": ["一番左は", "左から二番目は", "三番目は", "そして一番右は", "同じ速報ニュースを前に"],
    "S05": ["速報チラシには", "アキラは本文の細かい", "ところが、受け取った", "するとアキラの顔色", "「いや、ここに"],
    "S06": ["アキラが押した速報チラシから", "行動科学者", "ふたつ目が", "ユーザー行動を", "さらに、ソーシャル", "そして厄介なのが",
            "アキラのように、自分が", "アキラの席に戻って", "すると、向かいの相手"],
    "S08": ["リョウはアキラのように", "リョウは同じページを", "そこには、きちんと", "しかも本文には", "「よし、見た目",
            "相手は画面を覗き込んで", "リョウの指が"],
    "S09": ["リョウのタブレット画面から", "しかし現在では", "ページの中だけを縦に", "さらに注意が必要", "オープンサイエンスの",
            "ところが、研究を始める", "また、ハーバード", "二〇〇三年のフォーブス", "リョウの席に戻って"],
    "S11": ["同じ速報チラシとタブレットを前にしたミホ", "ミホは記事の見出しに目を留めた", "そして、記事を書いた団体名", "数分後、ミホ",
            "「この記事、見た目は", "それを聞いた相手"],
    "S12": ["ミホが横に開いた", "ワシントン大学", "第一に、ストップ", "第二に", "第三に", "そして第四に", "ひとつのページを最初から",
            "ミホの席に戻って"],
    "S14": ["実はタクヤのタブレット", "ところが、タクヤは", "そして左のページに", "タクヤがＡＩの挙げた", "さらに右のページに"],
    "S15": ["タクヤの両面ノートから", "ひとつ目は、生成", "実際、二〇二三年", "また二〇二五年", "ふたつ目の罠が", "この三つが重なると",
            "情報リテラシーの教材でも", "タクヤの席に戻って"],
    "S16": ["一番左、眼鏡", "整ったデザインや", "左から二番目、鉢巻", "自分の考えに合う話ほど", "三番目、髪留め", "ひとつの画面の中を",
            "そして一番右、帽子", "ＡＩの要約や仲間内", "こうして四つの机を"],
    "S17": ["けれど、どんなに", "まず一呼吸置くこと", "明日、思わず", "あなたの机の上で"],
}


CITE = {
    "S06": "出典：Kahneman 2011 / Nielsen 2011 / Wills 2017 / Vosoughi et al. 2018（Writing for Digital Media）",
    "S09": "出典：Scheel et al. 2021 / Casscells et al. 1978 / Forbes 2003 / Gallup 2018",
    "S12": "出典：Caulfield 2019 / Caulfield & Wineburg 2023（Research and the Information Landscape）",
    "S15": "出典：Ciampaglia & Menczer 2018（Writing for Digital Media）ほか教材の事例",
}


class Engine:
    def __init__(self):
        self.L = Layers()
        self.C = {c: Character(c) for c in ORDER}

    # -------------------------------------------------------------- world
    def world(self, ctx, cam, t, poses=None, seats=None, behind=None, on_desk=None, top=None, lamps=(1, 1, 1),
              lamp_aim=(0, 0, 0), night=0.0, lights=(), clock=None, xoff=None, yoff=None, tint=None, plates=1.0):
        """Draw the room through camera `cam` into ctx (screen space, already clipped)."""
        poses = poses or {}
        seats = seats if seats is not None else ORDER
        xoff = xoff or {}
        yoff = yoff or {}
        paint_layer(ctx, self.L.get("back", cam))
        ctx.save(); apply_cam(ctx, cam)
        if clock is not None:
            clock_hands(ctx, 960, 150, 74, clock)
        if behind:
            behind(ctx)
        ps = {}
        for c in seats:
            p = poses.get(c) or default_pose()
            if p.get("bob") == 0.0:
                p["bob"] = idle(t, c)
            ps[c] = p
            if yoff.get(c, 0) < 400:
                self.C[c].draw_body(ctx, SEAT_X[c] + xoff.get(c, 0), p, t, y=DESK_Y + yoff.get(c, 0))
        ctx.restore()
        paint_layer(ctx, self.L.get("front", cam))
        ctx.save(); apply_cam(ctx, cam)
        nameplates(ctx, plates * (1 - lin(cam[0], 1.03, 1.2)))
        for i, x in enumerate(LAMP_X):
            draw_lamp(ctx, x, lamps[i], lamp_aim[i])
        if on_desk:
            on_desk(ctx)
        for c in seats:
            if yoff.get(c, 0) < 60:
                self.C[c].draw_arms(ctx, SEAT_X[c] + xoff.get(c, 0), ps[c], t, y=DESK_Y + yoff.get(c, 0))
        if top:
            top(ctx)
        if night > 0:
            self._night(ctx, night, lights)
        ctx.restore()
        if tint:
            ctx.set_source_rgba(*tint); ctx.rectangle(0, 0, W, H); ctx.fill()

    def _night(self, ctx, amt, lights):
        ctx.push_group()
        ctx.set_source_rgba(0.02, 0.04, 0.1, 0.72 * amt)
        ctx.rectangle(-2000, -2000, 6000, 6000); ctx.fill()
        ctx.set_operator(cairo.OPERATOR_DEST_OUT)
        for (x, y, r, a) in lights:
            g = cairo.RadialGradient(x, y, 0, x, y, r)
            g.add_color_stop_rgba(0, 0, 0, 0, 0.95 * a); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.6 * a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
            ctx.set_source(g); circle(ctx, x, y, r); ctx.fill()
        ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.pop_group_to_source(); ctx.paint()
        for (x, y, r, a) in lights:
            radial_glow(ctx, x, y, r * 0.8, hexc("#ffcf7a"), 0.12 * a * amt)

    # -------------------------------------------------------------- frames / layouts
    def left_frame(self, ctx, draw_fn, accent=None, alpha=1.0):
        x, y, w, h = LEFT_BOX
        ctx.save()
        rrect(ctx, x, y, w, h, 26); ctx.clip()
        draw_fn(ctx)
        ctx.restore()
        rrect(ctx, x, y, w, h, 26)
        ctx.set_source_rgba(*(accent or MUTED)[:3], 0.9 * alpha); ctx.set_line_width(5); ctx.stroke()

    def right_panel(self, ctx, title="", accent=ACC_DATA, alpha=1.0, slide=1.0):
        x, y, w, h = RIGHT_BOX
        dx = (1 - ease_out(slide)) * 120
        ctx.save(); ctx.translate(dx, 0)
        ctx.push_group()
        rrect(ctx, x, y, w, h, 26); ctx.set_source_rgba(*PANEL); ctx.fill_preserve()
        ctx.set_source_rgba(*shade(PANEL, 1.25)); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx, x + 22, y + 26, 10, 52, 5); ctx.set_source_rgba(*accent); ctx.fill()
        if title:
            draw_text(ctx, title, x + 48, y + 52, 34, TEXT, "K", anchor="l")
        ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha * ease_out(slide))
        ctx.restore()

    def citation(self, ctx, label, alpha=1.0):
        if not label or alpha <= 0:
            return
        tw, th = text_size(label, 22, "M")
        x1 = 1840; x0 = x1 - tw - 36
        rrect(ctx, x0, 30, tw + 36, 40, 20)
        ctx.set_source_rgba(0.05, 0.08, 0.14, 0.78 * alpha); ctx.fill()
        draw_text(ctx, label, x1 - 18, 50, 22, MUTED, "M", anchor="r", alpha=alpha)

    def subtitle(self, ctx, text, alpha=1.0, dy=0.0):
        if not text or alpha <= 0:
            return
        size = 50
        tw, th = text_size(text, size, "B")
        pw = min(SUB_BOX[2], tw + 96)
        ph = min(SUB_BOX[3], th + 30)
        cx = 960
        cy = SUB_BOX[1] + SUB_BOX[3] / 2 + dy
        rrect(ctx, cx - pw / 2, cy - ph / 2, pw, ph, 30)
        ctx.set_source_rgba(0.035, 0.05, 0.09, 0.74 * alpha); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 0.10 * alpha); ctx.set_line_width(2); ctx.stroke()
        draw_text(ctx, text, cx, cy, size, TEXT, "B", alpha=alpha, stroke=3, stroke_col=hexc("#0a0f18"))

    def chip(self, ctx, text, x, y, col, alpha=1.0, size=28, anchor="l"):
        tw, th = text_size(text, size, "K")
        x0 = x if anchor == "l" else x - tw / 2 - 22
        rrect(ctx, x0, y - th / 2 - 8, tw + 44, th + 16, (th + 16) / 2)
        ctx.set_source_rgba(*col[:3], 0.95 * alpha); ctx.fill_preserve()
        ctx.set_source_rgba(*INK[:3], alpha); ctx.set_line_width(3); ctx.stroke()
        draw_text(ctx, text, x0 + 22 + tw / 2, y, size, TEXT, "K", alpha=alpha)


# ---------------------------------------------------------------------- scene base
class Scene:
    sid = ""
    layout = "center_stage"

    def __init__(self, E):
        self.E = E
        sc = SCENES[self.sid]
        self.sc = sc
        self.wav = wav_path(self.sid) if sc.get("narration") else None
        self.pb = sc.get("pause_before_sec", DEFAULT_PB if self.wav else 0.0)
        self.pa = sc.get("pause_after_sec", 0.0) + sc.get("pause_after_question_sec", 0.0)
        if self.wav:
            self.adur = scene_audio_dur(self.sid)
            self.dur = self.pb + self.adur + self.pa
        else:
            self.adur = 0.0
            self.dur = sc.get("duration_sec", 2.5)
        self.sfx = []           # (time, name, gain_db)
        self._subs = self._build_subs() if sc.get("subtitle_chunks") else []
        if self.sid in CITE:
            sc["citation_label"] = CITE[self.sid]

    def T(self, phrase, which="start", occ=0):
        return self.pb + phrase_time(self.sid, phrase, which, occurrence=occ)

    def _build_subs(self):
        chunks = self.sc["subtitle_chunks"]
        anchors = SUB_ANCHORS[self.sid]
        assert len(anchors) == len(chunks) - 1, (self.sid, len(anchors), len(chunks))
        starts = [self.pb] + [self.T(a) for a in anchors]
        for i in range(1, len(starts)):
            assert starts[i] > starts[i - 1] + 1.0, (self.sid, i, starts)
        ends = starts[1:] + [self.pb + self.adur + 0.15]
        return [(a, b, c) for a, b, c in zip(starts, ends, chunks)]

    def draw_subs(self, ctx, t):
        for a, b, text in self._subs:
            if b - a > 16.0:          # a long stretch under one chunk: keep it 14 s, then let the diagram breathe
                b = a + 14.0
            if a - 0.01 <= t < b:
                fi = lin(t, a, a + 0.18)
                fo = 1 - lin(t, b - 0.12, b) if b < self._subs[-1][1] else 1 - lin(t, b - 0.25, b)
                self.E.subtitle(ctx, text, min(fi, fo) if b != self._subs[-1][1] else min(fi, fo), dy=(1 - ease_out(fi)) * 8)

    def frame(self, ctx, t):
        raise NotImplementedError

    def render_frame(self, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * RS), int(H * RS))
        ctx = cairo.Context(surf)
        ctx.scale(RS, RS)
        ctx.set_source_rgba(*BG); ctx.paint()
        self.frame(ctx, t)
        self.draw_subs(ctx, t)
        lab = self.sc.get("citation_label") or (self.sc.get("research_box") or {}).get("citation")
        if lab:
            self.E.citation(ctx, lab, self.cite_alpha(t))
        return surf

    def cite_alpha(self, t):
        return 1.0


# ---------------------------------------------------------------------- render
def render_video(scene, out_mp4, audio_wav, n=None):
    n = n or int(round(scene.dur * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{int(W * RS)}x{int(H * RS)}", "-r", str(FPS), "-i", "-",
           "-i", audio_wav,
           "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("SCENE_CRF", "18"), "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-ar", "24000", "-ac", "1",
           "-t", f"{n / FPS:.3f}", "-movflags", "+faststart", out_mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        surf = scene.render_frame(t)
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed for " + out_mp4)
    return n


def stage(E, ctx, t, k_split, cam_full, cam_split, accent=None, **world_kw):
    """Draw the world either full-screen (k_split=0) or inside the rounded left box (k_split=1)."""
    k = ease(k_split)
    cam = cam_lerp(cam_full, cam_split, k) if 0 < k < 1 else (cam_split if k >= 1 else cam_full)
    if k <= 0:
        E.world(ctx, cam, t, **world_kw)
        return
    x0, y0, w0, h0 = LEFT_BOX
    x, y, w, h = lerp(0, x0, k), lerp(0, y0, k), lerp(W, w0, k), lerp(H, h0, k)
    ctx.save(); rrect(ctx, x, y, w, h, 26 * k); ctx.clip()
    E.world(ctx, cam, t, **world_kw)
    ctx.restore()
    rrect(ctx, x, y, w, h, 26 * k)
    ctx.set_source_rgba(*(accent or MUTED)[:3], 0.9 * k); ctx.set_line_width(5); ctx.stroke()


def split_cam(cid, z=1.45, wx_off=0, sy=500):
    return (z, SEAT_X[cid] + wx_off, 560, 490, sy)


class ChapterCard(Scene):
    """2.5 s chapter transition (no narration)."""
    def __init__(self, E, sid):
        self.sid = sid
        super().__init__(E)
        sc = self.sc
        num, rest = sc["title"].split("｜", 1)
        self.num = num
        self.title, self.sub = [x.strip() for x in rest.split("―", 1)] if "―" in rest else (rest, "")
        self.cid = {"S04": "akira", "S07": "ryo", "S10": "miho", "S13": "takuya"}[sid]
        self.sfx += [(0.05, "chapter", -4)]

    def frame(self, ctx, t):
        col = COL[self.cid]
        g = cairo.LinearGradient(0, 0, W, H)
        g.add_color_stop_rgba(0, *shade(BG, 1.0)); g.add_color_stop_rgba(1, *shade(WALL1, 1.1))
        ctx.set_source(g); ctx.paint()
        kin = ease_out(lin(t, 0.0, 0.55)); kout = ease_in(lin(t, self.dur - 0.35, self.dur))
        # diagonal colour band
        ctx.save(); ctx.translate((1 - kin) * -W + kout * W, 0)
        ctx.move_to(0, 330); ctx.line_to(W, 250); ctx.line_to(W, 640); ctx.line_to(0, 720); ctx.close_path()
        ctx.set_source_rgba(*shade(col, 0.85)); ctx.fill()
        ctx.move_to(0, 712); ctx.line_to(W, 632); ctx.line_to(W, 646); ctx.line_to(0, 726); ctx.close_path()
        ctx.set_source_rgba(*shade(col, 1.25)); ctx.fill()
        ctx.restore()
        a = lin(t, 0.25, 0.6) * (1 - kout)
        draw_text(ctx, f"CHAPTER {self.num}", 200, 380, 40, hexc("#ffffff", 0.85), "K", anchor="l", alpha=a)
        draw_text(ctx, f"第{int(self.num)}章", 200, 456, 64, TEXT, "K", anchor="l", alpha=a, stroke=5, stroke_col=shade(col, 0.5))
        kt = ease_out(lin(t, 0.4, 0.9))
        draw_text(ctx, self.title, 200 + (1 - kt) * 60, 556, 84, TEXT, "K", anchor="l", alpha=kt * (1 - kout), stroke=6,
                  stroke_col=shade(col, 0.45))
        ks = ease_out(lin(t, 0.7, 1.2))
        draw_text(ctx, "― " + self.sub, 206 + (1 - ks) * 60, 650, 40, hexc("#ffffff", 0.95), "B", anchor="l", alpha=ks * (1 - kout),
                  stroke=4, stroke_col=shade(col, 0.4))
        # theme character bust on the right
        p = default_pose(); p["expr"] = "focus"
        signature(self.cid, p, lin(t, 0.6, 2.1))
        p["bob"] = idle(t, self.cid)
        ctx.save()
        ctx.translate(1520, 820 + (1 - kin) * 400 + kout * 400); ctx.scale(1.25, 1.25)
        self.E.C[self.cid].draw_body(ctx, 0, p, t, y=0)
        self.E.C[self.cid].draw_arms(ctx, 0, p, t, y=0)
        ctx.restore()
        # bottom fade so the bust is cut cleanly
        g = cairo.LinearGradient(0, 860, 0, 1080)
        g.add_color_stop_rgba(0, *BG[:3], 0); g.add_color_stop_rgba(1, *BG[:3], 1)
        ctx.set_source(g); ctx.rectangle(0, 860, W, 220); ctx.fill()
