"""Unit tests for Thunar file manager plugin."""

from __future__ import annotations

import pytest

from globaltheme.plugins.thunar import ThunarPlugin
from globaltheme.tokens import DesignSystemTokens


def test_thunar_dry_run(sample_tokens: DesignSystemTokens, monkeypatch: pytest.MonkeyPatch) -> None:
    plugin = ThunarPlugin()
    monkeypatch.setattr(plugin, "is_available", lambda: True)
    res = plugin.apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith("thunar.css") for p in res.written_files)
