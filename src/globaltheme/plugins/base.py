"""Base plugin contract and registration registry for globaltheme."""

from __future__ import annotations

import logging
import shutil
import subprocess
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

from globaltheme.state import atomic_write
from globaltheme.tokens import DesignSystemTokens

logger = logging.getLogger(__name__)


@dataclass
class PluginResult:
    """Result returned by a plugin after applying a theme."""

    plugin_name: str
    status: str  # "applied" | "skipped" | "error" | "dry_run"
    message: str = ""
    written_files: list[str] = field(default_factory=list)


class ThemeTargetPlugin(ABC):
    """Base class for all theme target plugins."""

    name: str = ""
    category: str = "app"
    description: str = ""
    requires_root: bool = False

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if the target software or its config directory is present."""

    @abstractmethod
    def apply(self, tokens: DesignSystemTokens, dry_run: bool = False) -> PluginResult:
        """Create/update a theme named `tokens.theme_name` in the target tool."""

    def doctor(self, tokens: DesignSystemTokens) -> list[str]:
        """Return diagnostic messages for `globaltheme doctor`."""
        avail = "available" if self.is_available() else "not installed (skipped)"
        return [f"{self.name} ({self.category}): {avail} [theme={tokens.theme_name}]"]

    def write_single_file(
        self,
        target: Path,
        content: str,
        message: str,
        dry_run: bool = False,
    ) -> PluginResult:
        """Atomically write one generated theme file (unless dry_run) and build PluginResult."""
        if not dry_run:
            atomic_write(target, content)
        return PluginResult(self.name, "dry_run" if dry_run else "applied", message, [str(target)])

    @staticmethod
    def has_cmd(cmd: str) -> bool:
        return shutil.which(cmd) is not None

    @staticmethod
    def run_quiet(cmd: list[str], timeout: float = 5.0) -> bool:
        try:
            res = subprocess.run(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=timeout,
                check=False,
            )
            return res.returncode == 0
        except (OSError, subprocess.SubprocessError) as exc:
            logger.debug("Command %s failed: %s", cmd, exc)
            return False


PLUGIN_REGISTRY: dict[str, ThemeTargetPlugin] = {}


def register_plugin[T: ThemeTargetPlugin](cls: type[T]) -> type[T]:
    """Class decorator that registers a ThemeTargetPlugin in the global registry."""
    instance = cls()
    if not instance.name:
        raise ValueError(f"Plugin class {cls.__name__} must define a non-empty `name`")
    PLUGIN_REGISTRY[instance.name] = instance
    return cls
