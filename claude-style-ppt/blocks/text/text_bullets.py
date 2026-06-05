"""要点列表：标题 + 可选引言 + 暖橘方块前缀的要点。"""

from pptx.util import Inches

from blocks._shared import primitives as P

BLOCK_ID = "text/text_bullets"
DESCRIPTION = "要点列表：标题 + 若干并列要点（暖橘方块前缀），适合罗列多个并列点"
FIELDS = {
    "title": {"type": "str", "required": True, "max_len": 28},
    "intro": {"type": "str", "required": False, "max_len": 80},
    "items": {"type": "list", "required": True},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    P.add_title(
        slide, content["title"], T.MARGIN, Inches(0.95), T.CONTENT_W, Inches(1),
        size=T.SIZE_H1, scale=s,
    )
    P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
    y = 2.35
    if content.get("intro"):
        P.add_body(
            slide, content["intro"], T.MARGIN, Inches(y), T.TEXT_COL_W,
            Inches(0.7), size=T.SIZE_BODY, color=P.TC.TEXT_2, scale=s,
        )
        y += 0.9
    items = content.get("items", [])
    P.add_bullets(
        slide, items, T.MARGIN, Inches(y), Inches(11.3),
        Inches(6.9 - y), size=T.SIZE_BODY, scale=s,
    )
