"""Unit tests for plugin scaffolding (`globaltheme new-plugin`)."""

from __future__ import annotations

import argparse

from globaltheme.scaffold import cmd_new_plugin
from globaltheme.state import get_user_plugins_dir


def test_scaffold_creates_toml_and_py_files(isolated_env: object) -> None:
    _ = isolated_env
    assert cmd_new_plugin(argparse.Namespace(name="demo_toml", type="toml")) == 0
    assert cmd_new_plugin(argparse.Namespace(name="demo_py", type="py")) == 0
    plugins_dir = get_user_plugins_dir()
    assert (plugins_dir / "demo_toml.toml").is_file()
    assert (plugins_dir / "demo_py.py").is_file()
