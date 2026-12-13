"""Unit tests for Caelestia wallpaper and OSC sequence helpers."""

from __future__ import annotations

from pathlib import Path

from globaltheme.plugins.caelestia_sync import (
    WallpaperSyncMode,
    build_osc_sequences,
    sync_wallpaper_state,
)
from globaltheme.tokens import DesignSystemTokens


def test_caelestia_sync_helpers(sample_tokens: DesignSystemTokens, tmp_path: Path) -> None:
    seq = build_osc_sequences(sample_tokens.colours)
    assert "\x1b]10;rgb:" in seq
    wall = tmp_path / "bg.png"
    wall.write_bytes(b"img")
    written = sync_wallpaper_state(tmp_path / "state", wall, WallpaperSyncMode.DRY_RUN)
    assert len(written) == 2
