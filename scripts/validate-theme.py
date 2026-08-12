#!/usr/bin/env python3
"""Validate the Obsidian theme contract using only the Python standard library."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
THEME_PATH = ROOT / "terminal" / "obsidian-theme" / "theme.json"
SCHEMA_PATH = ROOT / "terminal" / "obsidian-theme" / "schema.json"
HEX_COLOR = re.compile(r"^#[0-9A-F]{6}$")
THEME_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class ValidationError(Exception):
    """A user-facing theme validation failure."""


def load_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValidationError(f"{path}: {error}") from error
    if not isinstance(value, dict):
        raise ValidationError(f"{path}: root must be an object")
    return value


def require_keys(value: dict[str, Any], expected: set[str], path: str) -> None:
    actual = set(value)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise ValidationError(f"{path}: keys differ; missing={missing}, extra={extra}")


def require_object(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValidationError(f"{path}: must be an object")
    return value


def require_color(value: Any, path: str) -> str:
    if not isinstance(value, str) or HEX_COLOR.fullmatch(value) is None:
        raise ValidationError(f"{path}: must be an uppercase #RRGGBB color")
    return value


def require_equal(left: Any, right: Any, description: str) -> None:
    if left != right:
        raise ValidationError(f"{description}: {left!r} != {right!r}")


def validate_schema(schema: dict[str, Any]) -> None:
    require_equal(
        schema.get("$schema"),
        "https://json-schema.org/draft/2020-12/schema",
        "schema draft",
    )
    require_equal(schema.get("type"), "object", "schema root type")
    require_equal(schema.get("additionalProperties"), False, "schema closed root")

    defs = require_object(schema.get("$defs"), "schema.$defs")
    hex_schema = require_object(defs.get("hexColor"), "schema.$defs.hexColor")
    require_equal(hex_schema.get("pattern"), HEX_COLOR.pattern, "schema hex pattern")
    palette = require_object(defs.get("palette"), "schema.$defs.palette")
    require_equal(palette.get("minItems"), 8, "schema palette minItems")
    require_equal(palette.get("maxItems"), 8, "schema palette maxItems")


def validate_theme(theme: dict[str, Any]) -> None:
    require_keys(
        theme,
        {"$schema", "schemaVersion", "id", "name", "appearance", "terminal", "tokens"},
        "theme",
    )
    require_equal(theme["$schema"], "./schema.json", "theme schema reference")
    require_equal(theme["schemaVersion"], 1, "theme schema version")
    require_equal(theme["appearance"], "dark", "theme appearance")
    if not isinstance(theme["id"], str) or THEME_ID.fullmatch(theme["id"]) is None:
        raise ValidationError("theme.id: must be a lowercase kebab-case identifier")
    if not isinstance(theme["name"], str) or not theme["name"].strip():
        raise ValidationError("theme.name: must be a non-empty string")

    terminal = require_object(theme["terminal"], "terminal")
    require_keys(
        terminal,
        {
            "background",
            "foreground",
            "cursor",
            "cursorText",
            "selectionBackground",
            "selectionForeground",
            "ansi",
            "brights",
        },
        "terminal",
    )
    tokens = require_object(theme["tokens"], "tokens")
    require_keys(tokens, {"text", "intent", "bg"}, "tokens")
    text = require_object(tokens["text"], "tokens.text")
    intent = require_object(tokens["intent"], "tokens.intent")
    backgrounds = require_object(tokens["bg"], "tokens.bg")
    require_keys(text, {"primary", "muted", "subtle", "faint"}, "tokens.text")
    require_keys(
        intent,
        {"success", "danger", "warning", "info", "structure", "accent"},
        "tokens.intent",
    )
    require_keys(backgrounds, {"surface", "highlight", "selection"}, "tokens.bg")

    color_paths: list[tuple[str, Any]] = [
        *((f"terminal.{key}", terminal[key]) for key in terminal if key not in {"ansi", "brights"}),
        *((f"tokens.text.{key}", value) for key, value in text.items()),
        *((f"tokens.intent.{key}", value) for key, value in intent.items()),
        *((f"tokens.bg.{key}", value) for key, value in backgrounds.items()),
    ]
    for palette_name in ("ansi", "brights"):
        palette = terminal[palette_name]
        if not isinstance(palette, list) or len(palette) != 8:
            raise ValidationError(f"terminal.{palette_name}: must contain exactly 8 colors")
        color_paths.extend(
            (f"terminal.{palette_name}[{index}]", color)
            for index, color in enumerate(palette)
        )
    for path, color in color_paths:
        require_color(color, path)

    ansi = terminal["ansi"]
    brights = terminal["brights"]
    require_equal(terminal["foreground"], text["primary"], "foreground maps to text.primary")
    require_equal(terminal["background"], terminal["cursorText"], "cursorText maps to background")
    require_equal(terminal["background"], ansi[0], "ANSI black maps to background")
    require_equal(terminal["selectionForeground"], text["primary"], "selection foreground mapping")
    require_equal(terminal["selectionBackground"], backgrounds["selection"], "selection background mapping")

    semantic_ansi = [
        terminal["background"],
        intent["danger"],
        intent["success"],
        intent["warning"],
        intent["info"],
        intent["accent"],
        intent["structure"],
        text["muted"],
    ]
    require_equal(ansi, semantic_ansi, "ANSI semantic mapping")
    require_equal(brights[0], text["faint"], "bright black maps to text.faint")
    require_equal(ansi[3], "#D4A373", "ANSI yellow design decision")
    require_equal(brights[3], "#E6C280", "bright yellow design decision")
    require_equal(brights[7], "#FFFFFF", "bright white")
    if brights[3] == brights[7]:
        raise ValidationError("bright yellow must remain distinct from bright white")


def main() -> int:
    try:
        schema = load_object(SCHEMA_PATH)
        theme = load_object(THEME_PATH)
        validate_schema(schema)
        validate_theme(theme)
    except ValidationError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"ok: {THEME_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
