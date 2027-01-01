"""Embedding seam. No provider is configured in this pass."""

from __future__ import annotations


class NullEmbeddingProvider:
    name = ""

    def embed(self, text: str) -> list[float] | None:
        return None


def get_embedding_provider() -> NullEmbeddingProvider:
    return NullEmbeddingProvider()
