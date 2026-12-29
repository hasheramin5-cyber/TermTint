"""Optional single-pass ANSI tokenizer and layout helpers (lazy import).

Example:
    >>> from termtint.ansi import tokenize, wrap_ansi
    >>> list(tokenize("\x1b[32mhi\x1b[0m"))
    [('sgr', '\\x1b[32m'), ('text', 'hi'), ('sgr', '\\x1b[0m')]
"""

import re
from collections.abc import Iterator

from termtint.core import RESET_CODE, visible_len

_TOKEN_RE = re.compile(
    r"(\x1b\[[0-?]*[ -/]*m)"
    r"|(\x1b\].*?(?:\x1b\\|\x07))"
    r"|(\x1b(?:\[[0-?]*[ -/]*[@-~]|[@-Z\\-_]))"
)
_RESET_SEQ = "\x1b[0m"


def tokenize(text: str) -> Iterator[tuple[str, str]]:
    """Yield ``(kind, value)`` tokens from ``text`` in a single pass.

    Kinds are ``"text"``, ``"sgr"``, ``"osc"``, and ``"esc"``.

    Example:
        >>> list(tokenize("hi"))
        [('text', 'hi')]
    """
    pos = 0
    for match in _TOKEN_RE.finditer(text):
        start = match.start()
        if start > pos:
            yield ("text", text[pos:start])
        sgr, osc, esc = match.groups()
        if sgr is not None:
            yield ("sgr", sgr)
        elif osc is not None:
            yield ("osc", osc)
        else:
            yield ("esc", esc)
        pos = match.end()
    if pos < len(text):
        yield ("text", text[pos:])


def _is_reset(seq: str) -> bool:
    return seq in (_RESET_SEQ, "\x1b[m")


def wrap_ansi(text: str, width: int) -> str:
    """Wrap ``text`` to ``width`` visible columns, preserving ANSI styles.

    Active SGR sequences are closed before a wrapped newline and reopened on
    the following line.

    Example:
        >>> wrap_ansi("\\x1b[31mhello world\\x1b[0m", 5)
        '\\x1b[31mhello\\x1b[0m\\n\\x1b[31mworld\\x1b[0m'
    """
    if width <= 0:
        raise ValueError(f"width must be positive, got {width}.")
    out: list[str] = []
    active: list[str] = []
    line_len = 0
    for kind, val in tokenize(text):
        if kind == "sgr":
            out.append(val)
            if _is_reset(val):
                active.clear()
            else:
                active.append(val)
            continue
        if kind != "text":
            out.append(val)
            continue
        for ch in val:
            if ch == "\n":
                if active:
                    out.append(RESET_CODE)
                out.append("\n")
                if active:
                    out.extend(active)
                line_len = 0
                continue
            ch_w = visible_len(ch)
            if line_len > 0 and line_len + ch_w > width:
                if active:
                    out.append(RESET_CODE)
                out.append("\n")
                if active:
                    out.extend(active)
                line_len = 0
                if ch == " ":
                    continue
            out.append(ch)
            line_len += ch_w
    return "".join(out)


def truncate_ansi(text: str, width: int, suffix: str = "...") -> str:
    """Truncate ``text`` to ``width`` visible columns, closing active styles.

    Example:
        >>> truncate_ansi("\\x1b[32mhello world\\x1b[0m", 8)
        '\\x1b[32mhello...\\x1b[0m'
    """
    if width < 0:
        raise ValueError(f"width must be non-negative, got {width}.")
    if visible_len(text) <= width:
        return text
    suffix_w = visible_len(suffix)
    target = max(0, width - suffix_w)
    out: list[str] = []
    has_active = False
    cur = 0
    done = False
    for kind, val in tokenize(text):
        if kind == "sgr":
            out.append(val)
            has_active = not _is_reset(val)
            continue
        if kind != "text":
            out.append(val)
            continue
        for ch in val:
            ch_w = visible_len(ch)
            if cur + ch_w > target:
                done = True
                break
            out.append(ch)
            cur += ch_w
        if done:
            break
    if suffix and suffix_w <= width:
        out.append(suffix)
    if has_active:
        out.append(RESET_CODE)
    return "".join(out)


def ljust_visible(text: str, width: int, fillchar: str = " ") -> str:
    """Left-justify ``text`` based on its visible terminal width.

    Example:
        >>> ljust_visible("\\x1b[31mhi\\x1b[0m", 5)
        '\\x1b[31mhi\\x1b[0m   '
    """
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character.")
    pad = max(0, width - visible_len(text))
    return f"{text}{fillchar * pad}"


def rjust_visible(text: str, width: int, fillchar: str = " ") -> str:
    """Right-justify ``text`` based on its visible terminal width.

    Example:
        >>> rjust_visible("\\x1b[31mhi\\x1b[0m", 5)
        '   \\x1b[31mhi\\x1b[0m'
    """
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character.")
    pad = max(0, width - visible_len(text))
    return f"{fillchar * pad}{text}"
