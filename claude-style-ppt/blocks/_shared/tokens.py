"""Claude 风格设计 token —— 颜色 / 字体 / 字号 / 间距的单一来源。

所有 block 只能引用这里的常量，不允许硬编码 RGB 或字体名。
颜色同时以 hex 字符串和 python-pptx 的 RGBColor 形式提供。
"""

from __future__ import annotations

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

# --------------------------------------------------------------------------- #
# 颜色（Claude 暖纸家族，绝不引入冷色）
# --------------------------------------------------------------------------- #
BG = "F4EEE1"          # 背景，温润米色（暖纸，比冷白 FAF9F5 更有纸感）
ACCENT1 = "A6645A"     # 赭红（砖红），强调主色——比陶土橘更深沉有分量
ACCENT2 = "8B7355"     # 旧书棕，强调次色
TEXT1 = "2C2826"       # 暖墨黑，正文
TEXT2 = "6F6A63"       # 暖灰，次级文字
LINE = "E5DFD3"        # 淡卡其，分割/边线

# 派生：卡片底、中性灰、亚麻灰、强调色淡化
CARD = "ECE5D6"        # 比 BG 略深的卡片底（暖），在米色底上仍能"浮起"
MIST = "E5E4E1"        # 中性微冷浅灰，比底色略深，少量使用以平衡暖意
LINEN = "8C857A"       # 亚麻灰，图标/次级装饰用，沉稳不抢戏
GOLD = "BFA068"        # 沉稳古金，用于图表渐变高光（亚麻灰→金色）
ACCENT1_SOFT = "D9BBB4"  # 赭红淡化（mindmap 中心底等）


def rgb(hex_str: str) -> RGBColor:
    """'FAF9F5' -> RGBColor。"""
    return RGBColor.from_string(hex_str)


# 便捷 RGBColor 形式
C_BG = rgb(BG)
C_ACCENT1 = rgb(ACCENT1)
C_ACCENT2 = rgb(ACCENT2)
C_TEXT1 = rgb(TEXT1)
C_TEXT2 = rgb(TEXT2)
C_LINE = rgb(LINE)
C_CARD = rgb(CARD)
C_MIST = rgb(MIST)
C_LINEN = rgb(LINEN)
C_GOLD = rgb(GOLD)

# Office Theme 12 色映射（gen_master 用）。键即 theme clrScheme 元素名。
THEME_COLORS = {
    "dk1": TEXT1,        # 主文字
    "lt1": BG,           # 主背景
    "dk2": ACCENT2,      # 次深
    "lt2": LINE,         # 次浅
    "accent1": ACCENT1,
    "accent2": ACCENT2,
    "accent3": TEXT2,
    "accent4": LINE,
    "accent5": CARD,
    "accent6": ACCENT1_SOFT,
    "hlink": ACCENT1,
    "folHlink": ACCENT2,
}

# --------------------------------------------------------------------------- #
# 字体（全衬线主导，带多级回退栈）
# --------------------------------------------------------------------------- #
# 西文（Latin）
FONT_SERIF_LATIN = "Source Serif Pro"
FONT_SERIF_LATIN_FALLBACK = "Georgia"
# 中文（东亚 ea 区段）
FONT_SERIF_EA = "Source Han Serif SC"      # 思源宋体
FONT_SERIF_EA_FALLBACK = "Noto Serif CJK SC"
FONT_SERIF_EA_FALLBACK2 = "SimSun"          # 兜底（系统自带）

# Major（标题）/ Minor（正文）—— 同族衬线，标题用更重字重通过 bold 体现
MAJOR_LATIN = FONT_SERIF_LATIN
MAJOR_EA = FONT_SERIF_EA
MINOR_LATIN = FONT_SERIF_LATIN
MINOR_EA = FONT_SERIF_EA

# 主题字体引用占位符（render 中用，确保用户换主题字体时同步）
THEME_FONT_MAJOR_EA = "+mj-ea"
THEME_FONT_MAJOR_LATIN = "+mj-lt"
THEME_FONT_MINOR_EA = "+mn-ea"
THEME_FONT_MINOR_LATIN = "+mn-lt"

# --------------------------------------------------------------------------- #
# 字号（pt）—— 梯度刻意收窄，避免戏剧化对比
# --------------------------------------------------------------------------- #
SIZE_DISPLAY = Pt(54)   # 封面大标题
SIZE_H1 = Pt(40)
SIZE_H2 = Pt(28)
SIZE_H3 = Pt(22)
SIZE_BODY = Pt(18)
SIZE_SMALL = Pt(14)
SIZE_CAPTION = Pt(12)
SIZE_STAT = Pt(96)      # 大数字页

# 行高（倍数）
LINE_SPACING_BODY = 1.6
LINE_SPACING_TIGHT = 1.3

# --------------------------------------------------------------------------- #
# 页面尺寸与间距（16:9）
# --------------------------------------------------------------------------- #
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

MARGIN = Inches(0.83)           # 约 60px @96dpi 的页边
GUTTER = Inches(0.33)           # 块内间距
CONTENT_W = SLIDE_W - MARGIN * 2

# 正文文本框宽度 = 整页宽的 ~60%（控制单行字数）
TEXT_COL_W = Inches(7.6)

# 引用条 / 细线规格
QUOTE_BAR_W = Pt(3)
DIVIDER_LINE_W = Pt(0.5)

# --------------------------------------------------------------------------- #
# density -> 字号系数（overrides.density 用）
# --------------------------------------------------------------------------- #
DENSITY_SCALE = {"low": 1.0, "medium": 0.92, "high": 0.84}
