"""引用块：左侧暖橘竖条 + 衬线引语 + 署名。Claude 招牌之二，大留白。"""

from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "text/text_quote_block"
DESCRIPTION = "引用块：左竖条 + 大字引语 + 署名，留白充足，适合名言/原文摘抄/金句"
FIELDS = {
    "quote": {"type": "str", "required": True, "max_len": 160},
    "attribution": {"type": "str", "required": False, "max_len": 40},
    "context": {"type": "str", "required": False, "max_len": 80},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    bar_x = T.MARGIN
    quote_x = T.MARGIN + Inches(0.4)
    quote_w = Inches(9.5)
    # 左竖条
    P.add_quote_bar(slide, bar_x, Inches(2.2), Inches(2.6))
    # 引语
    P.add_title(
        slide, content["quote"], quote_x, Inches(2.2), quote_w, Inches(2.6),
        size=T.SIZE_H2, anchor=MSO_ANCHOR.MIDDLE, scale=s,
    )
    # 署名
    if content.get("attribution"):
        P.add_body(
            slide, content["attribution"], quote_x, Inches(5.0), quote_w,
            Inches(0.6), size=T.SIZE_BODY, color=P.TC.ACCENT_2, scale=s,
        )
    if content.get("context"):
        P.add_body(
            slide, content["context"], quote_x, Inches(5.6), quote_w,
            Inches(0.6), size=T.SIZE_SMALL, color=P.TC.TEXT_2, scale=s,
        )
