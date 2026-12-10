"""Episode 7「シャープ 世界の亀山から鴻海買収まで」 — frame composition.
Timing: build/plan.json (cue t0/t1 on the assembled audio). Every visual V001–V080 (vis7.py) starts with its start_cue and
stays until the next visual. Layouts per cue:  dark (hook, black archive), full (narration: panel over the dimmed room),
split (dialogue: camera on the speaker at left, panel at right), room (背景 visuals)."""
import json, math
import numpy as np, soundfile as sf
from engine import *
from base3 import world_to_screen
from cues import CUES, BY_ID
import vis7
from vis7 import VIS, PW, PH, ACC, GOLD

PLAN = json.load(open(os.path.join(ROOT, "build", "plan.json")))
SUB_SIZE, SUB_CY = 48, 968
CHAPTERS = {"V010": ("第1章", "ブラウン管を捨てた会社"), "V020": ("第2章", "世界の亀山という勝利"),
            "V034": ("第3章", "堺 ─ 3,800億円の賭けと逆風"), "V052": ("第4章", "550円から88円へ ─ 身売りまでの4年")}
FINALE = "B054_01"          # 終盤の回収: small banner only (no title visual in the script)
CHAP_PRE, CHAP_POST = 1.25, 1.9


# ============================================================================ timeline objects
class Cue:
    def __init__(self, part, d):
        self.part = part
        self.c = BY_ID[d["id"]]
        self.id, self.t0, self.t1 = d["id"], d["t0"], d["t1"]
        n = [max(1, len("".join(card))) for card in self.c["cards"]]
        dur = self.t1 - self.t0; acc = 0.0; self.cards = []
        for card, m in zip(self.c["cards"], n):
            a = self.t0 + dur * acc / sum(n); acc += m
            self.cards.append((a, self.t0 + dur * acc / sum(n), "\n".join(card)))

    def K(self, j):
        j = min(j, len(self.cards) - 1)
        return self.cards[j][0]


class Vis:
    """Runtime info handed to a visual's draw function: absolute times in the part."""
    def __init__(self, vid, part, cue, t0, cues_by_id):
        self.id, self.part, self.cue, self.t0 = vid, part, cue, t0
        self._cues = cues_by_id
        self.t1 = None

    def K(self, j):                 # card j of the start cue
        return self.cue.K(j)

    def C(self, cue_id, j=0):       # card j of any later cue in this part
        return self._cues[cue_id].K(j)

    def E(self, cue_id=None):       # end of a cue
        return self._cues[cue_id or self.cue.id].t1


def mode_of(cue, vis_kind):
    c = cue.c
    if cue.id in ("B001_01", "B002_01", "B003_01", "B004_01"):
        return "dark"
    if vis_kind == "背景":
        return "room"
    if c["spk"] == "narr" or vis_kind == "章タイトル":
        return "full"
    return "split"


def speaker_cam(cid):
    return (1.5, SEAT_X[cid], 520, 470, 545)


LAY = {"room": dict(dim=0.0, pcx=960, pcy=470, ps=1.12, pa=0.0),
       "full": dict(dim=0.62, pcx=960, pcy=468, ps=1.12, pa=1.0),
       "split": dict(dim=0.10, pcx=1400, pcy=452, ps=0.90, pa=1.0),
       "dark": dict(dim=1.0, pcx=960, pcy=468, ps=1.12, pa=1.0)}


def lay_lerp(a, b, k):
    out = {key: a[key] + (b[key] - a[key]) * k for key in ("dim", "pcx", "pcy", "ps", "pa")}
    out["cam"] = cam_lerp(a["cam"], b["cam"], k)
    out["dark"] = a["dark"] + (b["dark"] - a["dark"]) * k
    return out


# ============================================================================ the part
class Part:
    def __init__(self, E, part):
        self.E, self.part = E, part
        P = PLAN[part]
        self.dur = P["dur"]
        self.cues = [Cue(part, d) for d in P["cues"]]
        self.by_id = {c.id: c for c in self.cues}
        # visuals schedule
        self.vis = []          # content visuals (Vis objects, sorted by start)
        self.chap = []         # (t_start, t_end, vid)
        for cu in self.cues:
            for vid in cu.c["visuals"]:
                if vid in CHAPTERS:
                    self.chap.append((cu.t0 - CHAP_PRE, cu.t0 + CHAP_POST, vid))
                    continue
                self.vis.append(Vis(vid, part, cu, cu.t0, self.by_id))
        for i, v in enumerate(self.vis):
            v.t1 = self.vis[i + 1].t0 if i + 1 < len(self.vis) else self.dur
        # layouts per cue
        self.lay = []
        for cu in self.cues:
            v = self.vis_at(cu.t0 + 0.01)
            kind = VIS[v.id]["kind"] if v else "背景"
            if any(x in CHAPTERS for x in cu.c["visuals"]) or (v and v.id == "V006"):
                kind = "章タイトル"
            m = mode_of(cu, kind)
            L = dict(LAY[m]); L["mode"] = m
            L["dark"] = 1.0 if m == "dark" else 0.0
            if m == "split":
                L["cam"] = speaker_cam(cu.c["cid"])
            else:
                L["cam"] = CAM_FULL
            self.lay.append(L)
        # mouth envelope from the assembled audio
        x, sr = sf.read(os.path.join(ROOT, "build", "audio", part + ".wav"))
        hop = sr // FPS
        n = len(x) // hop
        e = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1))
        self.env = 20 * np.log10(e + 1e-9)

    # -------------------------------------------------------------- lookups
    def cue_at(self, t):
        """(index, cue) of the cue whose slot contains t (slot = from previous cue end to this cue end)."""
        for i, c in enumerate(self.cues):
            if t < c.t1 + (self.cues[i + 1].t0 - c.t1 if i + 1 < len(self.cues) else 99):
                return i, c
        return len(self.cues) - 1, self.cues[-1]

    def vis_at(self, t):
        cur = None
        for v in self.vis:
            if v.t0 <= t:
                cur = v
        return cur

    def speaking(self, t):
        for c in self.cues:
            if c.t0 - 0.03 <= t <= c.t1 + 0.03:
                return c
        return None

    def layout(self, t):
        i, c = self.cue_at(t)
        cur = self.lay[i]
        if i > 0:
            prev = self.lay[i - 1]
            a = c.t0 - 0.28
            k = ease(lin(t, a, a + 0.62))
            if k < 1:
                return lay_lerp(prev, cur, k)
        return lay_lerp(cur, cur, 1.0)

    def mouth_open(self, t):
        f = int(t * FPS)
        if 0 <= f < len(self.env):
            return self.env[f] > -34
        return False

    # -------------------------------------------------------------- characters
    def poses(self, t):
        sc = self.speaking(t)
        spk = sc.c["cid"] if sc else None
        ps = {}
        for cid in ORDER:
            p = default_pose(); p["bob"] = idle(t, cid)
            if spk and spk != cid:
                p["look"] = (7 if SEAT_X[spk] > SEAT_X[cid] else -7, 1)
                p["turn"] = 0.12 if SEAT_X[spk] > SEAT_X[cid] else -0.12
            ps[cid] = p
        # expression holds through the slot (from cue start to the next cue)
        i, c = self.cue_at(t)
        cid = c.c["cid"]
        if cid:
            p = ps[cid]
            tl = t - c.t0
            w = ease(lin(tl, -0.15, 0.35)) * (1 - ease(lin(t, c.t1 + 0.15, c.t1 + 0.45)))
            p["expr"] = c.c["expr"] or "neutral"
            code = c.c["code"]
            if code == "P":         # 資料提示: point at the panel (to the right)
                p["hr"] = lerp2(REST["r"], (150, -250 + 6 * math.sin(t * 2.2)), w); p["hr_shape"] = "point"
                p["hr_dir"] = -0.55; p["turn"] = 0.18 * w; p["look"] = (8 * w, -2 * w)
            elif code == "A":       # 分析: index finger up, small explaining beats
                p["hr"] = lerp2(REST["r"], (70, -190 + 8 * math.sin(t * 3.1)), w); p["hr_shape"] = "point"
                p["hr_dir"] = -math.pi / 2 + 0.25; p["hr_elbow"] = "down"
            elif code == "T":       # ツッコミ: lean in, open hand
                p["lean"] = 0.10 * w; p["head_dy"] = 6 * w
                p["hr"] = lerp2(REST["r"], (120, -120 + 6 * math.sin(t * 6)), w); p["hr_shape"] = "open"
            elif code == "S":       # 驚き・絶句
                p["head_dy"] = -8 * w; p["sweat"] = 0.8 * w
                p["hl"] = lerp2(REST["l"], (-70, -110), w); p["hr"] = lerp2(REST["r"], (70, -110), w)
                p["hl_shape"] = p["hr_shape"] = "open"
            elif code == "Q":       # 疑問
                p["tilt"] = 0.10 * w
                p["hr"] = lerp2(REST["r"], (40, HEAD_Y + 120), w); p["hr_shape"] = "fist"
            elif code == "H":       # 笑顔・共感
                p["tilt"] = -0.05 * w * math.sin(t * 1.3)
            if self.mouth_open(t) and c.t0 - 0.03 <= t <= c.t1 + 0.03:
                p["mouth"] = "o" if p["expr"] != "happy" else "smile"
        return ps, spk

    def room(self, ctx, t, L):
        ps, spk = self.poses(t)

        def behind(cx):
            for cid in ORDER:
                if cid == spk:
                    radial_glow(cx, SEAT_X[cid], DESK_Y - 250, 300, COL[cid], 0.45)
            # archive file boxes on the back wall: a faint row of dated binders
            pass

        self.E.world(ctx, L["cam"], t, poses=ps, behind=behind, night=0.78,
                     lights=[(x, DESK_Y - 40, 440, 1.0) for x in LAMP_X], plates=0.0, clock=None)

    # -------------------------------------------------------------- panel
    def panel(self, ctx, t, L):
        if L["pa"] <= 0.01:
            return
        v = self.vis_at(t)
        if v is None or VIS[v.id]["kind"] == "背景":
            # fade the panel out while the room takes over
            return
        ctx.save()
        ctx.translate(L["pcx"], L["pcy"]); ctx.scale(L["ps"], L["ps"]); ctx.translate(-PW / 2, -PH / 2)
        ctx.push_group()
        vis7.panel_bg(ctx, VIS[v.id]["kind"])
        ctx.save(); rrect(ctx, 0, 0, PW, PH, 26); ctx.clip()
        idx = self.vis.index(v)
        prev = self.vis[idx - 1] if idx > 0 else None
        k = lin(t, v.t0, v.t0 + 0.30)
        same = prev is not None and VIS[prev.id].get("fam") and VIS[prev.id].get("fam") == VIS[v.id].get("fam")
        if prev is not None and k < 1 and not same and VIS[prev.id]["kind"] != "背景":
            ctx.push_group(); VIS[prev.id]["fn"](ctx, t, prev); ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - k)
            ctx.push_group(); VIS[v.id]["fn"](ctx, t, v); ctx.pop_group_to_source(); ctx.paint_with_alpha(k)
        else:
            VIS[v.id]["fn"](ctx, t, v)
        ctx.restore()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(L["pa"])
        ctx.restore()

    # -------------------------------------------------------------- overlays
    def chapter(self, ctx, t):
        for a, b, vid in self.chap:
            if a <= t <= b:
                k = min(ease_out(lin(t, a, a + 0.45)), 1 - ease(lin(t, b - 0.45, b)))
                no, title = CHAPTERS[vid]
                ctx.set_source_rgba(0.03, 0.05, 0.09, 0.86 * k); ctx.rectangle(0, 0, W, H); ctx.fill()
                # four seat-colour bars sweep in under the title
                for i, cid in enumerate(ORDER):
                    kk = ease_out(lin(t, a + 0.10 + 0.06 * i, a + 0.55 + 0.06 * i)) * k
                    x0 = 960 - 330 + i * 165
                    rrect(ctx, x0, 612, 150 * kk, 10, 5); ctx.set_source_rgba(*COL[cid][:3], k); ctx.fill()
                draw_text(ctx, no, 960, 402 - 14 * (1 - k), 46, GOLD, "K", alpha=k)
                size = 84 if len(title) <= 12 else 72
                draw_text(ctx, title, 960, 506 - 10 * (1 - k), size, TEXT, "K", alpha=k, stroke=4, stroke_col=hexc("#05080f"))
                return True
        return False

    def finale_banner(self, ctx, t):
        if FINALE not in self.by_id:
            return
        t0 = self.by_id[FINALE].t0 - 0.6
        if t0 <= t <= t0 + 3.6:
            k = min(ease_out(lin(t, t0, t0 + 0.4)), 1 - ease(lin(t, t0 + 3.1, t0 + 3.6)))
            vis7.tag(ctx, "終盤の回収", 960, 62, k, size=34)

    def subtitle(self, ctx, t):
        for i, c in enumerate(self.cues):
            if c.t0 - 0.1 <= t <= c.t1 + 0.6:
                nxt = self.cues[i + 1].t0 if i + 1 < len(self.cues) else c.t1 + 1.0
                for j, (a, b, text) in enumerate(c.cards):
                    end = b if j < len(c.cards) - 1 else min(c.t1 + 0.3, nxt - 0.06)
                    if a - 0.05 <= t < end:
                        al = min(lin(t, a - 0.05, a + 0.08), 1 - lin(t, end - 0.08, end))
                        self._sub(ctx, text, c.c["cid"], al)
                        return

    def _sub(self, ctx, text, cid, al):
        tw, th = text_size(text, SUB_SIZE, "B")
        pw, ph = min(1720, tw + 110), th + 30
        cy = SUB_CY + (th - 70) * 0.0
        if cy + ph / 2 > 1062:
            cy = 1062 - ph / 2
        x0 = 960 - pw / 2
        rrect(ctx, x0, cy - ph / 2, pw, ph, 28)
        ctx.set_source_rgba(0.035, 0.05, 0.09, 0.78 * al); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 0.10 * al); ctx.set_line_width(2); ctx.stroke()
        if cid:
            col = COL[cid]
            circle(ctx, x0 + 32, cy, 11); ctx.set_source_rgba(*col[:3], al); ctx.fill_preserve()
            ctx.set_source_rgba(*INK[:3], al); ctx.set_line_width(3); ctx.stroke()
        draw_text(ctx, text, 960 + (10 if cid else 0), cy, SUB_SIZE, TEXT, "B", alpha=al, stroke=3, stroke_col=hexc("#0a0f18"))

    # -------------------------------------------------------------- frame
    def render(self, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * RS), int(H * RS))
        ctx = cairo.Context(surf); ctx.scale(RS, RS)
        ctx.set_source_rgba(*BG); ctx.paint()
        L = self.layout(t)
        if L["dark"] < 1:
            self.room(ctx, t, L)
            v = self.vis_at(t)
            if v and v.id == "V080":
                vis7.room_end(ctx, t, v)
            if v and v.id == "V007":
                vis7.room_intro(ctx, t, v)
        if L["dim"] > 0:
            ctx.set_source_rgba(0.02, 0.035, 0.07, L["dim"] * (0.9 if L["dark"] < 1 else 1.0)); ctx.rectangle(0, 0, W, H); ctx.fill()
        if L["dark"] > 0:
            vis7.dark_bg(ctx, t, L["dark"])
        self.panel(ctx, t, L)
        if self.part == "main":
            self.finale_banner(ctx, t)
        self.chapter(ctx, t)
        self.subtitle(ctx, t)
        if self.part == "main" and t > self.dur - 2.5:      # fade to the ED
            k = lin(t, self.dur - 1.2, self.dur)
            ctx.set_source_rgba(0, 0, 0, k); ctx.rectangle(0, 0, W, H); ctx.fill()
        return surf

    def sfx(self):
        out = []
        for v in self.vis:
            for (when, nm, g) in VIS[v.id].get("sfx", []):
                tt = when(v) if callable(when) else v.t0 + when
                out.append((tt, nm, g))
        for a, b, vid in self.chap:
            out.append((a + 0.05, "chapter", -9))
        return sorted(out)
