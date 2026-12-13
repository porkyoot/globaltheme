"""Unit tests for Materialgram plugin."""

from __future__ import annotations

from globaltheme.plugins.materialgram import MaterialgramPlugin
from globaltheme.state import get_xdg_data_home
from globaltheme.tokens import DesignSystemTokens


def test_materialgram_dry_run(sample_tokens: DesignSystemTokens) -> None:
    (get_xdg_data_home() / "materialgram").mkdir(parents=True, exist_ok=True)
    res = MaterialgramPlugin().apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith(".tdesktop-palette") for p in res.written_files)
