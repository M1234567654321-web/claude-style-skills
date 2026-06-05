"""两栏对比：可选总标题 + 左右两栏（各含小标题 + 正文），中间细分隔线。"""

from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "comparison/two_column"
DESCRIPTION = "两栏对比：左右各一个标题与正文，中间分隔线，适合两两对比/并列概念"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "left_title": {"type": "str", "required": True, "max_len": 20},
    "left_body": {"type": "str", "required": True, "max_len": 220},
    "right_title": {"type": "str", "required": True, "max_len": 20},
    "right_body": {"type": "str", "required": True, "max_len": 220},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    top = 1.0
    if content.get("title"):
        P.add_title(
            slide, content["title"], T.MARGIN, Inches(0.95), T.CONTENT_W,
            Inches(1), size=T.SIZE_H1, scale=s,
        )
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top = 2.5

    col_w = Inches(5.4)
    left_x = T.MARGIN
    right_x = Inches(7.1)

    # 左栏（小标题靠颜色区分，不再加短线以免与总标题短线重复）
    P.add_title(
        slide, content["left_title"], left_x, Inches(top + 0.15), col_w,
        Inches(0.8), size=T.SIZE_H2, color=P.TC.ACCENT_1, scale=s,
    )
    P.add_body(
        slide, content["left_body"], left_x, Inches(top + 1.1), col_w,
        Inches(3.5), size=T.SIZE_BODY, scale=s,
    )
    # 右栏
    P.add_title(
        slide, content["right_title"], right_x, Inches(top + 0.15), col_w,
        Inches(0.8), size=T.SIZE_H2, color=P.TC.ACCENT_2, scale=s,
    )
    P.add_body(
        slide, content["right_body"], right_x, Inches(top + 1.1), col_w,
        Inches(3.5), size=T.SIZE_BODY, scale=s,
    )
