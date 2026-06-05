"""团队介绍（layout/team_profiles）—— 2-4 位成员并排。

每人:圆形头像占位(灰) + 姓名(墨色) + 职位(赭红) + 简介(暖灰)。
融资路演必备,也用于公司/团队介绍。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import tokens as TK

BLOCK_ID = "layout/team_profiles"
DESCRIPTION = "团队介绍：2-4 位成员(头像+姓名+职位+简介)并排,适合融资路演团队页、公司介绍"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "members": {"type": "list", "required": True},  # [{"name","role","bio"?}], 2-4 个
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    top = 1.0
    if content.get("title"):
        P.add_title(slide, content["title"], T.MARGIN, Inches(0.95),
                    T.CONTENT_W, Inches(1), size=T.SIZE_H1, scale=s)
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top = 2.5

    members = content.get("members", [])[:4]
    n = max(1, len(members))
    gap = Inches(0.5)
    col_w = (T.CONTENT_W - gap * (n - 1)) / n
    avatar_d = Inches(1.4)
    block_top = top + 0.3

    for i, m in enumerate(members):
        cx = T.MARGIN + i * (col_w + gap)
        center = cx + col_w / 2
        # 圆形头像占位(灰圆 + 中性填充)
        av = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, int(center - avatar_d / 2), int(Inches(block_top)),
            int(avatar_d), int(avatar_d),
        )
        av.fill.solid()
        av.fill.fore_color.rgb = T.C_MIST
        av.line.color.rgb = T.C_LINE
        av.line.width = Pt(0.75)
        av.shadow.inherit = False
        # 头像中心放一个亚麻灰 person 图标
        P.draw_icon(slide, "person", int(center - Inches(0.3)),
                    int(Inches(block_top) + avatar_d / 2 - Inches(0.32)), Inches(0.62))

        name_y = block_top + avatar_d.inches + 0.2
        P.add_body(slide, str(m.get("name", "")), int(cx), int(Inches(name_y)),
                   int(col_w), Inches(0.5), size=T.SIZE_H3, align=PP_ALIGN.CENTER,
                   color=P.TC.TEXT_1, scale=s)
        P.add_body(slide, str(m.get("role", "")), int(cx), int(Inches(name_y + 0.5)),
                   int(col_w), Inches(0.4), size=T.SIZE_SMALL, align=PP_ALIGN.CENTER,
                   color=P.TC.ACCENT_1, scale=s)
        if m.get("bio"):
            P.add_body(slide, str(m["bio"]), int(cx + Inches(0.15)),
                       int(Inches(name_y + 0.95)), int(col_w - Inches(0.3)), Inches(1.1),
                       size=T.SIZE_CAPTION, align=PP_ALIGN.CENTER,
                       color=P.TC.TEXT_2, scale=s)
