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

- `ANSI_ESCAPE_RE` (`core.py`): `\x1b(?:\[[0-?]*[ -/]*[@-~]|\].*?(?:\x1b\\|\x07)|[@-Z\\-_])`
  - First branch (`CSI`): disjoint character classes `[0-?]*`, `[ -/]*`, `[@-~]` — linear time.
  - Second branch (`OSC`): lazy `.*?` anchored by `\x1b\\` or `\x07` — linear for typical sequences; covered by Hypothesis fuzz tests.
  - Third branch: single character `[@-Z\\-_]` — constant time.
- `HEX_COLOR_RE` (`core.py`): `^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$` — fixed-length alternation, constant time.

## Reporting Vulnerabilities

See [`SECURITY.md`](../SECURITY.md) for private GitHub vulnerability reporting.
