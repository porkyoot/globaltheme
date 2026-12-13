"""Unit tests for GTK 3/4 toolkit plugin."""

from __future__ import annotations

from globaltheme.plugins.gtk import GtkPlugin
from globaltheme.tokens import DesignSystemTokens


def test_gtk_dry_run(sample_tokens: DesignSystemTokens) -> None:
    res = GtkPlugin().apply(sample_tokens, dry_run=True)
    assert res.status == "dry_run"
    assert any(p.endswith("index.theme") for p in res.written_files)
