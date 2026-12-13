"""Unit tests for WayVR OpenXR overlay plugin."""

from __future__ import annotations

from globaltheme.plugins.wayvr import WayVRPlugin
from globaltheme.state import get_xdg_config_home
from globaltheme.tokens import DesignSystemTokens


def test_wayvr_dry_run(sample_tokens: DesignSystemTokens) -> None:
    (get_xdg_config_home() / "wayvr").mkdir(parents=True, exist_ok=True)
    res = WayVRPlugin().apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith("90-globaltheme.yaml") for p in res.written_files)
