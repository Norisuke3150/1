import math

from PIL import ImageDraw

from ..anim import ease_in_out_cubic, ease_out_back, ease_out_cubic, fade, lerp, progress
from ..config import PALETTE, W
from ..draw import draw_text, flatten, font, new_layer, rgba
from .base import Template, register


@register("year_arrow")
class YearArrow(Template):
    """「A年」から矢印が伸び「＋N年」を経て「B年」に着地.

    params: from_label, to_label, span_label, from_note, to_note, arrow_start, arrow_sec
    """

    def frame(self, t, dur):
        img = self.base()
        L = new_layer()
        d = ImageDraw.Draw(L)
        a = fade(t, dur, 0.4)
        y = 430
        xa, xb = 470, W - 470
        fa = ease_out_cubic(progress(t, 0.1, 0.7))
        draw_text(L, (xa, y), self.p.get("from_label", "2006"), font("sans_bold", 120), PALETTE.text, a * fa, "mm")
        if self.p.get("from_note"):
            draw_text(L, (xa, y + 100), self.p["from_note"], font("sans", 30), PALETTE.text_dim, a * fa, "mm")
        s0 = float(self.p.get("arrow_start", 0.8))
        sd = float(self.p.get("arrow_sec", 2.2))
        ap = ease_in_out_cubic(progress(t, s0, sd))
        x0, x1 = xa + 190, xb - 190
        xe = lerp(x0, x1, ap)
        if ap > 0:
            d.line((x0, y, xe, y), fill=rgba(PALETTE.amber, a), width=6)
            # 矢じり
            d.polygon([(xe + 22, y), (xe - 6, y - 18), (xe - 6, y + 18)], fill=rgba(PALETTE.amber, a))
            # 年の目盛り
            n = int(self.p.get("ticks", 17))
            for i in range(1, n):
                tx = lerp(x0, x1, i / n)
                if tx < xe - 10:
                    d.line((tx, y - 10, tx, y + 10), fill=rgba(PALETTE.amber, a * 0.55), width=2)
            # ＋N年（矢印に追従してカウントアップ）
            yrs = int(round(ap * int(self.p.get("span_years", 17))))
            lab = self.p.get("span_label", "＋{n}年").format(n=yrs)
            draw_text(L, ((x0 + xe) / 2, y - 70), lab, font("sans_bold", 64), PALETTE.amber, a, "mm")
        # 着地
        lp = progress(t, s0 + sd - 0.05, 0.6)
        if lp > 0:
            sc = ease_out_back(lp)
            sz = max(10, int(120 * sc))
            draw_text(L, (xb, y), self.p.get("to_label", "2023"), font("sans_bold", sz), PALETTE.text, a, "mm")
            # 着地時のリング
            rp = progress(t, s0 + sd, 0.9)
            if 0 < rp < 1:
                r = 90 + 120 * ease_out_cubic(rp)
                d.ellipse((xb - r, y - r, xb + r, y + r), outline=rgba(PALETTE.amber, a * (1 - rp) * 0.7), width=3)
            if self.p.get("to_note"):
                draw_text(L, (xb, y + 100), self.p["to_note"], font("sans", 30), PALETTE.text_dim,
                          a * progress(t, s0 + sd + 0.3, 0.6), "mm")
        return flatten(img, L)
