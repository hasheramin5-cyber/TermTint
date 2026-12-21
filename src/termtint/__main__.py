"""Command-line entry point for ``python -m termtint``."""

import argparse
import json
import sys
from typing import Optional

from termtint import __version__, colored, styled
from termtint.core import COLORS, STYLES
from termtint.theme import DEFAULT_THEME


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
    }
    print(json.dumps(payload, indent=2))


def main(argv: Optional[list[str]] = None) -> int:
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
    if args.demo:
        _print_demo()
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
