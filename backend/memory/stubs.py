"""Stub memory store. Nothing is written, recalled, or forgotten."""

from __future__ import annotations

from memory.interfaces import MemoryRecord


class MemoryNotReady(RuntimeError):
    """Raised when a caller tries to mutate memory before the store is wired."""


class StubMemoryStore:
    def remember(self, user_id: str | None, record: MemoryRecord) -> MemoryRecord:
        raise MemoryNotReady("Memory store is a stub. Nothing is written.")

    def recall(self, user_id: str | None, query: str) -> list[MemoryRecord]:
        return []

    def forget(self, user_id: str | None, memory_id: str) -> None:
        raise MemoryNotReady("Memory store is a stub. Nothing is forgotten.")


def get_memory_store() -> StubMemoryStore:
    return StubMemoryStore()
