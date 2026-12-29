"""Tests for optional termtint.progress module."""

import io
import threading
import time

import pytest

from termtint.progress import ProgressBar, Spinner


class _FakeTTY(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_progress_bar_iterable_non_tty() -> None:
    buf = io.StringIO()
    items = list(ProgressBar([1, 2, 3], desc="load", stream=buf))
    assert items == [1, 2, 3]
    out = buf.getvalue()
    assert "\r" not in out
    assert "load: [" in out and "3/3 (100%)" in out


def test_progress_bar_manual_tty_and_no_total() -> None:
    tty = _FakeTTY()
    with ProgressBar(total=2, desc="job", stream=tty) as bar:
        bar.update(1)
        bar.update(1)
        bar.close()
        bar.update(1)  # ignored after close
    out = tty.getvalue()
    assert "\x1b[?25l" in out and "\x1b[?25h" in out
    assert "2/2 (100%)" in out

    buf = io.StringIO()
    bar2: ProgressBar[int] = ProgressBar(stream=buf)
    bar2.update(3)
    bar2.close()
    assert buf.getvalue().strip() == "3"


def test_progress_bar_validation_and_no_iterable() -> None:
    with pytest.raises(ValueError):
        ProgressBar(width=0)
    with pytest.raises(ValueError):
        ProgressBar(total=-1)
    with pytest.raises(TypeError):
        iter(ProgressBar(total=2, stream=io.StringIO()))


def test_spinner_non_tty_and_no_thread() -> None:
    before = set(threading.enumerate())
    buf = io.StringIO()
    with Spinner("work", stream=buf):
        assert set(threading.enumerate()) == before
    assert buf.getvalue() == "work...\nwork: done\n"

    buf2 = io.StringIO()
    with pytest.raises(RuntimeError):
        with Spinner("job", stream=buf2):
            raise RuntimeError("oops")
    assert "job: failed\n" in buf2.getvalue()


def test_spinner_tty_stops_cleanly_no_leaked_threads() -> None:
    before = set(threading.enumerate())
    tty = _FakeTTY()
    with Spinner("spin", interval=0.01, stream=tty):
        time.sleep(0.05)
    after = set(threading.enumerate())
    assert after == before
    out = tty.getvalue()
    assert "\x1b[?25l" in out and "\x1b[?25h" in out
    assert "done spin" in out


def test_spinner_validation() -> None:
    with pytest.raises(ValueError):
        Spinner(frames=())
    with pytest.raises(ValueError):
        Spinner(interval=0)
