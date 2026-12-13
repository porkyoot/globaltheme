"""Synchronization engine for `globaltheme`."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from globaltheme.palette import populate_tokens_palette
from globaltheme.plugins import discover_plugins
from globaltheme.plugins.base import PluginResult, ThemeTargetPlugin
from globaltheme.plugins.boot_targets import get_stage_dir
from globaltheme.reporter import (
    cmd_doctor,
    cmd_plugins,
    cmd_status,
    emit_plugin_result,
    emit_sync_header,
)
from globaltheme.state import atomic_write, save_resolved_state, save_tokens, theme_lock
from globaltheme.tokens import DesignSystemTokens

__all__ = [
    "SyncMode",
    "SyncOptions",
    "cmd_doctor",
    "cmd_plugins",
    "cmd_status",
    "run_sync",
]


class SyncMode(StrEnum):
    """Execution mode for theme synchronization."""

    APPLY = "apply"
    DRY_RUN = "dry_run"


@dataclass(frozen=True)
class SyncOptions:
    """Configuration options controlling a theme sync run."""

    only_targets: list[str] | None = None
    mode: SyncMode = SyncMode.APPLY
    skip_system: bool = False
    quiet: bool = False


def _should_skip_plugin(
    name: str,
    plugin: ThemeTargetPlugin,
    tokens: DesignSystemTokens,
    options: SyncOptions,
) -> bool:
    if options.only_targets:
        return name not in options.only_targets
    if options.skip_system and plugin.requires_root:
        return True
    return not tokens.targets.is_enabled(name)


def _execute_plugin(
    name: str,
    plugin: ThemeTargetPlugin,
    tokens: DesignSystemTokens,
    options: SyncOptions,
) -> PluginResult | None:
    if _should_skip_plugin(name, plugin, tokens, options):
        return None
    if not plugin.is_available():
        return (
            PluginResult(name, "skipped", "Target application/directory not installed")
            if (options.only_targets and name in options.only_targets)
            else None
        )
    try:
        return plugin.apply(tokens, dry_run=(options.mode == SyncMode.DRY_RUN))
    except Exception as exc:
        return PluginResult(name, "error", f"Error: {exc}")


def run_sync(
    tokens: DesignSystemTokens,
    options: SyncOptions | None = None,
) -> list[PluginResult]:
    """Resolve M3 Expressive palettes and execute all enabled target plugins."""
    opts = options or SyncOptions()
    is_dry_run = opts.mode == SyncMode.DRY_RUN
    with theme_lock():
        populate_tokens_palette(tokens)
        active_pal = tokens.colours
        if not is_dry_run:
            save_resolved_state(tokens)

        plugins = discover_plugins()
        results: list[PluginResult] = []
        if not opts.quiet:
            emit_sync_header(tokens, active_pal)

        for name, plugin in plugins.items():
            res = _execute_plugin(name, plugin, tokens, opts)
            if res is not None:
                results.append(res)
                if not opts.quiet:
                    emit_plugin_result(name, res, tokens, active_pal)

        if not is_dry_run:
            user_cfg = save_tokens(tokens)
            stage_dir = get_stage_dir()
            atomic_write(stage_dir / "theme.toml", user_cfg.read_text(encoding="utf-8"))

        return results
