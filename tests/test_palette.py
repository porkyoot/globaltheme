"""Unit tests for Material Design 3 palette generation."""

from __future__ import annotations

from globaltheme.palette import PaletteOptions, generate_m3_palette


def test_generate_m3_palette_variants() -> None:
    dark_pal = generate_m3_palette("cba6f7", PaletteOptions(mode="dark", variant="vibrant"))
    light_pal = generate_m3_palette("cba6f7", PaletteOptions(mode="light", variant="fidelity"))
    assert dark_pal["success"] == "b5ccba"
    assert light_pal["success"] == "4f6354"
    assert dark_pal["background"] != light_pal["background"]
