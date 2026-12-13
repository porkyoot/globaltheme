"""TOML serializer for DesignSystemTokens."""

from __future__ import annotations

import json
from dataclasses import fields, is_dataclass
from typing import NamedTuple

from globaltheme.tokens import DesignSystemTokens


class _TomlSection(NamedTuple):
    name: str
    items: dict[str, object]
    notes: dict[str, str] | None = None


_HEADER_LINES = [
    "# =============================================================================",
    "# globaltheme — Material Design 3 Expressive Single Source of Truth",
    "# =============================================================================",
    "# Run `globaltheme sync` after editing to propagate tokens across all systems.",
    "",
]


def _format_value(val: object) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, str):
        return json.dumps(val)
    if isinstance(val, list):
        return "[" + ", ".join(json.dumps(x) for x in val) + "]"
    return str(val)


def _render_mapping(section: str, items: dict[str, object], comments: dict[str, str] | None = None) -> list[str]:
    notes = comments or {}
    lines = [f"[{section}]"]
    for key, val in items.items():
        suffix = f"  # {notes[key]}" if key in notes else ""
        lines.append(f"{key} = {_format_value(val)}{suffix}")
    lines.append("")
    return lines


def _dataclass_flat_items(obj: object) -> dict[str, object]:
    if not is_dataclass(obj) or isinstance(obj, type):
        return {}
    result: dict[str, object] = {}
    for f in fields(obj):
        val = getattr(obj, f.name)
        if not is_dataclass(val):
            result[f.name] = val
    return result


def format_toml(tokens: DesignSystemTokens) -> str:
    """Serialize DesignSystemTokens to a clean, commented TOML document."""
    lines = list(_HEADER_LINES)
    profile_notes = {
        "name": "Theme name created in each tool (never overwrites defaults)",
        "mode": '"dark" | "light" | "auto"',
    }
    scheme_notes = {"source": '"preset" | "dynamic" (from wallpaper) | "seed"'}

    sections: list[_TomlSection] = [
        _TomlSection("profile", _dataclass_flat_items(tokens.profile), profile_notes),
        _TomlSection("scheme", _dataclass_flat_items(tokens.scheme), scheme_notes),
        _TomlSection("wallpaper", _dataclass_flat_items(tokens.wallpaper)),
        _TomlSection("cursor", _dataclass_flat_items(tokens.cursor)),
        _TomlSection("icons", _dataclass_flat_items(tokens.icons)),
        _TomlSection("typography", _dataclass_flat_items(tokens.typography)),
        _TomlSection("typography.axes", _dataclass_flat_items(tokens.typography.axes)),
        _TomlSection("shape", _dataclass_flat_items(tokens.shape)),
        _TomlSection("spacing", _dataclass_flat_items(tokens.spacing)),
        _TomlSection("padding", _dataclass_flat_items(tokens.padding)),
        _TomlSection("elevation", tokens.elevation.to_dict()),
        _TomlSection("motion", {"deform_scale": tokens.motion.deform_scale}),
        _TomlSection("motion.curves", _dataclass_flat_items(tokens.motion.curves)),
        _TomlSection("motion.durations", _dataclass_flat_items(tokens.motion.durations)),
        _TomlSection("targets", _dataclass_flat_items(tokens.targets)),
    ]
    for sec in sections:
        lines.extend(_render_mapping(sec.name, sec.items, sec.notes))

    overrides: dict[str, object] = dict(sorted(tokens.color_overrides.items()))
    lines.extend(_render_mapping("colors.overrides", overrides))
    return "\n".join(lines)
