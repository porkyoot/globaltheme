"""Unit tests for Prism Launcher plugin."""

from __future__ import annotations

from globaltheme.plugins.prismlauncher import PrismLauncherPlugin
from globaltheme.state import get_xdg_data_home
from globaltheme.tokens import DesignSystemTokens


def test_prismlauncher_dry_run(sample_tokens: DesignSystemTokens) -> None:
    (get_xdg_data_home() / "PrismLauncher").mkdir(parents=True, exist_ok=True)
    res = PrismLauncherPlugin().apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith("theme.json") for p in res.written_files)
