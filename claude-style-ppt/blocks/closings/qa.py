"""问答页（closings/qa）—— 居中 Q&A,可作末页。

大字"Q & A"或自定义标题 + 副标题 + 可选几个引导问题。
适合教育/答辩/分享的提问环节(常作末页或倒数页)。
"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "closings/qa"
DESCRIPTION = "问答页：居中 Q&A 大字 + 副标题 + 可选引导问题,适合答辩/教育/分享的提问环节"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 16},
    "subtitle": {"type": "str", "required": False, "max_len": 50},
    "prompts": {"type": "list", "required": False},  # 几个引导问题
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    title = content.get("title") or "Q & A"
    has_prompts = bool(content.get("prompts"))

    title_y = 2.0 if has_prompts else 2.7
    P.add_title(
        slide, title, T.MARGIN, Inches(title_y), T.CONTENT_W, Inches(1.4),
        size=T.SIZE_DISPLAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        color=P.TC.ACCENT_1, scale=s,
    )
    rule_w = Inches(0.9)
    P.add_accent_rule(slide, (T.SLIDE_W - rule_w) // 2, Inches(title_y + 1.55), rule_w)

    if content.get("subtitle"):
        P.add_body(
            slide, content["subtitle"], T.MARGIN, Inches(title_y + 1.8),
            T.CONTENT_W, Inches(0.7), size=T.SIZE_H3, align=PP_ALIGN.CENTER,
            color=P.TC.TEXT_2, scale=s,
        )

    if has_prompts:
        prompts = [f"· {p}" for p in content["prompts"][:4]]
        P.add_body(
            slide, "\n".join(prompts), Inches(3.5), Inches(4.3),
            T.SLIDE_W - Inches(7.0), Inches(2.2), size=T.SIZE_BODY,
            align=PP_ALIGN.CENTER, color=P.TC.TEXT_1, scale=s,
        )
