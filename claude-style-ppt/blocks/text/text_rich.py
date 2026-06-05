"""带行内强调的衬线长段：支持 **加粗** 与 ==陶土橘强调==。

正文里用 **重点** 标记加粗、用 ==关键词== 标记陶土橘强调(即"变红",
用 Claude 陶土橘而非刺眼纯红)。其余与 text_paragraph 一致。
"""

from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "text/text_rich"
DESCRIPTION = "带强调的衬线长段：正文用 **加粗** 和 ==陶土橘强调== 标记重点,适合需要突出关键词的说理"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 28},
    "body": {"type": "str", "required": True, "max_len": 450},
    # 右侧留白装饰；省略=默认渐变年轮。type: rings / mindmap{center,branches} / wordcloud{words}
    "aside": {"type": "dict", "required": False},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    tcw_in = T.TEXT_COL_W / 914400      # 左栏宽，给右侧装饰让位
    # 右侧留白装饰（先画，置于文字层下方）
    P.render_aside(slide, content.get("aside"))
    # 整簇纵向居中：按标题/正文行数估算，标题/细线/正文随之整体平移
    top, body_h, rule_dy, body_dy = P.vcenter_layout(
        content["body"], body_w_in=tcw_in, body_size_pt=T.SIZE_BODY.pt * s,
        line_spacing=T.LINE_SPACING_BODY, space_after_pt=8,
        title_text=content["title"], title_w_in=tcw_in,
        title_size_pt=T.SIZE_H1.pt * s,
    )
    P.add_title(
        slide, content["title"], T.MARGIN, Inches(top), T.TEXT_COL_W, Inches(1),
        size=T.SIZE_H1, scale=s,
    )
    P.add_accent_rule(slide, T.MARGIN, Inches(top + rule_dy), Inches(0.8))
    P.add_rich_body(
        slide, content["body"], T.MARGIN, Inches(top + body_dy), T.TEXT_COL_W,
        Inches(max(body_h, 0.6)), size=T.SIZE_BODY, scale=s,
    )
