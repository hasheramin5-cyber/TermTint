"""Optional minimal progress bar and spinner (lazy import, TTY-safe).

Example:
    >>> import io
    >>> from termtint.progress import ProgressBar
    >>> list(ProgressBar([1, 2], desc="work", stream=io.StringIO()))
    [1, 2]
"""

import sys
import threading
from collections.abc import Iterable, Iterator, Sized
from types import TracebackType
from typing import Generic, TextIO, TypeVar

from termtint.cursor import _is_tty, hide, show

T = TypeVar("T")


class ProgressBar(Generic[T]):
    """Minimal progress bar supporting iteration, manual updates, and non-TTY.

    Example:
        >>> import io
        >>> list(ProgressBar(range(3), stream=io.StringIO()))
        [0, 1, 2]
    """

    def __init__(
        self,
        iterable: Iterable[T] | None = None,
        total: int | None = None,
        desc: str = "",
        width: int = 30,
        stream: TextIO | None = None,
    ) -> None:
        if width < 1 or isinstance(width, bool):
            raise ValueError(f"width must be an integer >= 1, got {width!r}.")
        if total is not None and (isinstance(total, bool) or total < 0):
            raise ValueError(f"total must be an integer >= 0, got {total!r}.")
        self._iterable = iterable
        if total is None and isinstance(iterable, Sized):
            total = len(iterable)
        self.total = total
        self.desc = desc
        self.width = width
        self._stream = sys.stdout if stream is None else stream
        self._tty = _is_tty(self._stream)
        self.current = 0
        self._closed = False

    def _format_bar(self) -> str:
        prefix = f"{self.desc}: " if self.desc else ""
        if self.total and self.total > 0:
            ratio = min(1.0, self.current / self.total)
            filled = int(self.width * ratio)
            bar = "#" * filled + "-" * (self.width - filled)
            pct = int(ratio * 100)
            return f"{prefix}[{bar}] {self.current}/{self.total} ({pct}%)"
        return f"{prefix}{self.current}"

    def _render(self, final: bool = False) -> None:
        line = self._format_bar()
        if self._tty:
            end = "\n" if final else ""
            self._stream.write(f"\r{line}{end}")
        elif final:
            self._stream.write(f"{line}\n")
        else:
            return
        self._stream.flush()

    def update(self, n: int = 1) -> None:
        """Advance progress by ``n`` steps and re-render."""
        if self._closed:
            return
        self.current += n
        self._render(final=False)

    def close(self) -> None:
        """Finalize output with a newline."""
        if self._closed:
            return
        self._closed = True
        self._render(final=True)

    def __iter__(self) -> Iterator[T]:
        if self._iterable is None:
            raise TypeError("ProgressBar has no iterable to iterate over.")
        iterable = self._iterable

        def _gen() -> Iterator[T]:
            try:
                for item in iterable:
                    yield item
                    self.update(1)
            finally:
                self.close()

        return _gen()

    def __enter__(self) -> "ProgressBar[T]":
        if self._tty:
            hide(self._stream)
        self._render(final=False)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        try:
            self.close()
        finally:
            if self._tty:
                show(self._stream)


class Spinner:
    """Minimal context-manager spinner with clean thread shutdown.

    On non-TTY streams, prints plain start/done lines without spawning a thread.

    Example:
        >>> import io
        >>> with Spinner("loading", stream=io.StringIO()):
        ...     pass
    """

    def __init__(
        self,
        desc: str = "",
        frames: tuple[str, ...] = ("|", "/", "-", "\\"),
        interval: float = 0.1,
        stream: TextIO | None = None,
    ) -> None:
        if not frames:
            raise ValueError("frames must be a non-empty tuple of strings.")
        if interval <= 0:
            raise ValueError(f"interval must be > 0, got {interval!r}.")
        self.desc = desc
        self.frames = frames
        self.interval = interval
        self._stream = sys.stdout if stream is None else stream
        self._tty = _is_tty(self._stream)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def _run(self) -> None:
        idx = 0
        label = f" {self.desc}" if self.desc else ""
        while not self._stop.is_set():
            frame = self.frames[idx % len(self.frames)]
            self._stream.write(f"\r{frame}{label}")
            self._stream.flush()
            idx += 1
            self._stop.wait(self.interval)

    def __enter__(self) -> "Spinner":
        self._stop.clear()
        if self._tty:
            hide(self._stream)
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()
        elif self.desc:
            self._stream.write(f"{self.desc}...\n")
            self._stream.flush()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
        if self._tty:
            label = f" {self.desc}" if self.desc else ""
            status = "failed" if exc_type is not None else "done"
            self._stream.write(f"\r{status}{label}\n")
            self._stream.flush()
            show(self._stream)
        elif self.desc:
            status = "failed" if exc_type is not None else "done"
            self._stream.write(f"{self.desc}: {status}\n")
            self._stream.flush()
