"""Tests for TermTint v1.1.0 features."""

import io
import json
import logging
import os
import pickle
import subprocess
import sys

import pytest

from termtint import (
    Style,
    Theme,
    colored,
    disable_color,
    enable_color,
    print_green,
    reset_color_state,
    styled,
)
from termtint.__main__ import main as cli_main
from termtint.logging import ColorFormatter

BRIGHT_NAMES = [
    ("bright_black", "90", "100"),
    ("bright_red", "91", "101"),
    ("bright_green", "92", "102"),
    ("bright_yellow", "93", "103"),
    ("bright_blue", "94", "104"),
    ("bright_magenta", "95", "105"),
    ("bright_cyan", "96", "106"),
    ("bright_white", "97", "107"),
]


@pytest.fixture(autouse=True)
def _color_state():
    enable_color()
    yield
    reset_color_state()


@pytest.mark.parametrize("name,fg_code,bg_code", BRIGHT_NAMES)
def test_bright_colors_all_apis(name, fg_code, bg_code):
    assert colored("hi", name) == f"\033[{fg_code}mhi\033[0m"
    assert colored("hi", bg=name) == f"\033[{bg_code}mhi\033[0m"
    assert styled("hi", color=name, bg=name) == f"\033[{fg_code};{bg_code}mhi\033[0m"

    s = Style(name, bg=name)
    assert s("hi") == f"\033[{fg_code};{bg_code}mhi\033[0m"

    t = Theme({"b": {"color": name, "bg": name}})
    assert t.styled("hi", "b") == f"\033[{fg_code};{bg_code}mhi\033[0m"

    buf = io.StringIO()
    print_green("ok", bg=name, file=buf)
    assert f"\033[32;{bg_code}mok\033[0m" in buf.getvalue()


def test_hex_colors_all_apis():
    assert colored("x", "#ff8800") == "\033[38;2;255;136;0mx\033[0m"
    assert colored("x", "#f80") == "\033[38;2;255;136;0mx\033[0m"
    assert colored("x", "#112233", bg="#aBc") == (
        "\033[38;2;17;34;51;48;2;170;187;204mx\033[0m"
    )
    assert styled("x", color="#00ff00", bg="#000") == (
        "\033[38;2;0;255;0;48;2;0;0;0mx\033[0m"
    )

    s = Style(color="#f00", bg="#00f")
    assert s.rgb == (255, 0, 0)
    assert s.bg_rgb == (0, 0, 255)
    assert s("x") == "\033[38;2;255;0;0;48;2;0;0;255mx\033[0m"

    t = Theme({"hex": {"color": "#00ff00", "bg": "#111"}})
    assert t.styled("x", "hex") == "\033[38;2;0;255;0;48;2;17;17;17mx\033[0m"


def test_hex_color_fallback(monkeypatch):
    monkeypatch.setattr("termtint.core.supports_truecolor", lambda stream=None: False)
    monkeypatch.setattr("termtint.core.supports_256color", lambda stream=None: True)
    out = styled("x", color="#ff0000", fallback=True)
    assert out.startswith("\033[38;5;") and out.endswith("mx\033[0m")

    monkeypatch.setattr("termtint.core.supports_256color", lambda stream=None: False)
    out16 = styled("x", color="#ff0000", fallback=True)
    assert out16 == "\033[31mx\033[0m"


@pytest.mark.parametrize(
    "bad_hex", ["#", "#12", "#1234", "#1234567", "#ggg", "#zzzzzz"]
)
def test_invalid_hex_raises_value_error(bad_hex):
    with pytest.raises(ValueError, match="Invalid hex color"):
        colored("x", bad_hex)
    with pytest.raises(ValueError, match="Invalid background hex color"):
        colored("x", bg=bad_hex)


def test_hex_mutual_exclusivity():
    with pytest.raises(ValueError, match="Only one of 'color', 'rgb', or 'color256'"):
        colored("x", color="#ff0000", rgb=(255, 0, 0))
    with pytest.raises(
        ValueError, match="Only one of 'bg', 'bg_rgb', or 'bg_color256'"
    ):
        styled("x", bg="#000", bg_rgb=(0, 0, 0))


def test_did_you_mean_error_suggestions():
    with pytest.raises(ValueError, match="Did you mean 'green'"):
        colored("x", "gren")
    with pytest.raises(ValueError, match="Did you mean 'blue'"):
        colored("x", bg="bleu")
    with pytest.raises(ValueError, match="Did you mean 'bold'"):
        colored("x", "red", style="bpld")
    with pytest.raises(ValueError, match="Did you mean 'italic'"):
        styled("x", style="italc")


def test_style_slots_pickle_and_hash():
    s = Style("bright_cyan", bg="#123", style=["bold", "italic"], fallback=True)
    assert not hasattr(s, "__dict__")
    s2 = pickle.loads(pickle.dumps(s))
    assert s == s2
    assert hash(s) == hash(s2)


def test_color_formatter_colors_and_no_mutation():
    formatter = ColorFormatter("%(levelname)s: %(message)s")
    record = logging.LogRecord(
        "test", logging.WARNING, __file__, 1, "disk low", (), None
    )
    orig_msg = record.msg
    orig_args = record.args
    formatted = formatter.format(record)
    assert "\033[" in formatted and "disk low" in formatted
    assert record.msg == orig_msg
    assert record.args == orig_args


def test_color_formatter_respects_non_tty():
    reset_color_state()
    buf = io.StringIO()
    formatter = ColorFormatter("%(levelname)s: %(message)s", stream=buf)
    record = logging.LogRecord("test", logging.ERROR, __file__, 1, "boom", (), None)
    assert formatter.format(record) == "ERROR: boom"


def test_color_formatter_respects_disable_color():
    disable_color()
    formatter = ColorFormatter("%(levelname)s: %(message)s")
    record = logging.LogRecord("test", logging.INFO, __file__, 1, "hi", (), None)
    assert formatter.format(record) == "INFO: hi"


def test_cli_flags(capsys):
    assert cli_main(["--version"]) == 0
    assert "termtint " in capsys.readouterr().out

    assert cli_main(["--list-json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert "bright_red" in data["colors"]
    assert "bold" in data["styles"]
    assert "success" in data["theme_roles"]
    assert "termtint.agent" in data["optional_modules"]

    assert cli_main(["--schema"]) == 0
    schema = json.loads(capsys.readouterr().out)
    assert "$schema" in schema and "properties" in schema

    assert cli_main(["--demo"]) == 0
    demo_out = capsys.readouterr().out
    assert "Standard Colors:" in demo_out
    assert "Bright Colors:" in demo_out
    assert "Styles:" in demo_out
    assert "Theme Roles:" in demo_out


def test_lazy_imports_not_loaded():
    code = (
        "import sys; import termtint; "
        "bad = [m for m in ('logging', 'difflib', 'argparse', 'json') "
        "if m in sys.modules]; "
        "assert not bad, f'unexpectedly loaded: {bad}'"
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = "src"
    res = subprocess.run(
        [sys.executable, "-c", code],
        env=env,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
