"""共享绘制零件 —— 所有 block 调用同一函数，保证装饰元素一模一样。

颜色取主题色引用（theme_color），字体取主题字体占位（+mn-ea 等），
这样用户在 PowerPoint 改主题色/字体时全文档同步。
"""

from __future__ import annotations

import math
import re
from typing import Optional

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from . import tokens

# theme color 别名
TC = MSO_THEME_COLOR


def _set_run_font(run, *, size, ea_font, latin_font, color_theme=None,
                  color_rgb=None, bold=False, italic=False):
    run.font.size = size
    run.font.bold = bold
    run.font.italic = italic
    # 西文走主题字体占位；东亚单独设
    run.font.name = latin_font
    rPr = run._r.get_or_add_rPr()
    # 设置东亚字体
    ea = rPr.find(
        "{http://schemas.openxmlformats.org/drawingml/2006/main}ea"
    )
    if ea is None:
        from lxml import etree
        ea = etree.SubElement(
            rPr, "{http://schemas.openxmlformats.org/drawingml/2006/main}ea"
        )
    ea.set("typeface", ea_font)
    if color_theme is not None:
        run.font.color.theme_color = color_theme
    elif color_rgb is not None:
        run.font.color.rgb = color_rgb


def add_textbox(slide, x, y, w, h, *, anchor=MSO_ANCHOR.TOP, wrap=True):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    # 去除默认内边距
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tb, tf


def _est_wrapped_lines(text, chars_per_line):
    """估算一段文字（含 \\n）换行后的总行数。CJK 按 1 字宽，半角/西文按 0.55。"""
    total = 0
    for seg in str(text).split("\n"):
        w = sum(1.0 if ord(c) > 0x2E80 else 0.55 for c in seg)
        total += max(1, math.ceil(w / chars_per_line))
    return total


def vcenter_layout(body_text, *, body_w_in, body_size_pt, line_spacing,
                   space_after_pt, title_text="", title_w_in=7.6,
                   title_size_pt=40.0, slide_h_in=7.5, default_top_in=0.95):
    """估算行数，把「标题 + 细线 + 正文」整簇纵向居中。

    用于只有标题和一段正文的页（text_paragraph / text_rich）：文字短时
    不再贴在画面上方，而是整体落在纵向中线附近（横向仍靠左）。
    会估算标题行数：标题换行时，细线与正文顺势下移，避免被金线划过。
    正文长到撑满版心时，回退到 default_top_in（顶对齐），避免越界。

    返回 (title_top_in, body_h_in, rule_dy_in, body_dy_in)：
    rule_dy/body_dy 是细线、正文相对标题顶的偏移（单行标题时仍为 1.05/1.40，
    保持既有观感；标题每多一行各自下移一个标题行高）。
    """
    # 标题行数 -> 多出的行整体下推细线与正文
    t_cpl = max(6.0, (title_w_in * 72.0) / title_size_pt)
    title_lines = _est_wrapped_lines(title_text, t_cpl) if title_text else 1
    extra = (title_lines - 1) * (title_size_pt * 1.18) / 72.0
    rule_dy = 1.05 + extra
    body_dy = 1.40 + extra
    # 正文高度
    cpl = max(8.0, (body_w_in * 72.0) / body_size_pt)
    n_seg = len(str(body_text).split("\n"))
    lines = _est_wrapped_lines(body_text, cpl)
    body_h_in = (lines * body_size_pt * line_spacing
                 + n_seg * space_after_pt) / 72.0
    cluster_h = body_dy + body_h_in
    top = (slide_h_in - cluster_h) / 2.0
    if top < default_top_in:      # 长文回退顶对齐
        top = default_top_in
    return top, body_h_in, rule_dy, body_dy


def add_title(slide, text, x, y, w, h, *, size=None, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, color=TC.TEXT_1, scale=1.0):
    """衬线标题，走主题 Major 字体。"""
    size = size or tokens.SIZE_H1
    if scale != 1.0:
        size = Pt(int(size.pt * scale))
    tb, tf = add_textbox(slide, x, y, w, h, anchor=anchor)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    _set_run_font(
        run, size=size,
        ea_font=tokens.THEME_FONT_MAJOR_EA,
        latin_font=tokens.THEME_FONT_MAJOR_LATIN,
        color_theme=color, bold=True,
    )
    return tb


def add_body(slide, text, x, y, w, h, *, size=None, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, color=TC.TEXT_1, line_spacing=None,
             scale=1.0):
    """衬线正文，行高 1.6，走主题 Minor 字体。支持 \\n 多段。"""
    size = size or tokens.SIZE_BODY
    if scale != 1.0:
        size = Pt(int(size.pt * scale))
    line_spacing = line_spacing or tokens.LINE_SPACING_BODY
    tb, tf = add_textbox(slide, x, y, w, h, anchor=anchor)
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(6)
        run = p.add_run()
        run.text = line
        _set_run_font(
            run, size=size,
            ea_font=tokens.THEME_FONT_MINOR_EA,
            latin_font=tokens.THEME_FONT_MINOR_LATIN,
            color_theme=color,
        )
    return tb


def add_bullets(slide, items, x, y, w, h, *, size=None, color=TC.TEXT_1,
                scale=1.0):
    """要点列表，每项前置暖橘小方块（非图标）。"""
    size = size or tokens.SIZE_BODY
    if scale != 1.0:
        size = Pt(int(size.pt * scale))
    tb, tf = add_textbox(slide, x, y, w, h)
    marL = int(Pt(22))
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.4
        p.space_after = Pt(12)
        # 悬挂缩进：换行第二行对齐到文字而非 marker
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(marL))
        pPr.set("indent", str(-marL))
        marker = p.add_run()
        marker.text = "▪  "
        _set_run_font(
            marker, size=size,
            ea_font=tokens.THEME_FONT_MINOR_EA,
            latin_font=tokens.THEME_FONT_MINOR_LATIN,
            color_theme=TC.ACCENT_1,
        )
        run = p.add_run()
        run.text = str(item)
        _set_run_font(
            run, size=size,
            ea_font=tokens.THEME_FONT_MINOR_EA,
            latin_font=tokens.THEME_FONT_MINOR_LATIN,
            color_theme=color,
        )
    return tb


def add_quote_bar(slide, x, y, h):
    """引用块左侧 3pt 暖橘竖条。"""
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, tokens.QUOTE_BAR_W, h)
    bar.fill.solid()
    bar.fill.fore_color.theme_color = TC.ACCENT_1
    bar.line.fill.background()
    bar.shadow.inherit = False
    return bar


def add_divider_line(slide, x, y, w, *, color=TC.BACKGROUND_2):
    """0.5pt 细横线分割。"""
    line = slide.shapes.add_connector(2, x, y, x + w, y)  # 2 = straight
    line.line.color.theme_color = color
    line.line.width = tokens.DIVIDER_LINE_W
    return line


def add_accent_rule(slide, x, y, w, *, color=TC.ACCENT_1, weight=Pt(2)):
    """暖橘短粗线（封面/章节装饰）。"""
    line = slide.shapes.add_connector(2, x, y, x + w, y)
    line.line.color.theme_color = color
    line.line.width = weight
    return line


def add_wavy_underline(slide, x, y, w, *, enabled=True):
    """波浪下划线高亮（仿 CLAUDE-Typora）。

    enabled=False 时退化为直线（WPS 兼容降级）。
    """
    if not enabled:
        return add_accent_rule(slide, x, y, w, weight=Pt(0.75))
    # freeform 正弦波（波幅/周期调大，更舒展好看）
    amp = Emu(int(Pt(2.6)))
    period = Emu(int(Pt(14)))
    n = max(2, int(w / period))
    builder = slide.shapes.build_freeform(x, y, scale=1)
    pts = []
    for i in range(n * 2 + 1):
        px = x + Emu(int(i * period / 2))
        py = y + (amp if i % 2 else -amp)
        pts.append((px, py))
    builder.add_line_segments(pts[1:], close=False)
    shape = builder.convert_to_shape()
    shape.fill.background()
    shape.line.color.theme_color = TC.ACCENT_1
    shape.line.width = Pt(0.75)
    return shape


# --------------------------------------------------------------------------- #
# 右侧留白装饰（aside）：① 渐变年轮 / ③ 迷你思维导图 / ⑤ 雅致词星群
# 由 text_paragraph / text_rich 调用，按页面情境选用；默认 ① 年轮。
# 全部走古金(BFA068)/亚麻灰，细描边、无填充、无阴影，克制不抢戏。
# --------------------------------------------------------------------------- #
ASIDE_CX = 10.55     # 右侧装饰区中心 x（in）
ASIDE_CY = 3.75      # 纵向中线，与左侧文字簇呼应


def _shape_alpha(shape, pct):
    """给某 shape 描边里的 srgbClr 设透明度（pct 0-100）。"""
    ln = shape.line._get_or_add_ln()
    for s in ln.findall(".//" + qn("a:srgbClr")):
        for a in s.findall(qn("a:alpha")):
            s.remove(a)
        etree.SubElement(s, qn("a:alpha")).set("val", str(int(pct * 1000)))


def _aside_label(slide, text, cx_in, cy_in, size_pt, color_rgb, *,
                 bold=False, w_in=2.4, align=PP_ALIGN.CENTER):
    """以 (cx,cy) 为中心放一行字（装饰用小标签）。"""
    w, h = Inches(w_in), Inches(0.6)
    tb, tf = add_textbox(slide, int(Inches(cx_in) - w / 2),
                         int(Inches(cy_in) - h / 2), w, h,
                         anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = str(text)
    _set_run_font(run, size=Pt(size_pt), ea_font=tokens.THEME_FONT_MINOR_EA,
                  latin_font=tokens.THEME_FONT_MINOR_LATIN,
                  color_rgb=color_rgb, bold=bold)
    return tb


def add_aside_rings(slide, *, color=None):
    """① 渐变年轮：以右缘为圆心的同心圆，仅左半在画面内 → 同心半圆；
    内→外透明度渐变，像水波/年轮。纯装饰、零填写，适合概念/说理页。"""
    color = color or tokens.C_GOLD
    cx, cy = Inches(13.15), Inches(ASIDE_CY)
    out = []
    for r_in, a in zip((0.85, 1.35, 1.85, 2.35, 2.9, 3.5),
                       (88, 70, 54, 40, 28, 16)):
        r = Inches(r_in)
        ov = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                    int(cx - r), int(cy - r), int(2 * r), int(2 * r))
        ov.fill.background()
        ov.line.color.rgb = color
        ov.line.width = Pt(1.0)
        ov.shadow.inherit = False
        _shape_alpha(ov, a)
        out.append(ov)
    return out


def add_aside_mindmap(slide, center, branches):
    """③ 迷你思维导图（纵向树状）：中心药丸 + 2–5 条分支到子词。
    适合知识点拆解页。中心词走墨色加粗，分支金线连接、子词墨色。"""
    branches = [b for b in (branches or []) if str(b).strip()][:5]
    if not branches:
        return add_aside_rings(slide)
    ncx, ncy = Inches(9.55), Inches(ASIDE_CY)
    pill_w, pill_h = Inches(1.9), Inches(0.62)
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  int(ncx - pill_w / 2), int(ncy - pill_h / 2),
                                  pill_w, pill_h)
    pill.fill.solid(); pill.fill.fore_color.rgb = tokens.C_CARD
    pill.line.color.rgb = tokens.C_GOLD; pill.line.width = Pt(1.0)
    pill.shadow.inherit = False
    _aside_label(slide, center, 9.55, ASIDE_CY, 16, tokens.C_TEXT1,
                 bold=True, w_in=1.85)
    bx = 11.7
    n = len(branches)
    y0, y1 = 2.05, 5.45
    ys = [y0 + (y1 - y0) * i / max(1, n - 1) for i in range(n)] if n > 1 else [ASIDE_CY]
    for w, y in zip(branches, ys):
        ln = slide.shapes.add_connector(2, int(ncx + pill_w / 2), int(ncy),
                                        int(Inches(bx - 0.05)), int(Inches(y)))
        ln.line.color.rgb = tokens.C_GOLD; ln.line.width = Pt(0.9)
        ln.shadow.inherit = False
        _shape_alpha(ln, 55)
        _dot(slide, Inches(bx - 0.05), Inches(y), Inches(0.035), tokens.C_GOLD)
        _aside_label(slide, w, bx + 0.95, y, 13.5, tokens.C_TEXT1,
                     w_in=1.9, align=PP_ALIGN.LEFT)


# 词星群放射轴位置（idx0=核心居中，其余沿放射轴错落，非随机）
_WC_POS = [(0.0, 0.0), (-1.2, -0.95), (1.15, -0.72), (1.3, 0.68),
           (-1.05, 1.0), (-0.1, -1.65), (0.3, 1.55), (1.55, 0.0)]


def add_aside_wordcloud(slide, words):
    """⑤ 雅致词星群：5–8 个关键词，大小按 weight、沿放射轴错落（非随机）。
    words: [{"text","weight"}] 或 [(text, weight)]；weight 1–5。
    核心(最大)居中走赭红，其余按重要性墨色/次级灰。"""
    norm = []
    for w in (words or []):
        if isinstance(w, dict):
            norm.append((str(w.get("text", "")).strip(), int(w.get("weight", 3))))
        elif isinstance(w, (list, tuple)) and w:
            norm.append((str(w[0]).strip(), int(w[1]) if len(w) > 1 else 3))
    norm = [(t, wt) for t, wt in norm if t][:len(_WC_POS)]
    if not norm:
        return add_aside_rings(slide)
    norm.sort(key=lambda x: -x[1])
    _dot(slide, Inches(ASIDE_CX), Inches(ASIDE_CY), Inches(0.04), tokens.C_GOLD)
    for i, (txt, wt) in enumerate(norm):
        dx, dy = _WC_POS[i]
        size = 13 + max(1, min(5, wt)) * 3.4         # weight5→30, weight1→16.4
        if i == 0:
            color, bold = tokens.C_ACCENT1, True
        elif wt >= 3:
            color, bold = tokens.C_TEXT1, False
        else:
            color, bold = tokens.C_TEXT2, False
        _aside_label(slide, txt, ASIDE_CX + dx, ASIDE_CY + dy, size, color,
                     bold=bold, w_in=2.4)


def render_aside(slide, aside):
    """按 aside 规格画右侧装饰；aside 为 None/空 → 默认 ① 年轮。
    type: rings(默认) / mindmap{center,branches} / wordcloud{words}。"""
    if not aside or not isinstance(aside, dict):
        return add_aside_rings(slide)
    t = aside.get("type", "rings")
    if t == "mindmap":
        return add_aside_mindmap(slide, aside.get("center", ""),
                                 aside.get("branches", []))
    if t == "wordcloud":
        return add_aside_wordcloud(slide, aside.get("words", []))
    return add_aside_rings(slide)


def add_picture_fit(slide, image_path, x, y, w, h):
    """按目标框比例居中裁剪填充图片（用 crop 而非拉伸）。"""
    pic = slide.shapes.add_picture(str(image_path), x, y, w, h)
    # 计算原图比例与目标比例，裁剪多余
    try:
        from PIL import Image

        with Image.open(image_path) as im:
            iw, ih = im.size
    except Exception:
        return pic
    target = w / h
    src = iw / ih
    if src > target:
        # 原图更宽 -> 裁左右
        crop = (1 - target / src) / 2
        pic.crop_left = crop
        pic.crop_right = crop
    elif src < target:
        # 原图更高 -> 裁上下
        crop = (1 - src / target) / 2
        pic.crop_top = crop
        pic.crop_bottom = crop
    return pic


def add_page_number(slide, number, slide_w, slide_h):
    """右下角小号页码（次级文字色）。"""
    w = Pt(60)
    h = Pt(20)
    x = slide_w - tokens.MARGIN - w
    y = slide_h - Pt(28) - h
    tb, tf = add_textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.MIDDLE)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    run = p.add_run()
    run.text = str(number)
    _set_run_font(
        run, size=tokens.SIZE_CAPTION,
        ea_font=tokens.THEME_FONT_MINOR_EA,
        latin_font=tokens.THEME_FONT_MINOR_LATIN,
        color_theme=TC.TEXT_2,
    )
    return tb


def set_slide_bg(slide, hex_color=None):
    """显式给单页设暖纸底（防止某些 layout 不继承母版背景）。"""
    from lxml import etree

    hex_color = hex_color or tokens.BG
    cSld = slide._element.find(
        "{http://schemas.openxmlformats.org/presentationml/2006/main}cSld"
    )
    ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    ns_a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    existing = cSld.find(f"{{{ns_p}}}bg")
    if existing is not None:
        cSld.remove(existing)
    bg = etree.Element(f"{{{ns_p}}}bg")
    bgPr = etree.SubElement(bg, f"{{{ns_p}}}bgPr")
    fill = etree.SubElement(bgPr, f"{{{ns_a}}}solidFill")
    srgb = etree.SubElement(fill, f"{{{ns_a}}}srgbClr")
    srgb.set("val", hex_color)
    etree.SubElement(bgPr, f"{{{ns_a}}}effectLst")
    cSld.insert(0, bg)


# --------------------------------------------------------------------------- #
# 行内强调系统：**加粗** 与 ==陶土橘强调==
# --------------------------------------------------------------------------- #
_RICH_RE = re.compile(r"(\*\*.+?\*\*|==.+?==|~~.+?~~)")


def _apply_wavy_underline(run, hex_color):
    """给 run 加波浪下划线,并把下划线颜色设为 hex_color(文字本身不变色)。"""
    rPr = run._r.get_or_add_rPr()
    # wavyHeavy = 更重更明显的波浪（原生 wavy 波幅由渲染器固定，无法调大；
    # wavyHeavy 是原生能取到的最舒展的一档）
    rPr.set("u", "wavyHeavy")
    uFill = etree.SubElement(rPr, qn("a:uFill"))
    sf = etree.SubElement(uFill, qn("a:solidFill"))
    clr = etree.SubElement(sf, qn("a:srgbClr"))
    clr.set("val", hex_color)
    # uFill 须排在 latin/ea 之前(OOXML rPr 子元素顺序)
    latin = rPr.find(qn("a:latin"))
    if latin is not None:
        latin.addprevious(uFill)


def add_rich_body(slide, text, x, y, w, h, *, size=None, color=TC.TEXT_1,
                  align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
                  line_spacing=None, scale=1.0):
    """衬线正文,支持行内强调标记:
       **文字** -> 加粗(不改色,靠字重区分)
       ==文字== -> 赭红强调色 + 加粗(最重点,少用)
       ~~文字~~ -> 文字保持墨色 + 赭红波浪下划线(克制强调,最 Claude)
    支持 \\n 多段。
    """
    size = size or tokens.SIZE_BODY
    if scale != 1.0:
        size = Pt(int(size.pt * scale))
    line_spacing = line_spacing or tokens.LINE_SPACING_BODY
    tb, tf = add_textbox(slide, x, y, w, h, anchor=anchor)
    for li, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(8)
        for part in _RICH_RE.split(line):
            if not part:
                continue
            bold = False
            emph = False
            wavy = False
            txt = part
            if part.startswith("**") and part.endswith("**") and len(part) > 4:
                txt, bold = part[2:-2], True
            elif part.startswith("==") and part.endswith("==") and len(part) > 4:
                txt, bold, emph = part[2:-2], True, True
            elif part.startswith("~~") and part.endswith("~~") and len(part) > 4:
                txt, wavy = part[2:-2], True
            run = p.add_run()
            run.text = txt
            _set_run_font(
                run, size=size,
                ea_font=tokens.THEME_FONT_MINOR_EA,
                latin_font=tokens.THEME_FONT_MINOR_LATIN,
                color_theme=(TC.ACCENT_1 if emph else color), bold=bold,
            )
            if wavy:
                _apply_wavy_underline(run, tokens.ACCENT1)
    return tb


# --------------------------------------------------------------------------- #
# 矢量线性图标引擎（描边、无填充、走主题色、无阴影、可在 PPT 编辑）
# 禁止 emoji / 字体图标
# --------------------------------------------------------------------------- #
def _stroke(shape, color, w=None):
    # color 为 RGBColor（图标用固定亚麻灰等装饰色，不随主题）
    shape.fill.background()
    shape.line.color.rgb = color
    shape.line.width = w or Pt(1.25)
    shape.shadow.inherit = False
    return shape


def _line(slide, x1, y1, x2, y2, color, w=None):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, int(x1), int(y1), int(x2), int(y2))
    ln.line.color.rgb = color
    ln.line.width = w or Pt(1.25)
    ln.shadow.inherit = False
    return ln


def _dot(slide, cx, cy, r, color):
    d = slide.shapes.add_shape(MSO_SHAPE.OVAL, int(cx - r), int(cy - r), int(2 * r), int(2 * r))
    d.fill.solid()
    d.fill.fore_color.rgb = color
    d.line.fill.background()
    d.shadow.inherit = False
    return d


def _icon_focus(slide, x, y, s, color):
    out = []
    o = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, s, s)
    out.append(_stroke(o, color))
    p = int(s * 0.30)
    i = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + p, y + p, s - 2 * p, s - 2 * p)
    out.append(_stroke(i, color))
    out.append(_dot(slide, x + s / 2, y + s / 2, s * 0.08, color))
    return out


def _icon_time(slide, x, y, s, color):
    o = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, s, s)
    cx, cy = x + s / 2, y + s / 2
    return [_stroke(o, color),
            _line(slide, cx, cy, cx, y + s * 0.22, color),       # 时针朝上
            _line(slide, cx, cy, x + s * 0.74, cy + s * 0.04, color)]  # 分针朝右


def _icon_growth(slide, x, y, s, color):
    # 上升折线 + 末端箭头
    pts = [(x + s * 0.06, y + s * 0.82), (x + s * 0.36, y + s * 0.52),
           (x + s * 0.58, y + s * 0.66), (x + s * 0.92, y + s * 0.18)]
    out = []
    for a, b in zip(pts, pts[1:]):
        out.append(_line(slide, a[0], a[1], b[0], b[1], color))
    # 箭头两短边
    ex, ey = pts[-1]
    out.append(_line(slide, ex, ey, ex - s * 0.16, ey, color))
    out.append(_line(slide, ex, ey, ex, ey + s * 0.16, color))
    return out


def _icon_star(slide, x, y, s, color):
    st = slide.shapes.add_shape(MSO_SHAPE.STAR_5_POINT, x, y, s, s)
    return [_stroke(st, color)]


def _icon_idea(slide, x, y, s, color):
    out = []
    bulb = slide.shapes.add_shape(MSO_SHAPE.OVAL, int(x + s * 0.2), y, int(s * 0.6), int(s * 0.6))
    out.append(_stroke(bulb, color))
    base = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  int(x + s * 0.36), int(y + s * 0.6), int(s * 0.28), int(s * 0.22))
    out.append(_stroke(base, color))
    out.append(_line(slide, x + s * 0.5, y + s * 0.82, x + s * 0.5, y + s * 0.92, color))
    return out


def _icon_book(slide, x, y, s, color):
    out = []
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                  int(x + s * 0.12), int(y + s * 0.2), int(s * 0.76), int(s * 0.6))
    out.append(_stroke(rect, color))
    out.append(_line(slide, x + s * 0.5, y + s * 0.2, x + s * 0.5, y + s * 0.8, color))  # 书脊
    return out


def _icon_balance(slide, x, y, s, color):
    cx = x + s / 2
    out = [_line(slide, x + s * 0.1, y + s * 0.28, x + s * 0.9, y + s * 0.28, color),  # 横梁
           _line(slide, cx, y + s * 0.28, cx, y + s * 0.86, color),                     # 立柱
           _line(slide, x + s * 0.28, y + s * 0.82, x + s * 0.72, y + s * 0.82, color)] # 底座
    out.append(_dot(slide, x + s * 0.1, y + s * 0.4, s * 0.06, color))
    out.append(_dot(slide, x + s * 0.9, y + s * 0.4, s * 0.06, color))
    return out


def _icon_connect(slide, x, y, s, color):
    a = (x + s * 0.16, y + s * 0.22)
    b = (x + s * 0.84, y + s * 0.30)
    c = (x + s * 0.5, y + s * 0.84)
    out = [_line(slide, a[0], a[1], b[0], b[1], color),
           _line(slide, a[0], a[1], c[0], c[1], color),
           _line(slide, b[0], b[1], c[0], c[1], color)]
    for px, py in (a, b, c):
        out.append(_dot(slide, px, py, s * 0.08, color))
    return out


def _icon_person(slide, x, y, s, color):
    # 头(圆)+ 肩(上窄下宽梯形),线性人形
    out = []
    head_d = int(s * 0.40)
    head = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, int(x + s * 0.30), int(y + s * 0.06), head_d, head_d)
    out.append(_stroke(head, color))
    body = slide.shapes.add_shape(
        MSO_SHAPE.TRAPEZOID, int(x + s * 0.13), int(y + s * 0.55),
        int(s * 0.74), int(s * 0.42))
    out.append(_stroke(body, color))
    return out


_ICON_FNS = {
    "focus": _icon_focus, "time": _icon_time, "growth": _icon_growth,
    "star": _icon_star, "idea": _icon_idea, "book": _icon_book,
    "balance": _icon_balance, "connect": _icon_connect, "person": _icon_person,
}

ICON_NAMES = tuple(_ICON_FNS.keys())


def draw_icon(slide, name, x, y, size, color=None):
    """画一个极简线性图标(描边/无填充/无阴影)。
    color 为 RGBColor,默认亚麻灰(沉稳,不抢戏);想要强调可传 tokens.C_ACCENT1。
    name ∈ ICON_NAMES;未知名回退 focus。size = 图标边长(EMU)。
    返回组成图标的 shape 列表。
    """
    if color is None:
        color = tokens.C_LINEN
    fn = _ICON_FNS.get(name, _icon_focus)
    return fn(slide, int(x), int(y), int(size), color)


# --------------------------------------------------------------------------- #
# 温和淡入动画（注入 OOXML <p:timing>，纯 fade，无位移/缩放，克制）
# --------------------------------------------------------------------------- #
_TIMING_NS = (
    'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
)


def apply_sequential_fade(slide, dur_ms=500, after_ms=220, seq_threshold=6):
    """页内 shape 进入时温和淡入(纯 fade,无位移/缩放,符合 Claude 极简)。
    自适应:元素 ≤ seq_threshold 依次淡入(引导视线);元素多则整页同时淡入(不显碎)。
    第一个效果单击触发,其余自动跟随。
    """
    sp_ids = []
    for sh in slide.shapes:
        try:
            sp_ids.append(int(sh.shape_id))
        except Exception:
            continue
    if not sp_ids:
        return

    sequential = len(sp_ids) <= seq_threshold
    cid = 10
    pars = []
    for i, spid in enumerate(sp_ids):
        if i == 0:
            node_type, delay = "afterEffect", "0"   # 切到本页即自动开始,无需点击
        elif sequential:
            node_type, delay = "afterEffect", str(after_ms)
        else:
            node_type, delay = "withEffect", "0"   # 与前一个同时 -> 整页一次淡入
        eff_id, set_id, anim_id = cid, cid + 1, cid + 2
        cid += 3
        pars.append(
            f'<p:par><p:cTn id="{eff_id}" presetID="10" presetClass="entr" '
            f'presetSubtype="0" fill="hold" grpId="0" nodeType="{node_type}">'
            f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
            f'<p:set><p:cBhvr><p:cTn id="{set_id}" dur="1" fill="hold">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
            f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
            f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
            f'<p:animEffect transition="in" filter="fade"><p:cBhvr>'
            f'<p:cTn id="{anim_id}" dur="{dur_ms}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
            f'</p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>'
        )

    timing_xml = (
        f'<p:timing {_TIMING_NS}><p:tnLst><p:par>'
        f'<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
        f'<p:childTnLst><p:seq concurrent="1" nextAc="seek">'
        f'<p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
        f'{"".join(pars)}'
        f'</p:childTnLst></p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'
    )
    timing_el = etree.fromstring(timing_xml.encode("utf-8"))
    sld = slide._element
    existing = sld.find(qn("p:timing"))
    if existing is not None:
        sld.remove(existing)
    sld.append(timing_el)
