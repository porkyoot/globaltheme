"""Unit tests for Astra Airlock greetd plugin."""

from __future__ import annotations

import pytest

from globaltheme.plugins.astra_airlock import AstraAirlockPlugin
from globaltheme.tokens import DesignSystemTokens


def test_astra_airlock_dry_run(sample_tokens: DesignSystemTokens, monkeypatch: pytest.MonkeyPatch) -> None:
    plugin = AstraAirlockPlugin()
    monkeypatch.setattr(plugin, "is_available", lambda: True)
    res = plugin.apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert len(res.written_files) == 6
