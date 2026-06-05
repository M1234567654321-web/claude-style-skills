"""检测系统实际可用的衬线字体，保证调性不回退到黑体。

PowerPoint 渲染时若主题字体不存在，会回退到系统默认（中文=黑体类），
破坏"全衬线"调性。因此构建时检测真实可用的衬线字体名写入主题，
装了思源宋体的用最佳，没装的至少落到宋体(SimSun)而非黑体。
"""

from __future__ import annotations

import os
from pathlib import Path

# (文件名关键词小写, PowerPoint 字体显示名)，按优先级
_CJK_SERIF = [
    ("sourcehanserifsc", "Source Han Serif SC"),
    ("sourcehanserifcn", "Source Han Serif CN"),
    ("sourcehanserif", "Source Han Serif SC"),
    ("notoserifcjksc", "Noto Serif CJK SC"),
    ("notoserifsc", "Noto Serif SC"),
    ("notoserifcjk", "Noto Serif CJK SC"),
    ("songtisc", "Songti SC"),
    ("simsun", "SimSun"),
    ("simsunb", "SimSun"),
]
_CJK_FALLBACK = "SimSun"  # 中文 Windows 必有 simsun.ttc，衬线

_LATIN_SERIF = [
    ("sourceserif", "Source Serif Pro"),
    ("georgia", "Georgia"),
    ("times", "Times New Roman"),
]
_LATIN_FALLBACK = "Georgia"  # Windows 必有


def _font_dirs() -> list[Path]:
    dirs = []
    win = os.environ.get("WINDIR", r"C:\Windows")
    dirs.append(Path(win) / "Fonts")
    local = os.environ.get("LOCALAPPDATA")
    if local:
        dirs.append(Path(local) / "Microsoft" / "Windows" / "Fonts")
    # macOS / Linux
    dirs += [
        Path.home() / "Library" / "Fonts",
        Path("/Library/Fonts"),
        Path("/usr/share/fonts"),
        Path.home() / ".local" / "share" / "fonts",
    ]
    return [d for d in dirs if d.exists()]


def _installed_filenames() -> set[str]:
    names: set[str] = set()
    for d in _font_dirs():
        try:
            for f in d.rglob("*"):
                if f.suffix.lower() in (".ttf", ".ttc", ".otf", ".otc"):
                    names.add(f.stem.lower().replace(" ", "").replace("-", ""))
        except Exception:
            continue
    return names


def detect_fonts() -> dict[str, str]:
    """返回 {cjk_serif, latin_serif} 实际可用字体名。"""
    installed = _installed_filenames()

    def pick(cands, fallback):
        for kw, name in cands:
            for fn in installed:
                if kw in fn:
                    return name
        return fallback

    return {
        "cjk_serif": pick(_CJK_SERIF, _CJK_FALLBACK),
        "latin_serif": pick(_LATIN_SERIF, _LATIN_FALLBACK),
    }


if __name__ == "__main__":
    import json
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(json.dumps(detect_fonts(), ensure_ascii=False, indent=2))
