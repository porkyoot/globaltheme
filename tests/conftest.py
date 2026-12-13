"""Shared pytest fixtures for globaltheme test suite."""

from __future__ import annotations

from pathlib import Path

import pytest

from globaltheme.palette import populate_tokens_palette
from globaltheme.tokens import DesignSystemTokens


@pytest.fixture
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Create an isolated HOME and XDG directory structure in tmp_path."""
    home = tmp_path / "home"
    config = home / ".config"
    data = home / ".local" / "share"
    state = home / ".local" / "state"
    cache = home / ".cache"
    for d in [home, config, data, state, cache]:
        d.mkdir(parents=True, exist_ok=True)

    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    monkeypatch.setenv("XDG_DATA_HOME", str(data))
    monkeypatch.setenv("XDG_STATE_HOME", str(state))
    monkeypatch.setenv("XDG_CACHE_HOME", str(cache))
    return home


@pytest.fixture
def sample_tokens(isolated_env: Path) -> DesignSystemTokens:
    """Return a DesignSystemTokens instance populated with M3 Expressive colours."""
    _ = isolated_env
    tokens = DesignSystemTokens()
    populate_tokens_palette(tokens)
    return tokens
