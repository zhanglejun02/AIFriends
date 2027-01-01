"""Conversation contracts: sessions and the messages inside one exchange."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ConversationTurn:
    role: str
    content: str
    turn_id: str | None = None
    search_blocked: bool = False


@dataclass(frozen=True)
class ConversationSession:
    session_id: str
    title: str
    turns: tuple[ConversationTurn, ...] = field(default_factory=tuple)
    archived: bool = False


class ConversationStore(Protocol):
    def list_sessions(self, user_id: str | None) -> list[ConversationSession]:
        """Return sessions that belong to this user."""

    def get_session(self, session_id: str, user_id: str | None = None) -> ConversationSession | None:
        """Return one session, or None when it does not exist."""

    def create_session(self, user_id: str, title: str = "一段对话") -> ConversationSession:
        """Create a session owned by this user."""

    def append_turn(self, session_id: str, turn: ConversationTurn) -> ConversationSession:
        """Persist one turn."""

    def search_turns(
        self,
        user_id: str,
        query: str,
        limit: int = 5,
        exclude_turn_id: str | None = None,
    ) -> list[dict]:
        """Search saved turns, skipping search-blocked source text."""
