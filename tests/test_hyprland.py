"""Unit tests for Hyprland compositor plugin."""

from __future__ import annotations

import pytest

from globaltheme.plugins.hyprland import HyprlandPlugin
from globaltheme.tokens import DesignSystemTokens


def test_hyprland_dry_run(sample_tokens: DesignSystemTokens, monkeypatch: pytest.MonkeyPatch) -> None:
    plugin = HyprlandPlugin()
    monkeypatch.setattr(plugin, "is_available", lambda: True)
    res = plugin.apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert res.written_files
