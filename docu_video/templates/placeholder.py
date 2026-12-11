from ..anim import fade
from ..config import H, PALETTE, W
from ..draw import draw_text, flatten, font, new_layer, rounded_rect
from .base import Template, register


@register("placeholder")
class Placeholder(Template):
    """素材未配置 / 未実装テンプレート用の仮描画（ダーク背景＋カット ID）."""
    is_placeholder = True

    def __init__(self, cut, ctx, reason=None):
        super().__init__(cut, ctx)
        self.reason = reason or self.p.get("reason") or "素材未配置"

    def frame(self, t, dur):
        img = self.base()
        L = new_layer()
        a = fade(t, dur, 0.4)
        rounded_rect(L, (W / 2 - 420, H / 2 - 190, W / 2 + 420, H / 2 + 110), 16,
                     outline=PALETTE.muted, alpha=0.8 * a, width=2)
        draw_text(L, (W / 2, H / 2 - 90), self.cut.cut_id, font("sans_bold", 96), PALETTE.text, a, "mm")
        draw_text(L, (W / 2, H / 2 + 10), "PLACEHOLDER", font("sans", 30), PALETTE.amber, a, "mm", tracking=8)
        draw_text(L, (W / 2, H / 2 + 62), self.reason, font("sans", 26), PALETTE.text_dim, a, "mm")
        return flatten(img, L)
