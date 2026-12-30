"""Core text coloring and styling implementation for TermTint."""

import sys

from termtint._detect import (
    ColorState,
    set_color_state,
    should_color,
    supports_256color,
    supports_truecolor,
)
from termtint._detect import (
    reset_color_state as _reset_state,
)

COLORS: dict[str, str] = {
    "black": "30",
    "red": "31",
    "green": "32",
    "yellow": "33",
    "blue": "34",
    "magenta": "35",
    "cyan": "36",
    "white": "37",
    "bright_black": "90",
    "bright_red": "91",
    "bright_green": "92",
    "bright_yellow": "93",
    "bright_blue": "94",
    "bright_magenta": "95",
    "bright_cyan": "96",
    "bright_white": "97",
}

BG_COLORS: dict[str, str] = {
    "black": "40",
    "red": "41",
    "green": "42",
    "yellow": "43",
    "blue": "44",
    "magenta": "45",
    "cyan": "46",
    "white": "47",
    "bright_black": "100",
    "bright_red": "101",
    "bright_green": "102",
    "bright_yellow": "103",
    "bright_blue": "104",
    "bright_magenta": "105",
    "bright_cyan": "106",
    "bright_white": "107",
}

STYLES: dict[str, str] = {
    "normal": "0",
    "bright": "1",
    "bold": "1",
    "dim": "2",
    "italic": "3",
    "underline": "4",
    "reverse": "7",
    "strikethrough": "9",
}

RESET_CODE: str = "\033[0m"

_ANSI_ESCAPE_RE: object = None
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")

_RGB_ANSI_CACHE: dict[tuple[int, int, int], str] = {}
_RGB_256_CACHE: dict[tuple[int, int, int], int] = {}
_C256_ANSI_CACHE: dict[int, str] = {}

_CUBE_STEPS: tuple[int, ...] = (0, 95, 135, 175, 215, 255)
_STANDARD_ANSI_NAMES: tuple[str, ...] = (
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
)


def _suggest_hint(value: str, candidates: object) -> str:
    """Return a 'Did you mean ...?' suffix using difflib lazily."""
    import difflib

    matches = difflib.get_close_matches(value, list(candidates), n=1, cutoff=0.6)  # type: ignore[call-overload]
    if matches:
        return f" Did you mean '{matches[0]}'?"
    return ""


def _parse_hex_color(value: str, label: str = "hex color") -> tuple[int, int, int]:
    """Parse a '#rgb' or '#rrggbb' hex color string into an (r, g, b) tuple."""
    if (
        len(value) not in (4, 7)
        or not value.startswith("#")
        or not all(ch in _HEX_DIGITS for ch in value[1:])
    ):
        raise ValueError(
            f"Invalid {label} '{value}'. Expected '#rgb' or '#rrggbb' format."
        )
    digits = value[1:]
    if len(digits) == 3:
        digits = f"{digits[0]*2}{digits[1]*2}{digits[2]*2}"
    return (
        int(digits[0:2], 16),
        int(digits[2:4], 16),
        int(digits[4:6], 16),
    )


def strip_ansi(text: object) -> str:
    """Remove ANSI escape sequences from text.

    Example:
        >>> strip_ansi("\\x1b[32mok\\x1b[0m")
        'ok'

    Args:
        text: Any object or string containing ANSI escape codes.

    Returns:
        str: Plain string with all ANSI escape sequences removed.
    """
    text_str = text if isinstance(text, str) else str(text)
    if "\x1b" not in text_str:
        return text_str
    global _ANSI_ESCAPE_RE
    if _ANSI_ESCAPE_RE is None:
        import re

        _ANSI_ESCAPE_RE = re.compile(
            r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\].*?(?:\x1b\\|\x07)|[@-Z\\-_])"
        )
    sub = getattr(_ANSI_ESCAPE_RE, "sub")
    return str(sub("", text_str))


def visible_len(text: object) -> int:
    """Calculate the visible terminal display width of text excluding ANSI codes.

    Accounts for wide/fullwidth East Asian characters (width 2) and zero-width
    combining/format/control characters (width 0) using ``unicodedata``.

    Note:
        Terminal display width for complex grapheme clusters (such as ZWJ emoji
        sequences or regional indicator flags) depends on the terminal emulator
        and font, and is measured per Unicode code point here.

    Args:
        text: Any object or string containing ANSI escape codes.

    Returns:
        int: Estimated visible terminal column width.
    """
    stripped = strip_ansi(text)
    if stripped.isascii() and stripped.isprintable():
        return len(stripped)

    import unicodedata

    width = 0
    for ch in stripped:
        code = ord(ch)
        if code < 32 or 0x7F <= code < 0xA0:
            continue
        if unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            width += 2
        else:
            width += 1
    return width


def _validate_color_name(
    color: object, context: str = "", type_label: str = "Named color"
) -> str:
    """Validate a named foreground color and return its lowercase name."""
    if isinstance(color, bool) or not isinstance(color, str):
        tname = type(color).__name__
        raise TypeError(f"{type_label} must be a string, got {tname}.")
    color_lower = color.lower()
    if color_lower not in COLORS:
        valid_colors = ", ".join(sorted(COLORS.keys()))
        hint = _suggest_hint(color_lower, COLORS.keys())
        raise ValueError(
            f"Invalid color '{color}'{context}.{hint} "
            f"Supported colors are: {valid_colors}"
        )
    return color_lower


def _validate_bg_name(
    bg: object, context: str = "", type_label: str = "Named background color"
) -> str:
    """Validate a named background color and return its lowercase name."""
    if isinstance(bg, bool) or not isinstance(bg, str):
        tname = type(bg).__name__
        raise TypeError(f"{type_label} must be a string, got {tname}.")
    bg_lower = bg.lower()
    if bg_lower not in BG_COLORS:
        valid_bgs = ", ".join(sorted(BG_COLORS.keys()))
        hint = _suggest_hint(bg_lower, BG_COLORS.keys())
        raise ValueError(
            f"Invalid background color '{bg}'{context}.{hint} "
            f"Supported background colors are: {valid_bgs}"
        )
    return bg_lower


def _validate_rgb_values(rgb: object, label: str = "RGB") -> tuple[int, int, int]:
    """Validate an RGB sequence of 3 integers (0-255) and return (r, g, b)."""
    if isinstance(rgb, (bool, bytes, bytearray, str)):
        raise TypeError(
            f"{label} must be a tuple or list of 3 integers, got {type(rgb).__name__}."
        )
    if not isinstance(rgb, (tuple, list)):
        from collections.abc import Sequence

        if not isinstance(rgb, Sequence):
            raise TypeError(
                f"{label} must be a sequence of 3 integers, got {type(rgb).__name__}."
            )

    if len(rgb) != 3:
        raise ValueError(
            f"{label} must contain exactly 3 components (r, g, b), got {len(rgb)}."
        )

    r, g, b = rgb[0], rgb[1], rgb[2]
    if type(r) is int and type(g) is int and type(b) is int:
        if 0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255:
            return (r, g, b)

    for i, c in enumerate((r, g, b)):
        if isinstance(c, bool) or not isinstance(c, int):
            tname = type(c).__name__
            raise TypeError(
                f"{label} component at index {i} must be an integer, "
                f"got {tname} ({c!r})."
            )
        if not (0 <= c <= 255):
            raise ValueError(
                f"{label} component at index {i} must be between 0 and 255, got {c}."
            )

    return (int(r), int(g), int(b))


def _validate_rgb(rgb: object) -> str:
    """Validate RGB tuple and return ANSI SGR color code string.

    Args:
        rgb: Sequence of 3 integer components (0-255).

    Returns:
        str: SGR parameter string '38;2;R;G;B'.

    Raises:
        TypeError: If rgb or any component is not an integer or is a boolean.
        ValueError: If rgb does not have 3 items or values are out of 0-255 range.
    """
    r, g, b = _validate_rgb_values(rgb, label="RGB")
    return f"38;2;{r};{g};{b}"


def _validate_color256(color256: object) -> str:
    """Validate 256-color index and return ANSI SGR color code string.

    Args:
        color256: Integer color code (0-255).

    Returns:
        str: SGR parameter string '38;5;N'.

    Raises:
        TypeError: If color256 is not an integer or is a boolean.
        ValueError: If color256 is out of 0-255 range.
    """
    if isinstance(color256, bool) or not isinstance(color256, int):
        tname = type(color256).__name__
        raise TypeError(
            f"color256 must be an integer, got {tname} ({color256!r})."
        )
    if not (0 <= color256 <= 255):
        raise ValueError(
            f"color256 must be between 0 and 255, got {color256}."
        )

    return f"38;5;{color256}"


def _validate_bg_rgb(bg_rgb: object) -> str:
    """Validate background RGB tuple and return ANSI SGR background color code string.

    Args:
        bg_rgb: Sequence of 3 integer components (0-255).

    Returns:
        str: SGR parameter string '48;2;R;G;B'.

    Raises:
        TypeError: If bg_rgb or any component is not an integer or is a boolean.
        ValueError: If bg_rgb does not have 3 items or values are out of 0-255 range.
    """
    r, g, b = _validate_rgb_values(bg_rgb, label="Background RGB")
    return f"48;2;{r};{g};{b}"


def _validate_bg_color256(bg_color256: object) -> str:
    """Validate 256-color background index and return ANSI SGR color code string.

    Args:
        bg_color256: Integer color code (0-255).

    Returns:
        str: SGR parameter string '48;5;N'.

    Raises:
        TypeError: If bg_color256 is not an integer or is a boolean.
        ValueError: If bg_color256 is out of 0-255 range.
    """
    if isinstance(bg_color256, bool) or not isinstance(bg_color256, int):
        tname = type(bg_color256).__name__
        raise TypeError(
            f"Background color256 must be an integer, got {tname} ({bg_color256!r})."
        )
    if not (0 <= bg_color256 <= 255):
        raise ValueError(
            f"Background color256 must be between 0 and 255, got {bg_color256}."
        )

    return f"48;5;{bg_color256}"


ANSI_COLOR_RGB: dict[str, tuple[int, int, int]] = {
    "black": (0, 0, 0),
    "red": (205, 0, 0),
    "green": (0, 205, 0),
    "yellow": (205, 205, 0),
    "blue": (0, 0, 238),
    "magenta": (205, 0, 205),
    "cyan": (0, 205, 205),
    "white": (229, 229, 229),
}


def _rgb_to_ansi_cached(r: int, g: int, b: int) -> str:
    """Pure cached mapping of validated (r, g, b) to closest ANSI color name."""
    key = (r, g, b)
    cached = _RGB_ANSI_CACHE.get(key)
    if cached is not None:
        return cached
    best_color = "white"
    best_dist = float("inf")
    for name, (cr, cg, cb) in ANSI_COLOR_RGB.items():
        dist = (r - cr) ** 2 + (g - cg) ** 2 + (b - cb) ** 2
        if dist < best_dist:
            best_dist = dist
            best_color = name
    if len(_RGB_ANSI_CACHE) >= 256:
        _RGB_ANSI_CACHE.clear()
    _RGB_ANSI_CACHE[key] = best_color
    return best_color


def rgb_to_ansi(rgb: object) -> str:
    """Map an RGB color tuple to the closest standard named ANSI color.

    Args:
        rgb: Sequence of 3 integers (r, g, b) between 0 and 255.

    Returns:
        str: Closest standard color name (e.g. 'red', 'green', 'blue').

    Raises:
        TypeError: If rgb or its components are not valid integers.
        ValueError: If rgb does not have 3 components or components are out of range.
    """
    r, g, b = _validate_rgb_values(rgb)
    return _rgb_to_ansi_cached(r, g, b)


def _rgb_to_256_cached(r: int, g: int, b: int) -> int:
    """Pure cached mapping of validated (r, g, b) to closest 256-color index."""
    key = (r, g, b)
    cached = _RGB_256_CACHE.get(key)
    if cached is not None:
        return cached
    if r == g == b:
        if r < 8:
            result = 16
        elif r > 248:
            result = 231
        else:
            result = round(((r - 8) / 240) * 23) + 232
    else:

        def _closest_step(val: int) -> int:
            best_idx = 0
            min_diff = 999
            for idx, step in enumerate(_CUBE_STEPS):
                diff = abs(val - step)
                if diff < min_diff:
                    min_diff = diff
                    best_idx = idx
            return best_idx

        r_idx = _closest_step(r)
        g_idx = _closest_step(g)
        b_idx = _closest_step(b)
        result = 16 + (36 * r_idx) + (6 * g_idx) + b_idx
    if len(_RGB_256_CACHE) >= 256:
        _RGB_256_CACHE.clear()
    _RGB_256_CACHE[key] = result
    return result


def rgb_to_256(rgb: object) -> int:
    """Map an RGB color tuple to the closest 256-color ANSI code (0-255).

    Args:
        rgb: Sequence of 3 integers (r, g, b) between 0 and 255.

    Returns:
        int: ANSI 256-color index (0-255).

    Raises:
        TypeError: If rgb or its components are not valid integers.
        ValueError: If rgb does not have 3 components or components are out of range.
    """
    r, g, b = _validate_rgb_values(rgb)
    return _rgb_to_256_cached(r, g, b)


def _color256_to_ansi_cached(c: int) -> str:
    """Pure cached mapping of validated 256-color index to ANSI color name."""
    cached = _C256_ANSI_CACHE.get(c)
    if cached is not None:
        return cached
    if c < 8:
        result = _STANDARD_ANSI_NAMES[c]
    elif c < 16:
        result = _STANDARD_ANSI_NAMES[c - 8]
    elif c <= 231:
        idx = c - 16
        b_idx = idx % 6
        g_idx = (idx // 6) % 6
        r_idx = idx // 36
        result = _rgb_to_ansi_cached(
            _CUBE_STEPS[r_idx], _CUBE_STEPS[g_idx], _CUBE_STEPS[b_idx]
        )
    else:
        gray = 8 + 10 * (c - 232)
        result = "white" if gray >= 128 else "black"
    if len(_C256_ANSI_CACHE) >= 256:
        _C256_ANSI_CACHE.clear()
    _C256_ANSI_CACHE[c] = result
    return result


def color256_to_ansi(color256: object) -> str:
    """Map a 256-color ANSI index to the closest standard named ANSI color.

    Args:
        color256: Integer color code (0-255).

    Returns:
        str: Closest standard color name.

    Raises:
        TypeError: If color256 is not an integer or is a boolean.
        ValueError: If color256 is out of 0-255 range.
    """
    _validate_color256(color256)
    assert isinstance(color256, int)
    return _color256_to_ansi_cached(color256)


def _normalize_styles(style: object) -> list[str]:
    """Normalize and validate style input into a list of ANSI style codes.

    Args:
        style: Single style string, comma-separated string, or sequence of styles.

    Returns:
        list[str]: Unique ANSI style code strings.

    Raises:
        TypeError: If style or any element is not a string or is a boolean.
        ValueError: If any style name is unrecognized.
    """
    if style is None:
        return []

    if isinstance(style, bool):
        raise TypeError("Style must be a string or sequence of strings, got bool.")

    style_names: list[str] = []
    if isinstance(style, str):
        if "," in style:
            style_names = [s.strip() for s in style.split(",") if s.strip()]
            if not style_names:
                valid_styles = ", ".join(sorted(STYLES.keys()))
                raise ValueError(
                    f"Invalid style '{style}'. Supported styles are: {valid_styles}"
                )
        else:
            style_names = [style.strip()]
    elif isinstance(style, (list, tuple, set)):
        for item in style:
            if isinstance(item, bool) or not isinstance(item, str):
                tname = type(item).__name__
                raise TypeError(
                    f"Style element must be a string, got {tname} ({item!r})."
                )
            if "," in item:
                style_names.extend(
                    s.strip() for s in item.split(",") if s.strip()
                )
            else:
                style_names.append(item.strip())
    else:
        tname = type(style).__name__
        raise TypeError(
            f"Style must be a string or sequence of strings, got {tname}."
        )

    codes: list[str] = []
    valid_styles = ", ".join(sorted(STYLES.keys()))
    for name in style_names:
        name_lower = name.lower()
        if name_lower not in STYLES:
            hint = _suggest_hint(name_lower, STYLES.keys())
            raise ValueError(
                f"Invalid style '{name}'.{hint} Supported styles are: {valid_styles}"
            )
        code = STYLES[name_lower]
        if code not in codes:
            codes.append(code)

    if len(codes) > 1 and "0" in codes:
        codes.remove("0")

    return codes


def _resolve_color_and_bg(
    color: str | None = None,
    rgb: tuple[int, int, int] | None = None,
    color256: int | None = None,
    bg: str | None = None,
    bg_rgb: tuple[int, int, int] | None = None,
    bg_color256: int | None = None,
    fallback: bool = False,
    stream: object = None,
    truecolor_check: object = None,
    color256_check: object = None,
) -> tuple[str | None, str | None]:
    """Resolve foreground and background ANSI codes with optional fallback."""
    has_truecolor = supports_truecolor if truecolor_check is None else truecolor_check
    has_256color = supports_256color if color256_check is None else color256_check

    def _cap(fn: object) -> bool:
        return bool(fn(stream))  # type: ignore[operator]

    color_code: str | None = None
    if color is not None:
        if isinstance(color, str) and color.startswith("#"):
            rgb = _parse_hex_color(color, label="hex color")
            color = None
        else:
            color_code = COLORS[_validate_color_name(color)]
    if rgb is not None:
        if fallback and not _cap(has_truecolor):
            if _cap(has_256color):
                color_code = _validate_color256(rgb_to_256(rgb))
            else:
                color_code = COLORS[rgb_to_ansi(rgb)]
        else:
            color_code = _validate_rgb(rgb)
    elif color256 is not None:
        if fallback and not _cap(has_256color):
            color_code = COLORS[color256_to_ansi(color256)]
        else:
            color_code = _validate_color256(color256)

    bg_code: str | None = None
    if bg is not None:
        if isinstance(bg, str) and bg.startswith("#"):
            bg_rgb = _parse_hex_color(bg, label="background hex color")
            bg = None
        else:
            bg_code = BG_COLORS[_validate_bg_name(bg)]
    if bg_rgb is not None:
        if fallback and not _cap(has_truecolor):
            if _cap(has_256color):
                bg_code = _validate_bg_color256(rgb_to_256(bg_rgb))
            else:
                bg_code = BG_COLORS[rgb_to_ansi(bg_rgb)]
        else:
            bg_code = _validate_bg_rgb(bg_rgb)
    elif bg_color256 is not None:
        if fallback and not _cap(has_256color):
            bg_code = BG_COLORS[color256_to_ansi(bg_color256)]
        else:
            bg_code = _validate_bg_color256(bg_color256)

    return color_code, bg_code


def _render_ansi(
    text: object,
    color_code: str | None = None,
    style_codes: list[str] | None = None,
    bg_code: str | None = None,
    stream: object = None,
) -> str:
    """Render text with ANSI escape codes for color, background, and styles.

    Args:
        text: Content to render.
        color_code: Optional ANSI color code string (e.g. '31', '38;2;R;G;B').
        style_codes: Optional list of ANSI style code strings.
        bg_code: Optional ANSI background color code string (e.g. '41', '48;2;R;G;B').
        stream: Optional destination stream for color capability detection.

    Returns:
        str: ANSI formatted string when color is enabled, plain text otherwise.
    """
    text_str = text if type(text) is str else str(text)

    if color_code and not bg_code and (
        not style_codes or (len(style_codes) == 1 and style_codes[0] == "0")
    ):
        if not should_color(stream=stream):
            return text_str
        return f"\033[{color_code}m{text_str}{RESET_CODE}"

    active_styles = (
        [c for c in (style_codes or []) if c != "0"]
        if (color_code or bg_code)
        else (style_codes or [])
    )

    if not color_code and not active_styles and not bg_code:
        return text_str

    if not should_color(stream=stream):
        return text_str

    codes: list[str] = []
    if active_styles:
        codes.extend(active_styles)
    if color_code:
        codes.append(color_code)
    if bg_code:
        codes.append(bg_code)

    return f"\033[{';'.join(codes)}m{text_str}{RESET_CODE}"


def colored(
    text: object,
    color: str | None = None,
    style: str | None = None,
    rgb: tuple[int, int, int] | None = None,
    color256: int | None = None,
    stream: object = None,
    bg: str | None = None,
    bg_rgb: tuple[int, int, int] | None = None,
    bg_color256: int | None = None,
) -> str:
    """Format text with ANSI escape codes for color, bg, and optional style.

    Supports named colors, True Color (RGB), 256-color, and background colors.

    Args:
        text: Any object to be converted to a string and styled.
        color: Name of the foreground color (black, red, green, yellow, etc.).
        style: Optional style (normal, bold, bright, dim, italic, underline, etc.).
        rgb: Optional tuple/list of 3 integers (r, g, b) between 0 and 255.
        color256: Optional integer color code between 0 and 255.
        stream: Optional destination stream for color capability detection.
        bg: Optional name of the background color (black, red, green, etc.).
        bg_rgb: Optional tuple/list of 3 integers (r, g, b) for background True Color.
        bg_color256: Optional integer color code (0-255) for background 256-color.

    Returns:
        str: ANSI formatted string when color is enabled, plain text otherwise.

    Raises:
        ValueError: If invalid color/style or conflicting color options are specified.
        TypeError: If invalid types are supplied for colors, styles, or bg.
    """
    if (
        rgb is None
        and color256 is None
        and bg is None
        and bg_rgb is None
        and bg_color256 is None
        and style is None
        and type(color) is str
    ):
        fast_code = COLORS.get(color)
        if fast_code is not None:
            text_str = text if type(text) is str else str(text)
            if not should_color(stream=stream):
                return text_str
            return f"\033[{fast_code}m{text_str}{RESET_CODE}"

    color_specs = (color is not None) + (rgb is not None) + (color256 is not None)
    bg_specs = (bg is not None) + (bg_rgb is not None) + (bg_color256 is not None)
    if color_specs == 0 and bg_specs == 0:
        raise ValueError(
            "A color must be specified using 'color', 'rgb', 'color256', "
            "'bg', 'bg_rgb', or 'bg_color256'."
        )
    if color_specs > 1:
        raise ValueError(
            "Only one of 'color', 'rgb', or 'color256' may be specified."
        )
    if bg_specs > 1:
        raise ValueError(
            "Only one of 'bg', 'bg_rgb', or 'bg_color256' may be specified."
        )

    color_code = None
    if color is not None:
        if isinstance(color, str) and color.startswith("#"):
            color_code = _validate_rgb(_parse_hex_color(color, label="hex color"))
        else:
            color_code = COLORS[_validate_color_name(color)]
    elif rgb is not None:
        color_code = _validate_rgb(rgb)
    elif color256 is not None:
        color_code = _validate_color256(color256)

    bg_code = None
    if bg is not None:
        if isinstance(bg, str) and bg.startswith("#"):
            bg_code = _validate_bg_rgb(
                _parse_hex_color(bg, label="background hex color")
            )
        else:
            bg_code = BG_COLORS[_validate_bg_name(bg)]
    elif bg_rgb is not None:
        bg_code = _validate_bg_rgb(bg_rgb)
    elif bg_color256 is not None:
        bg_code = _validate_bg_color256(bg_color256)

    if style is not None:
        if isinstance(style, bool) or not isinstance(style, str):
            raise TypeError(
                f"Style must be a string, got {type(style).__name__}."
            )
        style_lower = style.lower()
        if style_lower not in STYLES:
            valid_styles = ", ".join(sorted(STYLES.keys()))
            hint = _suggest_hint(style_lower, STYLES.keys())
            raise ValueError(
                f"Invalid style '{style}'.{hint} Supported styles are: {valid_styles}"
            )
        style_codes = [STYLES[style_lower]]
    else:
        style_codes = ["0"]

    return _render_ansi(
        text,
        color_code=color_code,
        style_codes=style_codes,
        bg_code=bg_code,
        stream=stream,
    )


def styled(
    text: object,
    color: str | None = None,
    style: str | list[str] | tuple[str, ...] | set[str] | None = None,
    rgb: tuple[int, int, int] | None = None,
    color256: int | None = None,
    theme: str | None = None,
    fallback: object = False,
    stream: object = None,
    bg: str | None = None,
    bg_rgb: tuple[int, int, int] | None = None,
    bg_color256: int | None = None,
) -> str:
    """Format text with ANSI escape codes for colors, styles, background, and themes.

    Supports styles, named colors, RGB, 256-color, background, and themes.

    Args:
        text: Any object to be converted to a string and styled.
        color: Optional name of the foreground color (black, red, green, etc.).
        style: Optional style or sequence of styles (bold, italic, underline, etc.).
        rgb: Optional sequence of 3 integers (r, g, b) between 0 and 255.
        color256: Optional integer color code between 0 and 255.
        theme: Optional theme role name (e.g. 'success', 'error', 'warning', 'info').
        fallback: Whether to downgrade True Color/256-color if terminal lacks support.
        stream: Optional destination stream for color capability detection.
        bg: Optional name of the background color (black, red, green, etc.).
        bg_rgb: Optional sequence of 3 integers (r, g, b) for background True Color.
        bg_color256: Optional integer color code (0-255) for background 256-color.

    Returns:
        str: Formatted ANSI string when color is enabled, plain text otherwise.

    Raises:
        ValueError: If conflicting options or invalid color/style values are specified.
        TypeError: If invalid types are supplied.
        KeyError: If an unknown theme role is specified.
    """
    if (
        theme is None
        and fallback is False
        and rgb is None
        and color256 is None
        and bg is None
        and bg_rgb is None
        and bg_color256 is None
    ):
        cc = COLORS.get(color) if type(color) is str else None
        if cc is not None and style is None:
            text_str = text if type(text) is str else str(text)
            if not should_color(stream=stream):
                return text_str
            return f"\033[{cc}m{text_str}{RESET_CODE}"
        sc = STYLES.get(style) if type(style) is str else None
        if cc is not None and sc is not None:
            text_str = text if type(text) is str else str(text)
            if not should_color(stream=stream):
                return text_str
            if sc == "0":
                return f"\033[{cc}m{text_str}{RESET_CODE}"
            return f"\033[{sc};{cc}m{text_str}{RESET_CODE}"
        if color is None and sc is not None:
            text_str = text if type(text) is str else str(text)
            if not should_color(stream=stream):
                return text_str
            return f"\033[{sc}m{text_str}{RESET_CODE}"

    if isinstance(fallback, bool):
        use_fallback = fallback
    elif hasattr(fallback, "write") or hasattr(fallback, "isatty"):
        stream = fallback
        use_fallback = False
    else:
        raise TypeError(
            f"fallback must be a boolean, got {type(fallback).__name__}."
        )

    if theme is not None:
        if isinstance(theme, bool) or not isinstance(theme, str):
            tname = type(theme).__name__
            raise TypeError(f"Theme role must be a string, got {tname}.")
        if any(x is not None for x in (color, rgb, color256, bg, bg_rgb, bg_color256)):
            raise ValueError(
                "Cannot specify 'theme' together with 'color', 'rgb', 'color256', "
                "'bg', 'bg_rgb', or 'bg_color256'."
            )
        from termtint.theme import get_theme

        active_theme = get_theme()
        role_def = active_theme.get_role(theme)

        color_code, bg_code = _resolve_color_and_bg(
            color=role_def.get("color"),  # type: ignore[arg-type]
            rgb=role_def.get("rgb"),  # type: ignore[arg-type]
            color256=role_def.get("color256"),  # type: ignore[arg-type]
            bg=role_def.get("bg"),  # type: ignore[arg-type]
            bg_rgb=role_def.get("bg_rgb"),  # type: ignore[arg-type]
            bg_color256=role_def.get("bg_color256"),  # type: ignore[arg-type]
            fallback=use_fallback,
            stream=stream,
        )

        all_styles: list[object] = []
        if "style" in role_def:
            role_style = role_def["style"]
            if isinstance(role_style, (list, tuple, set)):
                all_styles.extend(role_style)
            else:
                all_styles.append(role_style)
        if style is not None:
            if isinstance(style, (list, tuple, set)):
                all_styles.extend(style)
            else:
                all_styles.append(style)

        style_codes = _normalize_styles(all_styles) if all_styles else []
        return _render_ansi(
            text,
            color_code=color_code,
            style_codes=style_codes,
            bg_code=bg_code,
            stream=stream,
        )

    color_specs = (color is not None) + (rgb is not None) + (color256 is not None)
    if color_specs > 1:
        raise ValueError(
            "Only one of 'color', 'rgb', or 'color256' may be specified."
        )

    bg_specs = (bg is not None) + (bg_rgb is not None) + (bg_color256 is not None)
    if bg_specs > 1:
        raise ValueError(
            "Only one of 'bg', 'bg_rgb', or 'bg_color256' may be specified."
        )

    color_code, bg_code = _resolve_color_and_bg(
        color=color,
        rgb=rgb,
        color256=color256,
        bg=bg,
        bg_rgb=bg_rgb,
        bg_color256=bg_color256,
        fallback=use_fallback,
        stream=stream,
    )

    style_codes = _normalize_styles(style)
    return _render_ansi(
        text,
        color_code=color_code,
        style_codes=style_codes,
        bg_code=bg_code,
        stream=stream,
    )


def enable_color() -> None:
    """Explicitly enable colored output."""
    set_color_state(ColorState.ENABLED)


def disable_color() -> None:
    """Explicitly disable colored output."""
    set_color_state(ColorState.DISABLED)


def is_color_enabled(stream: object = None) -> bool:
    """Check whether colored output is currently enabled.

    Args:
        stream: Optional file stream to inspect for color support.

    Returns:
        bool: True if color output is enabled, False otherwise.
    """
    return should_color(stream=stream)


def reset_color_state() -> None:
    """Reset color detection to automatic terminal capability detection."""
    _reset_state()


def _write_output(output: str, end: str, target: object, flush: bool) -> None:
    """Write ``output + end`` to ``target`` and optionally flush."""
    write = getattr(target, "write")
    write(output + end)
    if flush:
        getattr(target, "flush")()


def _print_color(
    color: str,
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Internal helper to print colored values."""
    target = file if file is not None else sys.stdout
    text = (
        values[0]
        if len(values) == 1 and type(values[0]) is str
        else sep.join(str(v) for v in values)
    )
    output = colored(text, color=color, style=style, bg=bg, stream=target)
    _write_output(output, end, target, flush)


def print_rgb(
    rgb: tuple[int, int, int],
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    bg_rgb: tuple[int, int, int] | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted with 24-bit True Color (RGB).

    Args:
        rgb: Sequence of 3 integers (r, g, b) between 0 and 255.
        *values: Values to be printed.
        style: Optional text style (normal, bold, bright, dim, italic, etc.).
        bg: Optional named background color.
        bg_rgb: Optional sequence of 3 integers (r, g, b) for background True Color.
        sep: String inserted between values, default a space.
        end: String appended after the last value, default a newline.
        file: A file-like object (stream); defaults to sys.stdout.
        flush: Whether to forcibly flush the stream.
    """
    target = file if file is not None else sys.stdout
    text = (
        values[0]
        if len(values) == 1 and type(values[0]) is str
        else sep.join(str(v) for v in values)
    )
    output = colored(text, rgb=rgb, style=style, bg=bg, bg_rgb=bg_rgb, stream=target)
    _write_output(output, end, target, flush)


def print_256(
    color256: int,
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    bg_color256: int | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted with 256-color ANSI code.

    Args:
        color256: Integer color code between 0 and 255.
        *values: Values to be printed.
        style: Optional text style (normal, bold, bright, dim, italic, etc.).
        bg: Optional named background color.
        bg_color256: Optional integer color code between 0 and 255 for background.
        sep: String inserted between values, default a space.
        end: String appended after the last value, default a newline.
        file: A file-like object (stream); defaults to sys.stdout.
        flush: Whether to forcibly flush the stream.
    """
    target = file if file is not None else sys.stdout
    text = (
        values[0]
        if len(values) == 1 and type(values[0]) is str
        else sep.join(str(v) for v in values)
    )
    output = colored(
        text,
        color256=color256,
        style=style,
        bg=bg,
        bg_color256=bg_color256,
        stream=target,
    )
    _write_output(output, end, target, flush)


def print_black(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in black."""
    _print_color(
        "black",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )


def print_red(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in red."""
    _print_color(
        "red",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )


def print_green(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in green."""
    _print_color(
        "green",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )


def print_yellow(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in yellow."""
    _print_color(
        "yellow",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )


def print_blue(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in blue."""
    _print_color(
        "blue",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )


def print_magenta(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in magenta."""
    _print_color(
        "magenta",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )


def print_cyan(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in cyan."""
    _print_color(
        "cyan",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )


def print_white(
    *values: object,
    style: str | None = None,
    bg: str | None = None,
    sep: str = " ",
    end: str = "\n",
    file: object = None,
    flush: bool = False,
) -> None:
    """Print text formatted in white."""
    _print_color(
        "white",
        *values,
        style=style,
        bg=bg,
        sep=sep,
        end=end,
        file=file,
        flush=flush,
    )
