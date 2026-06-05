"""入口 CLI：deck.json + master.pptx + blocks/ -> 可编辑 .pptx。

用法：
    python scripts/build_ppt.py <deck.json> [--output out.pptx]
        [--skip-images] [--validate] [--regen-images] [--master PATH] [-v]

退出码：0 成功 / 1 校验失败 / 2 渲染错误 / 3 图片全失败且 fail_on_missing_image / 4 未知
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
import traceback
from pathlib import Path

# Windows 控制台 UTF-8
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lxml import etree  # noqa: E402
from pptx import Presentation  # noqa: E402

from scripts import block_registry  # noqa: E402
from scripts._types import DeckValidationError, load_and_validate  # noqa: E402
from blocks._shared import primitives as P  # noqa: E402
from blocks._shared import tokens  # noqa: E402

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
MASTER_DEFAULT = ROOT / "blocks" / "_shared" / "master.pptx"


def _blank_layout(prs):
    for layout in prs.slide_layouts:
        if layout.name and layout.name.strip().lower() == "blank":
            return layout
    return prs.slide_layouts[6]  # 默认模板第 7 个即 Blank


def _apply_theme_overrides(prs, accent_hex=None, cjk_font=None, latin_font=None):
    """一次性覆盖主题：accent1 色 + 字体方案（major/minor 的 ea/latin）。"""
    theme_part = prs.slide_masters[0].part.part_related_by(
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme"
    )
    theme_el = etree.fromstring(theme_part.blob)

    if accent_hex:
        accent_hex = accent_hex.lstrip("#").upper()
        for name in ("accent1", "hlink"):
            node = theme_el.find(f".//{{{A}}}{name}")
            if node is not None:
                for ch in list(node):
                    node.remove(ch)
                srgb = etree.SubElement(node, f"{{{A}}}srgbClr")
                srgb.set("val", accent_hex)

    if cjk_font or latin_font:
        for which in ("majorFont", "minorFont"):
            font_el = theme_el.find(f".//{{{A}}}{which}")
            if font_el is None:
                continue
            if latin_font:
                latin_el = font_el.find(f"{{{A}}}latin")
                if latin_el is None:
                    latin_el = etree.SubElement(font_el, f"{{{A}}}latin")
                latin_el.set("typeface", latin_font)
            if cjk_font:
                ea_el = font_el.find(f"{{{A}}}ea")
                if ea_el is None:
                    ea_el = etree.SubElement(font_el, f"{{{A}}}ea")
                ea_el.set("typeface", cjk_font)

    theme_part._blob = etree.tostring(
        theme_el, xml_declaration=True, encoding="UTF-8", standalone=True
    )


def _make_resolver(deck, skip_images, verbose):
    """返回 resolve_image(image_dict, size_key)->path 或 None。"""
    if skip_images:
        return None
    try:
        from scripts import gen_image
    except Exception as e:  # noqa: BLE001
        if verbose:
            print(f"[warn] gen_image 不可用，转占位: {e}", file=sys.stderr)
        return None
    opts = deck.options
    budget = {"used": 0, "max": opts.get("max_ai_images", 8)}

    def resolver(image_dict, size_key):
        if budget["used"] >= budget["max"]:
            # 超配额：降级 Unsplash/占位
            return gen_image.get_image(
                image_dict, size_key, allow_ai=False, verbose=verbose
            )
        path = gen_image.get_image(
            image_dict, size_key, allow_ai=True, verbose=verbose
        )
        budget["used"] += 1
        return path

    return resolver


def build(deck_path, output, skip_images=False, regen_images=False,
          master_path=None, verbose=False):
    registry = block_registry.REGISTRY
    deck = load_and_validate(deck_path, registry=registry)

    master_path = Path(master_path) if master_path else MASTER_DEFAULT
    if not master_path.exists():
        raise FileNotFoundError(
            f"母版不存在: {master_path}；先运行 scripts/gen_master.py"
        )

    # 以 master 为基底
    tmp = Path(output).with_suffix(".building.pptx")
    shutil.copy(str(master_path), str(tmp))
    prs = Presentation(str(tmp))

    # 清空 master 自带的任何 slide
    xml_slides = prs.slides._sldIdLst
    for sid in list(xml_slides):
        xml_slides.remove(sid)

    # 主题覆盖：accent 色 + 检测到的真实衬线字体（避免回退黑体）
    ov = deck.overrides
    from scripts import fonts as _fonts

    detected = _fonts.detect_fonts()
    if verbose:
        print(f"[fonts] cjk={detected['cjk_serif']} latin={detected['latin_serif']}",
              file=sys.stderr)
    _apply_theme_overrides(
        prs,
        accent_hex=ov.get("accent_color"),
        cjk_font=detected["cjk_serif"],
        latin_font=detected["latin_serif"],
    )
    density = ov.get("density", "low")
    scale = tokens.DENSITY_SCALE.get(density, 1.0) * ov.get("font_size_scale", 1.0)

    resolver = _make_resolver(deck, skip_images, verbose)
    ctx_base = {
        "scale": scale,
        "wavy": True,
        "slide_w": prs.slide_width,
        "slide_h": prs.slide_height,
        "resolve_image": resolver,
    }

    blank = _blank_layout(prs)
    used_blocks = []
    t0 = time.time()
    for sl in deck.slides:
        mod = registry.get(sl.block_id)
        slide = prs.slides.add_slide(blank)
        P.set_slide_bg(slide, tokens.BG)
        mod.render(slide, tokens, sl.content, dict(ctx_base))
        # 页码（封面不显示）
        if deck.options.get("page_numbers", True) and not sl.block_id.startswith("covers/"):
            P.add_page_number(slide, sl.index, prs.slide_width, prs.slide_height)
        # 备注
        if sl.notes:
            slide.notes_slide.notes_text_frame.text = sl.notes
        # 温和淡入动画(可选)
        if deck.options.get("animations", False):
            P.apply_sequential_fade(slide)
        used_blocks.append(sl.block_id)

    prs.save(str(output))
    tmp.unlink(missing_ok=True)

    summary = {
        "ok": True,
        "output": str(output),
        "slides": len(deck.slides),
        "blocks": used_blocks,
        "images": "skipped" if skip_images else "generated",
        "warnings": deck.warnings,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    return summary


def main():
    ap = argparse.ArgumentParser(description="Claude 风格 PPT 构建器")
    ap.add_argument("deck", help="deck.json 路径")
    ap.add_argument("--output", default="output.pptx")
    ap.add_argument("--skip-images", action="store_true")
    ap.add_argument("--regen-images", action="store_true")
    ap.add_argument("--validate", action="store_true", help="只校验不生成")
    ap.add_argument("--master", default=None)
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    try:
        if args.validate:
            load_and_validate(args.deck, registry=block_registry.REGISTRY)
            print(json.dumps({"ok": True, "validated": args.deck}, ensure_ascii=False))
            return 0
        summary = build(
            args.deck, args.output,
            skip_images=args.skip_images,
            regen_images=args.regen_images,
            master_path=args.master,
            verbose=args.verbose,
        )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except DeckValidationError as e:
        print(e.to_json(), file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(json.dumps({"ok": False, "kind": "resource", "message": str(e)},
                         ensure_ascii=False), file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001
        err_log = ROOT / ".cache"
        err_log.mkdir(exist_ok=True)
        (err_log / "error.log").write_text(traceback.format_exc(), encoding="utf-8")
        print(json.dumps({"ok": False, "kind": "unknown", "message": str(e),
                          "log": str(err_log / "error.log")}, ensure_ascii=False),
              file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
