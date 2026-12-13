"""Auto-discovery of built-in and external Python/TOML plugins."""

from __future__ import annotations

import importlib
import importlib.util
import logging
import pkgutil
import tomllib
from pathlib import Path

from globaltheme.plugins.base import PLUGIN_REGISTRY, ThemeTargetPlugin
from globaltheme.plugins.declarative import DeclarativeTomlPlugin
from globaltheme.state import SYSTEM_PLUGINS_DIR, get_user_plugins_dir

logger = logging.getLogger(__name__)


def _load_external_plugin_file(file: Path) -> None:
    if file.suffix == ".py" and not file.name.startswith("_"):
        try:
            spec = importlib.util.spec_from_file_location(f"globaltheme_ext_{file.stem}", file)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
        except Exception as exc:
            logger.warning("Skipping external Python plugin %s: %s", file, exc)
    elif file.suffix == ".toml":
        try:
            data = tomllib.loads(file.read_text(encoding="utf-8"))
            plugin = DeclarativeTomlPlugin(file, data)
            PLUGIN_REGISTRY[plugin.name] = plugin
        except (OSError, ValueError) as exc:
            logger.warning("Skipping external TOML plugin %s: %s", file, exc)


def discover_plugins() -> dict[str, ThemeTargetPlugin]:
    """Auto-discover all built-in Python plugins plus external `.py` and `.toml` plugins."""
    pkg_dir = Path(__file__).parent
    skip = {"base", "declarative", "registry", "__init__"}
    for mod_info in pkgutil.iter_modules([str(pkg_dir)]):
        if mod_info.name not in skip:
            importlib.import_module(f"globaltheme.plugins.{mod_info.name}")

    repo_etc_plugins = Path(__file__).resolve().parents[3] / "etc/globaltheme/plugins"
    for ext_dir in [SYSTEM_PLUGINS_DIR, repo_etc_plugins, get_user_plugins_dir()]:
        if ext_dir.is_dir():
            for file in sorted(ext_dir.iterdir()):
                _load_external_plugin_file(file)

    return dict(PLUGIN_REGISTRY)


def get_registered_plugins() -> dict[str, ThemeTargetPlugin]:
    if not PLUGIN_REGISTRY:
        discover_plugins()
    return dict(PLUGIN_REGISTRY)
