"""大数字页：一个巨大的核心数字 + 标签 + 可选说明。打破文字疲劳。"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "data/stat_big_number"
DESCRIPTION = "大数字页：一个巨大核心数字 + 标签 + 说明，适合强调单个关键数据/结论"
FIELDS = {
    "number": {"type": "str", "required": True, "max_len": 12},
    "label": {"type": "str", "required": True, "max_len": 30},
    "description": {"type": "str", "required": False, "max_len": 90},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    cw = T.CONTENT_W
    # 巨大数字
    P.add_title(
        slide, content["number"], T.MARGIN, Inches(2.0), cw, Inches(2.2),
        size=T.SIZE_STAT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        color=P.TC.ACCENT_1, scale=s,
    )
    # 标签
    P.add_body(
        slide, content["label"], T.MARGIN, Inches(4.4), cw, Inches(0.8),
        size=T.SIZE_H2, align=PP_ALIGN.CENTER, scale=s,
    )
    # 说明
    if content.get("description"):
        P.add_body(
            slide, content["description"], Inches(2.5), Inches(5.4),
            T.SLIDE_W - Inches(5.0), Inches(1.2), size=T.SIZE_BODY,
            align=PP_ALIGN.CENTER, color=P.TC.TEXT_2, scale=s,
        )
