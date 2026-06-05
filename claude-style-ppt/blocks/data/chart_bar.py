"""柱状图（data/chart_bar）—— 原生可编辑 add_chart，暖纸配色。

复用 chart_line 的坐标轴/背景暖色化逻辑，柱体填暖色、宽松柱距、柱顶数值标注。
适合占比、对比、分组数据。
"""

from __future__ import annotations

from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.util import Inches, Pt

from blocks._shared import primitives as P
from blocks._shared import tokens as TK
from blocks.data import chart_line as CL   # 复用其暖色化辅助

# 单系列柱：各柱独立纯色，横向赭红明度递进（浅→深）
_BAR_LIGHT = "DCBDB4"   # 浅赭粉（第一根）
_BAR_DARK = "8A4E44"    # 深赭红（最后一根）


def _shades(n, light_hex, dark_hex):
    """生成 n 个从 light 到 dark 线性插值的 hex 色（横向色阶递进）。"""
    lr, lg, lb = (int(light_hex[i:i + 2], 16) for i in (0, 2, 4))
    dr, dg, db = (int(dark_hex[i:i + 2], 16) for i in (0, 2, 4))
    out = []
    for i in range(max(1, n)):
        t = i / (n - 1) if n > 1 else 0.0
        out.append("%02X%02X%02X" % (
            round(lr + (dr - lr) * t),
            round(lg + (dg - lg) * t),
            round(lb + (db - lb) * t),
        ))
    return out


def _fill_point(point, hex_color):
    point.format.fill.solid()
    point.format.fill.fore_color.rgb = RGBColor.from_string(hex_color)
    try:
        point.format.line.fill.background()
    except Exception:
        pass

BLOCK_ID = "data/chart_bar"
DESCRIPTION = "柱状对比图：分类柱体,暖纸配色原生可编辑,适合占比/分组/数量对比"
FIELDS = {
    "title": {"type": "str", "required": False, "max_len": 28},
    "categories": {"type": "list", "required": True},
    "series": {"type": "list", "required": True},   # [{"name","values"}], 1-3 条
    "x_label": {"type": "str", "required": False, "max_len": 24},
    "y_label": {"type": "str", "required": False, "max_len": 24},
    "show_values": {"type": "bool", "required": False},
}


def render(slide, T, content, ctx):
    s = ctx.get("scale", 1.0)
    cats = list(content["categories"])
    raw_series = content["series"][:3]

    if content.get("title"):
        P.add_title(slide, content["title"], T.MARGIN, Inches(0.95),
                    T.CONTENT_W, Inches(1), size=T.SIZE_H1, scale=s)
        P.add_accent_rule(slide, T.MARGIN, Inches(2.0), Inches(0.8))
        top, h = Inches(2.35), Inches(4.3)
    else:
        top, h = Inches(1.0), Inches(5.5)

    chart_data = CategoryChartData()
    chart_data.categories = cats
    for sdef in raw_series:
        vals = [None if v is None else float(v) for v in sdef["values"]]
        chart_data.add_series(str(sdef.get("name", "")), vals)

    gframe = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, T.MARGIN, top, T.CONTENT_W, h, chart_data,
    )
    try:
        gframe.shadow.inherit = False
    except Exception:
        pass
    chart = gframe.chart
    chart.has_title = False    # 去掉图表自带标题(页面已有大标题)

    if len(chart.series) == 1:
        # 单系列：各柱独立纯色，赭红明度横向递进（浅→深）
        shades = _shades(len(cats), _BAR_LIGHT, _BAR_DARK)
        for i, pt in enumerate(chart.series[0].points):
            _fill_point(pt, shades[i % len(shades)])
    else:
        # 多系列：每系列一个暖色纯色
        for i, series in enumerate(chart.series):
            series.format.fill.solid()
            series.format.fill.fore_color.rgb = CL._SERIES_RGB[i % len(CL._SERIES_RGB)]
            try:
                series.format.line.fill.background()
            except Exception:
                pass

    # 柱体更细、柱距更宽,精致不笨重
    try:
        plot = chart.plots[0]
        plot.gap_width = 160
        if content.get("show_values"):
            plot.has_data_labels = True
            dl = plot.data_labels
            dl.show_value = True
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
            dl.font.size = Pt(10)
            dl.font.color.rgb = T.C_TEXT2
            dl.font.name = CL._CHART_FONT
            dl.number_format = "0.#"
            dl.number_format_is_linked = False
    except Exception:
        pass

    if len(raw_series) > 1:
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = T.SIZE_CAPTION
        chart.legend.font.name = CL._CHART_FONT
        chart.legend.font.color.rgb = T.C_TEXT2
        chart.legend.font.bold = False
        CL._force_legend_serif(chart)
    else:
        chart.has_legend = False

    CL._style_axes(chart, T, content)
    CL._strip_cold_backgrounds(chart)
