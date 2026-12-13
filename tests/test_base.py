"""Unit tests for ThemeTargetPlugin base class and registration."""

from __future__ import annotations

from pathlib import Path

from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin
from globaltheme.tokens import DesignSystemTokens


class _DummyPlugin(ThemeTargetPlugin):
    name = "dummy_test"
    category = "app"
    description = "Dummy plugin"

    def is_available(self) -> bool:
        return True

    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        return PluginResult(self.name, "dry_run" if dry_run else "applied", tokens.theme_name)


def test_base_plugin_write_single_file(tmp_path: Path, sample_tokens: DesignSystemTokens) -> None:
    plugin = _DummyPlugin()
    out = tmp_path / "out.conf"
    res = plugin.write_single_file(out, "ok=1\n", "wrote", dry_run=False)
    assert res.status == "applied"
    assert out.read_text(encoding="utf-8") == "ok=1\n"
    assert plugin.doctor(sample_tokens)
