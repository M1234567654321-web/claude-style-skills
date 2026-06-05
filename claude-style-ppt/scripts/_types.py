"""deck.json 的数据契约：dataclass + JSON Schema 双重校验。

用法：
    from scripts._types import load_and_validate
    deck = load_and_validate("deck.json", registry=block_registry.REGISTRY)

校验顺序：
    1. JSON Schema (Draft-07) —— 结构/类型
    2. 业务结构规则 —— index 连续、首尾块、block_id 注册、字段必填、图片配额
校验失败抛 DeckValidationError，其 .to_json() 输出结构化错误数组。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import jsonschema

_SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "deck.schema.json"


class DeckValidationError(Exception):
    """聚合一个或多个校验错误。"""

    def __init__(self, errors: list[dict[str, Any]]):
        self.errors = errors
        super().__init__(f"{len(errors)} 处校验错误")

    def to_json(self) -> str:
        return json.dumps(
            {"ok": False, "errors": self.errors}, ensure_ascii=False, indent=2
        )


@dataclass
class Slide:
    index: int
    block_id: str
    content: dict[str, Any]
    notes: str = ""
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Deck:
    version: str
    meta: dict[str, Any]
    slides: list[Slide]
    overrides: dict[str, Any] = field(default_factory=dict)
    options: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    @property
    def title(self) -> str:
        return self.meta.get("title", "")


def _load_schema() -> dict[str, Any]:
    with open(_SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def _schema_errors(raw: dict[str, Any]) -> list[dict[str, Any]]:
    schema = _load_schema()
    validator = jsonschema.Draft7Validator(schema)
    errors = []
    for e in sorted(validator.iter_errors(raw), key=lambda x: list(x.path)):
        path = "/".join(str(p) for p in e.path) or "(root)"
        errors.append(
            {"kind": "schema", "path": path, "message": e.message}
        )
    return errors


def _structural_errors(
    raw: dict[str, Any],
    registry: Optional[Any],
    warnings: list[str],
) -> list[dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    slides = raw.get("slides", [])

    # index 从 1 连续递增
    for i, s in enumerate(slides, start=1):
        if s.get("index") != i:
            errors.append(
                {
                    "kind": "structure",
                    "path": f"slides/{i-1}/index",
                    "expected": i,
                    "actual": s.get("index"),
                    "message": f"index 应为 {i}（须从 1 连续递增）",
                }
            )

    # 首页 covers/* 末页 closings/*
    if slides:
        first = slides[0].get("block_id", "")
        last = slides[-1].get("block_id", "")
        if not first.startswith("covers/"):
            errors.append(
                {
                    "kind": "structure",
                    "path": "slides/0/block_id",
                    "expected": "covers/*",
                    "actual": first,
                    "message": "第 1 页必须是封面块 covers/*",
                }
            )
        if not last.startswith("closings/"):
            errors.append(
                {
                    "kind": "structure",
                    "path": f"slides/{len(slides)-1}/block_id",
                    "expected": "closings/*",
                    "actual": last,
                    "message": "末页必须是结尾块 closings/*",
                }
            )

    # 图片配额
    max_imgs = raw.get("options", {}).get("max_ai_images", 8)
    image_slides = 0

    # registry 相关：block_id 注册 + 字段必填 + max_len
    for i, s in enumerate(slides):
        bid = s.get("block_id", "")
        content = s.get("content", {})
        if registry is not None:
            mod = registry.get(bid)
            if mod is None:
                errors.append(
                    {
                        "kind": "structure",
                        "path": f"slides/{i}/block_id",
                        "actual": bid,
                        "message": f"未注册的 block_id: {bid}",
                    }
                )
                continue
            fields = getattr(mod, "FIELDS", {})
            for fname, spec in fields.items():
                if spec.get("required") and fname not in content:
                    errors.append(
                        {
                            "kind": "structure",
                            "path": f"slides/{i}/content/{fname}",
                            "message": f"缺少必填字段 '{fname}'（块 {bid}）",
                        }
                    )
                # max_len 警告 + 截断
                ml = spec.get("max_len")
                if ml and isinstance(content.get(fname), str) and len(content[fname]) > ml:
                    warnings.append(
                        f"slides[{i}].{fname} 超长 {len(content[fname])}>{ml}，已截断"
                    )
                    content[fname] = content[fname][: ml - 1] + "…"
                # 图片字段校验
                if spec.get("type") == "image_obj" and fname in content:
                    image_slides += 1
                    img = content[fname] or {}
                    if not img.get("prompt"):
                        errors.append(
                            {
                                "kind": "structure",
                                "path": f"slides/{i}/content/{fname}/prompt",
                                "message": "图片字段缺少 prompt",
                            }
                        )
                    if not img.get("fallback_keywords"):
                        errors.append(
                            {
                                "kind": "structure",
                                "path": f"slides/{i}/content/{fname}/fallback_keywords",
                                "message": "图片字段缺少 fallback_keywords（至少 1 个）",
                            }
                        )
        else:
            # 无 registry：仅按字段名启发式数图片
            for v in content.values():
                if isinstance(v, dict) and "prompt" in v and "fallback_keywords" in v:
                    image_slides += 1

    if image_slides > max_imgs:
        errors.append(
            {
                "kind": "structure",
                "path": "options/max_ai_images",
                "expected": f"<= {max_imgs}",
                "actual": image_slides,
                "message": f"含图片的页数 {image_slides} 超过配额 {max_imgs}",
            }
        )

    return errors


def load_and_validate(path: str | Path, registry: Optional[Any] = None) -> Deck:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    return validate_dict(raw, registry=registry)


def validate_dict(raw: dict[str, Any], registry: Optional[Any] = None) -> Deck:
    # 1. schema
    errors = _schema_errors(raw)
    if errors:
        raise DeckValidationError(errors)

    # 2. 结构
    warnings: list[str] = []
    errors = _structural_errors(raw, registry, warnings)
    if errors:
        raise DeckValidationError(errors)

    slides = [
        Slide(
            index=s["index"],
            block_id=s["block_id"],
            content=s["content"],
            notes=s.get("notes", ""),
            meta=s.get("_meta", {}),
        )
        for s in raw["slides"]
    ]
    return Deck(
        version=raw["version"],
        meta=raw["meta"],
        slides=slides,
        overrides=raw.get("overrides", {}),
        options=raw.get("options", {}),
        warnings=warnings,
    )
