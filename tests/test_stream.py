"""Tests for optional termtint.stream module."""

import io

from termtint import disable_color, enable_color, reset_color_state
from termtint.stream import StreamWrapper, wrap_stream


def test_stream_wrapper_strips_on_non_tty(monkeypatch) -> None:
    reset_color_state()
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("CLICOLOR_FORCE", raising=False)
    buf = io.StringIO()
    w = wrap_stream(buf)
    assert isinstance(w, StreamWrapper)
    assert w.isatty() is False
    w.write("\x1b[32mhello\x1b[0m")
    w.writelines(["\x1b[31m!\x1b[0m"])
    w.flush()
    assert buf.getvalue() == "hello!"


def test_stream_wrapper_keeps_ansi_when_enabled() -> None:
    enable_color()
    try:
        buf = io.StringIO()
        with wrap_stream(buf) as w:
            w.write("\x1b[32mhello\x1b[0m")
        assert buf.closed
    finally:
        reset_color_state()


def test_stream_wrapper_delegates_attrs_and_disable() -> None:
    disable_color()
    try:
        buf = io.StringIO()
        w = StreamWrapper(buf)
        w.write("\x1b[33mwarn\x1b[0m")
        assert w.getvalue() == "warn"
    finally:
        reset_color_state()
