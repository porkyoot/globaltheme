"""Unit tests for Equibop / Discord theme plugin."""

from __future__ import annotations

from globaltheme.plugins.equibop import EquibopPlugin
from globaltheme.state import get_xdg_config_home
from globaltheme.tokens import DesignSystemTokens


def test_equibop_dry_run(sample_tokens: DesignSystemTokens) -> None:
    (get_xdg_config_home() / "equibop").mkdir(parents=True, exist_ok=True)
    res = EquibopPlugin().apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith(".theme.css") for p in res.written_files)
