"""Optional ANSI-aware stream wrapper (lazy import).

Example:
    >>> import io
    >>> from termtint.stream import wrap_stream
    >>> buf = wrap_stream(io.StringIO())
    >>> buf.write("\\x1b[32mok\\x1b[0m")
    2
"""

from types import TracebackType
from typing import Any, TextIO

from termtint._detect import should_color
from termtint.core import strip_ansi


class StreamWrapper:
    """Wrap a text stream, keeping or stripping ANSI codes per detection.

    Example:
        >>> import io
        >>> w = StreamWrapper(io.StringIO())
        >>> w.write("\\x1b[31merr\\x1b[0m")
        3
    """

    __slots__ = ("_stream",)

    def __init__(self, stream: TextIO) -> None:
        self._stream = stream

    def write(self, data: str) -> int:
        """Write ``data``, stripping ANSI codes when color is disabled."""
        text = data if should_color(self._stream) else strip_ansi(data)
        return self._stream.write(text)

    def writelines(self, lines: Any) -> None:
        """Write an iterable of lines through ``write()``."""
        for line in lines:
            self.write(line)

    def flush(self) -> None:
        """Flush the underlying stream."""
        self._stream.flush()

    def isatty(self) -> bool:
        """Return whether the underlying stream is a TTY."""
        return bool(self._stream.isatty())

    def close(self) -> None:
        """Close the underlying stream."""
        self._stream.close()

    def __enter__(self) -> "StreamWrapper":
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()

    def __getattr__(self, name: str) -> Any:
        return getattr(self._stream, name)


def wrap_stream(stream: TextIO) -> StreamWrapper:
    """Return a :class:`StreamWrapper` around ``stream``.

    Example:
        >>> import io
        >>> w = wrap_stream(io.StringIO())
        >>> isinstance(w, StreamWrapper)
        True
    """
    return StreamWrapper(stream)
