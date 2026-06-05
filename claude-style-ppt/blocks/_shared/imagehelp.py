"""块内放置图片的统一入口。

block 调用 place_image(...)，由它向 ctx 索要图片路径（ctx["resolve_image"]
由 build_ppt 注入）。拿不到图片时画暖色占位矩形，保证渲染永不中断。
"""

from __future__ import annotations

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt

from . import primitives as P
from . import tokens


def _placeholder(slide, x, y, w, h, image_dict):
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    rect.fill.solid()
    rect.fill.fore_color.rgb = tokens.C_CARD
    rect.line.color.rgb = tokens.C_LINE
    rect.line.width = Pt(0.5)
    rect.shadow.inherit = False
    tf = rect.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pr = tf.paragraphs[0]
    pr.alignment = PP_ALIGN.CENTER
    alt = (image_dict or {}).get("alt") or "配图"
    run = pr.add_run()
    run.text = f"[ {alt} ]"
    run.font.size = tokens.SIZE_SMALL
    run.font.color.rgb = tokens.C_TEXT2
    run.font.name = tokens.MINOR_LATIN
    return rect


def place_image(slide, image_dict, ctx, x, y, w, h, size_key="square"):
    path = None
    resolver = ctx.get("resolve_image")
    if resolver is not None:
        try:
            path = resolver(image_dict, size_key)
        except Exception:
            path = None
    if path:
        return P.add_picture_fit(slide, path, x, y, w, h)
    return _placeholder(slide, x, y, w, h, image_dict)
