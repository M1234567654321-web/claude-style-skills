"""文字封面：居中大标题 + 副标题 + 暖橘短线装饰。通用兜底封面。"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "covers/cover_typography"
DESCRIPTION = "文字封面：居中大标题、副标题、暖橘短线装饰，适合任何主题开场"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 30},
    "subtitle": {"type": "str", "required": False, "max_len": 50},
    "author": {"type": "str", "required": False, "max_len": 30},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    cw = T.CONTENT_W
    # 暖橘短线（居中，标题上方）
    rule_w = Inches(0.9)
    P.add_accent_rule(
        slide, (T.SLIDE_W - rule_w) // 2, Inches(2.35), rule_w
    )
    # 大标题
    P.add_title(
        slide, content["title"], T.MARGIN, Inches(2.7), cw, Inches(1.4),
        size=T.SIZE_DISPLAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        scale=s,
    )
    # 副标题
    if content.get("subtitle"):
        P.add_body(
            slide, content["subtitle"], T.MARGIN, Inches(4.2), cw, Inches(0.8),
            size=T.SIZE_H3, align=PP_ALIGN.CENTER, color=P.TC.TEXT_2, scale=s,
        )
    # 作者
    if content.get("author"):
        P.add_body(
            slide, content["author"], T.MARGIN, Inches(6.4), cw, Inches(0.5),
            size=T.SIZE_SMALL, align=PP_ALIGN.CENTER, color=P.TC.TEXT_2, scale=s,
        )
