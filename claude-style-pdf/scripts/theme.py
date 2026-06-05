# -*- coding: utf-8 -*-
"""Claude 暖纸设计语言 —— PDF 版设计 token 与 CSS 单一来源。

与 claude-style-ppt 的 tokens.py 同源同色：暖米底、赭红、思源宋体+Source Serif Pro。
build_css() 把 token 注入一段 CSS（用 string.Template 的 $var，避开 CSS 花括号冲突）。
"""
from __future__ import annotations

from string import Template

# --------------------------------------------------------------------------- #
# 颜色（绝不引入冷色）—— 与 PPT skill 一致
# --------------------------------------------------------------------------- #
TOKENS = {
    "bg": "#F4EEE1",        # 背景，温润米色
    "accent": "#A6645A",    # 赭红（强调主色）
    "accent2": "#8B7355",   # 旧书棕
    "ink": "#2C2826",       # 暖墨黑，正文
    "sub": "#6F6A63",       # 暖灰，次级
    "line": "#E5DFD3",      # 淡卡其，细线
    "card": "#ECE5D6",      # 卡片底（比 bg 略深）
    "gold": "#BFA068",      # 沉稳古金，装饰
    "accent_soft": "#D9BBB4",
    # 字体栈
    "serif_cjk": "'Source Han Serif SC', 'Noto Serif SC', 'Noto Serif CJK SC', 'Songti SC', SimSun, serif",
    "serif_latin": "'Source Serif 4', 'Source Serif Pro', Georgia, 'Times New Roman', serif",
    "mono": "'Cascadia Code', 'Sarasa Mono SC', Consolas, 'Courier New', monospace",
}

# 字号梯度（pt）—— 与 PPT 收窄梯度呼应，文档版略小
SCALE_PT = {
    "cover_title": 38, "cover_sub": 16,
    "h1": 23, "h2": 16.5, "h3": 13.5,
    "lead": 13, "body": 11.5, "small": 9.5, "caption": 9,
    "toc_h": 18, "divider_num": 60, "divider_title": 26,
}

# 波浪强调：用 SVG 背景画更舒展的波浪（可控波幅，比 CSS wavy 大）
_WAVE_SVG = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='7'%3E"
    "%3Cpath d='M0 5 Q3.5 0 7 5 T14 5' fill='none' stroke='%23A6645A' "
    "stroke-width='1.4'/%3E%3C/svg%3E"
)

_CSS = Template(r"""
@page {
  size: A4;
  margin: 0;   /* 必须为 0：Chromium 不会把根背景画进任何页边距区域，
                  唯有 margin:0 才能让米色铺满整张纸的每一页、每个角。
                  内容的四周留白改由「表格 thead 跑版留白 + 单元格内边距 +
                  Playwright 底部页脚（自带米色底）」承担，见 .page / td.content。 */
}
* { box-sizing: border-box; }
/* 根背景传播到整张纸（含四角），保证满铺米色、每页都铺 */
html { font-size: ${body}pt; background: $bg; }

/* —— 内容留白机制（在 @page margin:0 下实现四周留白且每页重复）—— */
/* thead 在 Chromium 打印里每页自动重绘 → 充当每页顶部留白；
   td.content 左右内边距 → 每页左右留白；底部留白由 Playwright 页脚承担。 */
table.page { width: 100%; border-collapse: collapse; }
table.page td { border: none; }
table.page thead td, table.page tfoot td { padding: 0; }
table.page .run-top { height: 16mm; }    /* thead 每页重绘 → 顶部留白 */
table.page .run-bot { height: 14mm; }    /* tfoot 每页重绘 → 底部留白（页码盖印于此） */
table.page td.content { padding: 0 22mm; }   /* 左右留白（每页生效） */
body {
  margin: 0;
  background: $bg;
  color: $ink;
  font-family: $serif_cjk, $serif_latin;
  line-height: 1.6;
  font-size: ${body}pt;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
:lang(en), .latin { font-family: $serif_latin; }

/* 正文 */
p { margin: 0 0 0.85em; text-align: justify; text-justify: inter-character; }
.lead { font-size: ${lead}pt; color: $ink; margin-bottom: 1.1em; }
strong { font-weight: 700; }
em { font-style: italic; }
a { color: $accent; text-decoration: none; }

/* 三层强调（与 PPT 同语义） */
.accent { color: $accent; font-weight: 700; }          /* ==赭红强调== */
.wavy {
  background: url("$wave") repeat-x left 1.05em;
  background-size: 14px 7px;
  padding-bottom: 3px;
}

/* 标题层级 + 可选章节自动编号（body.numbered 时生效） */
h1, h2, h3 { font-family: $serif_cjk, $serif_latin; color: $ink; font-weight: 700;
             line-height: 1.3; break-after: avoid; }
h1 { font-size: ${h1}pt; margin: 1.6em 0 0.2em; padding-bottom: 0.28em; }
.doc h1::after { content: ""; display: block; width: 38px; height: 2px;
            background: $accent; margin-top: 0.42em; }
h2 { font-size: ${h2}pt; margin: 1.3em 0 0.35em; }
h3 { font-size: ${h3}pt; margin: 1.05em 0 0.3em; color: $accent2; }

/* 自动章节编号只作用于正文 .doc，不波及封面标题与目录标题 */
body.numbered .doc { counter-reset: h1; }
body.numbered .doc h1 { counter-reset: h2; }
body.numbered .doc h1::before {
  counter-increment: h1; content: counter(h1) "  ";
  color: $accent; font-variant-numeric: tabular-nums; }
body.numbered .doc h2::before {
  counter-increment: h2; content: counter(h1) "." counter(h2) "  ";
  color: $accent2; font-weight: 700; }

/* 引用块：赭红左竖条 */
blockquote {
  margin: 1.1em 0; padding: 0.2em 0 0.2em 1.1em;
  border-left: 3px solid $accent; color: $ink;
  font-size: ${lead}pt;
}
blockquote p { margin: 0.3em 0; }

/* 金句 pullquote */
.pullquote {
  margin: 1.4em 0; padding: 0.6em 0; text-align: center;
  font-size: ${h2}pt; color: $accent; font-weight: 700; line-height: 1.45;
  border-top: 1px solid $line; border-bottom: 1px solid $line;
}

/* callout 批注框：暖卡片底，可带图标，无阴影，圆角≤4px */
.callout {
  display: flex; gap: 0.7em; align-items: flex-start;
  margin: 1.1em 0; padding: 0.85em 1em;
  background: $card; border: 0.5px solid $line; border-radius: 4px;
  border-left: 3px solid $gold;
}
.callout.idea  { border-left-color: $gold; }
.callout.note  { border-left-color: $accent2; }
.callout.warn  { border-left-color: $accent; }
.callout .ico { flex: 0 0 22px; width: 22px; height: 22px; margin-top: 2px; color: $sub; }
.callout .body { flex: 1; }
.callout p:last-child { margin-bottom: 0; }

/* 图与图注 */
figure { margin: 1.3em 0; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; border-radius: 4px; }
figure .ph {
  background: $card; border: 0.5px dashed $line; border-radius: 4px;
  padding: 2.4em 1em; color: $sub; font-size: ${small}pt;
}
figcaption { margin-top: 0.5em; color: $sub; font-size: ${caption}pt; }

/* 表格：仅横细线，赭红表头 */
table { width: 100%; border-collapse: collapse; margin: 1.2em 0; font-size: ${small}pt; }
thead th {
  text-align: left; color: $accent; font-weight: 700;
  border-bottom: 1.5px solid $accent; padding: 0.5em 0.7em;
}
tbody td { border-bottom: 0.5px solid $line; padding: 0.5em 0.7em; vertical-align: top; }
tbody tr:last-child td { border-bottom: 1px solid $line; }

/* 代码 */
code { font-family: $mono; font-size: 0.92em; background: $card;
       padding: 0.1em 0.35em; border-radius: 3px; }
pre { background: $card; border: 0.5px solid $line; border-radius: 4px;
      padding: 0.9em 1.1em; overflow-x: auto; line-height: 1.5; }
pre code { background: none; padding: 0; font-size: ${small}pt; }

hr { border: none; border-top: 0.5px solid $line; margin: 1.6em 0; }
ul, ol { margin: 0.5em 0 0.9em; padding-left: 1.5em; }
li { margin: 0.25em 0; }
li::marker { color: $accent; }

/* ------- 封面 ------- */
.cover {
  position: relative; height: 283mm;     /* A4 高(297) - 页脚 14mm，留白靠内边距 */
  display: flex; flex-direction: column; justify-content: center;
  padding: 0 22mm;                        /* @page margin:0，封面内容靠内边距留白 */
  break-after: page; overflow: hidden;
}
.cover .rings { position: absolute; top: -40mm; right: -22mm; opacity: 0.9; }
.cover-title { font-size: ${cover_title}pt; font-weight: 700; line-height: 1.25;
               margin: 0 0 0.3em; max-width: 100%; }
.cover-rule { width: 54px; height: 3px; background: $accent; margin: 0.4em 0 0.9em; }
.cover-sub { font-size: ${cover_sub}pt; color: $sub; max-width: 70%; line-height: 1.5; }
.cover-meta { margin-top: 2.4em; color: $sub; font-size: ${small}pt; }
.cover-meta b { color: $ink; font-weight: 700; }

/* ------- 目录 ------- */
.toc { break-after: page; }
.toc h2 { font-size: ${toc_h}pt; margin-top: 0; }
.toc ol { list-style: none; padding: 0; counter-reset: toc; }
.toc li { margin: 0.5em 0; }
.toc .lvl2 { padding-left: 1.4em; font-size: ${small}pt; color: $sub; }
.toc a { color: $ink; display: flex; align-items: baseline; }
.toc .t { white-space: nowrap; }
.toc .dots { flex: 1; border-bottom: 1px dotted $line; margin: 0 0.4em; transform: translateY(-3px); }

/* ------- 章节分隔 ------- */
.section-divider {
  height: 257mm; position: relative; break-before: page; break-after: page;
  display: flex; flex-direction: column; justify-content: center;
  border-top: none;
}
.section-divider .num { font-size: ${divider_num}pt; color: $accent; font-weight: 700;
                        line-height: 1; opacity: 0.92; }
.section-divider .ln { width: 60px; height: 1.5px; background: $line; margin: 0.5em 0; }
.section-divider .ttl { font-size: ${divider_title}pt; font-weight: 700; }
.section-divider .sub { color: $sub; margin-top: 0.3em; }
""")


def build_css(scale: float = 1.0, accent: str | None = None) -> str:
    """返回完整 CSS 字符串。scale 整体缩放字号；accent 覆盖强调色。"""
    vals = dict(TOKENS)
    vals["wave"] = _WAVE_SVG
    if accent:
        vals["accent"] = accent if accent.startswith("#") else "#" + accent
    for k, pt in SCALE_PT.items():
        vals[k] = round(pt * scale, 2)
    return _CSS.safe_substitute(vals)
