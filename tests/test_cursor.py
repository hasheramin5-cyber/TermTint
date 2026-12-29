"""Tests for optional termtint.cursor module."""

import io

import pytest

from termtint import cursor


class _FakeTTY(io.StringIO):
    def isatty(self) -> bool:
        return True


class _BrokenTTY(io.StringIO):
    def isatty(self) -> bool:
        raise OSError("broken")


def test_cursor_noop_on_non_tty_and_broken_tty() -> None:
    buf = io.StringIO()
    for fn in (
        cursor.hide,
        cursor.show,
        cursor.save,
        cursor.restore,
    ):
        fn(buf)
    cursor.clear_line(2, buf)
    cursor.clear_screen(2, buf)
    cursor.move_up(2, buf)
    cursor.move_down(2, buf)
    cursor.move_right(2, buf)
    cursor.move_left(2, buf)
    cursor.move_to(1, 1, buf)
    with cursor.hidden_cursor(buf), cursor.saved_cursor(buf):
        pass
    assert buf.getvalue() == ""

    broken = _BrokenTTY()
    cursor.hide(broken)
    assert broken.getvalue() == ""


def test_cursor_writes_ansi_on_tty() -> None:
    tty = _FakeTTY()
    cursor.hide(tty)
    cursor.show(tty)
    cursor.move_up(2, tty)
    cursor.move_down(3, tty)
    cursor.move_right(4, tty)
    cursor.move_left(5, tty)
    cursor.move_to(2, 7, tty)
    cursor.clear_line(0, tty)
    cursor.clear_screen(2, tty)
    cursor.save(tty)
    cursor.restore(tty)
    assert tty.getvalue() == (
        "\x1b[?25l\x1b[?25h\x1b[2A\x1b[3B\x1b[4C\x1b[5D"
        "\x1b[2;7H\x1b[0K\x1b[2J\x1b7\x1b8"
    )


def test_hidden_cursor_restores_on_exception_and_keyboard_interrupt() -> None:
    tty = _FakeTTY()
    with pytest.raises(RuntimeError):
        with cursor.hidden_cursor(tty):
            raise RuntimeError("boom")
    assert tty.getvalue() == "\x1b[?25l\x1b[?25h"

    tty2 = _FakeTTY()
    with pytest.raises(KeyboardInterrupt):
        with cursor.hidden_cursor(tty2):
            raise KeyboardInterrupt
    assert tty2.getvalue() == "\x1b[?25l\x1b[?25h"


def test_saved_cursor_restores_on_exception() -> None:
    tty = _FakeTTY()
    with pytest.raises(ValueError):
        with cursor.saved_cursor(tty):
            raise ValueError("fail")
    assert tty.getvalue() == "\x1b7\x1b8"


def test_cursor_validation() -> None:
    tty = _FakeTTY()
    with pytest.raises(ValueError):
        cursor.move_up(0, tty)
    with pytest.raises(ValueError):
        cursor.move_up(True, tty)
    with pytest.raises(ValueError):
        cursor.move_to(0, 1, tty)
    with pytest.raises(ValueError):
        cursor.clear_line(3, tty)
    with pytest.raises(ValueError):
        cursor.clear_screen(-1, tty)
