"""Database-backed conversation store. Anonymous callers see nothing."""

from __future__ import annotations

from conversation.interfaces import ConversationSession, ConversationTurn
from conversation.models import ConversationSession as SessionRow
from conversation.models import ConversationTurn as TurnRow
from memory.index import keyword_match


def _session_from_row(row: SessionRow, include_turns: bool = True) -> ConversationSession:
    turns = ()
    if include_turns:
        turns = tuple(
            ConversationTurn(
                role=item.role,
                content=item.content,
                turn_id=str(item.pk),
                search_blocked=item.search_blocked,
            )
            for item in row.turns.all()
        )
    return ConversationSession(
        session_id=str(row.pk),
        title=row.title,
        turns=turns,
        archived=row.archived,
    )


class DjangoConversationStore:
    def list_sessions(self, user_id: str | None) -> list[ConversationSession]:
        if not user_id:
            return []
        rows = SessionRow.objects.filter(user_id=user_id, archived=False)
        return [_session_from_row(row, include_turns=False) for row in rows]

    def get_session(self, session_id: str, user_id: str | None = None) -> ConversationSession | None:
        if not user_id or not session_id or session_id == "draft":
            return None
        try:
            row = SessionRow.objects.prefetch_related("turns").get(pk=session_id, user_id=user_id)
        except (SessionRow.DoesNotExist, ValueError, TypeError):
            return None
        return _session_from_row(row)

    def create_session(self, user_id: str, title: str = "一段对话") -> ConversationSession:
        row = SessionRow.objects.create(user_id=user_id, title=title[:120] or "一段对话")
        return _session_from_row(row)

    def append_turn(self, session_id: str, turn: ConversationTurn) -> ConversationSession:
        row = SessionRow.objects.get(pk=session_id)
        TurnRow.objects.create(session=row, role=turn.role, content=turn.content)
        if row.title == "一段对话" and turn.role == "user":
            row.title = turn.content.strip()[:40] or row.title
        row.save(update_fields=["title", "updated_at"])
        row = SessionRow.objects.prefetch_related("turns").get(pk=row.pk)
        return _session_from_row(row)

    def search_turns(
        self,
        user_id: str,
        query: str,
        limit: int = 5,
        exclude_turn_id: str | None = None,
    ) -> list[dict]:
        if not user_id or not query.strip():
            return []
        rows = TurnRow.objects.filter(
            session__user_id=user_id,
            session__archived=False,
            search_blocked=False,
        )
        if exclude_turn_id:
            rows = rows.exclude(pk=exclude_turn_id)
        matched = [
            item
            for item in rows.select_related("session").order_by("-created_at")
            if keyword_match(query, item.content)
        ][:limit]
        return [
            {
                "turn_id": str(item.pk),
                "session_id": str(item.session_id),
                "role": item.role,
                "content": item.content,
            }
            for item in matched
        ]


def get_conversation_store() -> DjangoConversationStore:
    return DjangoConversationStore()
