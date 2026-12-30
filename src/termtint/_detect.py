"""Terminal color capability detection and state management."""

import os
import sys


def enable_vt_mode() -> bool:
    """Enable Virtual Terminal processing lazily on Windows consoles."""
    if sys.platform != "win32":
        return False
    from termtint._windows import enable_vt_mode as _win_enable_vt_mode

    return _win_enable_vt_mode()


class ColorState:
    """Enumeration-style constants for explicit color configuration state."""

    AUTO = 0
    ENABLED = 1
    DISABLED = 2


_ENV_KEYS = (
    "NO_COLOR",
    "FORCE_COLOR",
    "CLICOLOR",
    "CLICOLOR_FORCE",
    "TERM",
    "COLORTERM",
    "WT_SESSION",
    "ANSICON",
    "ConEmuANSI",
)

_current_state: int = ColorState.AUTO
_cached_auto: tuple[object, tuple[object, ...], bool] | None = None

_raw_env_initialized: bool = False
_raw_env_obj: object = None
_raw_env_data: dict[object, object] | None = None
_rk_no_color: object = None
_rk_force_color: object = None
_rk_clicolor: object = None
_rk_clicolor_force: object = None
_rk_term: object = None
_rk_colorterm: object = None
_rk_wt_session: object = None
_rk_ansicon: object = None
_rk_conemu: object = None
_rv_empty: object = ""
_rv_zero: object = "0"
_rv_force_true: tuple[object, ...] = ("1", "2", "3", "true", "TRUE")
_rv_clicolor_true: tuple[object, ...] = ("1", "true", "TRUE")
_rv_dumb: object = "dumb"
_rv_truecolor: tuple[object, ...] = ("truecolor", "24bit")


def _init_raw_env() -> None:
    """Lazily bind C-level dict access to os.environ when available."""
    global _raw_env_initialized, _raw_env_obj, _raw_env_data
    global _rk_no_color, _rk_force_color, _rk_clicolor, _rk_clicolor_force
    global _rk_term, _rk_colorterm, _rk_wt_session, _rk_ansicon, _rk_conemu
    global _rv_empty, _rv_zero, _rv_force_true, _rv_clicolor_true
    global _rv_dumb, _rv_truecolor

    _raw_env_initialized = True
    env = os.environ
    data = getattr(env, "_data", None)
    enc_k = getattr(env, "encodekey", None)
    enc_v = getattr(env, "encodevalue", None)
    if not (isinstance(data, dict) and callable(enc_k) and callable(enc_v)):
        return

    _raw_env_obj = env
    _raw_env_data = data
    _rk_no_color = enc_k("NO_COLOR")
    _rk_force_color = enc_k("FORCE_COLOR")
    _rk_clicolor = enc_k("CLICOLOR")
    _rk_clicolor_force = enc_k("CLICOLOR_FORCE")
    _rk_term = enc_k("TERM")
    _rk_colorterm = enc_k("COLORTERM")
    _rk_wt_session = enc_k("WT_SESSION")
    _rk_ansicon = enc_k("ANSICON")
    _rk_conemu = enc_k("ConEmuANSI")
    _rv_empty = enc_v("")
    _rv_zero = enc_v("0")
    _rv_force_true = tuple(enc_v(v) for v in ("1", "2", "3", "true", "TRUE"))
    _rv_clicolor_true = tuple(enc_v(v) for v in ("1", "true", "TRUE"))
    _rv_dumb = enc_v("dumb")
    _rv_truecolor = (enc_v("truecolor"), enc_v("24bit"))


def _env_snapshot() -> tuple[object, ...]:
    """Return a hashable snapshot of color-detection environment variables."""
    if not _raw_env_initialized:
        _init_raw_env()
    env = os.environ
    data = _raw_env_data
    if env is _raw_env_obj and data is not None:
        g = data.get
        return (
            g(_rk_no_color),
            g(_rk_force_color),
            g(_rk_clicolor),
            g(_rk_clicolor_force),
            g(_rk_term),
            g(_rk_colorterm),
            g(_rk_wt_session),
            g(_rk_ansicon),
            g(_rk_conemu),
        )
    return tuple(env.get(k) for k in _ENV_KEYS)


def set_color_state(state: int) -> None:
    """Set explicit color state.

    Args:
        state: The ColorState constant to set (AUTO, ENABLED, or DISABLED).
    """
    global _current_state, _cached_auto
    _current_state = state
    _cached_auto = None


def get_color_state() -> int:
    """Get current color state.

    Returns:
        int: Current ColorState constant.
    """
    return _current_state


def reset_color_state() -> None:
    """Reset color state to AUTO mode."""
    set_color_state(ColorState.AUTO)


def should_color(stream: object = None) -> bool:
    """Determine whether color output should be enabled.

    Args:
        stream: Optional file stream to check. Defaults to sys.stdout.

    Returns:
        bool: True if colors should be output, False otherwise.
    """
    state = _current_state
    if state == ColorState.ENABLED:
        return True
    if state == ColorState.DISABLED:
        return False

    global _cached_auto
    target_stream = stream if stream is not None else sys.stdout

    if target_stream is sys.stdout:
        env_key = _env_snapshot()
        cached = _cached_auto
        if cached is not None and cached[0] is target_stream and cached[1] == env_key:
            return cached[2]
        res = _detect_color_support(target_stream)
        _cached_auto = (target_stream, env_key, res)
        return res

    return _detect_color_support(target_stream)


def _detect_color_support(stream: object) -> bool:
    """Perform actual environment and terminal detection.

    Args:
        stream: File-like stream to inspect for TTY support.

    Returns:
        bool: True if terminal supports color output, False otherwise.
    """
    if not _raw_env_initialized:
        _init_raw_env()
    env = os.environ
    data = _raw_env_data
    if env is _raw_env_obj and data is not None:
        g = data.get
        # 1. Respect NO_COLOR standard (https://no-color.org)
        if g(_rk_no_color, _rv_empty) != _rv_empty:
            return False

        # 2. Check explicit force / disable environment flags
        force_val = g(_rk_force_color)
        if force_val == _rv_zero:
            return False
        if force_val in _rv_force_true:
            return True
        if g(_rk_clicolor_force) in _rv_clicolor_true:
            return True
        if g(_rk_clicolor) == _rv_zero:
            return False

        # 3. Check stream TTY capability
        try:
            isatty = getattr(stream, "isatty", None)
            if not callable(isatty) or not isatty():
                return False
        except Exception:
            return False

        # 4. Check TERM environment variable
        term_raw = g(_rk_term, _rv_empty)
        if isinstance(term_raw, (str, bytes)) and term_raw.lower() == _rv_dumb:
            return False

        # 5. Windows specific console checks
        if sys.platform == "win32":
            if (
                _rk_wt_session in data
                or _rk_ansicon in data
                or _rk_conemu in data
            ):
                return True
            ct_raw = g(_rk_colorterm, _rv_empty)
            if (
                isinstance(ct_raw, (str, bytes))
                and ct_raw.lower() in _rv_truecolor
            ):
                return True
            return enable_vt_mode()

        return True

    # 1. Respect NO_COLOR standard (https://no-color.org)
    if env.get("NO_COLOR", "") != "":
        return False

    # 2. Check explicit force / disable environment flags
    force_color = env.get("FORCE_COLOR")
    if force_color == "0":
        return False
    if force_color in ("1", "2", "3", "true", "TRUE"):
        return True
    if env.get("CLICOLOR_FORCE") in ("1", "true", "TRUE"):
        return True
    if env.get("CLICOLOR") == "0":
        return False

    # 3. Check stream TTY capability
    try:
        isatty = getattr(stream, "isatty", None)
        if not callable(isatty) or not isatty():
            return False
    except Exception:
        return False

    # 4. Check TERM environment variable
    term = env.get("TERM", "").lower()
    if term == "dumb":
        return False

    # 5. Windows specific console checks
    if sys.platform == "win32":
        if any(name in env for name in ("WT_SESSION", "ANSICON", "ConEmuANSI")):
            return True
        colorterm = env.get("COLORTERM", "").lower()
        if colorterm in ("truecolor", "24bit"):
            return True
        return enable_vt_mode()

    return True


def supports_color(stream: object = None) -> bool:
    """Determine whether the terminal or stream supports color output.

    Args:
        stream: Optional file stream to check. Defaults to sys.stdout.

    Returns:
        bool: True if colors are supported and enabled, False otherwise.
    """
    return should_color(stream=stream)


def supports_256color(stream: object = None) -> bool:
    """Determine whether the terminal or stream supports 256-color ANSI output.

    Args:
        stream: Optional file stream to check. Defaults to sys.stdout.

    Returns:
        bool: True if 256-color output is supported, False otherwise.
    """
    if not supports_color(stream=stream):
        return False

    if os.environ.get("FORCE_COLOR") in ("2", "3"):
        return True

    colorterm = os.environ.get("COLORTERM", "").lower()
    if colorterm in ("truecolor", "24bit"):
        return True

    term = os.environ.get("TERM", "").lower()
    if "256color" in term or term.endswith("-256"):
        return True
    if term in (
        "xterm-kitty",
        "alacritty",
        "foot",
        "wezterm",
        "ghostty",
        "screen-256color",
        "tmux-256color",
    ):
        return True

    if sys.platform == "win32":
        if any(env in os.environ for env in ("WT_SESSION", "ANSICON", "ConEmuANSI")):
            return True
        return enable_vt_mode()

    return False


def supports_truecolor(stream: object = None) -> bool:
    """Determine whether the terminal or stream supports 24-bit True Color (RGB).

    Args:
        stream: Optional file stream to check. Defaults to sys.stdout.

    Returns:
        bool: True if 24-bit True Color is supported, False otherwise.
    """
    if not supports_color(stream=stream):
        return False

    if os.environ.get("FORCE_COLOR") == "3":
        return True

    colorterm = os.environ.get("COLORTERM", "").lower()
    if colorterm in ("truecolor", "24bit"):
        return True

    term = os.environ.get("TERM", "").lower()
    if term in (
        "xterm-kitty",
        "alacritty",
        "foot",
        "wezterm",
        "ghostty",
        "iterm2",
    ):
        return True
    if term.startswith("xterm-direct"):
        return True

    if sys.platform == "win32":
        if "WT_SESSION" in os.environ:
            return True
        try:
            win_ver = sys.getwindowsversion()
            if getattr(win_ver, "build", 0) >= 14393:
                return enable_vt_mode()
        except Exception:
            return False

    return False
