"""Optional WCAG-aware semantic theme generator (lazy import).

Example:
    >>> from termtint.themegen import generate_theme
    >>> t = generate_theme("#3366cc", background="dark")
    >>> "brand" in t and "success" in t
    True
"""

import colorsys
from typing import Literal

from termtint.core import _parse_hex_color, _validate_rgb_values
from termtint.theme import Theme

_DARK_BG = (18, 18, 18)
_LIGHT_BG = (255, 255, 255)


def _channel_luminance(value: int) -> float:
    c = value / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return (
        0.2126 * _channel_luminance(r)
        + 0.7152 * _channel_luminance(g)
        + 0.0722 * _channel_luminance(b)
    )


def contrast_ratio(
    fg_rgb: tuple[int, int, int], bg_rgb: tuple[int, int, int]
) -> float:
    """Compute the WCAG 2.1 contrast ratio (1.0–21.0) between two RGB tuples.

    Example:
        >>> round(contrast_ratio((255, 255, 255), (0, 0, 0)), 1)
        21.0
    """
    fg = _validate_rgb_values(fg_rgb, label="Foreground RGB")
    bg = _validate_rgb_values(bg_rgb, label="Background RGB")
    l1 = _relative_luminance(fg)
    l2 = _relative_luminance(bg)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def _hls_to_rgb(h: float, lum: float, s: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, lum)), s)
    return (round(r * 255), round(g * 255), round(b * 255))


def adjust_for_contrast(
    rgb: tuple[int, int, int],
    bg_rgb: tuple[int, int, int],
    min_ratio: float = 4.5,
) -> tuple[int, int, int]:
    """Adjust ``rgb`` lightness until WCAG contrast vs ``bg_rgb`` >= ``min_ratio``.

    Example:
        >>> fg = adjust_for_contrast((40, 40, 40), (18, 18, 18), 4.5)
        >>> contrast_ratio(fg, (18, 18, 18)) >= 4.5
        True
    """
    fg = _validate_rgb_values(rgb, label="RGB")
    bg = _validate_rgb_values(bg_rgb, label="Background RGB")
    if min_ratio < 1.0 or min_ratio > 21.0:
        raise ValueError(f"min_ratio must be between 1.0 and 21.0, got {min_ratio}.")
    if contrast_ratio(fg, bg) >= min_ratio:
        return fg

    h, lum, s = colorsys.rgb_to_hls(fg[0] / 255.0, fg[1] / 255.0, fg[2] / 255.0)
    bg_lum = _relative_luminance(bg)
    step = 0.02 if bg_lum < 0.5 else -0.02
    candidate = fg
    for _ in range(60):
        lum = max(0.0, min(1.0, lum + step))
        candidate = _hls_to_rgb(h, lum, s)
        if contrast_ratio(candidate, bg) >= min_ratio:
            return candidate
        if lum in (0.0, 1.0):
            break
    return candidate


def _coerce_base_rgb(base_color: str | tuple[int, int, int]) -> tuple[int, int, int]:
    if isinstance(base_color, str):
        return _parse_hex_color(base_color, label="base hex color")
    return _validate_rgb_values(base_color, label="Base RGB")


def generate_theme(
    base_color: str | tuple[int, int, int],
    background: Literal["dark", "light"] = "dark",
    min_ratio: float = 4.5,
) -> Theme:
    """Generate a WCAG-checked semantic :class:`Theme` from one base color.

    Produces roles: ``brand``, ``success``, ``error``, ``warning``, ``info``,
    and ``muted``.

    Example:
        >>> theme = generate_theme("#3366cc", background="dark")
        >>> "error" in theme
        True
    """
    if background == "dark":
        bg_rgb = _DARK_BG
    elif background == "light":
        bg_rgb = _LIGHT_BG
    else:
        raise ValueError(
            f"background must be 'dark' or 'light', got {background!r}."
        )

    r, g, b = _coerce_base_rgb(base_color)
    h, lum, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    sat = max(0.55, s)
    base_lum = max(0.4, min(0.75, lum))

    raw_roles: dict[str, tuple[tuple[int, int, int], str | None]] = {
        "brand": (_hls_to_rgb(h, base_lum, sat), "bold"),
        "success": (_hls_to_rgb(135 / 360, base_lum, 0.60), "bold"),
        "error": (_hls_to_rgb(0 / 360, base_lum, 0.72), "bold"),
        "warning": (_hls_to_rgb(42 / 360, base_lum, 0.80), None),
        "info": (_hls_to_rgb(195 / 360, base_lum, 0.68), "italic"),
        "muted": (_hls_to_rgb(h, 0.55 if background == "dark" else 0.42, 0.12), "dim"),
    }

    roles: dict[str, dict[str, object]] = {}
    for role_name, (rgb, style) in raw_roles.items():
        checked = adjust_for_contrast(rgb, bg_rgb, min_ratio=min_ratio)
        entry: dict[str, object] = {"rgb": checked}
        if style is not None:
            entry["style"] = style
        roles[role_name] = entry
    return Theme(roles)
