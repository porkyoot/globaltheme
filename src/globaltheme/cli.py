"""Command-line interface and subcommand handlers for `globaltheme`."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, is_dataclass
from pathlib import Path

from globaltheme.cli_parser import build_parser
from globaltheme.scaffold import cmd_new_plugin
from globaltheme.state import (
    load_tokens,
    save_tokens,
    validate_hex_color,
    validate_theme_name,
)
from globaltheme.sync_engine import (
    SyncMode,
    SyncOptions,
    cmd_doctor,
    cmd_plugins,
    cmd_status,
    run_sync,
)
from globaltheme.tokens import DesignSystemTokens, ElevationTokens
from globaltheme.tui import cmd_tui

__all__ = ["cmd_doctor", "cmd_plugins", "cmd_status", "main", "run_sync"]


def _coerce_value(current_val: object, raw_str: str) -> object:
    if isinstance(current_val, bool):
        return raw_str.lower() in {"1", "true", "yes", "on"}
    if isinstance(current_val, int):
        return int(float(raw_str))
    if isinstance(current_val, float):
        return float(raw_str)
    return raw_str


def _get_nested_attr(tokens: DesignSystemTokens, dot_path: str) -> object:
    obj: object = tokens
    for part in dot_path.split("."):
        if not hasattr(obj, part):
            raise KeyError(f"Unknown token path '{dot_path}' (missing '{part}')")
        obj = getattr(obj, part)
    return obj


def _set_nested_attr(tokens: DesignSystemTokens, dot_path: str, raw_val: str) -> object:
    parts = dot_path.split(".")
    obj: object = tokens
    for part in parts[:-1]:
        if not hasattr(obj, part):
            raise KeyError(f"Unknown token section '{part}' in '{dot_path}'")
        obj = getattr(obj, part)
    leaf = parts[-1]
    if not hasattr(obj, leaf):
        raise KeyError(f"Unknown token key '{leaf}' in '{dot_path}'")
    coerced = _coerce_value(getattr(obj, leaf), raw_val)
    setattr(obj, leaf, coerced)
    return coerced


def _apply_optional_attrs(target: object, mapping: dict[str, object]) -> None:
    for attr_name, val in mapping.items():
        if val is not None:
            setattr(target, attr_name, val)


def _finish_mutation(tokens: DesignSystemTokens, no_sync: bool) -> int:
    save_tokens(tokens)
    if not no_sync:
        run_sync(tokens)
    return 0


def _handle_scheme_cmd(args: argparse.Namespace, tokens: DesignSystemTokens) -> int:
    _apply_optional_attrs(tokens.profile, {"mode": args.mode})
    _apply_optional_attrs(
        tokens.scheme,
        {"variant": args.variant, "source": args.source, "flavour": args.flavour},
    )
    if args.seed:
        tokens.scheme.seed_color = validate_hex_color(args.seed)
        tokens.scheme.source = args.source or "seed"
    if args.preset:
        tokens.scheme.preset = args.preset
        tokens.scheme.source = args.source or "preset"
    if args.contrast is not None:
        tokens.scheme.contrast_level = max(-1.0, min(1.0, args.contrast))
    if args.name:
        tokens.profile.name = validate_theme_name(args.name)
    return _finish_mutation(tokens, args.no_sync)


def _handle_font_cmd(args: argparse.Namespace, tokens: DesignSystemTokens) -> int:
    _apply_optional_attrs(
        tokens.typography,
        {
            "plain_family": args.sans,
            "ui_family": args.sans,
            "mono_family": args.mono,
            "brand_family": args.display,
            "console_font": args.console,
            "ui_size_pt": args.size,
            "mono_size_pt": args.mono_size,
            "scale": args.scale,
        },
    )
    return _finish_mutation(tokens, args.no_sync)


def _handle_size_cmd(args: argparse.Namespace, tokens: DesignSystemTokens) -> int:
    _apply_optional_attrs(tokens.shape, {"scale": args.rounding_scale})
    _apply_optional_attrs(tokens.spacing, {"scale": args.spacing_scale, "border_width": args.border_width})
    _apply_optional_attrs(tokens.padding, {"scale": args.padding_scale})
    if args.opacity is not None:
        tokens.elevation.window_opacity = max(0.1, min(1.0, args.opacity))
    return _finish_mutation(tokens, args.no_sync)


def _handle_set_cmd(args: argparse.Namespace, tokens: DesignSystemTokens) -> int:
    for item in args.assignments:
        if "=" not in item:
            sys.stderr.write(f"Invalid assignment '{item}', expected KEY=VALUE\n")
            return 1
        k, v = item.split("=", 1)
        try:
            _set_nested_attr(tokens, k.strip(), v.strip())
        except Exception as exc:
            sys.stderr.write(f"Failed setting '{k}': {exc}\n")
            return 1
    return _finish_mutation(tokens, args.no_sync)


def _handle_wallpaper_cmd(args: argparse.Namespace, tokens: DesignSystemTokens) -> int:
    wp_path = Path(args.path).expanduser().resolve()
    if not wp_path.is_file():
        sys.stderr.write(f"Wallpaper file not found: {wp_path}\n")
        return 1
    tokens.wallpaper.path = str(wp_path)
    if not args.no_extract:
        tokens.scheme.source = "dynamic"
    rc = _finish_mutation(tokens, args.no_sync)
    if rc == 0 and not args.no_sync and tokens.targets.is_enabled("caelestia"):
        from globaltheme.plugins.caelestia import sync_wallpaper_now
        from globaltheme.state import get_xdg_state_home

        sync_wallpaper_now(get_xdg_state_home() / "caelestia", wp_path)
    return rc


def _handle_cursor_or_icons(args: argparse.Namespace, tokens: DesignSystemTokens, is_cursor: bool) -> int:
    if is_cursor:
        _apply_optional_attrs(tokens.cursor, {"theme": args.theme, "size": args.size})
    else:
        _apply_optional_attrs(tokens.icons, {"theme_dark": args.theme_dark, "theme_light": args.theme_light})
    return _finish_mutation(tokens, args.no_sync)


def _handle_get_cmd(args: argparse.Namespace, tokens: DesignSystemTokens) -> int:
    try:
        val = _get_nested_attr(tokens, args.key)
    except KeyError as exc:
        sys.stderr.write(f"{exc}\n")
        return 1
    if isinstance(val, ElevationTokens):
        sys.stdout.write(f"{json.dumps(val.to_dict(), indent=2)}\n")
    elif is_dataclass(val) and not isinstance(val, type):
        sys.stdout.write(f"{json.dumps(asdict(val), indent=2)}\n")
    else:
        sys.stdout.write(f"{val}\n")
    return 0


def _handle_sync_cmd(args: argparse.Namespace, tokens: DesignSystemTokens) -> int:
    if args.name:
        tokens.profile.name = validate_theme_name(args.name)
    options = SyncOptions(
        only_targets=args.target,
        mode=SyncMode.DRY_RUN if args.dry_run else SyncMode.APPLY,
        skip_system=args.user_only,
        quiet=args.quiet,
    )
    results = run_sync(tokens, options)
    return 1 if any(r.status == "error" for r in results) else 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    tokens = load_tokens(args.config)
    cmd = args.subcommand or "status"

    handlers = {
        "status": lambda: cmd_status(tokens, as_json=getattr(args, "json", False)),
        "sync": lambda: _handle_sync_cmd(args, tokens),
        "get": lambda: _handle_get_cmd(args, tokens),
        "set": lambda: _handle_set_cmd(args, tokens),
        "scheme": lambda: _handle_scheme_cmd(args, tokens),
        "wallpaper": lambda: _handle_wallpaper_cmd(args, tokens),
        "font": lambda: _handle_font_cmd(args, tokens),
        "cursor": lambda: _handle_cursor_or_icons(args, tokens, is_cursor=True),
        "icons": lambda: _handle_cursor_or_icons(args, tokens, is_cursor=False),
        "size": lambda: _handle_size_cmd(args, tokens),
        "plugins": lambda: cmd_plugins(tokens, as_json=getattr(args, "json", False)),
        "new-plugin": lambda: cmd_new_plugin(args),
        "doctor": lambda: cmd_doctor(tokens),
        "tui": lambda: cmd_tui(tokens, run_sync),
    }
    handler = handlers.get(cmd)
    return handler() if handler else 0
