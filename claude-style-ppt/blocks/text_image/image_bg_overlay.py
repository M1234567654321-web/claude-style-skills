"""全图背景 + 底部压字。封面/章节/情绪烘托页。

为保证压字可读，图片上叠一层从底部向上的半透明暗色渐变带（用纯色半透实现）。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import imagehelp as IH

BLOCK_ID = "text_image/image_bg_overlay"
DESCRIPTION = "全图背景 + 底部压字：整屏配图叠标题，适合情绪烘托、章节、视觉冲击页"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 30},
    "subtitle": {"type": "str", "required": False, "max_len": 60},
    "image": {"type": "image_obj", "required": True},
}


def _overlay(slide, T):
    """底部暗色压条，提升压字对比度。"""
    h = Inches(3.2)
    rect = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), T.SLIDE_H - h, T.SLIDE_W, h
    )
    rect.fill.solid()
    rect.fill.fore_color.rgb = T.C_TEXT1
    rect.fill.transparency = 0  # python-pptx 不直接支持，靠 XML 调
    _set_alpha(rect, 45000)  # 45% 不透明
    rect.line.fill.background()
    rect.shadow.inherit = False
    return rect


def _set_alpha(shape, alpha):
    """给 solidFill 设置 alpha（0-100000）。"""
    from lxml import etree

    ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    srgb = shape.fill._xPr.find(f".//{{{ns}}}solidFill/{{{ns}}}srgbClr")
    if srgb is not None:
        a = etree.SubElement(srgb, f"{{{ns}}}alpha")
        a.set("val", str(alpha))


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    # 全屏图
    IH.place_image(
        slide, content["image"], ctx, Inches(0), Inches(0),
        T.SLIDE_W, T.SLIDE_H, size_key="wide",
    )
    _overlay(slide, T)
    # 压字（白色，强制可读）
    P.add_title(
        slide, content["title"], T.MARGIN, T.SLIDE_H - Inches(2.4),
        Inches(11), Inches(1.2), size=T.SIZE_H1,
        anchor=MSO_ANCHOR.BOTTOM, color=P.TC.BACKGROUND_1, scale=s,
    )
    if content.get("subtitle"):
        P.add_body(
            slide, content["subtitle"], T.MARGIN, T.SLIDE_H - Inches(1.15),
            Inches(11), Inches(0.7), size=T.SIZE_H3,
            color=P.TC.BACKGROUND_1, scale=s,
        )
