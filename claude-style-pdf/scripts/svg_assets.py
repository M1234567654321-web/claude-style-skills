# -*- coding: utf-8 -*-
"""暖纸装饰的内联 SVG：年轮（同心弧，金色透明度渐变）+ 9 个线性图标。

图标 viewBox 0 0 24 24，stroke=currentColor、fill=none、stroke-width 1.6，
颜色由 CSS 的 color 决定（callout 里走亚麻灰/次级色）。
"""
from __future__ import annotations

from .theme import TOKENS

GOLD = TOKENS["gold"]


def rings(size: int = 320, n: int = 6) -> str:
    """同心圆年轮（金色，内→外透明度渐变）。用于封面角饰/章节页。
    圆心在右下，配合封面 top/right 负偏移只露左下弧，像年轮透出。"""
    cx = cy = size
    base = size / (n + 0.5)
    circs = []
    for i in range(n, 0, -1):
        r = base * i
        op = 0.16 + 0.72 * (1 - (i - 1) / max(1, n - 1))   # 内圈不透明，外圈淡
        circs.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="none" '
            f'stroke="{GOLD}" stroke-width="1.2" opacity="{op:.2f}"/>'
        )
    return (f'<svg class="rings" width="{size}" height="{size}" '
            f'viewBox="0 0 {2*size} {2*size}" xmlns="http://www.w3.org/2000/svg">'
            + "".join(circs) + "</svg>")


# --- 9 个线性图标（与 PPT skill 同名）---------------------------------------- #
_ICONS = {
    "focus": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.4"/><circle cx="12" cy="12" r="0.6" fill="currentColor"/>',
    "time": '<circle cx="12" cy="12" r="8"/><path d="M12 12V7"/><path d="M12 12l3.4 1.2"/>',
    "growth": '<polyline points="4 17 9.5 11.5 13 14 20 6"/><polyline points="20 6 20 10.5"/><polyline points="20 6 15.5 6"/>',
    "star": '<path d="M12 3.5l2.6 5.3 5.9 0.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.3-4.1 5.9-0.9z"/>',
    "idea": '<circle cx="12" cy="9.5" r="5"/><path d="M9.5 15.5h5"/><path d="M10.5 18h3"/>',
    "book": '<rect x="5" y="5" width="14" height="14" rx="1"/><path d="M12 5v14"/>',
    "balance": '<path d="M4 8h16"/><path d="M12 8v11"/><path d="M7.5 19h9"/><circle cx="4" cy="10.6" r="1.1" fill="currentColor"/><circle cx="20" cy="10.6" r="1.1" fill="currentColor"/>',
    "connect": '<path d="M5.5 6.5L18 8M5.5 6.5L12 20M18 8L12 20"/><circle cx="5.5" cy="6.5" r="1.4" fill="currentColor"/><circle cx="18" cy="8" r="1.4" fill="currentColor"/><circle cx="12" cy="20" r="1.4" fill="currentColor"/>',
    "person": '<circle cx="12" cy="8" r="3.4"/><path d="M5.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/>',
}
ICON_NAMES = tuple(_ICONS.keys())


def icon(name: str, size: int = 22) -> str:
    """返回一个线性图标 SVG（currentColor 描边）。未知名回退 focus。"""
    body = _ICONS.get(name, _ICONS["focus"])
    return (f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')
