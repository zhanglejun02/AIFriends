"""Hybrid memory index.

Vector search is the preferred path when embeddings exist. Keyword search is
the fallback, and also runs beside vectors so exact wording still matches.
"""

from __future__ import annotations

import math

from memory.embeddings import get_embedding_provider
from memory.models import Memory


def keyword_match(query: str, content: str) -> bool:
    needle = (query or "").strip().lower()
    haystack = (content or "").lower()
    if not needle or not haystack:
        return False
    if needle in haystack or haystack in needle:
        return True
    longest = min(len(needle), 6)
    for size in range(longest, 1, -1):
        for index in range(len(needle) - size + 1):
            piece = needle[index:index + size]
            if piece.strip() and piece in haystack:
                return True
    return False


def _cosine(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


class MemoryIndex:
    def search(self, user_id: str, query: str, limit: int = 8) -> list[Memory]:
        rows = list(
            Memory.objects.filter(user_id=user_id, status="active").exclude(sensitivity="secret")
        )
        if not rows:
            return []
        query = (query or "").strip()
        if not query:
            return rows[:limit]

        keyword_hits = [row for row in rows if keyword_match(query, row.content)]
        provider = get_embedding_provider()
        query_vector = provider.embed(query)
        scored: dict[int, float] = {}
        if query_vector:
            for row in rows:
                if isinstance(row.embedding, list) and row.embedding:
                    scored[row.pk] = _cosine(query_vector, row.embedding)
        for row in keyword_hits:
            scored[row.pk] = max(scored.get(row.pk, 0.0), 0.55)
        if not scored:
            return keyword_hits[:limit]
        ranked = sorted(rows, key=lambda row: scored.get(row.pk, 0.0), reverse=True)
        return [row for row in ranked if scored.get(row.pk, 0.0) > 0][:limit]


def get_memory_index() -> MemoryIndex:
    return MemoryIndex()
