"""build_ppt 端到端 smoke 测试（--skip-images）。"""

from pathlib import Path

from pptx import Presentation

from scripts.build_ppt import build

FIXTURE = Path(__file__).parent / "fixtures" / "deck_minimal.json"


def test_build_minimal(tmp_path):
    out = tmp_path / "out.pptx"
    summary = build(str(FIXTURE), str(out), skip_images=True)
    assert summary["ok"] is True
    assert summary["slides"] == 2
    assert out.exists()
    # 可被重新打开
    prs = Presentation(str(out))
    assert len(prs.slides) == 2


def test_build_examples(tmp_path):
    examples = Path(__file__).resolve().parent.parent / "examples"
    for deck in sorted(examples.glob("deck_*.json")):
        out = tmp_path / (deck.stem + ".pptx")
        summary = build(str(deck), str(out), skip_images=True)
        assert summary["ok"] is True, f"{deck.name} 构建失败"
        assert out.exists()
        prs = Presentation(str(out))
        assert len(prs.slides) == summary["slides"]
