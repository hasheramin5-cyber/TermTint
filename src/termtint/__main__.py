"""Command-line entry point for ``python -m termtint``."""

import argparse
import json
import sys

from termtint import __version__, colored, styled
from termtint.core import COLORS, STYLES
from termtint.theme import DEFAULT_THEME

_OPTIONAL_MODULES = (
    "termtint.ansi",
    "termtint.stream",
    "termtint.cursor",
    "termtint.progress",
    "termtint.logging",
    "termtint.themegen",
    "termtint.agent",
)


def _print_demo() -> None:
    """Print a showcase of colors, bright colors, styles, and theme roles."""
    print(styled("Standard Colors:", style="bold"))
    standard = [c for c in COLORS if not c.startswith("bright_")]
    print("  " + " ".join(colored(c, c) for c in standard))

    print(styled("\nBright Colors:", style="bold"))
    bright = [c for c in COLORS if c.startswith("bright_")]
    print("  " + " ".join(colored(c, c) for c in bright))

    print(styled("\nStyles:", style="bold"))
    print("  " + " ".join(styled(s, style=s) for s in STYLES))

    print(styled("\nTheme Roles:", style="bold"))
    for role in DEFAULT_THEME._roles:
        print(f"  {styled(role, theme=role)}")


def _print_list_json() -> None:
    """Print all valid color names, style names, and theme roles as JSON."""
    payload = {
        "colors": sorted(COLORS.keys()),
        "styles": sorted(STYLES.keys()),
        "theme_roles": sorted(DEFAULT_THEME._roles.keys()),
        "optional_modules": list(_OPTIONAL_MODULES),
    }
    print(json.dumps(payload, indent=2))


def _print_schema() -> None:
    """Print a JSON Schema describing TermTint's styling options."""
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "TermTint Style Definition",
        "version": __version__,
        "type": "object",
        "properties": {
            "color": {
                "type": "string",
                "description": "Named color or '#rgb' / '#rrggbb' hex string.",
                "examples": sorted(COLORS.keys()) + ["#ff8800", "#f80"],
            },
            "rgb": {
                "type": "array",
                "items": {"type": "integer", "minimum": 0, "maximum": 255},
                "minItems": 3,
                "maxItems": 3,
            },
            "color256": {"type": "integer", "minimum": 0, "maximum": 255},
            "bg": {
                "type": "string",
                "description": "Background color name or hex string.",
                "examples": sorted(COLORS.keys()) + ["#112233", "#123"],
            },
            "bg_rgb": {
                "type": "array",
                "items": {"type": "integer", "minimum": 0, "maximum": 255},
                "minItems": 3,
                "maxItems": 3,
            },
            "bg_color256": {"type": "integer", "minimum": 0, "maximum": 255},
            "style": {
                "oneOf": [
                    {"type": "string", "enum": sorted(STYLES.keys())},
                    {
                        "type": "array",
                        "items": {"type": "string", "enum": sorted(STYLES.keys())},
                    },
                ]
            },
            "theme": {"type": "string", "enum": sorted(DEFAULT_THEME._roles.keys())},
            "fallback": {"type": "boolean"},
        },
        "additionalProperties": False,
    }
    print(json.dumps(schema, indent=2))


def main(argv: list[str] | None = None) -> int:
    """Run the TermTint CLI."""
    parser = argparse.ArgumentParser(
        prog="termtint",
        description="Lightweight, zero-dependency colored terminal output.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Print all colors, bright colors, styles, and theme roles.",
    )
    parser.add_argument(
        "--list-json",
        action="store_true",
        help="Print valid color names, style names, and theme roles as JSON.",
    )
    parser.add_argument(
        "--schema",
        action="store_true",
        help="Print JSON Schema for TermTint style definitions.",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Print the TermTint version.",
    )
    args = parser.parse_args(argv)

    if args.version:
        print(f"termtint {__version__}")
        return 0
    if args.list_json:
        _print_list_json()
        return 0
    if args.schema:
        _print_schema()
        return 0
    if args.demo:
        _print_demo()
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
