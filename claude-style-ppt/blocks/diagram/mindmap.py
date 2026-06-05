"""放射状思维导图：中心主题节点 + 3-6 个环绕分支节点，细曲线连接。

全矢量可编辑（autoshape + freeform 连线 + 文本框），暖纸调性、无阴影、无冷色。
中心节点淡橘底 + 陶土橘描边 + 衬线标题；分支节点淡卡片底 + 淡卡其描边；
连接线用 freeform 画淡卡其细弧线，整体按分支数自动环绕、对称平衡。
"""

from __future__ import annotations

import math

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

from blocks._shared import primitives as P

BLOCK_ID = "diagram/mindmap"
DESCRIPTION = "放射状思维导图：中心主题 + 3-6 个环绕分支节点与细曲线，适合概念发散/要素拆解"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "center": {"type": "str", "required": True, "max_len": 16},
    # branches: list of {"label": str, "detail": str(可选)}，3-6 项
    "branches": {"type": "list", "required": True},
}


# --------------------------------------------------------------------------- #
# 内部工具
# --------------------------------------------------------------------------- #
def _no_shadow(shape):
    shape.shadow.inherit = False
    return shape


def _round_rect(slide, x, y, w, h, *, fill_rgb, line_theme, line_w=Pt(0.75),
                radius=0.10):
    """淡底圆角矩形节点。radius 控制圆角（adjustments[0]，约 ≤8px）。"""
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    try:
        shp.adjustments[0] = radius
    except Exception:
        pass
    if fill_rgb is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_rgb
    shp.line.color.theme_color = line_theme
    shp.line.width = line_w
    _no_shadow(shp)
    return shp


def _node_text(slide, x, y, w, h, *, title, detail, T,
               title_color=P.TC.TEXT_1, title_size=None):
    """在节点框内叠加文字（标题加粗 + 可选次级说明），不用 shape 自带文本框
    以获得更可控的排版与衬线主题字体。"""
    title_size = title_size or T.SIZE_SMALL
    tb, tf = P.add_textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.MIDDLE)
    # 标题
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.15
    run = p.add_run()
    run.text = str(title)
    P._set_run_font(
        run, size=title_size,
        ea_font=T.THEME_FONT_MAJOR_EA,
        latin_font=T.THEME_FONT_MAJOR_LATIN,
        color_theme=title_color, bold=True,
    )
    # 次级说明
    if detail:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.line_spacing = 1.2
        p2.space_before = Pt(2)
        run2 = p2.add_run()
        run2.text = str(detail)
        P._set_run_font(
            run2, size=T.SIZE_CAPTION,
            ea_font=T.THEME_FONT_MINOR_EA,
            latin_font=T.THEME_FONT_MINOR_LATIN,
            color_theme=P.TC.TEXT_2,
        )
    return tb


def _curve_connector(slide, x1, y1, x2, y2, *, line_theme=P.TC.BACKGROUND_2,
                     line_w=Pt(1.0), bow=0.18):
    """用 freeform 画一条轻微外凸的细弧线连接两点（中心 -> 分支）。

    bow 为弧的弯曲量（相对两点距离），用一条折线近似平滑弧，
    保持克制不喧宾夺主。失败时退化为直线连接器。
    """
    try:
        ex1, ey1 = int(x1), int(y1)
        ex2, ey2 = int(x2), int(y2)
        dx = ex2 - ex1
        dy = ey2 - ey1
        dist = math.hypot(dx, dy) or 1.0
        # 垂直于连线方向的法向量，做轻微外凸
        nx = -dy / dist
        ny = dx / dist
        off = dist * bow
        mx = (ex1 + ex2) / 2 + nx * off
        my = (ey1 + ey2) / 2 + ny * off
        # 二次贝塞尔采样为折线
        segs = 14
        pts = []
        for i in range(segs + 1):
            t = i / segs
            bxv = (1 - t) ** 2 * ex1 + 2 * (1 - t) * t * mx + t ** 2 * ex2
            byv = (1 - t) ** 2 * ey1 + 2 * (1 - t) * t * my + t ** 2 * ey2
            pts.append((Emu(int(bxv)), Emu(int(byv))))
        builder = slide.shapes.build_freeform(pts[0][0], pts[0][1], scale=1)
        builder.add_line_segments(pts[1:], close=False)
        shape = builder.convert_to_shape()
        shape.fill.background()
        shape.line.color.theme_color = line_theme
        shape.line.width = line_w
        _no_shadow(shape)
        return shape
    except Exception:
        line = slide.shapes.add_connector(2, Emu(int(x1)), Emu(int(y1)),
                                          Emu(int(x2)), Emu(int(y2)))
        line.line.color.theme_color = line_theme
        line.line.width = line_w
        _no_shadow(line)
        return line


def _edge_point(cx, cy, w, h, ang):
    """从中心 (cx,cy) 沿角度 ang 求矩形边界交点，使连线从节点边缘出发。"""
    hw = w / 2.0
    hh = h / 2.0
    cos_a = math.cos(ang)
    sin_a = math.sin(ang)
    # 避免除零
    tx = hw / abs(cos_a) if abs(cos_a) > 1e-6 else float("inf")
    ty = hh / abs(sin_a) if abs(sin_a) > 1e-6 else float("inf")
    t = min(tx, ty)
    return cx + cos_a * t, cy + sin_a * t


# --------------------------------------------------------------------------- #
# render
# --------------------------------------------------------------------------- #
def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)

    branches = list(content.get("branches") or [])[:6]
    n = len(branches)
    if n < 1:
        return

    # 画布纵向区域：可选标题占顶部
    top = Inches(0.95)
    canvas_top = Inches(0.55)
    if content.get("title"):
        P.add_title(
            slide, content["title"], T.MARGIN, top, T.CONTENT_W, Inches(1),
            size=T.SIZE_H1, scale=s,
        )
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        canvas_top = Inches(2.35)

    # 放射区中心与半径（EMU），在剩余画布内居中
    cx = int(T.SLIDE_W / 2)
    canvas_bottom = int(T.SLIDE_H - Inches(0.55))
    cy = int((int(canvas_top) + canvas_bottom) / 2)

    # 半径：横向受页宽约束，纵向受剩余高度约束，取较稳妥者
    avail_h = (canvas_bottom - int(canvas_top))
    radius = int(min(Inches(4.0), Inches(2.55), avail_h / 2 - Inches(0.55)))
    radius = max(radius, int(Inches(1.9)))

    # 中心节点尺寸
    c_w = int(Inches(2.5) * s)
    c_h = int(Inches(1.15) * s)

    # 分支节点尺寸（按数量略调）
    b_w = int(Inches(2.55) * s)
    b_h = int(Inches(1.0) * s) if n <= 4 else int(Inches(0.92) * s)

    # 分支角度：从正上方开始顺时针均匀分布；偶数个数稍作旋转避免正上下挤标题
    start = -math.pi / 2
    if n % 2 == 0:
        start = -math.pi / 2 + math.pi / n  # 偏转半个间隔，左右对称更平衡
    angles = [start + 2 * math.pi * i / n for i in range(n)]

    # --- 先画连接线（置于节点下层） ---
    for ang in angles:
        # 起点：中心节点边缘
        sx, sy = _edge_point(cx, cy, c_w, c_h, ang)
        # 分支中心
        bx = cx + radius * math.cos(ang)
        by = cy + radius * math.sin(ang)
        # 终点：分支节点边缘（朝向中心）
        ex, ey = _edge_point(bx, by, b_w, b_h, ang + math.pi)
        _curve_connector(
            slide, sx, sy, ex, ey,
            line_theme=P.TC.BACKGROUND_2, line_w=Pt(1.0), bow=0.16,
        )

    # --- 分支节点 ---
    for ang, br in zip(angles, branches):
        if isinstance(br, dict):
            label = br.get("label", "")
            detail = br.get("detail", "")
        else:
            label = str(br)
            detail = ""
        bx = cx + radius * math.cos(ang)
        by = cy + radius * math.sin(ang)
        nx = int(bx - b_w / 2)
        ny = int(by - b_h / 2)
        _round_rect(
            slide, nx, ny, b_w, b_h,
            fill_rgb=T.C_CARD, line_theme=P.TC.BACKGROUND_2,
            line_w=Pt(0.75), radius=0.10,
        )
        pad = int(Pt(8))
        _node_text(
            slide, nx + pad, ny, b_w - 2 * pad, b_h,
            title=label, detail=detail, T=T,
            title_color=P.TC.TEXT_1, title_size=T.SIZE_SMALL,
        )

    # --- 中心节点（最后画，叠在连线之上）：淡橘底 + 陶土橘描边 + 衬线标题 ---
    nx = int(cx - c_w / 2)
    ny = int(cy - c_h / 2)
    center = _round_rect(
        slide, nx, ny, c_w, c_h,
        fill_rgb=T.rgb(T.ACCENT1_SOFT), line_theme=P.TC.ACCENT_1,
        line_w=Pt(0.75), radius=0.12,
    )
    pad = int(Pt(10))
    _node_text(
        slide, nx + pad, ny, c_w - 2 * pad, c_h,
        title=content["center"], detail="", T=T,
        title_color=P.TC.TEXT_1, title_size=T.SIZE_H3,
    )
    return center
