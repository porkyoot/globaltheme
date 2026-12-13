"""Unit tests for plugin auto-discovery registry."""

from __future__ import annotations

from globaltheme.plugins.registry import discover_plugins, get_registered_plugins


def test_registry_discovers_builtin_plugins(isolated_env: object) -> None:
    _ = isolated_env
    plugins = discover_plugins()
    assert "gtk" in plugins
    assert "caelestia" in get_registered_plugins()
