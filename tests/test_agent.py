"""Tests for optional termtint.agent module."""

from termtint import is_color_enabled, reset_color_state
from termtint.agent import (
    CI_OR_AGENT_ENV_VARS,
    configure_for_agent,
    is_ci_or_agent,
)


def _clear_all(monkeypatch) -> None:
    for name in CI_OR_AGENT_ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_is_ci_or_agent_false_when_clean(monkeypatch) -> None:
    _clear_all(monkeypatch)
    assert is_ci_or_agent() is False
    reset_color_state()
    assert configure_for_agent() is False


def test_is_ci_or_agent_ignores_falsy(monkeypatch) -> None:
    _clear_all(monkeypatch)
    monkeypatch.setenv("CI", "false")
    monkeypatch.setenv("GITHUB_ACTIONS", "0")
    monkeypatch.setenv("CLAUDECODE", "")
    assert is_ci_or_agent() is False


def test_is_ci_or_agent_detects_and_disables_color(monkeypatch) -> None:
    _clear_all(monkeypatch)
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    assert is_ci_or_agent() is True
    try:
        assert configure_for_agent() is True
        assert is_color_enabled() is False
    finally:
        reset_color_state()
