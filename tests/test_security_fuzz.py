"""Property-based fuzz tests (dev-only: hypothesis) for TermTint."""

import pytest

hypothesis = pytest.importorskip("hypothesis")
from hypothesis import given, settings  # noqa: E402
from hypothesis import strategies as st  # noqa: E402

from termtint import (  # noqa: E402
    color256_to_ansi,
    colored,
    enable_color,
    reset_color_state,
    rgb_to_256,
    rgb_to_ansi,
    strip_ansi,
    visible_len,
)


@given(st.text(max_size=200))
@settings(max_examples=100, deadline=None)
def test_fuzz_strip_ansi_and_visible_len(text: str) -> None:
    stripped = strip_ansi(text)
    assert isinstance(stripped, str)
    width = visible_len(text)
    assert isinstance(width, int)
    assert width >= 0


@given(
    st.integers(min_value=0, max_value=255),
    st.integers(min_value=0, max_value=255),
    st.integers(min_value=0, max_value=255),
)
@settings(max_examples=100, deadline=None)
def test_fuzz_rgb_conversions(r: int, g: int, b: int) -> None:
    ansi = rgb_to_ansi((r, g, b))
    assert isinstance(ansi, str)
    c256 = rgb_to_256((r, g, b))
    assert 0 <= c256 <= 255
    assert isinstance(color256_to_ansi(c256), str)


@given(st.text(max_size=50))
@settings(max_examples=100, deadline=None)
def test_fuzz_colored_roundtrip(text: str) -> None:
    enable_color()
    try:
        out = colored(text, "green")
        assert "\033[32m" in out
        assert out.endswith("\033[0m")
    finally:
        reset_color_state()
