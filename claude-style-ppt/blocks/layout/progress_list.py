"""进度列表（layout/progress_list）—— 若干条目 + 进度条。

每行:标签 + 赭红进度条(按 percent 填充) + 百分比数字。
适合会议复盘的项目进度、任务状态。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import tokens as TK

BLOCK_ID = "layout/progress_list"
DESCRIPTION = "进度列表：每项标签+进度条+百分比,适合项目进度、任务状态、复盘进展"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "items": {"type": "list", "required": True},  # [{"label","percent"(0-100),"note"?}]
}


def _bar(slide, x, y, w, h, percent, T):
    # 底条
    bg = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, int(x), int(y), int(w), int(h))
    try:
        bg.adjustments[0] = 0.5
    except Exception:
        pass
    bg.fill.solid()
    bg.fill.fore_color.rgb = T.C_LINE
    bg.line.fill.background()
    bg.shadow.inherit = False
    # 前景(赭红,按比例)
    pct = max(0, min(100, percent)) / 100.0
    fw = int(w * pct)
    if fw > int(h):
        fg = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, int(x), int(y), fw, int(h))
        try:
            fg.adjustments[0] = 0.5
        except Exception:
            pass
        fg.fill.solid()
        fg.fill.fore_color.rgb = T.C_ACCENT1
        fg.line.fill.background()
        fg.shadow.inherit = False


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    top = 1.0
    if content.get("title"):
        P.add_title(slide, content["title"], T.MARGIN, Inches(0.95),
                    T.CONTENT_W, Inches(1), size=T.SIZE_H1, scale=s)
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top = 2.5

    items = content.get("items", [])[:6]
    n = max(1, len(items))
    avail = 6.6 - top
    row_h = min(0.95, avail / n)

    label_w = Inches(3.4)
    bar_x = T.MARGIN + label_w + Inches(0.2)
    pct_w = Inches(0.9)
    bar_w = T.SLIDE_W - T.MARGIN - bar_x - pct_w - Inches(0.2)
    bar_h = Inches(0.22)

    for i, it in enumerate(items):
        y = top + i * row_h
        cy = Inches(y + row_h / 2)
        # 标签
        P.add_body(slide, str(it.get("label", "")), T.MARGIN, int(Inches(y)),
                   int(label_w), int(Inches(row_h)), size=T.SIZE_BODY,
                   anchor=MSO_ANCHOR.MIDDLE, color=P.TC.TEXT_1, scale=s)
        # 进度条
        pct = it.get("percent", 0)
        _bar(slide, bar_x, int(cy - bar_h / 2), int(bar_w), int(bar_h), pct, T)
        # 百分比
        P.add_body(slide, f"{int(pct)}%", int(bar_x + bar_w + Inches(0.15)),
                   int(Inches(y)), int(pct_w), int(Inches(row_h)),
                   size=T.SIZE_SMALL, anchor=MSO_ANCHOR.MIDDLE,
                   align=PP_ALIGN.LEFT, color=P.TC.ACCENT_1, scale=s)
