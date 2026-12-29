# TermTint

> A lightweight, zero-dependency Python library for simple colored and styled terminal output.

[![CI](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/ci.yml/badge.svg)](https://github.com/hasheramin5-cyber/TermTint/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/termtint.svg)](https://pypi.org/project/termtint/)
[![Python Versions](https://img.shields.io/pypi/pyversions/termtint.svg)](https://pypi.org/project/termtint/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

<p align="center">
  <img src="https://raw.githubusercontent.com/hasheramin5-cyber/TermTint/main/docs/gallery/termtint_pro_01_overview.png" alt="TermTint gallery overview" width="720">
</p>

## Why TermTint?

Normally, Python prints unstyled plain text in your terminal:

```python
print("Success!")
```

If you want colored output, writing raw ANSI escape sequences manually can quickly make your code hard to read:

```python
print("\033[32mSuccess!\033[0m")
```

**TermTint** solves this by providing a clean, simple, zero-dependency interface for colored and styled terminal text without the overhead of heavy CLI frameworks:

```python
from termtint import colored, styled

print(colored("Success!", "green"))
print(styled("Alert!", color="red", style=["bold", "underline"]))
print(styled("Deployed", theme="success"))
```

---

## Features

- **Zero Runtime Dependencies**: Uses only the Python standard library.
- **Background Color Support**: Full support for named background colors (`bg="blue"`), 24-bit True Color (`bg_rgb=(r, g, b)`), and 256-color ANSI backgrounds (`bg_color256=n`) across `colored()`, `styled()`, `Style`, `Theme`, and `print_*` functions.
- **ANSI Utility Functions**: `strip_ansi()` to remove ANSI escape sequences and `visible_len()` to measure visible terminal string width ignoring ANSI formatting.
- **Reusable `Style` Objects**: First-class, immutable styling objects with composable chaining (`.bold()`, `.italic()`, `.with_bg()`, etc.), operator composition (`+`), and direct application (`style("text")`).
- **Smart Capability Detection**: Query terminal color tier directly (`supports_color()`, `supports_256color()`, `supports_truecolor()`).
- **Intelligent Color Fallback**: Automatic graceful color degradation (True Color -> 256-color -> ANSI 16-color) for both foreground and background colors when running in limited terminals.
- **Fluent Styling (`styled`)**: Flexible formatting with single or multiple styles (`["bold", "underline"]`).
- **Semantic Themes (`Theme`)**: Role-based theming (`"success"`, `"error"`, `"warning"`, `"info"`, `"muted"`), full `Style` integration, and custom application themes.
- **Named, RGB & 256 Colors**: 8 standard colors, 24-bit True Color (`rgb=(r, g, b)`), and 256-color ANSI (`color256=n`).
- **8 Text Styles**: `normal`, `bold`, `bright`, `dim`, `italic`, `underline`, `reverse`, and `strikethrough`.
- **Modern Windows Support**: Native Virtual Terminal support on Windows 10/11.
- **NO_COLOR & FORCE_COLOR Compliant**: TermTint respects `NO_COLOR` and `FORCE_COLOR` standards in automatic mode.
- **Redirect & Stream Aware**: TermTint automatically avoids adding ANSI escape sequences when output is redirected to a file or pipe.
- **Convenience Helpers**: Direct `print_green()`, `print_rgb()`, `print_256()`, and other function helpers.
- **Ultra-Lightweight**: Minimal runtime overhead and clean, typed architecture.

---

## Installation

Install TermTint via PyPI using `pip`:

```bash
pip install termtint
```

---

## Quick Start

```python
from termtint import (
    Style,
    Theme,
    colored,
    styled,
    strip_ansi,
    visible_len,
    supports_truecolor,
    supports_256color,
    print_green,
    print_red,
    print_rgb,
    print_256,
)

# 1. Reusable Style objects with Background Colors (v0.5.0)
header_style = Style("cyan", bg="blue", style="bold").underline()
alert_style = Style("white", bg="red", style="bold")
badge_style = Style("black", bg_color256=198, style="bold")

print(header_style("=== Dashboard ==="))
print(alert_style("Critical fault detected!"))
badge_style.print("NEW")

# Style composition, background chaining, and smart fallback
composed = header_style + Style(style="italic")
truecolor_style = Style(rgb=(255, 255, 255), bg_rgb=(255, 120, 0), fallback=True)
truecolor_style.print("White on orange text that degrades gracefully on 16/256 color terminals")

# 2. Terminal capability detection
if supports_truecolor():
    print("Full 24-bit True Color supported!")
elif supports_256color():
    print("256-color ANSI supported!")

# 3. Fluent styling with styled() and Background Colors
print(styled("Header", style="bold"))
print(styled("Warning!", color="black", bg="yellow", style="bold"))
print(styled("Accent", rgb=(255, 255, 255), bg_rgb=(255, 128, 0), style="italic", fallback=True))
print(styled("Badge", color256=15, bg_color256=198, style=["bold"]))
print(styled("Alert", color="white", bg="red", style=("bold", "underline")))
print(styled("Success", theme="success"))

# 4. Classic colored() API with backgrounds
print(colored("Operation succeeded", "green", bg="black"))
print(colored("Custom coral tag", rgb=(255, 255, 255), bg_rgb=(255, 127, 80)))
print(colored("Vibrant banner", color256=0, bg_color256=208))

# 5. ANSI Utility Functions (v0.5.0)
styled_banner = styled("  STATUS: ACTIVE  ", color="white", bg="green", style="bold")
print(f"Formatted length: {len(styled_banner)}")       # includes ANSI escapes (e.g., 34)
print(f"Visible terminal width: {visible_len(styled_banner)}")  # 18 characters
clean_log = strip_ansi(styled_banner)                  # "  STATUS: ACTIVE  "

# 6. Role-based Theme API with Background Support
custom_theme = Theme({
    "success": Style("white", bg="green", style="bold"),
    "brand": {"color": "white", "bg_rgb": (0, 122, 255), "style": "bold"},
    "notice": Style(color256=0, bg_color256=214, style="italic"),
})
custom_theme.print("System online", "brand")
custom_theme.print("Backup complete", "success")

# 7. Convenience print functions with background colors
print_green("System online", bg="black")
print_red("Fatal crash occurred!", bg="white", style="bold")
print_rgb((255, 255, 255), "Warning: battery at 15%", bg_rgb=(255, 165, 0))
print_256(15, "Critical temperature threshold exceeded", bg_color256=196)
```

---

## Gallery

| Dashboard | Log viewer |
| :--: | :--: |
| ![Dashboard](https://raw.githubusercontent.com/hasheramin5-cyber/TermTint/main/docs/gallery/termtint_pro_14_dashboard.png) | ![Log viewer](https://raw.githubusercontent.com/hasheramin5-cyber/TermTint/main/docs/gallery/termtint_pro_11_log-viewer.png) |
| **True Color gradients** | **Tokyo Night palette** |
| ![True Color](https://raw.githubusercontent.com/hasheramin5-cyber/TermTint/main/docs/gallery/termtint_pro_19_true-color-gradients.png) | ![Tokyo Night](https://raw.githubusercontent.com/hasheramin5-cyber/TermTint/main/docs/gallery/termtint_pro_26_palette-tokyo-night.png) |

All screenshots are built with TermTint's own primitives and `visible_len()`.
See the [full gallery](https://github.com/hasheramin5-cyber/TermTint/blob/main/docs/gallery/gallery.md).

---

## Contributors

Thanks to everyone who has contributed to TermTint.

<a href="https://github.com/hasheramin5-cyber/TermTint/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=hasheramin5-cyber/TermTint&max=100&columns=12" alt="TermTint contributors" />
</a>

---

## Reusable Styles with `Style`

Introduced in **v0.4.0**, the `Style` class represents an immutable styling definition that can be stored, composed, and reused across your entire application.

### Creating and Applying Styles

```python
from termtint import Style

# Create reusable styles
success_style = Style("green", style="bold")
alert_style = Style("red", style=["bold", "underline"])
badge_style = Style(color256=198, style="reverse")

# Apply to text by calling the instance or using .apply()
msg = success_style("Operation successful")
header = alert_style.apply("CRITICAL SYSTEM ALERT")

# Print directly with standard print options
success_style.print("All systems operational", "Ready for deployment", sep=" | ")
```

### Composable Chaining and Operators

`Style` objects are immutable. Modifying methods return brand-new `Style` instances:

```python
base = Style("cyan")
bold_header = base.bold().underline()
italic_note = base.italic()

# Combine two styles using the + operator
warning_style = Style("yellow")
badge_style = Style(style="reverse")
full_badge = warning_style + badge_style  # yellow + reverse
```

Available chaining methods:
- `.bold()`: Adds bold/bright styling
- `.italic()`: Adds italic styling
- `.underline()`: Adds underline styling
- `.reverse()`: Adds reverse/inverted styling
- `.strikethrough()`: Adds strikethrough styling
- `.dim()`: Adds dim/faint styling
- `.with_color(color)`: Sets foreground color name
- `.with_rgb(rgb)`: Sets 24-bit True Color tuple
- `.with_color256(code)`: Sets 256-color ANSI index
- `.with_bg(bg)`: Sets background color name
- `.with_bg_rgb(rgb)`: Sets 24-bit True Color background tuple
- `.with_bg_color256(code)`: Sets 256-color ANSI background index
- `.with_style(style)`: Sets or overrides styles
- `.with_theme(role)`: Sets semantic theme role
- `.with_fallback(fallback)`: Sets fallback degradation flag

---

## Terminal Capability Detection

TermTint exposes lightweight, stream-aware inspection functions to determine the color capabilities of the destination terminal:

```python
from termtint import supports_color, supports_256color, supports_truecolor
import sys

# Check current standard output terminal capabilities
if supports_truecolor():
    print("Full 24-bit True Color supported!")
elif supports_256color():
    print("256-color ANSI supported!")
elif supports_color():
    print("Standard 8/16-color ANSI supported!")
else:
    print("Plain text terminal / output redirected.")

# Check destination stream specifically
supports_color(sys.stderr)
supports_truecolor(sys.stderr)
```

TermTint automatically factors in:
- Standard TTY stream status (`isatty()`)
- `NO_COLOR` standard (disables color when present)
- `FORCE_COLOR` specification (`1` for basic color, `2` for 256-color, `3` for true color)
- `COLORTERM` environment (`truecolor`, `24bit`)
- Known modern terminal emulators (`xterm-256color`, `alacritty`, `kitty`, `wezterm`, etc.)
- Windows 10/11 Virtual Terminal processing

---

## Smart Color Fallback

When using 24-bit True Color or 256-color ANSI, you can enable automatic fallback degradation by passing `fallback=True` to `styled()` or `Style`:

```python
from termtint import Style, styled

# True Color that automatically degrades if running in a 256 or 16-color terminal
sunset_style = Style(rgb=(255, 100, 50), fallback=True)
sunset_style.print("Graceful color degradation in action")

# Direct styled() usage with fallback
print(styled("Auto-adapting accent", rgb=(0, 122, 255), fallback=True))
```

- If True Color is unsupported but 256-color is supported, RGB is converted to the nearest ANSI 256-color index via Euclidean RGB distance.
- If 256-color is unsupported but basic color is supported, RGB or 256-color is converted to the nearest standard ANSI 16-color.
- If colors are disabled or redirected to a non-TTY, clean plain text is returned.

---

## Fluent Styling with `styled()`

The `styled()` function provides a unified entry point for all formatting:

```python
from termtint import styled

# Single or multiple styles
styled("Single style", style="bold")
styled("Multiple styles list", color="cyan", style=["bold", "underline"])
styled("Multiple styles tuple", color="red", style=("bold", "reverse"))
styled("Comma-separated string", color="green", style="bold, italic")

# Fallback with no styling returns plain text
styled("Plain text")  # -> "Plain text"
```

---

## Theme System

TermTint includes role-based theming so you can style messages by purpose rather than hardcoded colors.

### Built-in Roles

Use `styled(..., theme="role")` to tap into the active theme:

```python
from termtint import styled

print(styled("Task completed successfully", theme="success"))  # green + bold
print(styled("Database error", theme="error"))                # red + bold
print(styled("Low disk space", theme="warning"))              # yellow
print(styled("Info", theme="info"))                         # cyan + italic
print(styled("2026-09-14 12:00:00", theme="muted"))           # dim
```

### Custom Themes and Extension

```python
from termtint import Theme, set_theme, reset_theme

app_theme = Theme({
    "success": {"color": "green", "style": "bold"},
    "danger": {"color": "red", "style": ["bold", "underline"]},
    "brand": {"rgb": (120, 80, 255), "style": "bold"},
})

# Print directly with the theme
app_theme.print("Application ready", "brand")

# Extend without mutating the original
extended = app_theme.extend(
    accent={"color256": 208, "style": "italic"}
)

# Or set globally
set_theme(app_theme)
print(styled("App startup", theme="brand"))
reset_theme()  # Restore default theme
```

---

## Supported Colors

### 1. Named Terminal Colors

TermTint supports 8 standard terminal foreground colors:

| Color | Value | Code Example |
| :--- | :--- | :--- |
| `black` | Black | `colored("text", "black")` |
| `red` | Red | `colored("text", "red")` |
| `green` | Green | `colored("text", "green")` |
| `yellow` | Yellow | `colored("text", "yellow")` |
| `blue` | Blue | `colored("text", "blue")` |
| `magenta` | Magenta | `colored("text", "magenta")` |
| `cyan` | Cyan | `colored("text", "cyan")` |
| `white` | White | `colored("text", "white")` |

Invalid color names raise a `ValueError` with a `"Did you mean '...'?"` suggestion and the list of valid options.

Bright variants (`bright_black`, `bright_red`, `bright_green`, `bright_yellow`, `bright_blue`, `bright_magenta`, `bright_cyan`, `bright_white`) are also supported for both foreground (ANSI 90–97) and background `bg=` (ANSI 100–107).

Hex strings (`"#rgb"` and `"#rrggbb"`) are accepted in `color=` and `bg=` and routed through the RGB path so `fallback=True` works automatically:

```python
print(colored("Bright cyan", "bright_cyan"))
print(styled("Hex accent", color="#ff8800", bg="#112233", fallback=True))
```

### 2. RGB / True Color (24-bit)

Pass an `(r, g, b)` tuple with values from 0 to 255 to `rgb=`:

```python
print(colored("Custom purple", rgb=(138, 43, 226)))
print(styled("Sunset orange", rgb=(255, 69, 0), style="bold"))
```

### 3. 256-Color ANSI

Pass an integer color index (0 to 255) to `color256=`:

```python
print(colored("Bright red", color256=196))
print(styled("Electric blue", color256=33, style="underline"))
```

> [!NOTE]
> Foreground options (`color`, `rgb`, `color256`) are mutually exclusive.
> Background options (`bg`, `bg_rgb`, `bg_color256`) are likewise mutually exclusive.
> You can freely combine any foreground color option with any background color option!

### 4. Background Colors (v0.5.0)

TermTint supports full background styling via `bg`, `bg_rgb`, and `bg_color256`:

- **Named Background**: `bg="blue"` (options: `"black"`, `"red"`, `"green"`, `"yellow"`, `"blue"`, `"magenta"`, `"cyan"`, `"white"`)
- **True Color Background**: `bg_rgb=(255, 128, 0)`
- **256-Color Background**: `bg_color256=236`

```python
# Named background
print(colored("White on blue", "white", bg="blue"))
print(styled("Alert", color="black", bg="yellow", style="bold"))

# True Color (24-bit) background with fallback
print(styled("Header", color="white", bg_rgb=(30, 60, 120), fallback=True))

# 256-color background
print(styled("Code snippet", color256=255, bg_color256=236))
```

---

## ANSI Utilities (v0.5.0)

TermTint includes zero-dependency utility functions to handle ANSI-formatted strings cleanly:

### `strip_ansi(text)`
Strips all ANSI SGR formatting and OSC hyperlink escape codes from a string, returning pristine clean text. Ideal for logging, writing to plain files, or unit test assertions:

```python
from termtint import styled, strip_ansi

badge = styled("  READY  ", color="green", bg="black", style="bold")
clean = strip_ansi(badge)  # "  READY  "
```

### `visible_len(text)`
Calculates the estimated visible terminal column width of a string by stripping ANSI escape sequences and accounting for wide East Asian characters (width 2) and zero-width combining/control characters (width 0) via `unicodedata`. Essential for building aligned tables, CLI columns, and terminal borders:

> [!NOTE]
> Terminal rendering of complex grapheme clusters (such as ZWJ emoji sequences or regional indicator flags) varies across terminal emulators and fonts; `visible_len()` measures width per Unicode code point.

```python
from termtint import styled, visible_len

styled_text = styled("Hello, World!", color="cyan", style="bold")
raw_len = len(styled_text)          # 26 (including ANSI escape bytes)
col_width = visible_len(styled_text) # 13 (actual displayed characters)

# Perfect column padding:
pad = 20 - visible_len(styled_text)
print(styled_text + " " * pad + "| Next Column")
```

---

## Supported Styles

TermTint supports 8 standard text styles:

| Style | Description | Code Example |
| :--- | :--- | :--- |
| `normal` | Default normal weight | `styled("text", style="normal")` |
| `bold` | Bold weight (ANSI 1) | `styled("text", style="bold")` |
| `bright` | Bright / bold weight (ANSI 1) | `styled("text", style="bright")` |
| `dim` | Faded / lower intensity (ANSI 2) | `styled("text", style="dim")` |
| `italic` | Italic text (ANSI 3) | `styled("text", style="italic")` |
| `underline` | Underlined text (ANSI 4) | `styled("text", style="underline")` |
| `reverse` | Inverted foreground/background (ANSI 7) | `styled("text", style="reverse")` |
| `strikethrough` | Strikethrough text (ANSI 9) | `styled("text", style="strikethrough")` |

`bold` and `bright` map to the same ANSI escape code (1). All styles combine seamlessly with named colors, RGB, 256-color output, and themes.

---

## Convenience Print Functions

In addition to `colored()` and `styled()`, TermTint provides direct print functions:

```python
from termtint import (
    print_black,
    print_red,
    print_green,
    print_yellow,
    print_blue,
    print_magenta,
    print_cyan,
    print_white,
    print_rgb,
    print_256,
)

print_green("Success message")
print_red("Error message", style="bold")
print_yellow("Warning message", style="underline")
print_rgb((100, 200, 255), "Custom RGB notice")
print_256(214, "256-color amber alert")
```

All convenience functions support standard Python `print()` keyword arguments: `sep`, `end`, `file`, and `flush`.

---

## Enabling & Disabling Colors

By default, TermTint uses automatic terminal detection. You can explicitly force or disable colors programmatically:

```python
from termtint import enable_color, disable_color, reset_color_state, styled

# Force colors ON (e.g. CLI --color=always flag)
enable_color()
print(styled("Always colored", color="cyan"))

# Force colors OFF (e.g. CLI --no-color flag)
disable_color()
print(styled("Plain text only", color="cyan"))  # Output: "Plain text only"

# Reset back to automatic detection
reset_color_state()
```

---

## Automatic Terminal & Stream Detection

TermTint automatically detects terminal capabilities using a multi-step check:

1. **Explicit Toggle**: Respects programmatic `enable_color()` or `disable_color()`.
2. **`NO_COLOR` Variable**: TermTint respects `NO_COLOR` in automatic mode ([no-color.org](https://no-color.org)); any non-empty value disables color.
3. **`FORCE_COLOR` / `CLICOLOR_FORCE` Variables**: In automatic mode (unless `NO_COLOR` is set), `FORCE_COLOR` values `1`, `2`, `3`, `true`, or `TRUE` force color on (`2`/`3` also signal 256-color; `3` signals True Color). `CLICOLOR_FORCE` values `1`, `true`, or `TRUE` also force color on.
4. **Destination Stream & TTY Check**: If output is redirected (e.g. `python script.py > output.txt`) or a file-like stream is supplied (`file=f`), ANSI escape sequences are avoided automatically.
5. **Dumb Terminal Check**: If `TERM=dumb`, colors are disabled.

---

## Windows Support

On Windows 10 and 11, TermTint automatically enables Virtual Terminal (VT) processing using standard-library `ctypes` bindings to the Win32 Console API. If VT mode cannot be enabled, TermTint safely falls back to plain text without crashing.

---

## Colorama Comparison

TermTint is a focused, lightweight alternative for developers who primarily need simple colored terminal output:

| Feature / Goal | TermTint | Colorama |
| :--- | :--- | :--- |
| **Runtime Dependencies** | **Zero (Standard Library)** | External package |
| **Primary Goal** | Lightweight colored & styled output | Legacy ANSI translation |
| **API Style** | Clean functional API (`colored`, `styled`, `Theme`) | Module constants & stream wrappers |
| **`stdout` Patching** | Avoided (pure string format) | Global stream wrapping option |
| **Theme System** | Built-in role-based themes | Not supported |
| **Multiple Styles** | Supported natively | Manual constant concatenation |
| **Modern Windows 10/11** | Native VT API | Supported |
| **`NO_COLOR` Standard** | Supported in auto mode | Not native |

See [Migrating from Colorama to TermTint](docs/colorama_migration.md) for a side-by-side migration guide.

---

## Limitations

TermTint keeps its core intentionally small and focused on colored and styled text. Optional lazy-imported modules cover ANSI tokenization/wrapping (`termtint.ansi`), stream wrapping (`termtint.stream`), TTY-safe cursor control (`termtint.cursor`), and minimal progress bars/spinners (`termtint.progress`). It is **not** a full terminal UI framework:
- No full-screen TUI widgets or layout engines
- No table formatters
- No markdown rendering or syntax highlighting

If you require full TUI widgets or complex terminal graphics, consider tools like `Rich` or `Textual`.

---

## Stability & v1.0.0

TermTint **v1.0.0** is released and stable. Key guarantees include:

- **API Stability & Backward Compatibility**: The public API (`colored`, `styled`, `Style`, `Theme`, capability detection, print helpers, and ANSI utilities) follows Semantic Versioning.
- **Reliability & Cross-Platform Compatibility**: `NO_COLOR` / `FORCE_COLOR` / `CLICOLOR_FORCE` precedence, stream-redirection handling, Windows Virtual Terminal support, and Unicode display-width estimation are covered by regression tests.
- **Lightweight, Zero-Dependency Design**: Strictly standard-library-only with minimal runtime overhead.

---

## Development

Set up TermTint locally:

```bash
git clone https://github.com/hasheramin5-cyber/TermTint.git
cd TermTint
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Run tests and linters:

```bash
# Run test suite
pytest

# Run linter
ruff check .

# Run micro-benchmarks
python benchmarks/benchmark.py
```

---

## Documentation

Full documentation is available in the [`docs/`](docs/) directory:
- [API Reference](docs/api.md)
- [Usage Guide](docs/usage.md)
- [Architecture Overview](docs/architecture.md)
- [Migrating from Colorama](docs/colorama_migration.md)
- [Development Guide](docs/development.md)
- [Publishing Guide](docs/publishing.md)
- [AI Reference (`llms.txt`)](llms.txt)
- [Agent Guidelines (`AGENTS.md`)](AGENTS.md)

---

## License

TermTint is licensed under the [MIT License](LICENSE).
