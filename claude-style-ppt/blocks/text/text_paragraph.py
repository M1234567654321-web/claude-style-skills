"""衬线长段：标题 + 一段衬线正文。Claude 调性核心块。"""

from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "text/text_paragraph"
DESCRIPTION = "衬线长段：标题 + 一段说理性正文，适合概念定义、观点阐述"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 28},
    "body": {"type": "str", "required": True, "max_len": 450},
    "highlight_terms": {"type": "list", "required": False},
    # 右侧留白装饰；省略=默认渐变年轮。type: rings / mindmap{center,branches} / wordcloud{words}
    "aside": {"type": "dict", "required": False},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    tcw_in = T.TEXT_COL_W / 914400      # 左栏宽（标题与正文都收窄到此，给右侧装饰让位）
    # 右侧留白装饰（先画，置于文字层下方）
    P.render_aside(slide, content.get("aside"))
    # 整簇纵向居中：按标题/正文行数估算，标题/细线/正文随之整体平移
    top, body_h, rule_dy, body_dy = P.vcenter_layout(
        content["body"], body_w_in=tcw_in, body_size_pt=T.SIZE_BODY.pt * s,
        line_spacing=T.LINE_SPACING_BODY, space_after_pt=6,
        title_text=content["title"], title_w_in=tcw_in,
        title_size_pt=T.SIZE_H1.pt * s,
    )
    # 标题
    P.add_title(
        slide, content["title"], T.MARGIN, Inches(top), T.TEXT_COL_W, Inches(1),
        size=T.SIZE_H1, scale=s,
    )
    # 标题下暖橘短线
    P.add_accent_rule(slide, T.MARGIN, Inches(top + rule_dy), Inches(0.8))
    # 正文（收窄宽度控制单行字数）
    P.add_body(
        slide, content["body"], T.MARGIN, Inches(top + body_dy), T.TEXT_COL_W,
        Inches(max(body_h, 0.6)), size=T.SIZE_BODY, scale=s,
    )
