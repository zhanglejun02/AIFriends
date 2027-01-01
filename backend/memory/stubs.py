"""Compatibility import. Memory now persists for signed-in users."""

from memory.store import DjangoMemoryStore, MemoryAuthRequired, MemoryNotFound, get_memory_store

StubMemoryStore = DjangoMemoryStore


class MemoryNotReady(RuntimeError):
    """Raised only by older callers that still expect a stub refusal."""
