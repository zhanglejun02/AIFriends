"""Stub conversation store. No session is persisted."""

from __future__ import annotations

from conversation.interfaces import ConversationSession, ConversationTurn


class ConversationNotReady(RuntimeError):
    """Raised when a caller tries to persist a turn before the store is wired."""


class StubConversationStore:
    def list_sessions(self, user_id: str | None) -> list[ConversationSession]:
        return []

    def get_session(self, session_id: str) -> ConversationSession | None:
        return None

    def append_turn(self, session_id: str, turn: ConversationTurn) -> ConversationSession:
        raise ConversationNotReady(
            "Conversation store is a stub. Turns are not saved and no model is called."
        )


def get_conversation_store() -> StubConversationStore:
    return StubConversationStore()
