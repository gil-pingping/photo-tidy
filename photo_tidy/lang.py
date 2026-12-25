"""Terminal, error and helper-app text follows the Mac's language: Korean on a Korean Mac, English otherwise.

The web page picks its own language in the browser (static/index.html).
"""
from __future__ import annotations

import os
import re
import subprocess
from functools import cache


def detect(run=subprocess.run) -> str:
    """"ko" or "en". Asks macOS rather than $LANG first: login items start without $LANG."""
    try:
        out = run(["defaults", "read", "-g", "AppleLanguages"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        out = ""
    first = re.search(r"[A-Za-z]{2,}", out) or re.search(r"[A-Za-z]{2,}", os.environ.get("LANG", ""))
    return "ko" if first and first[0].lower() == "ko" else "en"


@cache
def current() -> str:
    return detect()


def L(ko: str, en: str) -> str:
    return ko if current() == "ko" else en


def plural(n: int, one: str, many: str | None = None) -> str:
    """English counts: "1 photo", "1,200 photos"."""
    return f"{n:,} {one if n == 1 else many or one + 's'}"
