"""左图右文：图片占左 45%，右侧标题 + 衬线段落 + 可选图注。"""

from pptx.util import Inches

from blocks._shared import primitives as P
from blocks._shared import imagehelp as IH

BLOCK_ID = "text_image/image_left"
DESCRIPTION = "左图右文：左侧配图、右侧标题与正文，适合故事/案例/图文并茂叙述"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 28},
    "body": {"type": "str", "required": True, "max_len": 320},
    "image": {"type": "image_obj", "required": True},
    "caption": {"type": "str", "required": False, "max_len": 24},
}

_IMG_X = Inches(0)
_IMG_W = Inches(5.6)
_TXT_X = Inches(6.2)
_TXT_W = Inches(6.3)


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    # 图片满高左栏
    IH.place_image(
        slide, content["image"], ctx, _IMG_X, Inches(0), _IMG_W, T.SLIDE_H,
        size_key="portrait",
    )
    # 右侧文字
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
