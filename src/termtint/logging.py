"""Optional structured logging formatter for TermTint (not imported by default).

Example:
    >>> import logging
    >>> from termtint.logging import ColorFormatter
    >>> handler = logging.StreamHandler()
    >>> handler.setFormatter(ColorFormatter("%(levelname)s: %(message)s"))
"""

import logging
from typing import Literal, TextIO

from termtint.core import colored, styled
from termtint.theme import get_theme

_LEVEL_ROLES: dict[int, str] = {
    logging.DEBUG: "muted",
    logging.INFO: "info",
    logging.WARNING: "warning",
    logging.ERROR: "error",
    logging.CRITICAL: "error",
}

_STANDARD_ATTRS = frozenset(
    logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys()
) | {"message", "asctime"}


def _extra_fields(record: logging.LogRecord) -> dict[str, object]:
    return {
        k: v
        for k, v in record.__dict__.items()
        if k not in _STANDARD_ATTRS and not k.startswith("_")
    }


class ColorFormatter(logging.Formatter):
    """Logging formatter with theme-colored levels, fields, and JSON mode.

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
        color_logger: bool = False,
        fields: bool = False,
        json_mode: bool = False,
    ) -> None:
        """Initialize a ColorFormatter.

        Args:
            fmt: Standard ``logging.Formatter`` format string.
            datefmt: Optional date format string.
            style: Format string style (``'%'``, ``'{'``, or ``'$'``).
            stream: Optional target stream for TTY/color capability detection.
            color_logger: Color the logger name in cyan when color is enabled.
            fields: Append extra ``LogRecord`` attributes as ``key=value``.
            json_mode: Emit JSON-formatted records (never ANSI-colored).
        """
        super().__init__(fmt=fmt, datefmt=datefmt, style=style)
        self.stream = stream
        self.color_logger = color_logger
        self.fields = fields
        self.json_mode = json_mode

    def format(self, record: logging.LogRecord) -> str:
        """Format a LogRecord without mutating it.

        Example:
            >>> import logging
            >>> r = logging.LogRecord("app", logging.INFO, "", 1, "ok", (), None)
            >>> "ok" in ColorFormatter().format(r)
            True
        """
        extras = _extra_fields(record)
        if self.json_mode:
            import json

            payload: dict[str, object] = {
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
            }
            if record.exc_info:
                payload["exc_info"] = self.formatException(record.exc_info)
            if extras:
                payload["fields"] = {k: str(v) for k, v in extras.items()}
            return json.dumps(payload)

        message = super().format(record)
        if self.color_logger and record.name and record.name in message:
            colored_name = colored(record.name, "cyan", stream=self.stream)
            message = message.replace(record.name, colored_name, 1)

        if self.fields and extras:
            kv = " ".join(f"{k}={v}" for k, v in sorted(extras.items()))
            message = f"{message} {kv}"

        role = _LEVEL_ROLES.get(record.levelno)
        if role is None or role not in get_theme():
            return message
        return styled(message, theme=role, stream=self.stream)
