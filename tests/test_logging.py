"""Tests for optional termtint.logging structured formatter."""

import io
import json
import logging

from termtint import disable_color, enable_color, reset_color_state
from termtint.logging import ColorFormatter


def _make_record(level: int = logging.INFO, msg: str = "hello", **extra: object):
    record = logging.LogRecord("svc.api", level, __file__, 10, msg, (), None)
    for k, v in extra.items():
        setattr(record, k, v)
    return record


def test_structured_fields_and_logger_color_no_mutation() -> None:
    enable_color()
    try:
        fmt = ColorFormatter(
            "%(levelname)s %(name)s: %(message)s",
            color_logger=True,
            fields=True,
        )
        rec = _make_record(logging.INFO, "ok", req_id="abc", status=200)
        orig_msg = rec.msg
        orig_args = rec.args
        orig_level = rec.levelname
        orig_name = rec.name
        out = fmt.format(rec)
        assert "\x1b[36msvc.api\x1b[0m" in out
        assert "req_id=abc" in out and "status=200" in out
        assert rec.msg == orig_msg
        assert rec.args == orig_args
        assert rec.levelname == orig_level
        assert rec.name == orig_name
        assert rec.__dict__["req_id"] == "abc"
        assert rec.__dict__["status"] == 200
    finally:
        reset_color_state()


def test_json_mode_never_colors_and_includes_fields() -> None:
    enable_color()
    try:
        fmt = ColorFormatter(json_mode=True)
        rec = _make_record(logging.ERROR, "failed", code=500)
        out = fmt.format(rec)
        assert "\x1b[" not in out
        data = json.loads(out)
        assert data["level"] == "ERROR"
        assert data["logger"] == "svc.api"
        assert data["message"] == "failed"
        assert data["fields"] == {"code": "500"}
    finally:
        reset_color_state()


def test_non_tty_and_disabled_plain() -> None:
    disable_color()
    try:
        fmt = ColorFormatter("%(levelname)s: %(message)s", stream=io.StringIO())
        rec = _make_record(logging.WARNING, "careful")
        assert fmt.format(rec) == "WARNING: careful"
    finally:
        reset_color_state()


def test_unmapped_level_returns_plain() -> None:
    enable_color()
    try:
        fmt = ColorFormatter("%(message)s")
        rec = logging.LogRecord("app", 5, __file__, 1, "trace", (), None)
        assert fmt.format(rec) == "trace"
    finally:
        reset_color_state()
