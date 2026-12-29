"""Tests for optional termtint.ansi module."""

import pytest

from termtint.ansi import (
    ljust_visible,
    rjust_visible,
    tokenize,
    truncate_ansi,
    wrap_ansi,
)


def test_tokenize_mixed_sequences() -> None:
    text = "a\x1b[31mred\x1b[0m\x1b]8;;https://example.com\x07link\x1b]8;;\x07\x1b[?25l"
    tokens = list(tokenize(text))
    assert tokens == [
        ("text", "a"),
        ("sgr", "\x1b[31m"),
        ("text", "red"),
        ("sgr", "\x1b[0m"),
        ("osc", "\x1b]8;;https://example.com\x07"),
        ("text", "link"),
        ("osc", "\x1b]8;;\x07"),
        ("esc", "\x1b[?25l"),
    ]


def test_tokenize_plain_text() -> None:
    assert list(tokenize("hello")) == [("text", "hello")]
    assert list(tokenize("")) == []


def test_wrap_ansi_reopens_styles_and_handles_newlines() -> None:
    text = "\x1b[31mhello world\x1b[0m"
    assert wrap_ansi(text, 5) == "\x1b[31mhello\x1b[0m\n\x1b[31mworld\x1b[0m"

    multi = "\x1b[1;32mab\ncd\x1b[0m"
    assert wrap_ansi(multi, 10) == "\x1b[1;32mab\x1b[0m\n\x1b[1;32mcd\x1b[0m"

    with_osc = "\x1b]8;;https://x\x07hello world\x1b]8;;\x07"
    assert "\n" in wrap_ansi(with_osc, 5)


def test_wrap_ansi_invalid_width() -> None:
    with pytest.raises(ValueError, match="width must be positive"):
        wrap_ansi("hi", 0)


def test_truncate_ansi() -> None:
    text = "\x1b[32mhello world\x1b[0m"
    assert truncate_ansi(text, 20) == text
    assert truncate_ansi(text, 8) == "\x1b[32mhello...\x1b[0m"
    assert truncate_ansi(text, 2, suffix="...") == "\x1b[32m\x1b[0m"
    assert truncate_ansi("\x1b]8;;u\x07abcdef", 4, suffix=".") == "\x1b]8;;u\x07abc."
    with pytest.raises(ValueError, match="non-negative"):
        truncate_ansi("hi", -1)


def test_ljust_and_rjust_visible() -> None:
    s = "\x1b[31mhi\x1b[0m"
    assert ljust_visible(s, 5) == f"{s}   "
    assert rjust_visible(s, 5) == f"   {s}"
    assert ljust_visible(s, 1) == s
    assert rjust_visible(s, 1, ".") == s
    with pytest.raises(ValueError, match="single character"):
        ljust_visible(s, 5, "ab")
    with pytest.raises(ValueError, match="single character"):
        rjust_visible(s, 5, "")


def test_ansi_to_html() -> None:
    from termtint.ansi import ansi_to_html

    raw = "\x1b[1;32m<ok>\x1b[0m \x1b[2;3;4;9mfmt\x1b[0m \x1b[38;2;10;20;30mrgb\x1b[0m"
    out = ansi_to_html(raw)
    assert "&lt;ok&gt;" in out
    assert "font-weight:bold" in out and "color:#0a0" in out
    assert "text-decoration:line-through" in out
    assert "color:rgb(10,20,30)" in out
    assert ansi_to_html("\x1b[31mopen") == '<span style="color:#c00">open</span>'
