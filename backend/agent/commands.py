"""Explicit memory commands the companion can honor without a model."""

from __future__ import annotations

import re

REMEMBER_PATTERNS = (
    re.compile(r"^(?:请)?记住[:：\s]*(.+)$"),
    re.compile(r"^帮我记住[:：\s]*(.+)$"),
)
FORGET_PATTERNS = (
    re.compile(r"^(?:请)?(?:忘掉|忘记)[:：\s]*(.+)$"),
    re.compile(r"^别再记(?:住)?[:：\s]*(.+)$"),
)
LIST_PATTERNS = (
    re.compile(r"你记得什么"),
    re.compile(r"你记住了什么"),
    re.compile(r"你都记得什么"),
)


def parse_memory_command(message: str) -> tuple[str, str] | None:
    text = (message or "").strip()
    if not text:
        return None
    for pattern in LIST_PATTERNS:
        if pattern.search(text):
            return ("list", "")
    for pattern in REMEMBER_PATTERNS:
        match = pattern.match(text)
        if match:
            return ("remember", match.group(1).strip())
    for pattern in FORGET_PATTERNS:
        match = pattern.match(text)
        if match:
            return ("forget", match.group(1).strip())
    return None
