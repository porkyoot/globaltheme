"""Unit tests for Plymouth and Limine boot template builders."""

from __future__ import annotations

from globaltheme.plugins.boot_targets import build_vt_16_colors
from globaltheme.plugins.boot_templates import (
    LimineRenderSpec,
    build_limine_block,
    build_plymouth_content,
)
from globaltheme.tokens import DesignSystemTokens


def test_boot_templates_render_blocks(sample_tokens: DesignSystemTokens) -> None:
    vt = build_vt_16_colors(sample_tokens.colours)
    plymouth = build_plymouth_content(sample_tokens, sample_tokens.colours)
    assert "[Plymouth Theme]" in plymouth
    limine = build_limine_block(sample_tokens, LimineRenderSpec("solarized", vt, False, ".png"))
    assert "### BEGIN GLOBALTHEME ###" in limine
    assert "wallpaper:" not in limine
