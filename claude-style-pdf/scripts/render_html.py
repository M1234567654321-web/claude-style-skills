# -*- coding: utf-8 -*-
"""Markdown(+frontmatter+:::块指令) -> 结构化 HTML 片段 + 目录。

强调语法（与 PPT 同语义）：**加粗** / ==赭红强调== / ~~波浪~~。
块指令（容器）：
    ::: callout idea | note | warn        批注框（首词选图标变体）
    ::: pullquote                          金句
    ::: figure caption="图1：…"           图 + 图注（内部放 ![alt](src)）
    ::: divider num="01" title="…" subtitle="…"   章节分隔整页
代码块/行内代码内的标记不被改写。
"""
from __future__ import annotations

import html as _htmlmod
import re
from typing import Any

import markdown as _md
import yaml

from . import svg_assets as SVG

_CALLOUT_ICON = {"idea": "idea", "note": "book", "warn": "balance"}
_FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_DIRECTIVE_OPEN = re.compile(r"^:::[ \t]*([A-Za-z_][\w-]*)[ \t]*(.*)$")
_DIRECTIVE_CLOSE = re.compile(r"^:::[ \t]*$")
_ATTR_RE = re.compile(r'(\w+)="([^"]*)"')


# --------------------------------------------------------------------------- #
# frontmatter
# --------------------------------------------------------------------------- #
def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    m = _FM_RE.match(text)
    if not m:
        return {}, text
    meta = yaml.safe_load(m.group(1)) or {}
    return (meta if isinstance(meta, dict) else {}), text[m.end():]


# --------------------------------------------------------------------------- #
# 代码遮罩（保护 ``` 与 `行内` 内的标记不被强调/指令改写）
# --------------------------------------------------------------------------- #
_FENCE_RE = re.compile(r"```[ \t]*([\w+-]*)[ \t]*\n(.*?)```", re.DOTALL)


def _mask_code(text: str) -> tuple[str, dict[str, str]]:
    """把代码块/行内代码替换成占位符，store 里存的是**已转好且转义的 HTML**。
    这样既能保护代码内的标记不被强调/指令改写，回填时又是真正的
    <pre><code>/<code>，而不是带反引号的字面文本。"""
    store: dict[str, str] = {}
    i = 0

    def stash_block(m):
        nonlocal i
        key = f"\x00CODE{i}\x00"
        i += 1
        code = m.group(2).rstrip("\n")
        store[key] = "<pre><code>" + _htmlmod.escape(code) + "</code></pre>"
        return key

    def stash_inline(m):
        nonlocal i
        key = f"\x00CODE{i}\x00"
        i += 1
        code = m.group(0)[1:-1]   # 去掉首尾反引号
        store[key] = "<code>" + _htmlmod.escape(code) + "</code>"
        return key

    text = _FENCE_RE.sub(stash_block, text)
    text = re.sub(r"`[^`\n]+`", stash_inline, text)
    return text, store


def _unmask(text: str, store: dict[str, str]) -> str:
    # markdown 会把独占一行的块级占位符包进 <p>…</p>，先拆掉避免 <p><pre> 嵌套
    text = re.sub(r"<p>(\x00CODE\d+\x00)</p>", r"\1", text)
    for k, v in store.items():
        text = text.replace(k, v)
    return text


def _emphasis(text: str) -> str:
    text = re.sub(r"==(.+?)==", r'<span class="accent">\1</span>', text)
    text = re.sub(r"~~(.+?)~~", r'<span class="wavy">\1</span>', text)
    return text


def _attrs(s: str) -> dict[str, str]:
    return {k: v for k, v in _ATTR_RE.findall(s or "")}


def _bare_words(s: str) -> list[str]:
    return [w for w in re.sub(_ATTR_RE, "", s or "").split() if w]


# --------------------------------------------------------------------------- #
# 主转换
# --------------------------------------------------------------------------- #
def _new_md() -> "_md.Markdown":
    return _md.Markdown(extensions=["extra", "sane_lists", "toc", "attr_list"],
                        extension_configs={"toc": {"toc_depth": "1-3"}})


def _render_inner(md_text: str, code_store: dict[str, str]) -> str:
    """转换块指令内部的 markdown（含强调、代码还原）。"""
    html = _new_md().convert(md_text)
    return _unmask(html, code_store)


def _figure_html(inner_md: str, attrs: dict, code_store) -> str:
    cap = attrs.get("caption", "")
    # 内部若是 ![alt](src)，交由 build_pdf 的图片解析处理；这里先转 HTML
    body = _render_inner(inner_md, code_store)
    cap_html = f'<figcaption>{cap}</figcaption>' if cap else ""
    return f'<figure>{body}{cap_html}</figure>'


def _callout_html(inner_md: str, variant: str, code_store) -> str:
    variant = variant if variant in _CALLOUT_ICON else "idea"
    ico = SVG.icon(_CALLOUT_ICON[variant])
    body = _render_inner(inner_md, code_store)
    return (f'<div class="callout {variant}">{ico}'
            f'<div class="body">{body}</div></div>')


def _divider_html(attrs: dict) -> str:
    num = attrs.get("num", "")
    ttl = attrs.get("title", "")
    sub = attrs.get("subtitle", "")
    sub_html = f'<div class="sub">{sub}</div>' if sub else ""
    return (f'<section class="section-divider"><div class="num">{num}</div>'
            f'<div class="ln"></div><div class="ttl">{ttl}</div>{sub_html}</section>')


def _pullquote_html(inner_md: str, code_store) -> str:
    body = _render_inner(inner_md, code_store)
    body = re.sub(r"^<p>|</p>$", "", body.strip())
    return f'<div class="pullquote">{body}</div>'


def render_body(md_text: str) -> tuple[str, list[dict]]:
    """返回 (正文 HTML, 目录 token 列表)。"""
    masked, code_store = _mask_code(md_text)
    masked = _emphasis(masked)

    # 扫描块指令，替换成占位符，单独渲染
    lines = masked.split("\n")
    out_lines: list[str] = []
    blocks: dict[str, str] = {}
    bi = 0
    i = 0
    while i < len(lines):
        m = _DIRECTIVE_OPEN.match(lines[i])
        if m and m.group(1) in ("callout", "pullquote", "figure", "divider"):
            dtype, rest = m.group(1), m.group(2)
            attrs = _attrs(rest)
            words = _bare_words(rest)
            inner: list[str] = []
            i += 1
            while i < len(lines) and not _DIRECTIVE_CLOSE.match(lines[i]):
                inner.append(lines[i])
                i += 1
            i += 1  # 跳过收尾 :::
            inner_md = "\n".join(inner).strip()
            if dtype == "callout":
                html = _callout_html(inner_md, words[0] if words else "idea", code_store)
            elif dtype == "pullquote":
                html = _pullquote_html(inner_md, code_store)
            elif dtype == "figure":
                html = _figure_html(inner_md, attrs, code_store)
            else:  # divider
                html = _divider_html(attrs)
            # 用 \x00 定界，避免 DIRECTIVE1 成为 DIRECTIVE10 的前缀而误伤回填
            key = f"\x00DIRECTIVE{bi}\x00"
            blocks[key] = html
            bi += 1
            out_lines.append("")
            out_lines.append(key)
            out_lines.append("")
        else:
            out_lines.append(lines[i])
            i += 1

    md = _new_md()
    body_html = md.convert("\n".join(out_lines))
    body_html = _unmask(body_html, code_store)
    # 回填块指令（markdown 会把独行占位符包进 <p>）
    for key, html in blocks.items():
        body_html = body_html.replace(f"<p>{key}</p>", html).replace(key, html)

    toc = getattr(md, "toc_tokens", []) or []
    return body_html, toc


# --------------------------------------------------------------------------- #
# 目录 HTML（衬线 + 引导点；Chromium 打印不支持 TOC 页码，故只列条目）
# --------------------------------------------------------------------------- #
def build_toc_html(toc_tokens: list[dict], title: str = "目录") -> str:
    items: list[str] = []

    def walk(tokens, lvl):
        for t in tokens:
            if lvl > 2:
                break
            cls = "lvl1" if lvl == 1 else "lvl2"
            items.append(
                f'<li class="{cls}"><a href="#{t["id"]}">'
                f'<span class="t">{t["name"]}</span>'
                f'<span class="dots"></span></a></li>'
            )
            if t.get("children"):
                walk(t["children"], lvl + 1)

    walk(toc_tokens, 1)
    if not items:
        return ""
    return (f'<section class="toc"><h2>{title}</h2><ol>'
            + "".join(items) + "</ol></section>")
