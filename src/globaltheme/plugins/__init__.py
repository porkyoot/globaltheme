"""
Built-in and extensible target plugins for globaltheme.
"""

from globaltheme.plugins.base import (
    PluginResult,
    ThemeTargetPlugin,
    register_plugin,
)
from globaltheme.plugins.declarative import (
    DeclarativeTomlPlugin,
    expand_target_path,
    render_token_template,
)
from globaltheme.plugins.registry import (
    discover_plugins,
    get_registered_plugins,
)

__all__ = [
    "DeclarativeTomlPlugin",
    "PluginResult",
    "ThemeTargetPlugin",
    "discover_plugins",
    "expand_target_path",
    "get_registered_plugins",
    "register_plugin",
    "render_token_template",
]
