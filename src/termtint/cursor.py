"""Optional terminal cursor control helpers (lazy import, TTY-safe).

Every operation is a no-op on non-TTY streams.

Example:
    >>> import io
    >>> from termtint.cursor import hide, hidden_cursor
    >>> hide(io.StringIO())  # no-op on non-TTY
"""

import sys
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TextIO


def _is_tty(stream: TextIO) -> bool:
    """Return True if ``stream`` reports being an interactive TTY."""
    try:
        return bool(stream.isatty())
    except Exception:
        return False


def _write(seq: str, stream: TextIO | None = None) -> None:
    """Write an ANSI control sequence only when ``stream`` is a TTY."""
    target = sys.stdout if stream is None else stream
    if _is_tty(target):
        target.write(seq)
        target.flush()


def _check_positive(n: int, name: str = "n") -> int:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError(f"{name} must be an integer >= 1, got {n!r}.")
    return n


def hide(stream: TextIO | None = None) -> None:
    """Hide the terminal cursor on a TTY stream.

    Example:
        >>> import io
        >>> hide(io.StringIO())
    """
    _write("\x1b[?25l", stream)


def show(stream: TextIO | None = None) -> None:
    """Show the terminal cursor on a TTY stream.

    Example:
        >>> import io
        >>> show(io.StringIO())
    """
    _write("\x1b[?25h", stream)


def move_up(n: int = 1, stream: TextIO | None = None) -> None:
    """Move the cursor up by ``n`` rows.

    Example:
        >>> import io
        >>> move_up(2, io.StringIO())
    """
    _write(f"\x1b[{_check_positive(n)}A", stream)


def move_down(n: int = 1, stream: TextIO | None = None) -> None:
    """Move the cursor down by ``n`` rows.

    Example:
        >>> import io
        >>> move_down(2, io.StringIO())
    """
    _write(f"\x1b[{_check_positive(n)}B", stream)


def move_right(n: int = 1, stream: TextIO | None = None) -> None:
    """Move the cursor right by ``n`` columns.

    Example:
        >>> import io
        >>> move_right(3, io.StringIO())
    """
    _write(f"\x1b[{_check_positive(n)}C", stream)


def move_left(n: int = 1, stream: TextIO | None = None) -> None:
    """Move the cursor left by ``n`` columns.

    Example:
        >>> import io
        >>> move_left(3, io.StringIO())
    """
    _write(f"\x1b[{_check_positive(n)}D", stream)


def move_to(row: int, col: int, stream: TextIO | None = None) -> None:
    """Move the cursor to 1-based ``(row, col)``.

    Example:
        >>> import io
        >>> move_to(1, 1, io.StringIO())
    """
    r = _check_positive(row, "row")
    c = _check_positive(col, "col")
    _write(f"\x1b[{r};{c}H", stream)


def clear_line(mode: int = 2, stream: TextIO | None = None) -> None:
    """Clear the current line (0=to end, 1=to start, 2=entire line).

    Example:
        >>> import io
        >>> clear_line(2, io.StringIO())
    """
    if isinstance(mode, bool) or mode not in (0, 1, 2):
        raise ValueError(f"mode must be 0, 1, or 2, got {mode!r}.")
    _write(f"\x1b[{mode}K", stream)


def clear_screen(mode: int = 2, stream: TextIO | None = None) -> None:
    """Clear the screen (0=to end, 1=to start, 2=entire screen).

    Example:
        >>> import io
        >>> clear_screen(2, io.StringIO())
    """
    if isinstance(mode, bool) or mode not in (0, 1, 2):
        raise ValueError(f"mode must be 0, 1, or 2, got {mode!r}.")
    _write(f"\x1b[{mode}J", stream)


def save(stream: TextIO | None = None) -> None:
    """Save the current cursor position.

    Example:
        >>> import io
        >>> save(io.StringIO())
    """
    _write("\x1b7", stream)


def restore(stream: TextIO | None = None) -> None:
    """Restore the previously saved cursor position.

    Example:
        >>> import io
        >>> restore(io.StringIO())
    """
    _write("\x1b8", stream)


@contextmanager
def hidden_cursor(stream: TextIO | None = None) -> Iterator[None]:
    """Context manager that hides the cursor and always restores it.

    Example:
        >>> import io
        >>> with hidden_cursor(io.StringIO()):
        ...     pass
    """
    target = sys.stdout if stream is None else stream
    active = _is_tty(target)
    if active:
        target.write("\x1b[?25l")
        target.flush()
    try:
        yield
    finally:
        if active:
            target.write("\x1b[?25h")
            target.flush()


@contextmanager
def saved_cursor(stream: TextIO | None = None) -> Iterator[None]:
    """Context manager that saves the cursor position and always restores it.

    Example:
        >>> import io
        >>> with saved_cursor(io.StringIO()):
        ...     pass
    """
    target = sys.stdout if stream is None else stream
    active = _is_tty(target)
    if active:
        target.write("\x1b7")
        target.flush()
    try:
        yield
    finally:
        if active:
            target.write("\x1b8")
            target.flush()
