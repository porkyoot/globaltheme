"""Unit tests for Caelestia Shell plugin."""

from __future__ import annotations

import pytest

from globaltheme.plugins.caelestia import CaelestiaPlugin
from globaltheme.tokens import DesignSystemTokens


def test_caelestia_dry_run(sample_tokens: DesignSystemTokens, monkeypatch: pytest.MonkeyPatch) -> None:
    plugin = CaelestiaPlugin()
    monkeypatch.setattr(plugin, "is_available", lambda: True)
    res = plugin.apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert len(res.written_files) >= 5
