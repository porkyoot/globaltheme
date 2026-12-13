"""Unit tests for synchronization engine."""

from __future__ import annotations

from globaltheme.sync_engine import SyncMode, SyncOptions, run_sync
from globaltheme.tokens import DesignSystemTokens


def test_run_sync_dry_run_mode(sample_tokens: DesignSystemTokens) -> None:
    opts = SyncOptions(only_targets=["gtk"], mode=SyncMode.DRY_RUN, quiet=True)
    results = run_sync(sample_tokens, opts)
    assert len(results) == 1
    assert results[0].status == "dry_run"
