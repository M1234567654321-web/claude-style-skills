"""block_registry 注册测试。"""

from scripts import block_registry

EXPECTED = {
    # v1 基础 12 块
    "covers/cover_typography",
    "covers/cover_quote",
    "dividers/divider_numbered",
    "text/text_paragraph",
    "text/text_bullets",
    "text/text_quote_block",
    "text_image/image_left",
    "text_image/image_right",
    "text_image/image_bg_overlay",
    "comparison/two_column",
    "data/stat_big_number",
    "closings/thanks",
    # v2 富媒体 7 块
    "text/text_rich",
    "layout/icon_points",
    "layout/cards_grid",
    "data/table_simple",
    "data/chart_line",
    "diagram/flow_steps",
    "diagram/mindmap",
    # v3 商业场景 7 块
    "data/chart_bar",
    "data/stat_cards",
    "diagram/timeline",
    "layout/team_profiles",
    "comparison/before_after",
    "closings/qa",
    "layout/progress_list",
}


def test_all_blocks_registered():
    ids = set(block_registry.REGISTRY.ids())
    missing = EXPECTED - ids
    extra = ids - EXPECTED
    assert not missing, f"未注册: {missing}"
    assert not extra, f"多出未预期块: {extra}"
    assert len(ids) == len(EXPECTED)


def test_each_block_has_contract():
    for bid, mod in block_registry.REGISTRY.all().items():
        assert isinstance(getattr(mod, "DESCRIPTION", None), str) and mod.DESCRIPTION
        fields = getattr(mod, "FIELDS", None)
        assert isinstance(fields, dict) and fields, f"{bid} 缺 FIELDS"
        assert callable(getattr(mod, "render", None)), f"{bid} 缺 render"
        for fname, spec in fields.items():
            assert "type" in spec, f"{bid}.{fname} 缺 type"
            assert "required" in spec, f"{bid}.{fname} 缺 required"
