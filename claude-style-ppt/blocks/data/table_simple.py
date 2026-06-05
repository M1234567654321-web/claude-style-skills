"""Claude 风格表格：仅水平细线、无竖线、无箱型、衬线暖色。

用 python-pptx 原生 add_table(可编辑),但清除内置表格样式,并用 lxml
为单元格注入"仅底边"细线(API 不暴露单元格边框)。表头陶土橘加粗。
"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt
from lxml import etree

from blocks._shared import primitives as P
from blocks._shared import tokens as TK

BLOCK_ID = "data/table_simple"
DESCRIPTION = "极简表格：仅水平细线无竖线,表头陶土橘加粗,衬线暖色,适合并列数据/对照"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "headers": {"type": "list", "required": True},
    "rows": {"type": "list", "required": True},   # [[c1, c2, ...], ...]
    "note": {"type": "str", "required": False, "max_len": 60},
}

_NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def _qa(tag):
    return f"{{{_NS_A}}}{tag}"


def _clear_table_style(table):
    """移除内置表格样式与首行/带状底色,避免 Office 默认蓝色箱型。"""
    tbl = table._tbl
    tblPr = tbl.find(_qa("tblPr"))
    if tblPr is not None:
        tblPr.set("firstRow", "0")
        tblPr.set("bandRow", "0")
        sid = tblPr.find(_qa("tableStyleId"))
        if sid is not None:
            tblPr.remove(sid)


def _cell_bottom_border(cell, hex_color, width_pt):
    """给单元格只设底边线(lnB),其余边 noFill。"""
    tc = cell._tc
    tcPr = tc.find(_qa("tcPr"))
    if tcPr is None:
        tcPr = etree.SubElement(tc, _qa("tcPr"))
        tc.insert(0, tcPr)
    # 移除已有边框定义
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(_qa(edge))
        if old is not None:
            tcPr.remove(old)
    # 底边实线
    lnB = etree.SubElement(tcPr, _qa("lnB"))
    lnB.set("w", str(int(Pt(width_pt))))
    lnB.set("cap", "flat")
    fill = etree.SubElement(lnB, _qa("solidFill"))
    clr = etree.SubElement(fill, _qa("srgbClr"))
    clr.set("val", hex_color)
    # 其余三边无线
    for edge in ("lnL", "lnR", "lnT"):
        ln = etree.SubElement(tcPr, _qa(edge))
        etree.SubElement(ln, _qa("noFill"))


def _fill_cell(cell, text, *, header, align, scale):
    cell.fill.solid()
    cell.fill.fore_color.rgb = TK.C_MIST if header else TK.C_BG
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.12)
    cell.margin_right = Inches(0.12)
    cell.margin_top = Inches(0.06)
    cell.margin_bottom = Inches(0.06)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = str(text)
    sz = TK.SIZE_SMALL if header else TK.SIZE_SMALL
    run.font.size = Pt(int(sz.pt * scale))
    run.font.bold = bool(header)
    run.font.name = TK.THEME_FONT_MINOR_LATIN
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(_qa("ea"))
    if ea is None:
        ea = etree.SubElement(rPr, _qa("ea"))
    ea.set("typeface", TK.THEME_FONT_MINOR_EA)
    run.font.color.rgb = TK.C_ACCENT1 if header else TK.C_TEXT1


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

    headers = list(content["headers"])
    rows = [list(r) for r in content["rows"]]
    ncol = len(headers)
    nrow = len(rows) + 1

    tbl_w = T.CONTENT_W
    row_h = Inches(0.55)
    tbl_h = row_h * nrow
    gframe = slide.shapes.add_table(nrow, ncol, T.MARGIN, Inches(top), tbl_w, tbl_h)
    try:
        gframe.shadow.inherit = False
    except Exception:
        pass
    table = gframe.table
    _clear_table_style(table)

    # 列宽均分(首列略宽)
    base = int(tbl_w / ncol)
    table.columns[0].width = Emu(int(base * 1.2))
    for c in range(1, ncol):
        table.columns[c].width = Emu(int((tbl_w - base * 1.2) / (ncol - 1)))

    # 表头
    for c, htext in enumerate(headers):
        cell = table.cell(0, c)
        _fill_cell(cell, htext, header=True, align=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER, scale=s)
        _cell_bottom_border(cell, TK.ACCENT2, 0.75)
    table.rows[0].height = row_h

    # 数据行
    for r, rowvals in enumerate(rows, start=1):
        for c in range(ncol):
            val = rowvals[c] if c < len(rowvals) else ""
            cell = table.cell(r, c)
            _fill_cell(cell, val, header=False, align=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER, scale=s)
            _cell_bottom_border(cell, TK.LINE, 0.5)
        table.rows[r].height = row_h

    if content.get("note"):
        P.add_body(
            slide, content["note"], T.MARGIN,
            Inches(top) + tbl_h + Inches(0.15), T.CONTENT_W, Inches(0.4),
            size=T.SIZE_CAPTION, color=P.TC.TEXT_2, scale=s,
        )
