"""配图：Nano Banana 生图 → Unsplash 兜底 → 暖色占位图。

对外主入口：
    get_image(image_dict, size_key, allow_ai=True, verbose=False) -> str(path)

image_dict: {"prompt": ..., "fallback_keywords": [...], "alt": ...}
永远返回一个可用的本地图片路径（最差也是占位 PNG），不抛异常。
"""

from __future__ import annotations

import hashlib
import io
import sys
from pathlib import Path
from typing import Any, Optional

# Windows 控制台 UTF-8
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import config  # noqa: E402


def _cache_dir() -> Path:
    providers = config.load_providers()
    d = (providers.get("cache", {}) or {}).get("dir") or ""
    base = Path(d) if d else config.user_cache_dir() / "images"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _sizes() -> dict[str, list[int]]:
    return config.load_image_style().get(
        "sizes", {"square": [1024, 1024], "portrait": [1024, 1280], "wide": [1920, 1080]}
    )


def _style_suffix(size_key: str) -> str:
    style = config.load_image_style()
    suffix = " ".join(str(style.get("style_suffix", "")).split())
    if size_key == "wide":
        suffix += ", " + style.get("overlay_extra", "")
    return suffix


def _cache_key(prompt: str, size_key: str, suffix: str) -> str:
    h = hashlib.sha256(f"{prompt}||{size_key}||{suffix}".encode("utf-8")).hexdigest()
    return h[:24]


def _vlog(verbose: bool, msg: str) -> None:
    if verbose:
        print(f"[gen_image] {msg}", file=sys.stderr)


# --------------------------------------------------------------------------- #
# Provider 1: Gemini Nano Banana
# --------------------------------------------------------------------------- #
def _try_gemini(full_prompt: str, w: int, h: int, out: Path, verbose: bool) -> bool:
    providers = config.load_providers()
    primary = providers.get("image_generation", {}).get("primary", {})
    if primary.get("provider") != "gemini":
        return False
    key = config.get_api_key(primary)
    if not key:
        _vlog(verbose, "无 Gemini 密钥，跳过")
        return False
    try:
        from google import genai
        from google.genai import types
    except Exception as e:  # noqa: BLE001
        _vlog(verbose, f"google-genai 未安装: {e}")
        return False
    try:
        client_kwargs = {"api_key": key}
        base_url = primary.get("base_url")
        if base_url:
            client_kwargs["http_options"] = types.HttpOptions(base_url=base_url)
        client = genai.Client(**client_kwargs)
        model = primary.get("model", "gemini-2.5-flash-image")
        resp = client.models.generate_content(
            model=model,
            contents=[f"{full_prompt}. Aspect ratio approximately {w}x{h}."],
        )
        for part in resp.candidates[0].content.parts:
            if getattr(part, "inline_data", None) and part.inline_data.data:
                from PIL import Image

                img = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
                img = _resize_cover(img, w, h)
                img.save(str(out), "PNG")
                _vlog(verbose, f"Gemini 出图 -> {out.name}")
                return True
        _vlog(verbose, "Gemini 返回无图像数据")
        return False
    except Exception as e:  # noqa: BLE001
        _vlog(verbose, f"Gemini 失败: {e}")
        return False


# --------------------------------------------------------------------------- #
# Provider 2: Unsplash
# --------------------------------------------------------------------------- #
def _try_unsplash(keywords: list[str], w: int, h: int, out: Path,
                  verbose: bool) -> bool:
    providers = config.load_providers()
    fb = providers.get("image_generation", {}).get("fallback", {})
    if fb.get("provider") != "unsplash":
        return False
    key = config.get_api_key(fb)
    if not key:
        _vlog(verbose, "无 Unsplash 密钥，跳过")
        return False
    try:
        import requests
        from PIL import Image

        query = " ".join(keywords) if keywords else "abstract texture"
        r = requests.get(
            "https://api.unsplash.com/search/photos",
            params={"query": query, "per_page": 1, "orientation":
                    "landscape" if w >= h else "portrait"},
            headers={"Authorization": f"Client-ID {key}"},
            timeout=fb.get("timeout_seconds", 15),
        )
        r.raise_for_status()
        results = r.json().get("results", [])
        if not results:
            _vlog(verbose, f"Unsplash 无结果: {query}")
            return False
        img_url = results[0]["urls"]["regular"]
        img_data = requests.get(img_url, timeout=fb.get("timeout_seconds", 15)).content
        img = Image.open(io.BytesIO(img_data)).convert("RGB")
        img = _resize_cover(img, w, h)
        img = _apply_claude_filter(img)
        img.save(str(out), "PNG")
        _vlog(verbose, f"Unsplash 出图({query}) -> {out.name}")
        return True
    except Exception as e:  # noqa: BLE001
        _vlog(verbose, f"Unsplash 失败: {e}")
        return False


# --------------------------------------------------------------------------- #
# Provider 3: 占位图
# --------------------------------------------------------------------------- #
def _placeholder(alt: str, w: int, h: int, out: Path, verbose: bool) -> None:
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (w, h), (229, 223, 211))  # E5DFD3
    draw = ImageDraw.Draw(img)
    text = f"[ {alt} ]"
    try:
        tw = draw.textlength(text)
    except Exception:
        tw = len(text) * 8
    draw.text(((w - tw) / 2, h / 2 - 10), text, fill=(111, 106, 99))
    img.save(str(out), "PNG")
    _vlog(verbose, f"占位图 -> {out.name}")


# --------------------------------------------------------------------------- #
# 图像工具
# --------------------------------------------------------------------------- #
def _resize_cover(img, w: int, h: int):
    """等比缩放并居中裁剪到 w×h。"""
    from PIL import Image

    src_ratio = img.width / img.height
    dst_ratio = w / h
    if src_ratio > dst_ratio:
        new_h = h
        new_w = int(h * src_ratio)
    else:
        new_w = w
        new_h = int(w / src_ratio)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - w) // 2
    top = (new_h - h) // 2
    return img.crop((left, top, left + w, top + h))


def _apply_claude_filter(img):
    """Unsplash 兜底图调色：降饱和 + 暖膜。"""
    from PIL import Image, ImageEnhance

    style = config.load_image_style().get("unsplash_filter", {})
    desat = 1.0 - float(style.get("desaturate", 0.15))
    img = ImageEnhance.Color(img).enhance(desat)
    hexv = style.get("warm_overlay_hex", "D97757")
    alpha = float(style.get("warm_overlay_alpha", 0.05))
    overlay = Image.new("RGB", img.size, tuple(int(hexv[i:i+2], 16) for i in (0, 2, 4)))
    return Image.blend(img, overlay, alpha)


# --------------------------------------------------------------------------- #
# 主入口
# --------------------------------------------------------------------------- #
def get_image(image_dict: dict[str, Any], size_key: str = "square",
              allow_ai: bool = True, verbose: bool = False) -> str:
    image_dict = image_dict or {}
    prompt = image_dict.get("prompt", "")
    keywords = image_dict.get("fallback_keywords", []) or []
    alt = image_dict.get("alt") or "配图"
    sizes = _sizes()
    w, h = sizes.get(size_key, sizes["square"])
    suffix = _style_suffix(size_key)
    full_prompt = f"{prompt}, {suffix}" if prompt else suffix

    cache = _cache_dir()
    key = _cache_key(full_prompt, size_key, "v1")
    out = cache / f"{key}.png"
    if out.exists():
        _vlog(verbose, f"缓存命中 -> {out.name}")
        return str(out)

    if allow_ai and _try_gemini(full_prompt, w, h, out, verbose):
        return str(out)
    if _try_unsplash(keywords, w, h, out, verbose):
        return str(out)
    _placeholder(alt, w, h, out, verbose)
    return str(out)


def _main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description="单图测试")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--keywords", default="")
    ap.add_argument("--size", default="square", choices=["square", "portrait", "wide"])
    ap.add_argument("--output", default="test_image.png")
    ap.add_argument("--no-ai", action="store_true")
    args = ap.parse_args()
    path = get_image(
        {"prompt": args.prompt,
         "fallback_keywords": args.keywords.split() if args.keywords else [],
         "alt": args.prompt[:20]},
        size_key=args.size, allow_ai=not args.no_ai, verbose=True,
    )
    import shutil as _sh

    _sh.copy(path, args.output)
    print(f"-> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
