"""Argument parser builder for `globaltheme` CLI."""

from __future__ import annotations

import argparse
from pathlib import Path

from globaltheme import __version__
from globaltheme.palette import M3_VARIANTS


def _add_core_subparsers(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p_sync = sub.add_parser("sync", help="Synchronize all enabled targets with the global theme")
    p_sync.add_argument("-t", "--target", action="append")
    p_sync.add_argument("--user-only", action="store_true")
    p_sync.add_argument("--dry-run", action="store_true")
    p_sync.add_argument("-q", "--quiet", action="store_true")
    p_sync.add_argument("--name")

    sub.add_parser("status", help="Display design tokens and plugins").add_argument("--json", action="store_true")
    sub.add_parser("get", help="Get a design token value by dot-path").add_argument("key")

    p_set = sub.add_parser("set", help="Set one or more design tokens by dot-path")
    p_set.add_argument("assignments", nargs="+")
    p_set.add_argument("--no-sync", action="store_true")

    sub.add_parser("plugins", help="List registered target plugins").add_argument("--json", action="store_true")
    p_new = sub.add_parser("new-plugin", help="Scaffold a new modular plugin (TOML or Python)")
    p_new.add_argument("name")
    p_new.add_argument("--type", choices=["toml", "py"], default="toml")

    sub.add_parser("doctor", help="Run health checks on all themed applications")
    sub.add_parser("tui", help="Launch interactive Charm Gum TUI")


def _add_appearance_subparsers(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p_scheme = sub.add_parser("scheme", help="Configure Material Design 3 Expressive color scheme")
    p_scheme.add_argument("-m", "--mode", choices=["dark", "light", "auto"])
    p_scheme.add_argument("-v", "--variant", choices=list(M3_VARIANTS.keys()))
    p_scheme.add_argument("-s", "--source", choices=["dynamic", "seed", "preset"])
    for flag in ["--seed", "--preset", "--flavour", "--name"]:
        p_scheme.add_argument(flag)
    p_scheme.add_argument("-c", "--contrast", type=float)
    p_scheme.add_argument("--no-sync", action="store_true")

    p_wall = sub.add_parser("wallpaper", help="Set system wallpaper and sync M3 Expressive colors")
    p_wall.add_argument("path")
    p_wall.add_argument("--no-extract", action="store_true")
    p_wall.add_argument("--no-sync", action="store_true")

    p_font = sub.add_parser("font", help="Set system-wide typography families and sizes")
    for flag in ["--sans", "--mono", "--display", "--console"]:
        p_font.add_argument(flag)
    p_font.add_argument("--size", type=int)
    p_font.add_argument("--mono-size", type=int)
    p_font.add_argument("--scale", type=float)
    p_font.add_argument("--no-sync", action="store_true")

    p_cursor = sub.add_parser("cursor", help="Set system-wide cursor theme and size")
    p_cursor.add_argument("--theme")
    p_cursor.add_argument("--size", type=int)
    p_cursor.add_argument("--no-sync", action="store_true")

    p_icons = sub.add_parser("icons", help="Set system-wide icon theme")
    p_icons.add_argument("--theme-dark")
    p_icons.add_argument("--theme-light")
    p_icons.add_argument("--no-sync", action="store_true")

    p_size = sub.add_parser("size", help="Adjust M3 Expressive shape/rounding, spacing, padding, and opacity")
    for flag in ["--rounding-scale", "--spacing-scale", "--padding-scale", "--opacity"]:
        p_size.add_argument(flag, type=float)
    p_size.add_argument("--border-width", type=int)
    p_size.add_argument("--no-sync", action="store_true")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="globaltheme",
        description="System-wide Material Design 3 Expressive single source of truth theme synchronizer",
    )
    parser.add_argument("--version", action="version", version=f"globaltheme {__version__}")
    parser.add_argument("--config", type=Path, default=None, help="Path to custom theme.toml file")
    sub = parser.add_subparsers(dest="subcommand")
    _add_core_subparsers(sub)
    _add_appearance_subparsers(sub)
    return parser
