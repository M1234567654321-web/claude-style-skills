"""引语封面：大引号 + 引语 + 署名 + 小标题。最 Claude 的开场。"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "covers/cover_quote"
DESCRIPTION = "引语封面：一句引语居中、作者署名、底部小标题，适合读书/观点分享开场"
FIELDS = {
    "quote": {"type": "str", "required": True, "max_len": 60},
    "attribution": {"type": "str", "required": False, "max_len": 40},
    "title": {"type": "str", "required": False, "max_len": 30},
    "subtitle": {"type": "str", "required": False, "max_len": 50},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    cw = Inches(9.5)
    cx = (T.SLIDE_W - cw) // 2
    # 大引号装饰
    P.add_title(
        slide, "“", cx, Inches(1.1), Inches(2), Inches(1.4),
        size=T.SIZE_STAT, align=PP_ALIGN.LEFT, color=P.TC.ACCENT_1, scale=s,
    )
    # 引语
    P.add_title(
        slide, content["quote"], cx, Inches(2.6), cw, Inches(1.8),
        size=T.SIZE_H1, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, scale=s,
    )
    # 署名
    if content.get("attribution"):
        P.add_body(
            slide, content["attribution"], cx, Inches(4.6), cw, Inches(0.6),
            size=T.SIZE_H3, align=PP_ALIGN.CENTER, color=P.TC.ACCENT_2, scale=s,
        )
    # 底部分隔线 + 标题
    if content.get("title"):
        rule_w = Inches(0.9)
        P.add_accent_rule(slide, (T.SLIDE_W - rule_w) // 2, Inches(5.7), rule_w)
        P.add_body(
            slide, content["title"], T.MARGIN, Inches(5.95), T.CONTENT_W,
            Inches(0.7), size=T.SIZE_H3, align=PP_ALIGN.CENTER, scale=s,
        )
    if content.get("subtitle"):
        P.add_body(
            slide, content["subtitle"], T.MARGIN, Inches(6.6), T.CONTENT_W,
            Inches(0.5), size=T.SIZE_SMALL, align=PP_ALIGN.CENTER,
            color=P.TC.TEXT_2, scale=s,
        )
