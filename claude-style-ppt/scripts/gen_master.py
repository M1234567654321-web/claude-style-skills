"""程序生成极薄母版 master.pptx。

母版只承载三件事，保证用户在 PowerPoint 里"换皮"时全文档同步：
  1. Office Theme 色板（12 色锁定为 Claude 暖纸家族）
  2. Office Theme 字体方案（Major/Minor，含东亚 ea 区段 = 思源宋体）
  3. Slide Master 背景 = #FAF9F5 实色

运行：python scripts/gen_master.py [--output blocks/_shared/master.pptx]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Windows 控制台默认 GBK，强制 UTF-8 输出避免中文/符号报错
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

# 允许 `python scripts/gen_master.py` 直接运行
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from blocks._shared import tokens  # noqa: E402

A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def _srgb(parent: etree._Element, hex_val: str) -> None:
    """把 parent 的现有颜色子节点替换为单个 <a:srgbClr val="HEX"/>。"""
    for child in list(parent):
        parent.remove(child)
    clr = etree.SubElement(parent, f"{{{A}}}srgbClr")
    clr.set("val", hex_val)


def _set_color_scheme(theme_el: etree._Element) -> None:
    clr_scheme = theme_el.find(f".//{{{A}}}clrScheme")
    if clr_scheme is None:
        raise RuntimeError("theme 缺少 clrScheme")
    for name, hex_val in tokens.THEME_COLORS.items():
        node = clr_scheme.find(f"{{{A}}}{name}")
        if node is None:
            node = etree.SubElement(clr_scheme, f"{{{A}}}{name}")
        _srgb(node, hex_val)


def _set_font_for(font_el: etree._Element, latin: str, ea: str) -> None:
    latin_el = font_el.find(f"{{{A}}}latin")
    if latin_el is None:
        latin_el = etree.SubElement(font_el, f"{{{A}}}latin")
    latin_el.set("typeface", latin)
    ea_el = font_el.find(f"{{{A}}}ea")
    if ea_el is None:
        ea_el = etree.SubElement(font_el, f"{{{A}}}ea")
    ea_el.set("typeface", ea)
    cs_el = font_el.find(f"{{{A}}}cs")
    if cs_el is None:
        cs_el = etree.SubElement(font_el, f"{{{A}}}cs")
    cs_el.set("typeface", latin)


def _set_font_scheme(theme_el: etree._Element) -> None:
    font_scheme = theme_el.find(f".//{{{A}}}fontScheme")
    if font_scheme is None:
        raise RuntimeError("theme 缺少 fontScheme")
    major = font_scheme.find(f"{{{A}}}majorFont")
    minor = font_scheme.find(f"{{{A}}}minorFont")
    _set_font_for(major, tokens.MAJOR_LATIN, tokens.MAJOR_EA)
    _set_font_for(minor, tokens.MINOR_LATIN, tokens.MINOR_EA)


def _set_master_background(prs: Presentation) -> None:
    """Slide Master 背景填充 = 暖纸底色。"""
    master = prs.slide_masters[0]
    cSld = master.element.find(qn("p:cSld"))
    # 删除已有 bg
    existing = cSld.find(qn("p:bg"))
    if existing is not None:
        cSld.remove(existing)
    bg = etree.SubElement(cSld, qn("p:bg"))
    # cSld 中 bg 必须排在最前
    cSld.remove(bg)
    cSld.insert(0, bg)
    bgPr = etree.SubElement(bg, qn("p:bgPr"))
    solidFill = etree.SubElement(bgPr, f"{{{A}}}solidFill")
    srgb = etree.SubElement(solidFill, f"{{{A}}}srgbClr")
    srgb.set("val", tokens.BG)
    etree.SubElement(bgPr, f"{{{A}}}effectLst")


def build_master(output: Path) -> Path:
    prs = Presentation()
    # 16:9 尺寸
    prs.slide_width = tokens.SLIDE_W
    prs.slide_height = tokens.SLIDE_H

    # 编辑主题
    theme_part = prs.slide_masters[0].part.part_related_by(
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme"
    )
    theme_el = etree.fromstring(theme_part.blob)
    _set_color_scheme(theme_el)
    _set_font_scheme(theme_el)
    theme_part._blob = etree.tostring(
        theme_el, xml_declaration=True, encoding="UTF-8", standalone=True
    )

    _set_master_background(prs)

    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output))
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 Claude 风格极薄母版")
    parser.add_argument(
        "--output",
        default=str(ROOT / "blocks" / "_shared" / "master.pptx"),
        help="输出路径",
    )
    args = parser.parse_args()
    out = build_master(Path(args.output))

    # 自检：重开断言主题色
    prs = Presentation(str(out))
    theme_part = prs.slide_masters[0].part.part_related_by(
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme"
    )
    theme_el = etree.fromstring(theme_part.blob)
    a1 = theme_el.find(f".//{{{A}}}accent1/{{{A}}}srgbClr").get("val")
    assert a1 == tokens.ACCENT1, f"accent1 应为 {tokens.ACCENT1}，实为 {a1}"
    print(f"✓ master.pptx 已生成: {out}")
    print(f"  accent1={a1}  size={prs.slide_width}x{prs.slide_height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
