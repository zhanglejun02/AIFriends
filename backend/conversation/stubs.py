"""Compatibility import. Conversations now persist for signed-in users."""

from conversation.store import DjangoConversationStore, get_conversation_store

StubConversationStore = DjangoConversationStore


class ConversationNotReady(RuntimeError):
    """Raised only by older callers that still expect a stub refusal."""
