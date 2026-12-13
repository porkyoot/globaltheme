"""Unit tests for preset scheme constants and reader."""

from __future__ import annotations

from pathlib import Path

from globaltheme.presets import M3_VARIANTS, list_presets, read_preset_file


def test_read_and_list_presets(tmp_path: Path) -> None:
    assert "expressive" in M3_VARIANTS
    scheme_file = tmp_path / "nord" / "polar" / "dark.txt"
    scheme_file.parent.mkdir(parents=True, exist_ok=True)
    scheme_file.write_text("primary 88c0d0\n# comment only\nbackground 2e3440\n", encoding="utf-8")
    parsed = read_preset_file(scheme_file)
    assert parsed == {"primary": "88c0d0", "background": "2e3440"}
    assert list_presets(tmp_path) == {"nord": {"polar": ["dark"]}}
