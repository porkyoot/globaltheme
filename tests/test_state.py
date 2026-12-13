"""Unit tests for state I/O and validation."""

from __future__ import annotations

from pathlib import Path

import pytest

from globaltheme.state import atomic_write, load_tokens, validate_hex_color, validate_theme_name


def test_state_validation_and_corrupt_toml(isolated_env: Path, tmp_path: Path) -> None:
    _ = isolated_env
    assert validate_theme_name("solarized") == "solarized"
    assert validate_hex_color("#002B36") == "002b36"
    bad_toml = tmp_path / "broken.toml"
    atomic_write(bad_toml, "not = [valid toml")
    loaded = load_tokens(bad_toml)
    assert loaded.profile.name == "globaltheme"
    with pytest.raises(ValueError):
        validate_theme_name("bad/name")
