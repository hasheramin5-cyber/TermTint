"""Tests for termtint._detect and termtint._windows modules."""

import contextlib
import io
import sys
import threading
from unittest.mock import MagicMock, patch

import pytest

from termtint._detect import (
    ColorState,
    _detect_color_support,
    get_color_state,
    reset_color_state,
    set_color_state,
    should_color,
)
from termtint._windows import enable_vt_mode


@pytest.fixture(autouse=True)
def reset_detection_state():
    """Reset color detection state before and after each test."""
    reset_color_state()
    yield
    reset_color_state()


def test_color_state_management():
    assert get_color_state() == ColorState.AUTO

    set_color_state(ColorState.ENABLED)
    assert get_color_state() == ColorState.ENABLED
    assert should_color() is True

    set_color_state(ColorState.DISABLED)
    assert get_color_state() == ColorState.DISABLED
    assert should_color() is False

    reset_color_state()
    assert get_color_state() == ColorState.AUTO


def test_no_color_environment(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    reset_color_state()
    assert should_color() is False

    # Empty string should not disable color
    monkeypatch.setenv("NO_COLOR", "")
    reset_color_state()
    with patch("termtint._detect._detect_color_support", return_value=True):
        assert should_color() is True


def test_force_color_environment(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    reset_color_state()
    assert should_color() is True

    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.setenv("CLICOLOR_FORCE", "1")
    reset_color_state()
    assert should_color() is True


def test_non_tty_stream(monkeypatch):
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("CLICOLOR_FORCE", raising=False)
    stream = io.StringIO()  # StringIO is non-TTY
    assert should_color(stream) is False


def test_term_dumb_environment(monkeypatch):
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("CLICOLOR_FORCE", raising=False)
    monkeypatch.setenv("TERM", "dumb")
    mock_tty = MagicMock()
    mock_tty.isatty.return_value = True
    assert _detect_color_support(mock_tty) is False


def test_windows_environment_detection(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")
    monkeypatch.setattr(sys, "platform", "win32")
    mock_tty = MagicMock()
    mock_tty.isatty.return_value = True

    # When Windows Terminal env is present
    monkeypatch.setenv("WT_SESSION", "abc-123")
    assert _detect_color_support(mock_tty) is True

    monkeypatch.delenv("WT_SESSION")
    monkeypatch.setenv("ANSICON", "1")
    assert _detect_color_support(mock_tty) is True


def test_enable_vt_mode_non_windows(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert enable_vt_mode() is False


def test_enable_vt_mode_windows_exception(monkeypatch):
    import ctypes
    monkeypatch.setattr(sys, "platform", "win32")
    mock_kernel32 = MagicMock()
    mock_kernel32.GetStdHandle.side_effect = Exception("ctypes error")
    mock_windll = MagicMock()
    mock_windll.kernel32 = mock_kernel32

    mock_wintypes = MagicMock()
    monkeypatch.setattr(ctypes, "windll", mock_windll, raising=False)
    monkeypatch.setattr(ctypes, "wintypes", mock_wintypes, raising=False)
    monkeypatch.setitem(sys.modules, "ctypes.wintypes", mock_wintypes)

    assert enable_vt_mode() is False


def test_enable_vt_mode_windows_success(monkeypatch):
    import ctypes
    monkeypatch.setattr(sys, "platform", "win32")
    mock_kernel32 = MagicMock()
    mock_kernel32.GetStdHandle.return_value = 1
    mock_kernel32.GetConsoleMode.return_value = True
    mock_kernel32.SetConsoleMode.return_value = True
    mock_windll = MagicMock()
    mock_windll.kernel32 = mock_kernel32

    mock_wintypes = MagicMock()
    monkeypatch.setattr(ctypes, "windll", mock_windll, raising=False)
    monkeypatch.setattr(ctypes, "wintypes", mock_wintypes, raising=False)
    monkeypatch.setitem(sys.modules, "ctypes.wintypes", mock_wintypes)
    monkeypatch.setattr(ctypes, "byref", lambda x: x)

    assert enable_vt_mode() is True


def test_cached_auto_result_sys_stdout(monkeypatch):
    reset_color_state()
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    # First call caches the auto result for sys.stdout
    assert should_color() is True
    # Second call hits the cached branch
    assert should_color() is True


def test_detect_non_windows_platform(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("CLICOLOR_FORCE", raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")
    monkeypatch.setattr(sys, "platform", "linux")
    mock_tty = MagicMock()
    mock_tty.isatty.return_value = True
    assert _detect_color_support(mock_tty) is True


def test_enable_vt_mode_windows_invalid_handles(monkeypatch):
    import ctypes

    monkeypatch.setattr(sys, "platform", "win32")
    mock_kernel32 = MagicMock()
    mock_kernel32.GetStdHandle.return_value = 0
    mock_windll = MagicMock()
    mock_windll.kernel32 = mock_kernel32
    monkeypatch.setattr(ctypes, "windll", mock_windll, raising=False)

    assert enable_vt_mode() is False

    mock_kernel32.GetStdHandle.return_value = -1
    assert enable_vt_mode() is False


def test_enable_vt_mode_windows_get_console_mode_failure(monkeypatch):
    import ctypes

    monkeypatch.setattr(sys, "platform", "win32")
    mock_kernel32 = MagicMock()
    mock_kernel32.GetStdHandle.return_value = 1
    mock_kernel32.GetConsoleMode.return_value = False
    mock_windll = MagicMock()
    mock_windll.kernel32 = mock_kernel32
    mock_wintypes = MagicMock()
    monkeypatch.setattr(ctypes, "windll", mock_windll, raising=False)
    monkeypatch.setattr(ctypes, "wintypes", mock_wintypes, raising=False)
    monkeypatch.setitem(sys.modules, "ctypes.wintypes", mock_wintypes)
    monkeypatch.setattr(ctypes, "byref", lambda x: x)

    assert enable_vt_mode() is False


def test_enable_vt_mode_windows_set_console_mode_failure(monkeypatch):
    import ctypes

    monkeypatch.setattr(sys, "platform", "win32")
    mock_kernel32 = MagicMock()
    mock_kernel32.GetStdHandle.return_value = 1
    mock_kernel32.GetConsoleMode.return_value = True
    mock_kernel32.SetConsoleMode.return_value = False
    mock_windll = MagicMock()
    mock_windll.kernel32 = mock_kernel32
    mock_wintypes = MagicMock()
    monkeypatch.setattr(ctypes, "windll", mock_windll, raising=False)
    monkeypatch.setattr(ctypes, "wintypes", mock_wintypes, raising=False)
    monkeypatch.setitem(sys.modules, "ctypes.wintypes", mock_wintypes)
    monkeypatch.setattr(ctypes, "byref", lambda x: x)

    assert enable_vt_mode() is False


def test_stdout_redirection_invalidates_auto_cache(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("CLICOLOR_FORCE", raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")

    mock_tty = MagicMock()
    mock_tty.isatty.return_value = True
    monkeypatch.setattr(sys, "stdout", mock_tty)
    reset_color_state()

    with patch("termtint._detect.enable_vt_mode", return_value=True):
        assert should_color() is True

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert should_color() is False


def test_env_precedence_no_color_overrides_force_color(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("FORCE_COLOR", "3")
    monkeypatch.setenv("CLICOLOR_FORCE", "1")
    mock_tty = MagicMock()
    mock_tty.isatty.return_value = True
    assert _detect_color_support(mock_tty) is False

    # FORCE_COLOR=0 is not treated as forced-on
    monkeypatch.delenv("NO_COLOR")
    monkeypatch.delenv("CLICOLOR_FORCE")
    monkeypatch.setenv("FORCE_COLOR", "0")
    non_tty = io.StringIO()
    assert _detect_color_support(non_tty) is False


def test_concurrent_should_color():
    reset_color_state()
    errors: list[Exception] = []

    def worker() -> None:
        try:
            for _ in range(50):
                _ = should_color(io.StringIO())
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors


def test_env_change_invalidates_auto_cache(monkeypatch):
    reset_color_state()
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("CLICOLOR", raising=False)
    monkeypatch.delenv("CLICOLOR_FORCE", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert should_color() is True

    monkeypatch.setenv("NO_COLOR", "1")
    assert should_color() is False

    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "0")
    assert should_color() is False

    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.setenv("CLICOLOR", "0")
    assert should_color() is False


def test_env_snapshot_fallback_with_plain_dict():
    reset_color_state()
    with patch.dict("os.environ", {"FORCE_COLOR": "1"}, clear=True):
        assert should_color() is True
    with patch("os.environ", {"NO_COLOR": "1"}):
        assert should_color() is False
    with patch("os.environ", {"FORCE_COLOR": "1"}):
        assert should_color() is True


