"""Reusable and composable Style object for TermTint."""

import sys

from termtint._detect import should_color, supports_256color, supports_truecolor
from termtint.core import (
    RESET_CODE,
    _normalize_styles,
    _parse_hex_color,
    _render_ansi,
    _resolve_color_and_bg,
    _validate_bg_color256,
    _validate_bg_name,
    _validate_bg_rgb,
    _validate_color256,
    _validate_color_name,
    _validate_rgb,
)


class Style:
    """A reusable, immutable styling configuration for terminal output."""

    __slots__ = (
        "_color",
        "_rgb",
        "_color256",
        "_bg",
        "_bg_rgb",
        "_bg_color256",
        "_styles",
        "_theme",
        "_fallback",
        "_prefix",
    )

    def __init__(
        self,
        color: str | None = None,
        style: str | list[str] | tuple[str, ...] | set[str] | None = None,
        rgb: tuple[int, int, int] | None = None,
        color256: int | None = None,
        theme: str | None = None,
        fallback: bool = False,
        bg: str | None = None,
        bg_rgb: tuple[int, int, int] | None = None,
        bg_color256: int | None = None,
    ) -> None:
        """Initialize a new Style instance.

        Args:
            color: Optional standard named foreground color.
            style: Optional style or sequence of styles.
            rgb: Optional 24-bit True Color tuple (r, g, b).
            color256: Optional 256-color ANSI code (0-255).
            theme: Optional semantic theme role name.
            fallback: Whether to downgrade True Color/256-color if unsupported.
            bg: Optional standard named background color.
            bg_rgb: Optional 24-bit True Color background tuple (r, g, b).
            bg_color256: Optional 256-color ANSI background code (0-255).

        Raises:
            ValueError: If conflicting options or invalid values are specified.
            TypeError: If arguments have invalid types.
        """
        if not isinstance(fallback, bool):
            raise TypeError(
                f"fallback must be a boolean, got {type(fallback).__name__}."
            )
        self._fallback = fallback

        if theme is not None:
            if isinstance(theme, bool) or not isinstance(theme, str):
                tname = type(theme).__name__
                raise TypeError(f"Theme role must be a string, got {tname}.")
            if any(
                x is not None
                for x in (color, rgb, color256, bg, bg_rgb, bg_color256)
            ):
                raise ValueError(
                    "Cannot specify 'theme' together with 'color', 'rgb', "
                    "'color256', 'bg', 'bg_rgb', or 'bg_color256'."
                )
            self._theme: str | None = theme
            self._color: str | None = None
            self._rgb: tuple[int, int, int] | None = None
            self._color256: int | None = None
            self._bg: str | None = None
            self._bg_rgb: tuple[int, int, int] | None = None
            self._bg_color256: int | None = None
        else:
            self._theme = None
            color_specs = sum(x is not None for x in (color, rgb, color256))
            if color_specs > 1:
                raise ValueError(
                    "Only one of 'color', 'rgb', or 'color256' may be specified."
                )

            if color is not None:
                if isinstance(color, str) and color.startswith("#"):
                    self._rgb = _parse_hex_color(color, label="hex color")
                    self._color = None
                    self._color256 = None
                else:
                    self._color = _validate_color_name(color)
                    self._rgb = None
                    self._color256 = None
            elif rgb is not None:
                _validate_rgb(rgb)
                self._rgb = (rgb[0], rgb[1], rgb[2])
                self._color = None
                self._color256 = None
            elif color256 is not None:
                _validate_color256(color256)
                self._color256 = color256
                self._color = None
                self._rgb = None
            else:
                self._color = None
                self._rgb = None
                self._color256 = None

            bg_specs = sum(x is not None for x in (bg, bg_rgb, bg_color256))
            if bg_specs > 1:
                raise ValueError(
                    "Only one of 'bg', 'bg_rgb', or 'bg_color256' may be specified."
                )

            if bg is not None:
                if isinstance(bg, str) and bg.startswith("#"):
                    self._bg_rgb = _parse_hex_color(bg, label="background hex color")
                    self._bg = None
                    self._bg_color256 = None
                else:
                    self._bg = _validate_bg_name(bg)
                    self._bg_rgb = None
                    self._bg_color256 = None
            elif bg_rgb is not None:
                _validate_bg_rgb(bg_rgb)
                self._bg_rgb = (bg_rgb[0], bg_rgb[1], bg_rgb[2])
                self._bg = None
                self._bg_color256 = None
            elif bg_color256 is not None:
                _validate_bg_color256(bg_color256)
                self._bg_color256 = bg_color256
                self._bg = None
                self._bg_rgb = None
            else:
                self._bg = None
                self._bg_rgb = None
                self._bg_color256 = None

        if style is not None:
            _normalize_styles(style)
            raw_items: list[str] = []
            if isinstance(style, str):
                if "," in style:
                    raw_items = [s.strip() for s in style.split(",") if s.strip()]
                else:
                    raw_items = [style.strip()]
            elif isinstance(style, (list, tuple, set)):
                for item in style:
                    if "," in item:
                        raw_items.extend(
                            s.strip() for s in item.split(",") if s.strip()
                        )
                    else:
                        raw_items.append(item.strip())
            self._styles: tuple[str, ...] = tuple(
                dict.fromkeys(item.lower() for item in raw_items)
            )
        else:
            self._styles = ()

        self._prefix: str | None = None
        if self._theme is None and not self._fallback:
            cc, bc = _resolve_color_and_bg(
                color=self._color,
                rgb=self._rgb,
                color256=self._color256,
                bg=self._bg,
                bg_rgb=self._bg_rgb,
                bg_color256=self._bg_color256,
                fallback=False,
                stream=None,
                truecolor_check=supports_truecolor,
                color256_check=supports_256color,
            )
            sc = _normalize_styles(self._styles) if self._styles else []
            if cc and not bc and (not sc or (len(sc) == 1 and sc[0] == "0")):
                self._prefix = f"\033[{cc}m"
            else:
                active = [c for c in sc if c != "0"] if (cc or bc) else sc
                if not cc and not active and not bc:
                    self._prefix = ""
                else:
                    codes: list[str] = []
                    if active:
                        codes.extend(active)
                    if cc:
                        codes.append(cc)
                    if bc:
                        codes.append(bc)
                    self._prefix = f"\033[{';'.join(codes)}m"

    @property
    def color(self) -> str | None:
        """Return the named color if configured."""
        return self._color

    @property
    def rgb(self) -> tuple[int, int, int] | None:
        """Return the RGB tuple if configured."""
        return self._rgb

    @property
    def color256(self) -> int | None:
        """Return the 256-color index if configured."""
        return self._color256

    @property
    def bg(self) -> str | None:
        """Return the named background color if configured."""
        return self._bg

    @property
    def bg_rgb(self) -> tuple[int, int, int] | None:
        """Return the background RGB tuple if configured."""
        return self._bg_rgb

    @property
    def bg_color256(self) -> int | None:
        """Return the 256-color background index if configured."""
        return self._bg_color256

    @property
    def style(self) -> tuple[str, ...]:
        """Return the tuple of configured text styles."""
        return self._styles

    @property
    def theme(self) -> str | None:
        """Return the theme role if configured."""
        return self._theme

    @property
    def fallback(self) -> bool:
        """Return whether smart color fallback is enabled."""
        return self._fallback

    def _clone(
        self,
        color: object = ...,
        style: object = ...,
        rgb: object = ...,
        color256: object = ...,
        theme: object = ...,
        fallback: object = ...,
        bg: object = ...,
        bg_rgb: object = ...,
        bg_color256: object = ...,
    ) -> "Style":
        """Internal helper to create a modified clone."""
        new_color = self._color if color is ... else color
        new_style = self._styles if style is ... else style
        new_rgb = self._rgb if rgb is ... else rgb
        new_color256 = self._color256 if color256 is ... else color256
        new_theme = self._theme if theme is ... else theme
        new_fallback = self._fallback if fallback is ... else fallback
        new_bg = self._bg if bg is ... else bg
        new_bg_rgb = self._bg_rgb if bg_rgb is ... else bg_rgb
        new_bg_color256 = self._bg_color256 if bg_color256 is ... else bg_color256
        return Style(
            color=new_color,  # type: ignore[arg-type]
            style=new_style,  # type: ignore[arg-type]
            rgb=new_rgb,  # type: ignore[arg-type]
            color256=new_color256,  # type: ignore[arg-type]
            theme=new_theme,  # type: ignore[arg-type]
            fallback=new_fallback,  # type: ignore[arg-type]
            bg=new_bg,  # type: ignore[arg-type]
            bg_rgb=new_bg_rgb,  # type: ignore[arg-type]
            bg_color256=new_bg_color256,  # type: ignore[arg-type]
        )

    def bold(self) -> "Style":
        """Return a new Style with 'bold' added."""
        styles = list(self._styles)
        if "bold" not in styles:
            styles.append("bold")
        return self._clone(style=styles)

    def italic(self) -> "Style":
        """Return a new Style with 'italic' added."""
        styles = list(self._styles)
        if "italic" not in styles:
            styles.append("italic")
        return self._clone(style=styles)

    def underline(self) -> "Style":
        """Return a new Style with 'underline' added."""
        styles = list(self._styles)
        if "underline" not in styles:
            styles.append("underline")
        return self._clone(style=styles)

    def reverse(self) -> "Style":
        """Return a new Style with 'reverse' added."""
        styles = list(self._styles)
        if "reverse" not in styles:
            styles.append("reverse")
        return self._clone(style=styles)

    def strikethrough(self) -> "Style":
        """Return a new Style with 'strikethrough' added."""
        styles = list(self._styles)
        if "strikethrough" not in styles:
            styles.append("strikethrough")
        return self._clone(style=styles)

    def dim(self) -> "Style":
        """Return a new Style with 'dim' added."""
        styles = list(self._styles)
        if "dim" not in styles:
            styles.append("dim")
        return self._clone(style=styles)

    def with_color(self, color: str | None) -> "Style":
        """Return a new Style with the specified named color."""
        return self._clone(color=color, rgb=None, color256=None, theme=None)

    def with_rgb(self, rgb: tuple[int, int, int] | None) -> "Style":
        """Return a new Style with the specified RGB tuple."""
        return self._clone(color=None, rgb=rgb, color256=None, theme=None)

    def with_color256(self, color256: int | None) -> "Style":
        """Return a new Style with the specified 256-color index."""
        return self._clone(color=None, rgb=None, color256=color256, theme=None)

    def with_bg(self, bg: str | None) -> "Style":
        """Return a new Style with the specified named background color."""
        return self._clone(bg=bg, bg_rgb=None, bg_color256=None, theme=None)

    def with_bg_rgb(self, bg_rgb: tuple[int, int, int] | None) -> "Style":
        """Return a new Style with the specified background RGB tuple."""
        return self._clone(bg=None, bg_rgb=bg_rgb, bg_color256=None, theme=None)

    def with_bg_color256(self, bg_color256: int | None) -> "Style":
        """Return a new Style with the specified 256-color background index."""
        return self._clone(bg=None, bg_rgb=None, bg_color256=bg_color256, theme=None)

    def with_style(
        self, style: str | list[str] | tuple[str, ...] | set[str] | None
    ) -> "Style":
        """Return a new Style with the specified styles."""
        return self._clone(style=style)

    def with_theme(self, theme: str | None) -> "Style":
        """Return a new Style with the specified theme role."""
        return self._clone(
            color=None,
            rgb=None,
            color256=None,
            bg=None,
            bg_rgb=None,
            bg_color256=None,
            theme=theme,
        )

    def with_fallback(self, fallback: bool) -> "Style":
        """Return a new Style with the specified fallback behavior."""
        return self._clone(fallback=fallback)

    def to_dict(self) -> dict[str, object]:
        """Convert style attributes to a role definition dictionary."""
        d: dict[str, object] = {}
        if self._color is not None:
            d["color"] = self._color
        elif self._rgb is not None:
            d["rgb"] = self._rgb
        elif self._color256 is not None:
            d["color256"] = self._color256

        if self._bg is not None:
            d["bg"] = self._bg
        elif self._bg_rgb is not None:
            d["bg_rgb"] = self._bg_rgb
        elif self._bg_color256 is not None:
            d["bg_color256"] = self._bg_color256

        if self._styles:
            d["style"] = list(self._styles)
        return d

    @classmethod
    def from_role(
        cls, role: str, theme: object = None
    ) -> "Style":
        """Create a Style instance from a registered theme role.

        Args:
            role: Name of the semantic role.
            theme: Optional Theme instance (defaults to active global theme).

        Returns:
            Style: Reusable Style matching the theme role.
        """
        from termtint.theme import Theme, get_theme

        if theme is None:
            theme = get_theme()
        elif not isinstance(theme, Theme):
            tname = type(theme).__name__
            raise TypeError(f"theme must be a Theme instance, got {tname}.")
        result: Style = theme.get_style(role)
        return result

    def apply(self, text: object, stream: object = None) -> str:
        """Apply this style to text, returning an ANSI string or plain text.

        Args:
            text: Any content to convert to string and style.
            stream: Optional destination stream for color capability detection.

        Returns:
            str: Styled ANSI string if color is enabled, plain text otherwise.
        """
        prefix = self._prefix
        if prefix is not None:
            text_str = text if type(text) is str else str(text)
            if not prefix or not should_color(stream=stream):
                return text_str
            return f"{prefix}{text_str}{RESET_CODE}"

        if self._theme is not None:
            from termtint.theme import get_theme

            active_theme = get_theme()
            role_def = active_theme.get_role(self._theme)

            color_code, bg_code = _resolve_color_and_bg(
                color=role_def.get("color"),  # type: ignore[arg-type]
                rgb=role_def.get("rgb"),  # type: ignore[arg-type]
                color256=role_def.get("color256"),  # type: ignore[arg-type]
                bg=role_def.get("bg"),  # type: ignore[arg-type]
                bg_rgb=role_def.get("bg_rgb"),  # type: ignore[arg-type]
                bg_color256=role_def.get("bg_color256"),  # type: ignore[arg-type]
                fallback=self._fallback,
                stream=stream,
                truecolor_check=supports_truecolor,
                color256_check=supports_256color,
            )

            all_styles: list[object] = []
            if "style" in role_def:
                rs = role_def["style"]
                if isinstance(rs, (list, tuple, set)):
                    all_styles.extend(rs)
                else:
                    all_styles.append(rs)
            all_styles.extend(self._styles)
            style_codes = _normalize_styles(all_styles) if all_styles else []
            return _render_ansi(
                text,
                color_code=color_code,
                style_codes=style_codes,
                bg_code=bg_code,
                stream=stream,
            )

        color_code, bg_code = _resolve_color_and_bg(
            color=self._color,
            rgb=self._rgb,
            color256=self._color256,
            bg=self._bg,
            bg_rgb=self._bg_rgb,
            bg_color256=self._bg_color256,
            fallback=self._fallback,
            stream=stream,
            truecolor_check=supports_truecolor,
            color256_check=supports_256color,
        )

        style_codes = _normalize_styles(self._styles) if self._styles else []
        return _render_ansi(
            text,
            color_code=color_code,
            style_codes=style_codes,
            bg_code=bg_code,
            stream=stream,
        )

    def print(
        self,
        *values: object,
        sep: str = " ",
        end: str = "\n",
        file: object = None,
        flush: bool = False,
    ) -> None:
        """Print styled values directly to a stream.

        Args:
            *values: Objects to format and print.
            sep: Separator between values (default: single space).
            end: Trailing string (default: newline).
            file: Destination stream (default: sys.stdout).
            flush: Whether to forcibly flush the stream.
        """
        target_file = file if file is not None else sys.stdout
        write = getattr(target_file, "write")
        if not values:
            write(end)
        else:
            formatted = [self.apply(v, stream=target_file) for v in values]
            write(sep.join(formatted) + end)
        if flush:
            getattr(target_file, "flush")()

    def __call__(self, text: object, stream: object = None) -> str:
        """Allow calling the Style instance directly like a function."""
        return self.apply(text, stream=stream)

    def __add__(self, other: object) -> "Style":
        """Combine two styles together into a new Style instance."""
        if not isinstance(other, Style):
            return NotImplemented

        styles_combined = list(self._styles)
        for s in other._styles:
            if s not in styles_combined:
                styles_combined.append(s)

        if other._theme is not None:
            color = None
            rgb = None
            color256 = None
            bg = None
            bg_rgb = None
            bg_color256 = None
            theme = other._theme
        elif (
            other._color is not None
            or other._rgb is not None
            or other._color256 is not None
            or other._bg is not None
            or other._bg_rgb is not None
            or other._bg_color256 is not None
        ):
            theme = None
            if other._color is not None:
                color = other._color
                rgb = None
                color256 = None
            elif other._rgb is not None:
                color = None
                rgb = other._rgb
                color256 = None
            elif other._color256 is not None:
                color = None
                rgb = None
                color256 = other._color256
            else:
                color = self._color
                rgb = self._rgb
                color256 = self._color256

            if other._bg is not None:
                bg = other._bg
                bg_rgb = None
                bg_color256 = None
            elif other._bg_rgb is not None:
                bg = None
                bg_rgb = other._bg_rgb
                bg_color256 = None
            elif other._bg_color256 is not None:
                bg = None
                bg_rgb = None
                bg_color256 = other._bg_color256
            else:
                bg = self._bg
                bg_rgb = self._bg_rgb
                bg_color256 = self._bg_color256
        else:
            theme = self._theme
            color = self._color
            rgb = self._rgb
            color256 = self._color256
            bg = self._bg
            bg_rgb = self._bg_rgb
            bg_color256 = self._bg_color256

        fallback = self._fallback or other._fallback

        return Style(
            color=color,
            style=styles_combined,
            rgb=rgb,
            color256=color256,
            theme=theme,
            fallback=fallback,
            bg=bg,
            bg_rgb=bg_rgb,
            bg_color256=bg_color256,
        )

    def __repr__(self) -> str:
        parts = []
        if self._color:
            parts.append(f"color={self._color!r}")
        if self._rgb:
            parts.append(f"rgb={self._rgb!r}")
        if self._color256 is not None:
            parts.append(f"color256={self._color256!r}")
        if self._bg:
            parts.append(f"bg={self._bg!r}")
        if self._bg_rgb:
            parts.append(f"bg_rgb={self._bg_rgb!r}")
        if self._bg_color256 is not None:
            parts.append(f"bg_color256={self._bg_color256!r}")
        if self._styles:
            parts.append(f"style={list(self._styles)!r}")
        if self._theme:
            parts.append(f"theme={self._theme!r}")
        if self._fallback:
            parts.append("fallback=True")
        return f"Style({', '.join(parts)})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Style):
            return False
        return (
            self._color == other._color
            and self._rgb == other._rgb
            and self._color256 == other._color256
            and self._bg == other._bg
            and self._bg_rgb == other._bg_rgb
            and self._bg_color256 == other._bg_color256
            and self._theme == other._theme
            and self._styles == other._styles
            and self._fallback == other._fallback
        )

    def __hash__(self) -> int:
        return hash(
            (
                self._color,
                self._rgb,
                self._color256,
                self._bg,
                self._bg_rgb,
                self._bg_color256,
                self._theme,
                self._styles,
                self._fallback,
            )
        )
