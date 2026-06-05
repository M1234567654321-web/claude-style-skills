"""右图左文：图片占右 45%，左侧标题 + 衬线段落。与 image_left 交替破单调。"""

from pptx.util import Inches

from blocks._shared import primitives as P
from blocks._shared import imagehelp as IH

BLOCK_ID = "text_image/image_right"
DESCRIPTION = "右图左文：右侧配图、左侧标题与正文，与 image_left 交替使用避免单调"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 28},
    "body": {"type": "str", "required": True, "max_len": 320},
    "image": {"type": "image_obj", "required": True},
    "caption": {"type": "str", "required": False, "max_len": 24},
}

_TXT_X = Inches(0.83)
_TXT_W = Inches(6.3)
_IMG_X = Inches(7.733)
_IMG_W = Inches(5.6)


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    IH.place_image(
        slide, content["image"], ctx, _IMG_X, Inches(0), _IMG_W, T.SLIDE_H,
        size_key="portrait",
    )
    P.add_title(
        slide, content["title"], _TXT_X, Inches(1.5), _TXT_W, Inches(1),
        size=T.SIZE_H1, scale=s,
    )
    P.add_accent_rule(slide, _TXT_X, Inches(2.55), Inches(0.8))
    P.add_body(
        slide, content["body"], _TXT_X, Inches(2.9), _TXT_W, Inches(3.0),
        size=T.SIZE_BODY, scale=s,
    )
    if content.get("caption"):
        P.add_body(
            slide, content["caption"], _TXT_X, Inches(6.2), _TXT_W, Inches(0.5),
            size=T.SIZE_CAPTION, color=P.TC.TEXT_2, scale=s,
        )
