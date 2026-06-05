"""章节分隔：大号衬线编号 + 细横线 + 章节名。"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "dividers/divider_numbered"
DESCRIPTION = "章节分隔：左侧大号编号(01)、细横线、章节标题，用于内容分章切换"
FIELDS = {
    "number": {"type": "str", "required": True, "max_len": 4},
    "title": {"type": "str", "required": True, "max_len": 24},
    "subtitle": {"type": "str", "required": False, "max_len": 50},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    # 大号编号
    P.add_title(
        slide, content["number"], T.MARGIN, Inches(2.4), Inches(4), Inches(2),
        size=T.SIZE_STAT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
        color=P.TC.ACCENT_1, scale=s,
    )
    # 细横线
    P.add_divider_line(
        slide, T.MARGIN, Inches(4.55), Inches(5.5), color=P.TC.ACCENT_1
    )
    # 章节名
    P.add_title(
        slide, content["title"], T.MARGIN, Inches(4.75), Inches(9), Inches(1),
        size=T.SIZE_H1, align=PP_ALIGN.LEFT, scale=s,
    )
    if content.get("subtitle"):
        P.add_body(
            slide, content["subtitle"], T.MARGIN, Inches(5.85), Inches(9),
            Inches(0.7), size=T.SIZE_BODY, color=P.TC.TEXT_2, scale=s,
        )
