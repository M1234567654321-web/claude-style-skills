"""图标要点：每条要点前置一个矢量线性图标(非 emoji)。

比纯 bullets 更有画面,适合"特性/原则/步骤"等并列要点。
图标名 ∈ primitives.ICON_NAMES: focus/time/growth/star/idea/book/balance/connect。
"""

from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "layout/icon_points"
DESCRIPTION = "图标要点：每条要点配一个矢量线性图标,适合特性/原则的并列罗列(比纯文字列表更有画面)"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 28},
    "intro": {"type": "str", "required": False, "max_len": 80},
    "items": {"type": "list", "required": True},  # [{"icon": "focus", "heading": str, "text": str}]
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    P.add_title(
        slide, content["title"], T.MARGIN, Inches(0.95), T.CONTENT_W, Inches(1),
        size=T.SIZE_H1, scale=s,
    )
    P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))

    top = 2.4
    if content.get("intro"):
        P.add_body(
            slide, content["intro"], T.MARGIN, Inches(top), T.TEXT_COL_W,
            Inches(0.6), size=T.SIZE_BODY, color=P.TC.TEXT_2, scale=s,
        )
        top += 0.85

    items = content.get("items", [])[:5]
    n = max(1, len(items))
    avail = 6.7 - top
    row_h = min(1.15, avail / n)
    icon_sz = Inches(min(0.5, row_h * 0.55))
    text_x = T.MARGIN + Inches(0.95)
    text_w = Inches(10.5)

    for i, it in enumerate(items):
        y = top + i * row_h
        # 图标(垂直居中于行)
        P.draw_icon(
            slide, it.get("icon", "focus"), T.MARGIN,
            Inches(y + (row_h - icon_sz.inches) / 2), icon_sz,
        )
        heading = it.get("heading", "")
        text = it.get("text", "")
        if heading and text:
            P.add_body(
                slide, heading, text_x, Inches(y), text_w, Inches(0.5),
                size=T.SIZE_H3, color=P.TC.TEXT_1, anchor=MSO_ANCHOR.MIDDLE, scale=s,
            )
            P.add_body(
                slide, text, text_x, Inches(y + 0.5), text_w, Inches(row_h - 0.5),
                size=T.SIZE_SMALL, color=P.TC.TEXT_2, scale=s,
            )
        else:
            P.add_body(
                slide, heading or text, text_x, Inches(y), text_w, Inches(row_h),
                size=T.SIZE_H3, color=P.TC.TEXT_1, anchor=MSO_ANCHOR.MIDDLE, scale=s,
            )
