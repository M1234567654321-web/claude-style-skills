"""卡片网格：2-4 张并排卡片,每卡 可选图标 + 标题 + 正文。

卡片用淡卡片底 #F2EEE6(与暖纸底 6 色阶差,靠色差"浮起"而非阴影)+ 细描边,
圆角约 8px。无阴影。标题陶土橘,正文暖墨黑小号。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import tokens as TK

BLOCK_ID = "layout/cards_grid"
DESCRIPTION = "卡片网格：2-4 张并排卡片(可带图标),适合并列概念/特性分组,画面有结构感"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "cards": {"type": "list", "required": True},  # [{"icon"?, "heading", "body"}], 2-4 张
}


def _card_bg(slide, x, y, w, h):
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, int(x), int(y), int(w), int(h))
    try:
        rect.adjustments[0] = 0.06   # ~8px 圆角
    except Exception:
        pass
    rect.fill.solid()
    rect.fill.fore_color.rgb = TK.C_CARD
    rect.line.color.rgb = TK.C_LINE
    rect.line.width = Pt(0.5)
    rect.shadow.inherit = False
    return rect


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    top = 1.0
    if content.get("title"):
        P.add_title(
            slide, content["title"], T.MARGIN, Inches(0.95), T.CONTENT_W,
            Inches(1), size=T.SIZE_H1, scale=s,
        )
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top = 2.45

    cards = content.get("cards", [])[:4]
    n = max(1, len(cards))
    gap = Inches(0.4)
    total_w = T.CONTENT_W
    card_w = (total_w - gap * (n - 1)) / n
    card_h = Inches(min(3.8, 6.6 - top))
    pad = Inches(0.32)

    for i, card in enumerate(cards):
        cx = T.MARGIN + i * (card_w + gap)
        _card_bg(slide, cx, Inches(top), card_w, card_h)
        inner_x = cx + pad
        inner_w = card_w - pad * 2
        cur = top + 0.32

        if card.get("icon"):
            icon_sz = Inches(0.5)
            P.draw_icon(slide, card["icon"], inner_x, Inches(cur), icon_sz)
            cur += 0.7

        P.add_body(
            slide, card.get("heading", ""), inner_x, Inches(cur), inner_w, Inches(0.6),
            size=T.SIZE_H3, color=P.TC.ACCENT_2, scale=s,
        )
        cur += 0.7
        P.add_body(
            slide, card.get("body", ""), inner_x, Inches(cur), inner_w,
            Inches(top + card_h.inches - cur - 0.3),
            size=T.SIZE_SMALL, color=P.TC.TEXT_1, scale=s,
        )
