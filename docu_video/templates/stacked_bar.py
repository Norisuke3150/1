from PIL import ImageDraw

from ..anim import ease_out_cubic, fade, progress
from ..config import PALETTE, W
from ..draw import draw_text, flatten, fmt_int, font, new_layer, rgba
from .base import Template, register


@register("stacked_bar")
class StackedBar(Template):
    """積み上げ棒グラフ（＋比較用の単独棒）.

    params:
      title, unit
      bars: [
        {label, segments:[{label, value, color}], total_label, total_color},
        {label, segments:[{label, value, color}]}   # 比較棒
      ]
      max_value   縦軸の最大値（省略時は合計の最大×1.12）
    """

    def frame(self, t, dur):
        img = self.base()
        L = new_layer()
        d = ImageDraw.Draw(L)
        a = fade(t, dur, 0.4)
        bars = self.p.get("bars", [])
        totals = [sum(s["value"] for s in b["segments"]) for b in bars]
        vmax = float(self.p.get("max_value", max(totals or [1]) * 1.12))
        base_y, top_y = 790, 220
        ph = base_y - top_y
        title = self.p.get("title", "")
        draw_text(L, (140, 110), title, font("sans_bold", 50), PALETTE.text, a, "lm")
        if self.p.get("unit"):
            draw_text(L, (140, 165), f"単位：{self.p['unit']}", font("sans", 26), PALETTE.text_dim, a, "lm")
        d.line((180, base_y, W - 180, base_y), fill=rgba(PALETTE.grid, a), width=3)

        n = len(bars)
        bw = 230
        xs = [W * 0.36, W * 0.72] if n == 2 else [W * (i + 1) / (n + 1) for i in range(n)]
        seg_dur = 1.0
        clock = 0.5
        for bi, (b, x) in enumerate(zip(bars, xs)):
            y = base_y
            draw_text(L, (x, base_y + 44), b.get("label", ""), font("sans_bold", 34), PALETTE.text, a, "mm")
            if b.get("sub"):
                draw_text(L, (x, base_y + 86), b["sub"], font("sans", 26), PALETTE.text_dim, a, "mm")
            for si, s in enumerate(b["segments"]):
                gp = ease_out_cubic(progress(t, clock, seg_dur))
                clock += seg_dur * 0.85
                h = ph * s["value"] / vmax * gp
                if h <= 0:
                    continue
                col = getattr(PALETTE, s.get("color", "muted"))
                d.rectangle((x - bw / 2, y - h, x + bw / 2, y), fill=rgba(col, a * 0.95))
                d.line((x - bw / 2, y - h, x + bw / 2, y - h), fill=rgba((12, 16, 24), a), width=3)
                # 区分ラベル（棒の左/右にリーダー線）
                lp = progress(t, clock - 0.2, 0.5) if s.get("label") else 0.0
                side = -1 if bi == 0 else 1
                lx = x + side * (bw / 2 + 40)
                ym = y - h / 2
                d.line((x + side * bw / 2, ym, lx, ym), fill=rgba(PALETTE.text_dim, a * lp), width=2)
                anchor = "rm" if side < 0 else "lm"
                tx = lx + side * 12
                draw_text(L, (tx, ym - 22), s.get("label", ""), font("sans", 28), PALETTE.text_dim, a * lp, anchor)
                draw_text(L, (tx, ym + 22), fmt_int(s["value"] * gp), font("sans_bold", 44), col if col != PALETTE.muted else PALETTE.text,
                          a * lp, anchor)
                y -= h
            # 合計
            if b.get("total_label"):
                tp = ease_out_cubic(progress(t, clock, 0.8))
                if tp > 0:
                    tc = getattr(PALETTE, b.get("total_color", "red"))
                    yt = base_y - ph * totals[bi] / vmax - 64 - 20 * (1 - tp)
                    draw_text(L, (x, yt - 40), b["total_label"], font("sans", 28), PALETTE.text_dim, a * tp, "mm")
                    draw_text(L, (x, yt + 8), f"{fmt_int(totals[bi] * tp)}{self.p.get('total_unit', '億円')}",
                              font("sans_bold", 64), tc, a * tp, "mm")
                clock += 0.6
            elif bi > 0:
                tp = ease_out_cubic(progress(t, clock - 0.4, 0.8))
                yt = base_y - ph * totals[bi] / vmax - 50
                draw_text(L, (x, yt), b.get("top_label", f"約{fmt_int(totals[bi])}億円"),
                          font("sans_bold", 54), PALETTE.text, a * tp, "mm")
        # 内訳の式（任意）: "6,253 ＋ 872 ＝ 7,125億円"
        eq = self.p.get("equation")
        if eq:
            ep_ = ease_out_cubic(progress(t, float(self.p.get("equation_at", clock)), 0.7))
            draw_text(L, (W - 140, 110 + 10 * (1 - ep_)), eq, font("sans_bold", 44), PALETTE.amber, a * ep_, "rm")
        # 比較の差分ガイド線（任意）
        if self.p.get("compare_line") and n == 2:
            cp = progress(t, clock + 0.3, 0.8)
            yv = base_y - ph * totals[1] / vmax
            x0 = xs[0] - bw / 2
            x1 = x0 + (xs[1] + bw / 2 - x0) * ease_out_cubic(cp)
            for xx in range(int(x0), int(x1), 22):
                d.line((xx, yv, min(xx + 11, x1), yv), fill=rgba(PALETTE.amber, a * 0.8), width=2)
        return flatten(img, L)
