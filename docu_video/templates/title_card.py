from PIL import ImageDraw

from ..anim import ease_out_cubic, fade, progress
from ..config import H, PALETTE, W
from ..draw import draw_text, flatten, font, new_layer, rgba
from .base import Template, register


@register("title_card")
class TitleCard(Template):
    """黒画面に白文字（日付など）のみ。params: text, sub(任意), bg(black|navy)."""

    def __init__(self, cut, ctx):
        super().__init__(cut, ctx)
        self.bg = self.p.get("bg", "black")

    def frame(self, t, dur):
        img = self.base()
        L = new_layer()
        a = fade(t, dur, float(self.p.get("fade_in", 0.8)), 0.0)
        p = ease_out_cubic(progress(t, 0.0, 2.5))
        tracking = int(28 - 14 * p)          # 字間がゆっくり締まる
        draw_text(L, (W / 2, H / 2 - 10), self.p.get("text", ""), font("sans", 132),
                  PALETTE.text, a, "mm", tracking=tracking)
        # 細いラインが左右に伸びる
        lw = 360 * ease_out_cubic(progress(t, 0.6, 1.6)) if self.p.get("rule", False) else 0
        if lw > 1:
            ImageDraw.Draw(L).line((W / 2 - lw, H / 2 + 92, W / 2 + lw, H / 2 + 92),
                                   fill=rgba(PALETTE.text_dim, 0.6 * a), width=2)
        if self.p.get("sub"):
            draw_text(L, (W / 2, H / 2 + 140), self.p["sub"], font("sans", 34), PALETTE.text_dim,
                      a * progress(t, 1.2, 0.8), "mm")
        return flatten(img, L)
