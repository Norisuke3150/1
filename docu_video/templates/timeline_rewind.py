from PIL import ImageDraw

from ..anim import ease_in_out_cubic, ease_out_back, ease_out_cubic, fade, lerp, progress
from ..config import PALETTE, W
from ..draw import draw_text, flatten, fmt_int, font, new_layer, rgba, rounded_rect
from .base import Template, register


@register("timeline_rewind")
class TimelineRewind(Template):
    """年表が from_year → to_year へ巻き戻り、到着点にカードを表示.

    params:
      from_year, to_year, rewind_start, rewind_sec
      card: {kicker, title, value_prefix, value, value_unit, value_note, accent}
      events: [{year, label}]   年表上の小さな注記（任意）
    """

    def __init__(self, cut, ctx):
        super().__init__(cut, ctx)
        self.y0 = int(self.p.get("from_year", 2023))
        self.y1 = int(self.p.get("to_year", 2006))
        self.rs = float(self.p.get("rewind_start", 0.4))
        self.rd = float(self.p.get("rewind_sec", 3.2))
        self.px_per_year = 230

    def frame(self, t, dur):
        img = self.base()
        L = new_layer()
        d = ImageDraw.Draw(L)
        a = fade(t, dur, 0.4)
        rp = ease_in_out_cubic(progress(t, self.rs, self.rd))
        cur = lerp(self.y0, self.y1, rp)                  # 画面中央の年（連続値）
        cx, ly = W / 2, 330
        # 軸
        d.line((0, ly, W, ly), fill=rgba(PALETTE.grid, a), width=3)
        lo, hi = min(self.y0, self.y1) - 6, max(self.y0, self.y1) + 6
        for y in range(lo, hi + 1):
            x = cx + (y - cur) * self.px_per_year
            if -100 < x < W + 100:
                near = max(0.0, 1 - abs(y - cur) / 4)
                big = y in (self.y0, self.y1)
                col = PALETTE.text if big else PALETTE.text_dim
                d.line((x, ly - (16 if big else 10), x, ly + (16 if big else 10)),
                       fill=rgba(col, a), width=3 if big else 2)
                draw_text(L, (x, ly + 46), str(y), font("sans_bold" if big else "sans", 34 if big else 28),
                          col, a * (0.45 + 0.55 * near), "mm", shadow=False)
            for e in self.p.get("events", []):
                if int(e["year"]) == y and -100 < x < W + 100:
                    draw_text(L, (x, ly - 50), e["label"], font("sans", 24), PALETTE.text_dim,
                              a * 0.8, "mm", shadow=False)
        # 中央のプレイヘッドと年カウンター
        d.polygon([(cx - 12, ly - 34), (cx + 12, ly - 34), (cx, ly - 18)], fill=rgba(PALETTE.amber, a))
        draw_text(L, (cx, 170), str(int(round(cur))), font("sans_bold", 120), PALETTE.text, a, "mm")
        # 巻き戻し中は小さく REWIND 表示
        if 0 < rp < 1:
            draw_text(L, (cx, 82), "◀◀", font("sans", 30), PALETTE.amber, a * 0.8, "mm", shadow=False)
        # 到着後のカード
        card = self.p.get("card")
        if card:
            ct = self.rs + self.rd + 0.15
            cp = ease_out_cubic(progress(t, ct, 0.7))
            if cp > 0:
                self._card(L, card, cp, t - ct, a)
        return flatten(img, L)

    def _card(self, L, c, cp, lt, a):
        cw, ch = 1100, 340
        x0 = W / 2 - cw / 2
        y0 = 450 + 50 * (1 - cp)
        al = a * cp
        rounded_rect(L, (x0, y0, x0 + cw, y0 + ch), 14, fill=PALETTE.panel, alpha=0.92 * al,
                     outline=PALETTE.grid, width=2)
        acc = getattr(PALETTE, c.get("accent", "amber"))
        ImageDraw.Draw(L).rectangle((x0, y0, x0 + 8, y0 + ch), fill=rgba(acc, al))
        draw_text(L, (x0 + 60, y0 + 52), c.get("kicker", ""), font("sans", 30), PALETTE.text_dim, al, "lm")
        draw_text(L, (x0 + 60, y0 + 112), c.get("title", ""), font("sans_bold", 52), PALETTE.text, al, "lm")
        # 数値カウントアップ
        vp = ease_out_cubic(progress(lt, 0.3, 1.4))
        v = float(c.get("value", 0)) * vp
        dec = int(c.get("decimals", 0))
        vs = f"{v:,.{dec}f}" if dec else fmt_int(v)
        pre = c.get("value_prefix", "")
        fpre, fval, funit = font("sans", 40), font("sans_bold", 108), font("sans_bold", 54)
        x = x0 + 60
        yb = y0 + 250
        draw_text(L, (x, yb), pre, fpre, PALETTE.text_dim, al, "ls")
        x += fpre.getlength(pre) + 18
        draw_text(L, (x, yb), vs, fval, acc, al, "ls")
        x += fval.getlength(f"{float(c.get('value', 0)):,.{dec}f}" if dec else fmt_int(c.get("value", 0))) + 10
        draw_text(L, (x, yb), c.get("value_unit", ""), funit, acc, al, "ls")
        note = c.get("value_note")
        if note:
            np_ = progress(lt, 1.5, 0.6)
            draw_text(L, (x0 + 60, y0 + ch - 42), note, font("sans", 38), PALETTE.text,
                      al * np_, "lm")
