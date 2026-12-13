"""Unit tests for CLI argument parser."""

from __future__ import annotations

from globaltheme.cli_parser import build_parser


def test_build_parser_parses_sync_flags() -> None:
    parser = build_parser()
    args = parser.parse_args(["sync", "-t", "kitty", "--dry-run", "--user-only", "-q", "--name", "demo"])
    assert args.subcommand == "sync"
    assert args.target == ["kitty"]
    assert args.dry_run is True
    assert args.user_only is True
    assert args.quiet is True
    assert args.name == "demo"
