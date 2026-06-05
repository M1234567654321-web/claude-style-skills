"""扫描 blocks/ 目录，自动注册所有 slide block。

block 模块契约（每个 blocks/<cat>/<name>.py 必须定义）：
    BLOCK_ID:   str          唯一 id，形如 "text/text_paragraph"
    DESCRIPTION: str         一句话说明（供 Claude 选块）
    FIELDS:     dict         字段名 -> {type, required, max_len?}
    render(slide, tokens, content, ctx) -> None

用法：
    from scripts import block_registry
    reg = block_registry.REGISTRY          # 单例
    mod = reg.get("text/text_paragraph")
"""

from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parent.parent
BLOCKS_DIR = ROOT / "blocks"


class Registry:
    def __init__(self) -> None:
        self._by_id: dict[str, Any] = {}

    def register(self, module: Any) -> None:
        bid = getattr(module, "BLOCK_ID", None)
        if not bid:
            return
        self._by_id[bid] = module

    def get(self, block_id: str) -> Optional[Any]:
        return self._by_id.get(block_id)

    def has(self, block_id: str) -> bool:
        return block_id in self._by_id

    def ids(self) -> list[str]:
        return sorted(self._by_id.keys())

    def all(self) -> dict[str, Any]:
        return dict(self._by_id)

    def describe(self) -> list[dict[str, Any]]:
        out = []
        for bid in self.ids():
            mod = self._by_id[bid]
            out.append(
                {
                    "id": bid,
                    "description": getattr(mod, "DESCRIPTION", ""),
                    "fields": getattr(mod, "FIELDS", {}),
                }
            )
        return out


def _iter_block_modules():
    """遍历 blocks/ 下除 _shared 外所有子包里的模块。"""
    import blocks  # 包

    for cat_finder, cat_name, is_pkg in pkgutil.iter_modules(blocks.__path__):
        if not is_pkg or cat_name.startswith("_"):
            continue
        cat_pkg = importlib.import_module(f"blocks.{cat_name}")
        for _f, mod_name, _p in pkgutil.iter_modules(cat_pkg.__path__):
            if mod_name.startswith("_"):
                continue
            yield importlib.import_module(f"blocks.{cat_name}.{mod_name}")


def build_registry() -> Registry:
    reg = Registry()
    for mod in _iter_block_modules():
        reg.register(mod)
    return reg


# 模块级单例（import 时构建一次）
REGISTRY = build_registry()
