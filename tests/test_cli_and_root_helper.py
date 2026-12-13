"""Tests for CLI subcommands, sync engine, and TUI scaffolding."""

from __future__ import annotations

import argparse
from pathlib import Path

import pytest

from globaltheme.cli import main
from globaltheme.state import save_tokens
from globaltheme.sync_engine import (
    SyncMode,
    SyncOptions,
    cmd_doctor,
    cmd_plugins,
    cmd_status,
    run_sync,
)
from globaltheme.tokens import DesignSystemTokens
from globaltheme.tui import (
    _gum_choose,
    _gum_input,
    _handle_tui_action,
    _tui_select_preset,
    _tui_select_source,
    cmd_new_plugin,
    cmd_tui,
)


def test_sync_engine_and_diagnostics(sample_tokens: DesignSystemTokens) -> None:
    dry_opts = SyncOptions(only_targets=["kitty", "wayvr"], mode=SyncMode.DRY_RUN, quiet=False)
    results = run_sync(sample_tokens, dry_opts)
    assert len(results) == 2
    real_opts = SyncOptions(only_targets=["wayvr", "gtk"], skip_system=True, mode=SyncMode.APPLY, quiet=False)
    real_res = run_sync(sample_tokens, real_opts)
    assert len(real_res) == 2

    assert cmd_status(sample_tokens, as_json=False) == 0
    assert cmd_status(sample_tokens, as_json=True) == 0
    assert cmd_plugins(sample_tokens, as_json=False) == 0
    assert cmd_plugins(sample_tokens, as_json=True) == 0
    assert cmd_doctor(sample_tokens) in {0, 1}


def test_cli_core_subcommands(sample_tokens: DesignSystemTokens) -> None:
    save_tokens(sample_tokens)
    for argv in [
        ["status"],
        ["status", "--json"],
        ["get", "profile.name"],
        ["get", "typography"],
        ["set", "profile.name=mytheme", "shape.scale=1.2", "elevation.blur_enabled=true", "--no-sync"],
        ["plugins"],
        ["plugins", "--json"],
        ["sync", "-t", "wayvr", "--dry-run", "-q", "--name", "mytheme"],
    ]:
        assert main(argv) == 0
    for bad_argv in [
        ["get", "nonexistent.key"],
        ["set", "invalid_assignment", "--no-sync"],
        ["set", "bad.key=1", "--no-sync"],
    ]:
        assert main(bad_argv) == 1


def test_cli_appearance_subcommands(
    sample_tokens: DesignSystemTokens,
    tmp_path: Path,
) -> None:
    save_tokens(sample_tokens)
    wp = tmp_path / "wall.png"
    wp.write_bytes(b"wall-data")
    for argv in [
        [
            "scheme",
            "-m",
            "dark",
            "-v",
            "expressive",
            "--seed",
            "#cba6f7",
            "-c",
            "0.2",
            "--name",
            "mytheme",
            "--no-sync",
        ],
        ["scheme", "--preset", "catppuccin", "--flavour", "mocha", "--no-sync"],
        ["wallpaper", str(wp), "--no-sync"],
        ["font", "--sans", "Inter", "--mono", "Fira Code", "--size", "12", "--scale", "1.1", "--no-sync"],
        ["cursor", "--theme", "breeze_cursors", "--size", "24", "--no-sync"],
        ["icons", "--theme-dark", "Papirus-Dark", "--theme-light", "Papirus-Light", "--no-sync"],
        [
            "size",
            "--rounding-scale",
            "1.1",
            "--spacing-scale",
            "1.0",
            "--opacity",
            "0.9",
            "--border-width",
            "2",
            "--no-sync",
        ],
    ]:
        assert main(argv) == 0
    assert main(["wallpaper", str(tmp_path / "missing.png"), "--no-sync"]) == 1


def test_tui_and_new_plugin_scaffolding(
    sample_tokens: DesignSystemTokens,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    assert cmd_new_plugin(argparse.Namespace(name="my_custom_target", type="toml")) == 0
    assert cmd_new_plugin(argparse.Namespace(name="my_py_target", type="py")) == 0

    monkeypatch.setattr("shutil.which", lambda _c: None)
    assert cmd_tui(sample_tokens, run_sync) == 1

    monkeypatch.setattr("subprocess.run", lambda *_a, **_kw: argparse.Namespace(returncode=0, stdout="picked\n"))
    assert _gum_choose("hdr", ["a", "b"]) == "picked" and _gum_input("hdr", "def") == "picked"

    wp = tmp_path / "wall.png"
    wp.write_bytes(b"img")
    monkeypatch.setattr("globaltheme.tui._gum_choose", lambda _h, opts: opts[0] if opts else None)
    monkeypatch.setattr(
        "globaltheme.tui._gum_input", lambda _h, default: str(wp) if "wallpaper" in _h else default
    )
    _tui_select_preset(sample_tokens)
    for src_val in ("preset", "seed"):
        monkeypatch.setattr("globaltheme.tui._gum_choose", lambda _h, _opts, sv=src_val: sv)
        assert _tui_select_source(sample_tokens)

    monkeypatch.setattr("globaltheme.tui._gum_choose", lambda _h, opts: opts[0] if opts else None)
    assert all(_handle_tui_action(f"{i}.", sample_tokens) for i in range(1, 10))

    choices = iter(["2. Toggle", "0. Exit"])
    monkeypatch.setattr("shutil.which", lambda _c: "/usr/bin/gum")
    monkeypatch.setattr("globaltheme.tui._gum_choose", lambda _h, _opts: next(choices))
    assert cmd_tui(sample_tokens, lambda _t: None) == 0
