"""Tests for optional termtint.themegen module."""

import pytest

from termtint.themegen import adjust_for_contrast, contrast_ratio, generate_theme


def test_contrast_ratio_black_white() -> None:
    assert round(contrast_ratio((255, 255, 255), (0, 0, 0)), 1) == 21.0
    assert contrast_ratio((100, 100, 100), (100, 100, 100)) == 1.0


def test_adjust_for_contrast_dark_and_light() -> None:
    dark_bg = (18, 18, 18)
    fg = adjust_for_contrast((30, 30, 30), dark_bg, 4.5)
    assert contrast_ratio(fg, dark_bg) >= 4.5

    light_bg = (255, 255, 255)
    fg2 = adjust_for_contrast((240, 240, 240), light_bg, 4.5)
    assert contrast_ratio(fg2, light_bg) >= 4.5

    already = (255, 255, 255)
    assert adjust_for_contrast(already, dark_bg, 4.5) == already

    with pytest.raises(ValueError):
        adjust_for_contrast((0, 0, 0), dark_bg, 0.5)


@pytest.mark.parametrize(
    "bg,bg_rgb", [("dark", (18, 18, 18)), ("light", (255, 255, 255))]
)
def test_generate_theme_wcag_roles(bg: str, bg_rgb: tuple[int, int, int]) -> None:
    theme = generate_theme("#3366cc", background=bg, min_ratio=4.5)  # type: ignore[arg-type]
    for role in ("brand", "success", "error", "warning", "info", "muted"):
        assert role in theme
        rgb = theme.get_role(role)["rgb"]
        assert contrast_ratio(rgb, bg_rgb) >= 4.5


def test_generate_theme_rgb_tuple_and_invalid_bg() -> None:
    theme = generate_theme((200, 80, 120), background="dark")
    assert "brand" in theme
    with pytest.raises(ValueError, match="must be 'dark' or 'light'"):
        generate_theme("#3366cc", background="sepia")  # type: ignore[arg-type]
