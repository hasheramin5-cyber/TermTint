# Security & Threat Model

## Threat Model

TermTint builds ANSI escape sequences for terminal output and inspects a small set of standard environment variables (`NO_COLOR`, `FORCE_COLOR`, `CLICOLOR`, `CLICOLOR_FORCE`, `TERM`, `COLORTERM`, plus Windows console variables `WT_SESSION`, `ANSICON`, `ConEmuANSI`).

- **Untrusted text**: TermTint does **not** sanitize untrusted input that already contains raw ANSI escape sequences (CSI/OSC). If your application displays or logs untrusted strings, strip them first:

  ```python
  from termtint import colored, strip_ansi

  safe_text = strip_ansi(user_input)
  print(colored(safe_text, "green"))
  ```

- **Windows `ctypes` integration**: `termtint._windows.enable_vt_mode()` uses standard-library `ctypes` only on `win32` and fails safely to `False` if the console handle is invalid or `SetConsoleMode` fails.
- **No runtime dependencies**: Zero third-party packages are installed or imported at runtime.

## Regex ReDoS Review

All regular expressions in TermTint are reviewed for catastrophic backtracking:

- `_ANSI_ESCAPE_RE` (`core.py`, compiled lazily only when `\x1b` is present): `\x1b(?:\[[0-?]*[ -/]*[@-~]|\].*?(?:\x1b\\|\x07)|[@-Z\\-_])`
  - First branch (`CSI`): disjoint character classes `[0-?]*`, `[ -/]*`, `[@-~]` — linear time.
  - Second branch (`OSC`): lazy `.*?` anchored by `\x1b\\` or `\x07` — linear for typical sequences; covered by Hypothesis fuzz tests.
  - Third branch: single character `[@-Z\\-_]` — constant time.
- Hex colour validation (`_parse_hex_color` in `core.py`): pure-Python length + `frozenset` membership check (no regex, constant time).
- `_TOKEN_RE` (`ansi.py`, optional lazy module): same disjoint CSI/OSC/ESC structure as `_ANSI_ESCAPE_RE`.
- `ansi_to_html()` (`ansi.py`): escapes all text and style attribute values with `html.escape(..., quote=True)` and validates every 256-color and RGB byte strictly (`isascii()`, `isdigit()`, `0..255`).

## Reporting Vulnerabilities

See [`SECURITY.md`](../SECURITY.md) for private GitHub vulnerability reporting.
