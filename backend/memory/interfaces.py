"""Memory contracts.

Keep lifetimes separate:
- session window: what this conversation just said
- curated long-term memory: stable preferences, constraints, identity facts
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class MemoryRecord:
    memory_id: str
    kind: str
    content: str
    source: str
    status: str = "active"
    sensitivity: str = "normal"
    session_id: str = ""
    turn_id: str = ""
    pinned: bool = False
    do_not_mention: bool = False


class MemoryStore(Protocol):
    def remember(self, user_id: str | None, record: MemoryRecord) -> MemoryRecord:
        """Write a curated memory."""

    def recall(self, user_id: str | None, query: str) -> list[MemoryRecord]:
        """Return memories relevant to the query."""

    def forget(self, user_id: str | None, memory_id: str) -> None:
        """Remove or supersede a memory and block its source turns from search."""
