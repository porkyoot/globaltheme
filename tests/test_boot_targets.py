"""Unit tests for TTY and Limine boot target plugins."""

from __future__ import annotations

import pytest

from globaltheme.plugins.boot_targets import LiminePlugin, RgbColor, hex_to_rgb_tuple
from globaltheme.tokens import DesignSystemTokens


def test_limine_dry_run_and_rgb(sample_tokens: DesignSystemTokens, monkeypatch: pytest.MonkeyPatch) -> None:
    assert hex_to_rgb_tuple("002b36") == RgbColor(0, 43, 54)
    plugin = LiminePlugin()
    monkeypatch.setattr(plugin, "is_available", lambda: True)
    res = plugin.apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert len(res.written_files) == 2
