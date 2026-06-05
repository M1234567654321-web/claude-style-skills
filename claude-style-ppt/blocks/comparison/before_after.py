"""前后对比（comparison/before_after）—— 强调"转变"。

左"之前"(暖灰沉静) → 中间箭头 → 右"之后"(赭红强调),
每侧标题 + 要点列表。区别于 two_column(纯并列),它表达"改进/转变"。
适合产品营销前后对比、方案改进前后。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import tokens as TK

BLOCK_ID = "comparison/before_after"
DESCRIPTION = "前后对比：左'之前'右'之后'中间箭头,强调转变/改进,适合产品对比、方案前后效果"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "before": {"type": "dict", "required": True},  # {"label", "points": [..]}
    "after": {"type": "dict", "required": True},   # {"label", "points": [..]}
}


def _panel(slide, T, x, w, top, h, data, *, accent, scale):
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, int(x), int(top), int(w), int(h))
    try:
        rect.adjustments[0] = 0.05
    except Exception:
        pass
    rect.fill.solid()
    rect.fill.fore_color.rgb = T.C_CARD
    rect.line.color.rgb = (T.C_ACCENT1 if accent else T.C_LINE)
    rect.line.width = Pt(1.0 if accent else 0.5)
    rect.shadow.inherit = False

    pad = Inches(0.35)
    P.add_body(
        slide, data.get("label", ""), int(x + pad), int(top + Inches(0.3)),
        int(w - pad * 2), Inches(0.6), size=T.SIZE_H2,
        color=(P.TC.ACCENT_1 if accent else P.TC.TEXT_2), scale=scale,
    )
    pts = data.get("points", [])
    P.add_bullets(
        slide, pts, int(x + pad), int(top + Inches(1.15)),
        int(w - pad * 2), int(h - Inches(1.4)), size=T.SIZE_BODY, scale=scale,
    )


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    top = 1.0
    if content.get("title"):
        P.add_title(slide, content["title"], T.MARGIN, Inches(0.95),
                    T.CONTENT_W, Inches(1), size=T.SIZE_H1, scale=s)
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top = 2.5

    panel_top = Inches(top)
    panel_h = Inches(min(3.9, 6.7 - top))
    arrow_w = Inches(0.9)
    panel_w = (T.CONTENT_W - arrow_w) / 2

    _panel(slide, T, T.MARGIN, panel_w, panel_top, panel_h,
           content["before"], accent=False, scale=s)

    # 中间箭头
    ax = T.MARGIN + panel_w
    arrow = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, int(ax + Inches(0.12)),
        int(panel_top + panel_h / 2 - Inches(0.3)),
        int(arrow_w - Inches(0.24)), int(Inches(0.6)),
    )
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = T.C_ACCENT1
    arrow.line.fill.background()
    arrow.shadow.inherit = False

    _panel(slide, T, T.MARGIN + panel_w + arrow_w, panel_w, panel_top, panel_h,
           content["after"], accent=True, scale=s)
