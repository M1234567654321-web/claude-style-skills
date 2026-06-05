"""多指标卡（data/stat_cards）—— 2-4 个关键指标并排。

商业汇报/融资路演的"关键指标"页:大数字赭红,标签墨色,备注暖灰。
比 stat_big_number(单数字)更适合并列多个 KPI。
"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from blocks._shared import primitives as P

BLOCK_ID = "data/stat_cards"
DESCRIPTION = "多指标卡：2-4 个关键数字并排(大数字+标签+备注),适合 KPI/市场规模/核心数据"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "stats": {"type": "list", "required": True},  # [{"number","label","note"?}], 2-4 个
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    top = 1.0
    if content.get("title"):
        P.add_title(slide, content["title"], T.MARGIN, Inches(0.95),
                    T.CONTENT_W, Inches(1), size=T.SIZE_H1, scale=s)
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top = 2.6

    stats = content.get("stats", [])[:4]
    n = max(1, len(stats))
    gap = Inches(0.4)
    col_w = (T.CONTENT_W - gap * (n - 1)) / n
    block_top = top + (6.6 - top) * 0.18  # 垂直略居中偏上

    for i, st in enumerate(stats):
        cx = T.MARGIN + i * (col_w + gap)
        # 大数字
        P.add_title(
            slide, str(st.get("number", "")), cx, Inches(block_top), col_w,
            Inches(1.5), size=Pt(60), align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE, color=P.TC.ACCENT_1, scale=s,
        )
        # 标签
        P.add_body(
            slide, str(st.get("label", "")), cx, Inches(block_top + 1.5), col_w,
            Inches(0.6), size=T.SIZE_H3, align=PP_ALIGN.CENTER,
            color=P.TC.TEXT_1, scale=s,
        )
        # 备注
        if st.get("note"):
            P.add_body(
                slide, str(st["note"]), cx, Inches(block_top + 2.15), col_w,
                Inches(0.8), size=T.SIZE_SMALL, align=PP_ALIGN.CENTER,
                color=P.TC.TEXT_2, scale=s,
            )
        # 指标间细竖分隔线(除最后一个)
        if i < n - 1:
            line_x = cx + col_w + gap / 2
            ln = slide.shapes.add_connector(
                2, int(line_x), Inches(block_top + 0.2),
                int(line_x), Inches(block_top + 2.2),
            )
            ln.line.color.rgb = T.C_LINE
            ln.line.width = Pt(0.5)
            ln.shadow.inherit = False
