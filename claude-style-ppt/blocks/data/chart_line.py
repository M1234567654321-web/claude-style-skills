"""折线图（data/chart_line）—— 原生可编辑 add_chart，强制暖纸配色。

用 slide.shapes.add_chart + CategoryChartData 生成 PowerPoint 原生折线图，
线条/标记点显式改成陶土橘 / 旧书棕 / 暖灰（绝不留 Office 默认冷色）；
去掉图表外框、坐标轴脊线，主网格线降为极淡卡其 0.5pt；
图例与坐标轴标签走衬线小号暖灰；chartSpace / plotArea 背景注入暖纸底。

柱状变体见文件末尾 _CHART_VARIANT_NOTE 说明（改一个枚举 + 一处填充 API）。
"""

from __future__ import annotations

from lxml import etree

from pptx.chart.data import CategoryChartData
from pptx.enum.chart import (
    XL_CHART_TYPE,
    XL_LEGEND_POSITION,
    XL_MARKER_STYLE,
)
from pptx.util import Emu, Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import tokens as TK

BLOCK_ID = "data/chart_line"
DESCRIPTION = "折线趋势图：1-3 条系列随分类变化，暖纸配色原生可编辑图表，适合趋势/对比"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "categories": {"type": "list", "required": True},
    "series": {"type": "list", "required": True},   # [{"name": str, "values": list}], 1-3 条
    "x_label": {"type": "str", "required": False, "max_len": 24},
    "y_label": {"type": "str", "required": False, "max_len": 24},
}

# 命名空间
_NS_C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
_NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"

# 暖色系列序列（最多 3 条 + 兜底暖灰），全部走 RGB 装饰色
_SERIES_HEX = [TK.ACCENT1, TK.ACCENT2, TK.TEXT2]
_SERIES_RGB = [TK.C_ACCENT1, TK.C_ACCENT2, TK.C_TEXT2]

# 衬线字体回退（图表内部不支持主题字体占位符，用安全衬线名）
_CHART_FONT = TK.FONT_SERIF_LATIN_FALLBACK   # "Georgia"


# --------------------------------------------------------------------------- #
# lxml 小工具
# --------------------------------------------------------------------------- #
def _qc(tag):
    return f"{{{_NS_C}}}{tag}"


def _qa(tag):
    return f"{{{_NS_A}}}{tag}"


def _solid_fill_el(hex_color):
    """<a:solidFill><a:srgbClr val=".."/></a:solidFill>"""
    fill = etree.Element(_qa("solidFill"))
    clr = etree.SubElement(fill, _qa("srgbClr"))
    clr.set("val", hex_color)
    return fill


def _no_fill_ln_spPr():
    """返回一个 <c:spPr>，内含无线条（用于去掉坐标轴脊线 / 图表外框）。"""
    spPr = etree.Element(_qc("spPr"))
    # 形状本身无填充（透明继承暖纸底）
    etree.SubElement(spPr, _qa("noFill"))
    ln = etree.SubElement(spPr, _qa("ln"))
    etree.SubElement(ln, _qa("noFill"))
    return spPr


def _bg_spPr():
    """返回一个填充暖纸底、无边框的 <c:spPr>。"""
    spPr = etree.Element(_qc("spPr"))
    spPr.append(_solid_fill_el(TK.BG))
    ln = etree.SubElement(spPr, _qa("ln"))
    etree.SubElement(ln, _qa("noFill"))
    return spPr


def _insert_spPr(parent, spPr):
    """把 spPr 插到 parent 中合法位置：替换已存在的，否则按 schema 顺序插入。

    对 catAx/valAx：spPr 应在 <c:txPr> 之前；对 plotArea/chartSpace：放末尾安全。
    简化处理：移除旧的 spPr，再插到第一个 txPr 之前（找不到则 append）。
    """
    old = parent.find(_qc("spPr"))
    if old is not None:
        parent.remove(old)
    txPr = parent.find(_qc("txPr"))
    if txPr is not None:
        txPr.addprevious(spPr)
    else:
        parent.append(spPr)


def _txPr(size_pt, hex_color, *, bold=False):
    """构造坐标轴 / 图例文字属性 <c:txPr>，衬线小号暖灰。"""
    txPr = etree.Element(_qc("txPr"))
    bodyPr = etree.SubElement(txPr, _qa("bodyPr"))
    etree.SubElement(txPr, _qa("lstStyle"))
    p = etree.SubElement(txPr, _qa("p"))
    pPr = etree.SubElement(p, _qa("pPr"))
    defRPr = etree.SubElement(pPr, _qa("defRPr"))
    defRPr.set("sz", str(int(size_pt * 100)))   # 单位百分点
    defRPr.set("b", "1" if bold else "0")
    defRPr.append(_solid_fill_el(hex_color))
    # 衬线字体
    latin = etree.SubElement(defRPr, _qa("latin"))
    latin.set("typeface", _CHART_FONT)
    ea = etree.SubElement(defRPr, _qa("ea"))
    ea.set("typeface", _CHART_FONT)
    etree.SubElement(p, _qa("endParaRPr"))
    return txPr


def _set_axis_txPr(ax_el, size_pt, hex_color):
    old = ax_el.find(_qc("txPr"))
    if old is not None:
        ax_el.remove(old)
    # txPr 应在 crossAx 之前；简化：放在 spPr 之后、其余元素之前
    ax_el.append(_txPr(size_pt, hex_color))
    # python-pptx 不强校验顺序，PowerPoint 可正常解析末尾 txPr


# --------------------------------------------------------------------------- #
# render
# --------------------------------------------------------------------------- #
def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)

    cats = list(content["categories"])
    raw_series = content["series"][:3]   # 最多 3 条

    # ---- 标题 ----
    has_title = bool(content.get("title"))
    if has_title:
        P.add_title(
            slide, content["title"], T.MARGIN, Inches(0.95), T.CONTENT_W,
            Inches(1), size=T.SIZE_H1, scale=s,
        )
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        chart_top = Inches(2.35)
        chart_h = Inches(4.3)
    else:
        chart_top = Inches(1.0)
        chart_h = Inches(5.5)

    chart_x = T.MARGIN
    chart_w = T.CONTENT_W

    # ---- 构造数据 ----
    chart_data = CategoryChartData()
    chart_data.categories = cats
    for sdef in raw_series:
        vals = [None if v is None else float(v) for v in sdef["values"]]
        chart_data.add_series(str(sdef.get("name", "")), vals)

    gframe = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE_MARKERS,   # 柱状变体改为 XL_CHART_TYPE.COLUMN_CLUSTERED
        chart_x, chart_top, chart_w, chart_h, chart_data,
    )
    # GraphicFrame.shadow 在部分 python-pptx 版本未实现，保护性处理；
    # 图表本身默认无阴影，且 _strip_cold_backgrounds 注入的 spPr 不含 effect。
    try:
        gframe.shadow.inherit = False
    except (NotImplementedError, AttributeError):
        pass
    chart = gframe.chart
    chart.has_title = False    # 去掉图表自带标题(页面已有大标题)

    # ---- 系列：显式暖色（线 + 标记点）----
    for i, series in enumerate(chart.series):
        hexc = _SERIES_HEX[i % len(_SERIES_HEX)]
        rgbc = _SERIES_RGB[i % len(_SERIES_RGB)]
        # 线条颜色 / 线宽（柱状变体：删掉这 3 行，改用 series.format.fill）
        series.format.line.color.rgb = rgbc
        series.format.line.width = Pt(2.0)
        series.smooth = False
        # 标记点（柱状变体不需要 marker，可删）
        try:
            series.marker.style = XL_MARKER_STYLE.CIRCLE
            series.marker.size = 6
            mk = series.marker.format
            mk.fill.solid()
            mk.fill.fore_color.rgb = rgbc
            mk.line.color.rgb = rgbc
            mk.line.width = Pt(1.0)
        except Exception:
            pass
        # 柱状变体在此处改为：
        #   series.format.fill.solid()
        #   series.format.fill.fore_color.rgb = rgbc
        #   series.format.line.color.rgb = T.C_BG   # 柱描边走背景色或不描边

    # ---- 图例：仅多系列时显示，衬线小号暖灰 ----
    if len(raw_series) > 1:
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = T.SIZE_CAPTION
        chart.legend.font.name = _CHART_FONT
        chart.legend.font.color.rgb = T.C_TEXT2
        chart.legend.font.bold = False
        # 东亚衬线 + 衬线 latin（确保中文系列名也衬线）
        _force_legend_serif(chart)
    else:
        chart.has_legend = False

    # ---- 坐标轴 + 网格线 + 背景：XML 层暖色化 ----
    _style_axes(chart, T, content)
    _strip_cold_backgrounds(chart)


def _force_legend_serif(chart):
    """给图例 defRPr 补东亚衬线字体，避免中文系列名走默认无衬线。"""
    try:
        legend_el = chart.legend._element
        txPr = legend_el.find(_qc("txPr"))
        if txPr is None:
            return
        for defRPr in txPr.iter(_qa("defRPr")):
            ea = defRPr.find(_qa("ea"))
            if ea is None:
                ea = etree.SubElement(defRPr, _qa("ea"))
            ea.set("typeface", TK.FONT_SERIF_EA)
    except Exception:
        pass


def _style_axes(chart, T, content):
    """坐标轴脊线去除、刻度标签暖灰衬线、网格线极淡卡其、轴标题。"""
    plot = chart.plots[0]
    # ---- 分类轴（X）----
    try:
        cax = chart.category_axis
        cax.has_major_gridlines = False
        cax.has_minor_gridlines = False
        cax.tick_labels.font.size = T.SIZE_CAPTION
        cax.tick_labels.font.name = _CHART_FONT
        cax.tick_labels.font.color.rgb = T.C_TEXT2
        cax_el = cax._element
        # 去掉坐标轴脊线（spPr -> ln noFill）
        _insert_spPr(cax_el, _no_fill_ln_spPr())
        _set_axis_txPr(cax_el, T.SIZE_CAPTION.pt, T.TEXT2)
        if content.get("x_label"):
            cax.has_title = True
            cax.axis_title.text_frame.text = content["x_label"]
            _style_axis_title(cax.axis_title, T)
    except Exception:
        pass

    # ---- 数值轴（Y）----
    try:
        vax = chart.value_axis
        vax.has_major_gridlines = True
        vax.major_gridlines.format.line.color.rgb = T.C_LINE
        vax.major_gridlines.format.line.width = Pt(0.5)
        vax.has_minor_gridlines = False
        vax.tick_labels.font.size = T.SIZE_CAPTION
        vax.tick_labels.font.name = _CHART_FONT
        vax.tick_labels.font.color.rgb = T.C_TEXT2
        vax_el = vax._element
        # 去掉 Y 轴脊线（只留极淡水平网格）
        _insert_spPr(vax_el, _no_fill_ln_spPr())
        _set_axis_txPr(vax_el, T.SIZE_CAPTION.pt, T.TEXT2)
        if content.get("y_label"):
            vax.has_title = True
            vax.axis_title.text_frame.text = content["y_label"]
            _style_axis_title(vax.axis_title, T)
    except Exception:
        pass


def _style_axis_title(axis_title, T):
    """轴标题：衬线小号暖灰。"""
    try:
        tf = axis_title.text_frame
        for para in tf.paragraphs:
            for run in para.runs:
                run.font.size = T.SIZE_CAPTION
                run.font.name = _CHART_FONT
                run.font.bold = False
                run.font.color.rgb = T.C_TEXT2
                # 东亚衬线
                rPr = run._r.get_or_add_rPr()
                ea = rPr.find(_qa("ea"))
                if ea is None:
                    ea = etree.SubElement(rPr, _qa("ea"))
                ea.set("typeface", TK.FONT_SERIF_EA)
    except Exception:
        pass


def _strip_cold_backgrounds(chart):
    """chartSpace 与 plotArea 背景注入暖纸底、去掉默认白底与外框。"""
    chartSpace = chart._chartSpace
    # plotArea
    plotArea = chartSpace.find(f".//{_qc('plotArea')}")
    if plotArea is not None:
        # plotArea 背景透明（继承 chartSpace 暖纸），并去边框
        _insert_spPr(plotArea, _no_fill_ln_spPr())
    # chartSpace 整体：暖纸底 + 无外框
    _insert_spPr(chartSpace, _bg_spPr())


# --------------------------------------------------------------------------- #
# 柱状变体说明（_CHART_VARIANT_NOTE）
# --------------------------------------------------------------------------- #
_CHART_VARIANT_NOTE = """
改成柱状图（data/chart_bar）只需三处改动，配色 / 背景 / 轴逻辑完全复用：

1) 图表类型：
   add_chart(XL_CHART_TYPE.LINE_MARKERS, ...) -> XL_CHART_TYPE.COLUMN_CLUSTERED

2) 系列上色：把 series.format.line + marker 那段换成填充：
       series.format.fill.solid()
       series.format.fill.fore_color.rgb = rgbc          # 暖色序列同上
       series.format.line.color.rgb = T.C_BG             # 柱描边走暖纸底（等于无描边感）
       series.format.line.width = Pt(0.75)
   并删掉 marker.style / marker.size 相关代码（柱状不需要标记点）。

3) 柱间距宽松（可选）：在 _style_axes 末尾对 plots[0] 注入 gapWidth，
   让柱子有呼吸感、避免拥挤：
       barChart = chartSpace.find('.//' + _qc('barChart'))
       gw = barChart.find(_qc('gapWidth'))
       if gw is None:
           gw = etree.SubElement(barChart, _qc('gapWidth'))
       gw.set('val', '80')               # 默认 150 偏挤，80 更松
   柱顶数值标注（替代 Y 轴可读性）：
       series.data_labels.show_value = True
       series.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
       series.data_labels.font.size = Pt(10)
       series.data_labels.font.color.rgb = T.C_TEXT2
       series.data_labels.number_format = '0'
   其余（图例 / 网格 / 轴脊去除 / 暖纸背景）一字不改。
"""
