"""Unit tests for Kitty terminal plugin."""

from __future__ import annotations

import pytest

from globaltheme.plugins.kitty import KittyPlugin
from globaltheme.tokens import DesignSystemTokens


def test_kitty_dry_run(sample_tokens: DesignSystemTokens, monkeypatch: pytest.MonkeyPatch) -> None:
    plugin = KittyPlugin()
    monkeypatch.setattr(plugin, "is_available", lambda: True)
    res = plugin.apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert res.written_files
