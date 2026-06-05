"""横向步骤流程：3-5 个圆角矩形卡片等距横排，序号(陶土橘)+标题+短描述，
细箭头连接器串联。autoshape + connector 全矢量可编辑，无阴影、暖纸调性。"""

from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt, Emu

from blocks._shared import primitives as P

BLOCK_ID = "diagram/flow_steps"
DESCRIPTION = "横向步骤流程：3-5 个卡片含序号/标题/短描述，箭头连接，适合流程/步骤/阶段"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "steps": {
        "type": "list", "required": True,
        # 每项为 dict {"label": 标题, "desc": 短描述(可选)}；3-5 项
    },
}


def _set_arrow_end(connector):
    """给直线连接器加纤细三角箭头端点（XML，保持线性克制）。"""
    ns_a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    ln = connector.line._get_or_add_ln()
    tailEnd = ln.find(f"{{{ns_a}}}tailEnd")
    if tailEnd is None:
        from lxml import etree
        tailEnd = etree.SubElement(ln, f"{{{ns_a}}}tailEnd")
    tailEnd.set("type", "triangle")
    tailEnd.set("w", "med")
    tailEnd.set("len", "med")


def _add_card(slide, T, x, y, w, h):
    """淡卡片底圆角矩形（圆角约 6px），0.75pt 淡卡其描边，无阴影。"""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    # 压小默认大圆角到 ~6-8px
    try:
        card.adjustments[0] = 0.06
    except (IndexError, ValueError):
        pass
    card.fill.solid()
    card.fill.fore_color.rgb = T.C_CARD          # 装饰性纯色，淡卡片底
    card.line.color.rgb = T.C_LINE               # 0.75pt 淡卡其细线
    card.line.width = Pt(0.75)
    card.shadow.inherit = False
    # 卡片自身不放文字，文字单独叠加以便精确排版
    card.text_frame.word_wrap = True
    return card


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)

    steps = list(content.get("steps") or [])
    # 规整为 dict，并裁到 3-5 项
    norm = []
    for st in steps:
        if isinstance(st, dict):
            norm.append({
                "label": str(st.get("label", "")),
                "desc": str(st.get("desc", "")),
            })
        else:
            norm.append({"label": str(st), "desc": ""})
    norm = norm[:5]
    n = len(norm)
    if n == 0:
        return

    # 顶部标题（可选）
    top = 1.05
    if content.get("title"):
        P.add_title(
            slide, content["title"], T.MARGIN, Inches(0.95), T.CONTENT_W,
            Inches(1), size=T.SIZE_H1, scale=s,
        )
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top = 2.55

    # ----- 横向均分布局 -----
    avail_w = int(T.CONTENT_W)          # EMU
    left = int(T.MARGIN)                # EMU
    # 卡片间留出箭头空隙；间隙随卡片数量略收
    gap = int(Inches(0.42))
    total_gap = gap * (n - 1)
    card_w = int((avail_w - total_gap) / n)
    # 卡片高度：标题 + 描述，垂直居中于内容区
    card_h = int(Inches(2.05))
    cy = int(Inches(top + 0.55))        # 卡片顶 y

    # 内边距
    pad_x = int(Pt(14))
    pad_top = int(Pt(16))

    centers_y = cy + card_h // 2
    card_rights = []
    card_lefts = []

    for i, st in enumerate(norm):
        cx = left + i * (card_w + gap)
        card_lefts.append(cx)
        card_rights.append(cx + card_w)

        _add_card(slide, T, Emu(cx), Emu(cy), Emu(card_w), Emu(card_h))

        # 序号：01 02 03 …（陶土橘衬线小字，走主题色引用）
        num_tb, num_tf = P.add_textbox(
            slide, Emu(cx + pad_x), Emu(cy + pad_top),
            Emu(card_w - pad_x * 2), Emu(int(Pt(26))),
            anchor=MSO_ANCHOR.TOP,
        )
        np_ = num_tf.paragraphs[0]
        np_.alignment = PP_ALIGN.LEFT
        nrun = np_.add_run()
        nrun.text = f"{i + 1:02d}"
        P._set_run_font(
            nrun, size=Pt(int(T.SIZE_SMALL.pt * s)),
            ea_font=T.THEME_FONT_MAJOR_EA,
            latin_font=T.THEME_FONT_MAJOR_LATIN,
            color_theme=P.TC.ACCENT_1, bold=True,
        )

        # 标题（暖墨黑，衬线 bold，H3）
        lbl_y = cy + pad_top + int(Pt(28))
        lbl_tb, lbl_tf = P.add_textbox(
            slide, Emu(cx + pad_x), Emu(lbl_y),
            Emu(card_w - pad_x * 2), Emu(int(Pt(52))),
            anchor=MSO_ANCHOR.TOP,
        )
        lp = lbl_tf.paragraphs[0]
        lp.alignment = PP_ALIGN.LEFT
        lp.line_spacing = T.LINE_SPACING_TIGHT
        lrun = lp.add_run()
        lrun.text = st["label"]
        P._set_run_font(
            lrun, size=Pt(int(T.SIZE_H3.pt * s)),
            ea_font=T.THEME_FONT_MAJOR_EA,
            latin_font=T.THEME_FONT_MAJOR_LATIN,
            color_theme=P.TC.TEXT_1, bold=True,
        )

        # 描述（次级暖灰小字，可选）
        if st["desc"]:
            desc_y = lbl_y + int(Pt(56))
            desc_tb, desc_tf = P.add_textbox(
                slide, Emu(cx + pad_x), Emu(desc_y),
                Emu(card_w - pad_x * 2),
                Emu(cy + card_h - desc_y - pad_top),
                anchor=MSO_ANCHOR.TOP,
            )
            dp = desc_tf.paragraphs[0]
            dp.alignment = PP_ALIGN.LEFT
            dp.line_spacing = 1.4
            drun = dp.add_run()
            drun.text = st["desc"]
            P._set_run_font(
                drun, size=Pt(int(T.SIZE_CAPTION.pt * s)),
                ea_font=T.THEME_FONT_MINOR_EA,
                latin_font=T.THEME_FONT_MINOR_LATIN,
                color_theme=P.TC.TEXT_2,
            )

    # ----- 卡片间细箭头连接器（淡卡其，带纤细三角箭头）-----
    for i in range(n - 1):
        x1 = Emu(card_rights[i])
        x2 = Emu(card_lefts[i + 1])
        y = Emu(centers_y)
        conn = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, x1, y, x2, y,
        )
        conn.line.color.rgb = T.C_LINE
        conn.line.width = Pt(1)
        conn.shadow.inherit = False
        _set_arrow_end(conn)
