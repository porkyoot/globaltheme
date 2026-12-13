"""Unit tests for HCT color math and image seed extraction."""

from __future__ import annotations

from pathlib import Path

from globaltheme.color_math import darken_hct, grayscale_hct, hct_to_hex, hex_to_hct, lighten_hct


def test_color_math_transformations(tmp_path: Path) -> None:
    base = hex_to_hct("#336699")
    assert lighten_hct(base, 0.2).tone > base.tone
    assert darken_hct(base, 0.2).tone < base.tone
    gray = grayscale_hct(base, is_light=False)
    assert gray.chroma < 5.0
    assert len(hct_to_hex(base)) == 6
    assert tmp_path.is_dir()
