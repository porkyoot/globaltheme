"""Unit tests for Qt 5/6 & KDE Frameworks toolkit plugin."""

from __future__ import annotations

import pytest

from globaltheme.plugins.qt import QtPlugin
from globaltheme.tokens import DesignSystemTokens


def test_qt_dry_run(sample_tokens: DesignSystemTokens, monkeypatch: pytest.MonkeyPatch) -> None:
    plugin = QtPlugin()
    monkeypatch.setattr(plugin, "is_available", lambda: True)
    res = plugin.apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith(".colors") for p in res.written_files)
