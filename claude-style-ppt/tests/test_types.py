"""_types.py 的校验测试。"""

import copy
import json
from pathlib import Path

import pytest

from scripts._types import (
    Deck,
    DeckValidationError,
    load_and_validate,
    validate_dict,
)

FIXTURE = Path(__file__).parent / "fixtures" / "deck_minimal.json"


def _raw():
    with open(FIXTURE, encoding="utf-8") as f:
        return json.load(f)


def test_valid_minimal_passes():
    deck = load_and_validate(FIXTURE)
    assert isinstance(deck, Deck)
    assert deck.title == "最小测试 deck"
    assert len(deck.slides) == 2


def test_missing_closing_fails():
    raw = _raw()
    raw["slides"][-1]["block_id"] = "text/text_paragraph"
    with pytest.raises(DeckValidationError) as exc:
        validate_dict(raw)
    assert any("末页" in e["message"] for e in exc.value.errors)


def test_first_not_cover_fails():
    raw = _raw()
    raw["slides"][0]["block_id"] = "text/text_paragraph"
    with pytest.raises(DeckValidationError) as exc:
        validate_dict(raw)
    assert any("第 1 页" in e["message"] for e in exc.value.errors)


def test_index_gap_fails():
    raw = _raw()
    raw["slides"][1]["index"] = 5
    with pytest.raises(DeckValidationError) as exc:
        validate_dict(raw)
    assert any("index" in e["path"] for e in exc.value.errors)


def test_too_few_slides_fails():
    raw = _raw()
    raw["slides"] = raw["slides"][:1]
    with pytest.raises(DeckValidationError):
        validate_dict(raw)


def test_quota_exceeded_fails():
    raw = _raw()
    raw["options"]["max_ai_images"] = 0
    # 给末页前插一张带图的页（用 image_obj 启发式）
    img_slide = {
        "index": 2,
        "block_id": "text_image/image_left",
        "content": {
            "title": "图",
            "body": "x",
            "image": {"prompt": "a cat", "fallback_keywords": ["cat"]},
        },
    }
    raw["slides"].insert(1, img_slide)
    raw["slides"][2]["index"] = 3
    with pytest.raises(DeckValidationError) as exc:
        validate_dict(raw)
    assert any("配额" in e["message"] for e in exc.value.errors)


def test_bad_accent_color_fails():
    raw = _raw()
    raw["overrides"] = {"accent_color": "notacolor"}
    with pytest.raises(DeckValidationError):
        validate_dict(raw)


def test_to_json_structured():
    raw = _raw()
    raw["slides"][-1]["block_id"] = "text/text_paragraph"
    try:
        validate_dict(raw)
    except DeckValidationError as e:
        payload = json.loads(e.to_json())
        assert payload["ok"] is False
        assert isinstance(payload["errors"], list)
