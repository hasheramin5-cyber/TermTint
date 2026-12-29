"""Optional logging formatter for TermTint (not imported by default).

Example:
    >>> import logging
    >>> from termtint.logging import ColorFormatter
    >>> handler = logging.StreamHandler()
    >>> handler.setFormatter(ColorFormatter("%(levelname)s: %(message)s"))
"""

import logging
from typing import Literal, TextIO

from termtint.core import styled
from termtint.theme import get_theme

_LEVEL_ROLES: dict[int, str] = {
    logging.DEBUG: "muted",
    logging.INFO: "info",
    logging.WARNING: "warning",
    logging.ERROR: "error",
    logging.CRITICAL: "error",
}


class ColorFormatter(logging.Formatter):
    """Logging formatter that colors formatted output using the active Theme.

    Respects color detection for the provided stream and never mutates the
    original ``LogRecord``.

    Example:
        >>> formatter = ColorFormatter("%(levelname)s: %(message)s")
    """

    def __init__(
        self,
        fmt: str | None = None,
        datefmt: str | None = None,
        style: Literal["%", "{", "$"] = "%",
        stream: TextIO | None = None,
    ) -> None:
        """Initialize a ColorFormatter.

        Args:
            fmt: Standard ``logging.Formatter`` format string.
            datefmt: Optional date format string.
            style: Format string style (``'%'``, ``'{'``, or ``'$'``).
            stream: Optional target stream for TTY/color capability detection.
        """
        super().__init__(fmt=fmt, datefmt=datefmt, style=style)
        self.stream = stream

    def format(self, record: logging.LogRecord) -> str:
        """Format a LogRecord and apply the theme role for its level.

        Args:
            record: LogRecord instance to format (never mutated).

        Returns:
            str: Formatted log message, ANSI-colored when stream supports color.
        """
        message = super().format(record)
        role = _LEVEL_ROLES.get(record.levelno)
        if role is None:
            return message
        if role not in get_theme():
            return message
        return styled(message, theme=role, stream=self.stream)
