"""Small console UI helpers."""

from __future__ import annotations

import sys


class C:
    """ANSI color constants."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    GRAY = "\033[90m"
    WHITE = "\033[97m"


def enable_windows_ansi() -> None:
    """Enable ANSI color support on older Windows consoles when possible."""

    try:
        import colorama  # type: ignore

        colorama.just_fix_windows_console()
    except Exception:
        pass


def line(char: str = "─", width: int = 72) -> str:
    return char * width


def log(message: str, *, enabled: bool = False) -> None:
    if enabled:
        print(f"{C.GRAY}[agent] {message}{C.RESET}", file=sys.stderr, flush=True)


def print_step(title: str, body: str | None = None, color: str = C.CYAN) -> None:
    print(f"{color}▶ {title}{C.RESET}")
    if body:
        print(f"  {body}")
