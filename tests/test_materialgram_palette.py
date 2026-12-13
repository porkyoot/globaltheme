"""Unit tests for Materialgram `.tdesktop-palette` builder."""

from __future__ import annotations

from globaltheme.plugins.materialgram_palette import build_tdesktop_palette
from globaltheme.tokens import DesignSystemTokens


def test_build_tdesktop_palette_contains_core_keys(sample_tokens: DesignSystemTokens) -> None:
    text = build_tdesktop_palette("solarized", sample_tokens.colours)
    assert "windowBg:" in text
    assert "toastBg:" in text
    assert "solarized" in text
