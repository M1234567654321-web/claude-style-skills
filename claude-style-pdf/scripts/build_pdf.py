# -*- coding: utf-8 -*-
"""入口 CLI：Markdown -> 暖纸风 HTML -> Playwright/Chromium 无头打印 -> PDF。

用法：
    python scripts/build_pdf.py input.md --output out.pdf [-v] [--no-images]

设计语言与 claude-style-ppt 同源（见 theme.py）。引擎用 Playwright/Chromium
（全保真 CSS + 真 SVG，Windows 无需额外原生库；无头、无弹窗）。
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from jinja2 import Template

from scripts import render_html as R
from scripts import svg_assets as SVG
from scripts import theme as TH

_IMG_RE = re.compile(r"<img\b[^>]*>")
_SRC_RE = re.compile(r'src="([^"]*)"')
_ALT_RE = re.compile(r'alt="([^"]*)"')

DENSITY_SCALE = {"low": 1.06, "medium": 1.0, "high": 0.92}


def _data_uri(path: Path) -> str | None:
    mime, _ = mimetypes.guess_type(str(path))
    if not mime or not mime.startswith("image"):
        mime = "image/png"
    try:
        b = path.read_bytes()
    except OSError:
        return None
    return f"data:{mime};base64,{base64.b64encode(b).decode()}"


def _resolve_images(body_html: str, base_dir: Path, *, allow_ai: bool,
                    verbose: bool) -> tuple[str, int, int]:
    """本地存在的图 -> 内嵌 data URI；否则 -> 占位框（显示 prompt/alt）。
    返回 (html, embedded, placeholders)。AI 生图留作可选钩子（默认占位）。"""
    embedded = placeholders = 0

    def repl(m):
        nonlocal embedded, placeholders
        tag = m.group(0)
        src_m = _SRC_RE.search(tag)
        alt_m = _ALT_RE.search(tag)
        src = (src_m.group(1) if src_m else "").strip()
        alt = (alt_m.group(1) if alt_m else "").strip()
        # 本地文件（绝对或相对 md 目录）
        cand = Path(src)
        if not cand.is_absolute():
            cand = (base_dir / src)
        if src and cand.exists() and cand.is_file():
            uri = _data_uri(cand)
            if uri:
                embedded += 1
                return f'<img src="{uri}" alt="{alt}">'
        # 否则占位
        placeholders += 1
        label = alt or src or "配图"
        if verbose:
            print(f"[img] 占位：{label}", file=sys.stderr)
        return f'<div class="ph">[配图占位] {label}</div>'

    return _IMG_RE.sub(repl, body_html), embedded, placeholders


def build(md_path: str, output: str, *, verbose: bool = False,
          no_images: bool = False) -> dict:
    md_path = Path(md_path)
    text = md_path.read_text(encoding="utf-8")
    meta, body_md = R.split_frontmatter(text)

    scale = DENSITY_SCALE.get(str(meta.get("density", "medium")), 1.0)
    css = TH.build_css(scale=scale, accent=meta.get("accent"))

    body_html, toc_tokens = R.render_body(body_md)
    body_html, n_emb, n_ph = _resolve_images(
        body_html, md_path.parent, allow_ai=not no_images, verbose=verbose)

    show_toc = bool(meta.get("toc")) and bool(toc_tokens)
    toc_html = R.build_toc_html(toc_tokens) if show_toc else ""

    body_class = " ".join(
        c for c in ["doc-root",
                    "numbered" if meta.get("numbered") else ""] if c)

    tpl = Template((ROOT / "templates" / "document.html.j2").read_text(encoding="utf-8"))
    html = tpl.render(
        css=css, meta=meta, body_class=body_class,
        show_cover=bool(meta.get("cover")),
        rings_svg=SVG.rings(size=300) if meta.get("cover") else "",
        toc_html=toc_html, body_html=body_html,
    )

    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_html = out.with_suffix(".build.html")
    tmp_html.write_text(html, encoding="utf-8")

    _render_pdf(tmp_html, out, meta, verbose=verbose)
    try:
        tmp_html.unlink()
    except OSError:
        pass

    return {"ok": True, "output": str(out), "pages_md": md_path.name,
            "toc": show_toc, "images_embedded": n_emb, "images_placeholder": n_ph}


def _render_pdf(html_path: Path, out: Path, meta: dict, *, verbose: bool) -> None:
    from playwright.sync_api import sync_playwright

    # 关键：Playwright 四边页边距全 0 + CSS @page margin:0 → 米色（html 背景）
    # 铺满整张纸的每一页每个角，绝无白边。内容四周留白全部在版芯内实现：
    # 顶=thead 跑版、底=tfoot 跑版、左右=td 内边距。
    # 不用 Playwright 页眉页脚——Chromium 会强制丢弃页脚背景色，必然露白条。
    # 页码改为渲染后用 PyMuPDF 盖印到版芯内的米色区（见 _stamp_page_numbers）。
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(out), format="A4", print_background=True,
            display_header_footer=False,
            margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"},
            prefer_css_page_size=False,
        )
        browser.close()
    _postprocess_pdf(out, meta, verbose=verbose)
    if verbose:
        print(f"[pdf] 写出 {out}", file=sys.stderr)


def _postprocess_pdf(out: Path, meta: dict, *, verbose: bool) -> None:
    """渲染后用 PyMuPDF 做两件事（需要 fitz，缺失则跳过、不影响其余渲染）：
    1) 每页最底层铺满页米色矩形（overlay=False）→ 填掉 Chromium 输出在纸张
       顶/右边缘留下的亚毫米发丝缝，且不遮挡文字与年轮装饰。
    2) 真实页码盖印到每页右下角的米色留白带内（封面默认不标号）。"""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        if verbose:
            print("[pdf] 未装 PyMuPDF，跳过满铺修边与页码", file=sys.stderr)
        return
    mm = 72 / 25.4
    paper = (0xF4 / 255, 0xEE / 255, 0xE1 / 255)  # $bg 暖纸米色
    sub = (0x6F / 255, 0x6A / 255, 0x63 / 255)    # $sub 暖灰
    skip_cover = bool(meta.get("cover"))
    try:
        doc = fitz.open(str(out))
        edge = 1.6 * mm   # 仅覆盖最外侧极窄边缘，版芯内容缩进≥16mm，绝不遮挡
        for i, pg in enumerate(doc):
            # 1) 用米色盖掉 Chromium 在四边留下的亚毫米发丝缝（盖在最上层）
            r = pg.rect
            for strip in (
                fitz.Rect(r.x0, r.y0, r.x1, r.y0 + edge),        # 顶
                fitz.Rect(r.x0, r.y1 - edge, r.x1, r.y1),        # 底
                fitz.Rect(r.x0, r.y0, r.x0 + edge, r.y1),        # 左
                fitz.Rect(r.x1 - edge, r.y0, r.x1, r.y1),        # 右
            ):
                pg.draw_rect(strip, color=None, fill=paper, overlay=True)
            # 2) 页码（在内容之上）
            if skip_cover and i == 0:
                continue
            label = str(i + 1)
            fs = 9.0
            w = fitz.get_text_length(label, fontname="Times-Roman", fontsize=fs)
            x = pg.rect.width - 22 * mm - w      # 右边距 22mm，右对齐
            y = pg.rect.height - 7 * mm          # 距底 7mm（落在 14mm 留白带内）
            pg.insert_text((x, y), label, fontname="Times-Roman",
                           fontsize=fs, color=sub, overlay=True)
        doc.saveIncr()   # 原地增量保存：无需临时文件，规避 Windows 文件锁
        doc.close()
    except Exception as e:  # noqa: BLE001
        if verbose:
            print(f"[pdf] 后处理失败（已忽略）：{e}", file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(description="暖纸风 Markdown -> PDF")
    ap.add_argument("input", help="输入 .md")
    ap.add_argument("--output", "-o", required=True, help="输出 .pdf")
    ap.add_argument("--no-images", action="store_true", help="不生成 AI 配图（全占位）")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)
    try:
        res = build(args.input, args.output, verbose=args.verbose,
                    no_images=args.no_images)
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
