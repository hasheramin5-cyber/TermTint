# TermTint Usage Guide

This guide provides real-world examples and recipes for incorporating **TermTint** into CLI tools, scripts, and Python applications.

---

## Fluent Styling with `styled()`

The `styled()` function provides a flexible, unified interface for styling terminal text:

```python
from termtint import styled

# 1. Style without color
print(styled("Header", style="bold"))

# 2. Color and single style
print(styled("Warning!", color="yellow", style="bold"))

# 3. 24-bit True Color with style
print(styled("Accent", rgb=(255, 128, 0), style="italic"))

# 4. 256-color with multiple styles
print(styled("Badge", color256=198, style=["bold", "reverse"]))

# 5. Multiple styles using a tuple or comma-separated string
print(styled("Alert", color="red", style=("bold", "underline")))
print(styled("Notice", color="cyan", style="bold, italic"))

# 6. Plain text fallback (returns plain string if no style or color is given)
print(styled("Clean unstyled text"))
```

---

## Reusable Styles with `Style`

Introduced in **v0.4.0**, `Style` objects encapsulate colors, styles, and theme roles into immutable, reusable instances:

```python
from termtint import Style

# 1. Defining styles
header = Style("cyan", style="bold").underline()
alert = Style("red", style="bold")
badge = Style(color256=198, style="reverse")

# 2. Applying styles (call syntax or .apply())
print(header("=== Application Dashboard ==="))
print(alert.apply("Warning: High CPU temperature!"))

# 3. Direct printing with Style.print()
alert.print("Disk write failure:", "/dev/sda1", sep=" ")

# 4. Fluent chaining (creates new instances, preserving immutability)
base = Style("blue")
bold_blue = base.bold()
italic_blue = base.italic()

# 5. Composition using the + operator
pill = Style("green") + Style(style="reverse")
pill.print(" ACTIVE ")
```

---

## Semantic Theme System

TermTint includes role-based theming, separating presentation logic from business code.

### 1. Built-in Roles via `styled()`

TermTint comes pre-configured with standard semantic roles:

```python
from termtint import styled

print(styled("Deployment succeeded", theme="success"))   # Green + Bold
print(styled("Critical disk error", theme="error"))     # Red + Bold
print(styled("Connection sluggish", theme="warning"))   # Yellow
print(styled("Checking status...", theme="info"))       # Cyan + Italic
print(styled("Timestamp: 12:00:00", theme="muted"))     # Dim
```

### 2. Custom Themes and Style Integration

Define domain-specific roles for your application using `Theme`. Roles can be defined as dictionaries or `Style` instances:

```python
from termtint import Theme, Style

# Define roles using Style or dictionaries
app_theme = Theme({
    "success": Style("green", style="bold"),
    "danger": Style("red", style=["bold", "underline"]),
    "highlight": Style(color256=214, style="bold"),
    "brand": {"rgb": (120, 80, 255), "style": "bold"},
    "trace": Style(style="dim"),
})

# Format text with Theme.styled()
formatted = app_theme.styled("Operation OK", "success")
print(formatted)

# Print directly with Theme.print()
app_theme.print("System startup", "brand")
app_theme.print("Disk full", "danger")

# Extract roles as reusable Style objects
brand_style = app_theme.get_style("brand")
brand_style.print("Welcome to Acme CLI")
```

### 3. Extending Themes

Create variations of existing themes without mutating the original:

```python
# Create an extended theme with additional roles
extended_theme = app_theme.extend(
    accent=Style("magenta", style="italic"),
    danger=Style("red", style=["bold", "reverse"]),  # Overrides danger
)

extended_theme.print("Special announcement", "accent")
```

### 4. Global Theme State

Set a theme application-wide so that `styled(..., theme="role")` automatically uses it:

```python
from termtint import set_theme, get_theme, reset_theme, styled

# Activate custom theme globally
set_theme(app_theme)

# styled() will now resolve roles from app_theme
print(styled("Startup notice", theme="brand"))

# Reset back to DEFAULT_THEME
reset_theme()
```

---

## Classic Formatting with `colored()`

`colored()` remains fully supported and 100% backward compatible:

```python
from termtint import colored

# Basic colors
print(colored("Success!", "green"))
print(colored("Warning!", "yellow"))
print(colored("Error!", "red"))
print(colored("Info:", "cyan"))

# 24-bit True Color (RGB)
print(colored("Custom coral", rgb=(255, 127, 80)))
print(colored("Deep sea blue", rgb=(0, 105, 148)))

# 256-color ANSI
print(colored("Bright orange", color256=208))
print(colored("Vibrant purple", color256=141))
```

---

## Supported Styles Reference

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

Styles can be combined in `styled()` using a list, tuple, or comma-separated string:
```python
styled("Combined", color="green", style=["bold", "underline"])
```

---

## Convenience Functions

Convenience functions allow direct printing without explicitly calling `print(colored(...))`:

```python
from termtint import print_green, print_yellow, print_red, print_rgb, print_256

print_green("Deployment complete!")
print_yellow("Memory usage above 85%")
print_red("Database connection lost!", style="bright")
print_rgb((255, 140, 0), "Battery level critical")
print_256(208, "Sensor calibration warning")
```

Multiple arguments and standard `print` options are fully supported:

```python
from termtint import print_cyan

print_cyan("Processing", "batch", 5, sep=" - ", end="...\n")
```

---

## Stream-Aware Output and Files

TermTint automatically avoids adding ANSI escape sequences when output is redirected to a file or piped to another program:

```bash
# ANSI escape sequences are avoided automatically when output is redirected
python my_script.py > log.txt
```

Inside `log.txt`, the text will be clean and free from raw ANSI control sequences like `\033[31m`.

You can also pass a destination `file` parameter directly:

```python
from termtint import print_green, styled

with open("output.txt", "w") as f:
    print_green("Hello file", file=f)  # Outputs clean plain text without ANSI
    f.write(styled("Logged event", color="blue", stream=f) + "\n")
```

---

## Terminal Capabilities & Smart Color Fallback

Introduced in **v0.4.0**, TermTint lets you query the exact terminal capability tier and automatically fall back to supported colors:

### 1. Direct Capability Queries

```python
from termtint import supports_color, supports_256color, supports_truecolor
import sys

# Query default stdout capabilities
print("Basic ANSI supported:", supports_color())
print("256-color supported:", supports_256color())
print("True Color supported:", supports_truecolor())

# Query destination stream
if not supports_color(sys.stderr):
    print("stderr is redirected or plain text")
```

### 2. Smart Color Degradation with `fallback=True`

In real-world environments (CI runners, embedded terminals, remote SSH sessions), True Color might not be supported even if color is enabled.

Passing `fallback=True` ensures that colors degrade gracefully instead of being stripped completely or rendering incorrectly:

```python
from termtint import Style, styled

# RGB style that gracefully falls back to 256 or 16 colors
button = Style(rgb=(0, 122, 255), style="bold", fallback=True)
button.print("Click Here")

# styled() with fallback
print(styled("Graceful RGB", rgb=(255, 140, 0), fallback=True))
print(styled("Graceful 256", color256=208, fallback=True))
```

- When True Color is supported: Renders full 24-bit True Color (`\033[38;2;r;g;bm`).
- When only 256 colors are supported: Automatically converts RGB to the closest 256-color index (`\033[38;5;nm`).
- When only basic ANSI is supported: Automatically converts RGB or 256-color to the nearest 16-color ANSI (`\033[3Xm`).
- When color is disabled or redirected: Returns clean plain text.

---

## Environment Configuration

### NO_COLOR Compliance & Detection Precedence

TermTint evaluates color enablement in the following order (first matching rule wins):

| Priority | Condition | Result |
|:---------|:----------|:-------|
| 1 | `enable_color()` / `disable_color()` | `True` / `False` |
| 2 | `NO_COLOR` is set and non-empty ([no-color.org](https://no-color.org)) | `False` |
| 3 | `FORCE_COLOR=0` | `False` |
| 4 | `FORCE_COLOR` in `("1", "2", "3", "true", "TRUE")` | `True` |
| 5 | `CLICOLOR_FORCE` in `("1", "true", "TRUE")` | `True` |
| 6 | `CLICOLOR=0` | `False` |
| 7 | Stream is not a TTY (`not stream.isatty()`) | `False` |
| 8 | `TERM=dumb` (case-insensitive) | `False` |
| 9 | Windows VT / `WT_SESSION` / `ANSICON` / `ConEmuANSI` / `COLORTERM` | `True` (else `enable_vt_mode()`) |
| 10 | Other platforms (TTY, non-dumb `TERM`) | `True` |

When the `NO_COLOR` environment variable is set to any non-empty value, automatic color formatting is disabled:

```bash
NO_COLOR=1 python my_script.py
```

### Overriding Automatic Detection

If you explicitly want colors regardless of TTY state, or if you want to turn off colors programmatically, explicit function calls override automatic detection:

```python
from termtint import enable_color, disable_color, styled

# Explicitly force colors ON (overrides automatic detection and NO_COLOR)
enable_color()
print(styled("Forced color text", color="magenta"))

# Explicitly force colors OFF
disable_color()
print(styled("Plain text output", color="magenta"))
```

---

## Background Colors (v0.5.0)

TermTint supports comprehensive background color formatting via `bg`, `bg_rgb`, and `bg_color256` across `styled()`, `colored()`, `Style`, `Theme`, and `print_*` functions:

```python
from termtint import Style, colored, styled, print_red

# 1. Named Backgrounds
print(colored("White on blue", "white", bg="blue"))
print(styled("Warning Banner", color="black", bg="yellow", style="bold"))

# 2. 24-bit True Color and 256-color Backgrounds
print(styled("Accent Tag", color="white", bg_rgb=(120, 80, 255)))
print(styled("Log Badge", color256=15, bg_color256=238))

# 3. Background Fluent Chaining on Style
alert_box = (
    Style("white", style="bold")
    .with_bg("red")
    .underline()
)
alert_box.print("CRITICAL HARDWARE FAILURE")

# 4. Convenience print functions with background
print_red("Disk full!", bg="white", style="bold")
```

---

## ANSI Utilities (v0.5.0)

When dealing with styled terminal text, strings contain ANSI escape sequences that distort standard length calculations or pollute log files. TermTint provides two lightweight, zero-dependency utility functions:

### 1. Stripping ANSI Codes with `strip_ansi()`

Use `strip_ansi()` to clean formatted output for plain text files, loggers, or unit tests:

```python
from termtint import strip_ansi, styled

styled_title = styled("System Report", color="cyan", bg="black", style="bold")

# Write clean string to log file
clean_title = strip_ansi(styled_title)
with open("system.log", "a") as f:
    f.write(clean_title + "\n")
```

### 2. Precise Column Alignment with `visible_len()`

Standard `len()` counts invisible ANSI control bytes, making table alignment uneven. `visible_len()` calculates the visible terminal width:

```python
from termtint import styled, visible_len

rows = [
    ("Status", styled("PASS", color="green", style="bold")),
    ("Warning", styled("DEGRADED", color="yellow")),
    ("Error", styled("FAILED", color="red", style="bold")),
]

col_width = 15
for label, val in rows:
    pad = col_width - visible_len(val)
    print(f"{label:<10} | {val}{' ' * pad} |")
```

---

## Recipes

### CLI Error Output
```python
import sys
from termtint import styled

print(styled("error:", theme="error", stream=sys.stderr), "file not found", file=sys.stderr)
```

### Status Badges
```python
from termtint import Style

ok = Style("white", bg="green", style="bold")
warn = Style("black", bg="bright_yellow", style="bold")
print(ok(" PASS "), warn(" WARN "))
```

### Aligned Columns with `visible_len()`
```python
from termtint import styled, visible_len

item = styled("DONE", color="bright_green", style="bold")
print(item + " " * (12 - visible_len(item)) + "| build")
```

### Logging Setup
```python
import logging
from termtint.logging import ColorFormatter

handler = logging.StreamHandler()
handler.setFormatter(ColorFormatter("%(levelname)s: %(message)s", stream=handler.stream))
logging.getLogger().addHandler(handler)
```

### `NO_COLOR` and `--color` Flag Handling
```python
import argparse
from termtint import disable_color, enable_color, reset_color_state

parser = argparse.ArgumentParser()
parser.add_argument("--color", choices=["auto", "always", "never"], default="auto")
args = parser.parse_args()
if args.color == "always":
    enable_color()
elif args.color == "never":
    disable_color()
else:
    reset_color_state()
```

