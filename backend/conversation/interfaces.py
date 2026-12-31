"""Conversation contracts: sessions and the messages inside one exchange."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ConversationTurn:
    role: str
    content: str


@dataclass(frozen=True)
class ConversationSession:
    session_id: str
    title: str
    turns: tuple[ConversationTurn, ...] = field(default_factory=tuple)


class ConversationStore(Protocol):
    def list_sessions(self, user_id: str | None) -> list[ConversationSession]:
        """Return sessions that belong to this user."""

    def get_session(self, session_id: str) -> ConversationSession | None:
        """Return one session, or None when it does not exist."""

    def append_turn(self, session_id: str, turn: ConversationTurn) -> ConversationSession:
        """Persist one turn. Stub implementations must refuse to pretend this works."""
