"""Optional single-pass ANSI tokenizer, layout, and HTML helpers (lazy import).

Example:
    >>> from termtint.ansi import tokenize
    >>> list(tokenize("\\x1b[32mhi\\x1b[0m"))
    [('sgr', '\\x1b[32m'), ('text', 'hi'), ('sgr', '\\x1b[0m')]
"""

import html
import re
from collections.abc import Iterator

from termtint.core import RESET_CODE, visible_len

_TOKEN_RE = re.compile(
    r"(\x1b\[[0-?]*[ -/]*m)|(\x1b\].*?(?:\x1b\\|\x07))|"
    r"(\x1b(?:\[[0-?]*[ -/]*[@-~]|[@-Z\\-_]))"
)
_RESET_SEQS = ("\x1b[0m", "\x1b[m")
_FG_HEX = {
    "30": "#000", "31": "#c00", "32": "#0a0", "33": "#a60",
    "34": "#00c", "35": "#a0a", "36": "#0aa", "37": "#ccc",
    "90": "#555", "91": "#f55", "92": "#5f5", "93": "#ff5",
    "94": "#55f", "95": "#f5f", "96": "#5ff", "97": "#fff",
}
_SGR_CSS = {
    "1": "font-weight:bold", "2": "opacity:0.65", "3": "font-style:italic",
    "4": "text-decoration:underline", "9": "text-decoration:line-through",
}
_CUBE = (0, 95, 135, 175, 215, 255)


def tokenize(text: str) -> Iterator[tuple[str, str]]:
    """Yield ``(kind, value)`` tokens (``text``, ``sgr``, ``osc``, ``esc``)."""
    pos = 0
    for m in _TOKEN_RE.finditer(text):
        if m.start() > pos:
            yield ("text", text[pos : m.start()])
        sgr, osc, esc = m.groups()
        yield ("sgr", sgr) if sgr else (("osc", osc) if osc else ("esc", esc))
        pos = m.end()
    if pos < len(text):
        yield ("text", text[pos:])


def wrap_ansi(text: str, width: int) -> str:
    """Wrap ``text`` to ``width`` visible columns, closing/reopening styles."""
    if width <= 0:
        raise ValueError(f"width must be positive, got {width}.")
    out: list[str] = []
    active: list[str] = []
    line_len = 0
    for kind, val in tokenize(text):
        if kind == "sgr":
            out.append(val)
            active.clear() if val in _RESET_SEQS else active.append(val)
            continue
        if kind != "text":
            out.append(val)
            continue
        for ch in val:
            if ch == "\n":
                out.extend([RESET_CODE, "\n", *active] if active else ["\n"])
                line_len = 0
                continue
            ch_w = visible_len(ch)
            if line_len > 0 and line_len + ch_w > width:
                out.extend([RESET_CODE, "\n", *active] if active else ["\n"])
                line_len = 0
                if ch == " ":
                    continue
            out.append(ch)
            line_len += ch_w
    return "".join(out)


def truncate_ansi(text: str, width: int, suffix: str = "...") -> str:
    """Truncate ``text`` to ``width`` visible columns, closing active styles."""
    if width < 0:
        raise ValueError(f"width must be non-negative, got {width}.")
    if visible_len(text) <= width:
        return text
    suffix_w = visible_len(suffix)
    target = max(0, width - suffix_w)
    out: list[str] = []
    has_active, cur, done = False, 0, False
    for kind, val in tokenize(text):
        if kind == "sgr":
            out.append(val)
            has_active = val not in _RESET_SEQS
        elif kind != "text":
            out.append(val)
        else:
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
    """Left-justify ``text`` using visible width."""
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character.")
    return f"{text}{fillchar * max(0, width - visible_len(text))}"


def rjust_visible(text: str, width: int, fillchar: str = " ") -> str:
    """Right-justify ``text`` using visible width."""
    if len(fillchar) != 1:
        raise ValueError("fillchar must be a single character.")
    return f"{fillchar * max(0, width - visible_len(text))}{text}"


def _byte(s: str) -> int | None:
    return int(s) if s.isascii() and s.isdigit() and 0 <= int(s) <= 255 else None


def _c256_hex(n: int) -> str:
    if n < 8:
        return _FG_HEX[str(30 + n)]
    if n < 16:
        return _FG_HEX[str(82 + n)]
    if n < 232:
        i = n - 16
        return f"#{_CUBE[i//36]:02x}{_CUBE[(i//6)%6]:02x}{_CUBE[i%6]:02x}"
    g = 8 + 10 * (n - 232)
    return f"#{g:02x}{g:02x}{g:02x}"


def _sgr_to_css(codes: list[str]) -> str:
    css: list[str] = []
    i = 0
    while i < len(codes):
        c = codes[i]
        prop = "background-color" if c == "48" else "color"
        if c in _FG_HEX:
            css.append(f"color:{_FG_HEX[c]}")
        elif c.isascii() and c.isdigit() and str(int(c) - 10) in _FG_HEX:
            css.append(f"background-color:{_FG_HEX[str(int(c) - 10)]}")
        elif c in _SGR_CSS:
            css.append(_SGR_CSS[c])
        elif c in ("38", "48") and i + 2 < len(codes) and codes[i + 1] == "5":
            n = _byte(codes[i + 2])
            if n is not None:
                css.append(f"{prop}:{_c256_hex(n)}")
            i += 2
        elif c in ("38", "48") and i + 4 < len(codes) and codes[i + 1] == "2":
            r, g, b = _byte(codes[i + 2]), _byte(codes[i + 3]), _byte(codes[i + 4])
            if r is not None and g is not None and b is not None:
                css.append(f"{prop}:rgb({r},{g},{b})")
            i += 4
        i += 1
    return ";".join(css)


def ansi_to_html(text: str) -> str:
    """Convert ANSI SGR text into HTML-escaped ``<span>`` markup.

    Example:
        >>> ansi_to_html("\\x1b[32mok\\x1b[0m")
        '<span style="color:#0a0">ok</span>'
    """
    parts: list[str] = []
    open_span = False
    for kind, val in tokenize(text):
        if kind == "text":
            parts.append(html.escape(val, quote=True))
        elif kind == "sgr":
            if open_span:
                parts.append("</span>")
                open_span = False
            codes = val[2:-1].split(";") if val[2:-1] else ["0"]
            if codes != ["0"] and (style := _sgr_to_css(codes)):
                parts.append(f'<span style="{html.escape(style, quote=True)}">')
                open_span = True
    if open_span:
        parts.append("</span>")
    return "".join(parts)
