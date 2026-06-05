"""横向时间线（diagram/timeline）—— 带时间点的里程碑/路线图。

一条横轴 + 3-6 个节点,节点赭红圆点,时间标在轴附近,
标题/描述上下交替排布避免拥挤。区别于 flow_steps(纯步骤无时间轴)。
适合融资里程碑、实施计划、课程节奏。
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import tokens as TK

BLOCK_ID = "diagram/timeline"
DESCRIPTION = "横向时间线：带时间点的里程碑/路线图,节点上下交替,适合计划/里程碑/发展历程"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "events": {"type": "list", "required": True},  # [{"time","label","desc"?}], 3-6 个
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    if content.get("title"):
        P.add_title(slide, content["title"], T.MARGIN, Inches(0.95),
                    T.CONTENT_W, Inches(1), size=T.SIZE_H1, scale=s)
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))

    events = content.get("events", [])[:6]
    n = max(1, len(events))
    axis_y = Inches(3.9)
    left = T.MARGIN + Inches(0.4)
    right = T.SLIDE_W - T.MARGIN - Inches(0.4)
    span = right - left

    # 主横轴
    ln = slide.shapes.add_connector(2, int(left), int(axis_y), int(right), int(axis_y))
    ln.line.color.rgb = T.C_LINE
    ln.line.width = Pt(1.25)
    ln.shadow.inherit = False

    for i, ev in enumerate(events):
        cx = left + span * (i / (n - 1)) if n > 1 else left + span / 2
        # 节点圆点(赭红)
        r = Pt(6)
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, int(cx - r), int(axis_y - r), int(2 * r), int(2 * r))
        dot.fill.solid()
        dot.fill.fore_color.rgb = T.C_ACCENT1
        dot.line.color.rgb = T.C_BG
        dot.line.width = Pt(1.5)
        dot.shadow.inherit = False

        # 时间标签(贴轴,赭红小字)
        P.add_body(
            slide, str(ev.get("time", "")), int(cx - Inches(1)), int(axis_y + Inches(0.12)),
            Inches(2), Inches(0.4), size=T.SIZE_SMALL, align=PP_ALIGN.CENTER,
            color=P.TC.ACCENT_1, scale=s,
        )

        # 标题+描述,奇偶交替上/下
        up = (i % 2 == 0)
        box_w = Inches(2.2)
        bx = int(cx - box_w / 2)
        if up:
            by_title = int(axis_y - Inches(1.5))
            by_desc = int(axis_y - Inches(1.0))
        else:
            by_title = int(axis_y + Inches(0.55))
            by_desc = int(axis_y + Inches(1.05))
        P.add_body(
            slide, str(ev.get("label", "")), bx, by_title, int(box_w), Inches(0.5),
            size=T.SIZE_H3, align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.BOTTOM if up else MSO_ANCHOR.TOP, color=P.TC.TEXT_1, scale=s,
        )
        if ev.get("desc"):
            P.add_body(
                slide, str(ev["desc"]), bx, by_desc, int(box_w), Inches(0.9),
                size=T.SIZE_SMALL, align=PP_ALIGN.CENTER, color=P.TC.TEXT_2, scale=s,
            )
