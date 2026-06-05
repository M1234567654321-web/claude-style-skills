"""结尾页：居中致谢标题 + 副标题 + 暖橘短线。"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "closings/thanks"
DESCRIPTION = "结尾页：居中致谢标题 + 副标题（联系方式/延伸阅读），收束全篇"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 20},
    "subtitle": {"type": "str", "required": False, "max_len": 60},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    cw = T.CONTENT_W
    P.add_title(
        slide, content["title"], T.MARGIN, Inches(2.7), cw, Inches(1.4),
        size=T.SIZE_DISPLAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        scale=s,
    )
    rule_w = Inches(0.9)
    P.add_accent_rule(slide, (T.SLIDE_W - rule_w) // 2, Inches(4.25), rule_w)
    if content.get("subtitle"):
        P.add_body(
            slide, content["subtitle"], T.MARGIN, Inches(4.5), cw, Inches(0.8),
            size=T.SIZE_H3, align=PP_ALIGN.CENTER, color=P.TC.TEXT_2, scale=s,
        )
