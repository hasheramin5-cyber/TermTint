"""Optional CI and AI-agent environment detection (lazy import).

Checks only officially documented CI/agent environment variables:
``CI``, ``GITHUB_ACTIONS``, ``GITLAB_CI``, ``CIRCLECI``, ``TRAVIS``,
``BUILDKITE``, ``TF_BUILD``, ``CLAUDECODE``, ``CODEX_CI``, ``CURSOR_AGENT``.

Example:
    >>> from termtint.agent import is_ci_or_agent
    >>> isinstance(is_ci_or_agent(), bool)
    True
"""

import os

from termtint.core import disable_color

CI_OR_AGENT_ENV_VARS: tuple[str, ...] = (
    "CI",
    "GITHUB_ACTIONS",
    "GITLAB_CI",
    "CIRCLECI",
    "TRAVIS",
    "BUILDKITE",
    "TF_BUILD",
    "CLAUDECODE",
    "CODEX_CI",
    "CURSOR_AGENT",
)

_FALSY = frozenset({"", "0", "false", "no", "off"})


def is_ci_or_agent() -> bool:
    """Return True when running inside a documented CI runner or AI agent.

    Example:
        >>> import os
        >>> from termtint.agent import is_ci_or_agent
        >>> isinstance(is_ci_or_agent(), bool)
        True
    """
    env = os.environ
    for name in CI_OR_AGENT_ENV_VARS:
        val = env.get(name)
        if val is not None and val.strip().lower() not in _FALSY:
            return True
    return False


def configure_for_agent() -> bool:
    """Disable ANSI color output if running in a CI runner or AI agent.

    Returns:
        bool: True if color output was disabled, False otherwise.

    Example:
        >>> from termtint.agent import configure_for_agent
        >>> isinstance(configure_for_agent(), bool)
        True
    """
    if is_ci_or_agent():
        disable_color()
        return True
    return False
