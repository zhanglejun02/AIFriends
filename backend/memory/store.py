"""Database-backed memory store."""

from __future__ import annotations

from django.utils import timezone

from conversation.models import ConversationTurn
from memory.embeddings import get_embedding_provider
from memory.index import get_memory_index
from memory.interfaces import MemoryRecord
from memory.models import Memory, MemorySettings

SENSITIVE_MARKERS = (
    "病",
    "医院",
    "过敏",
    "药",
    "健康",
    "工资",
    "存款",
    "银行",
    "财务",
    "欠",
    "恋爱",
    "分手",
    "亲密",
    "结婚",
    "离婚",
)


class MemoryAuthRequired(RuntimeError):
    """Raised when a caller tries to write memory without a signed-in user."""


class MemoryNotFound(RuntimeError):
    """Raised when a memory does not belong to this user."""


def classify_sensitivity(content: str) -> str:
    text = content or ""
    if any(marker in text for marker in SENSITIVE_MARKERS):
        return "sensitive"
    return "normal"


def get_or_create_settings(user_id: str) -> MemorySettings:
    settings, _created = MemorySettings.objects.get_or_create(user_id=user_id)
    return settings


def record_from_row(row: Memory) -> MemoryRecord:
    return MemoryRecord(
        memory_id=str(row.pk),
        kind=row.kind,
        content=row.content,
        source=row.source,
        status=row.status,
        sensitivity=row.sensitivity,
        session_id=row.session_id,
        turn_id=row.turn_id,
        pinned=row.pinned,
        do_not_mention=row.do_not_mention,
    )


def serialize_memory(row: Memory) -> dict:
    return {
        "memory_id": str(row.pk),
        "kind": row.kind,
        "content": row.content,
        "source": row.source,
        "status": row.status,
        "sensitivity": row.sensitivity,
        "session_id": row.session_id,
        "turn_id": row.turn_id,
        "pinned": row.pinned,
        "do_not_mention": row.do_not_mention,
        "embedding_model": row.embedding_model,
        "has_embedding": bool(row.embedding),
        "created_at": row.created_at.isoformat(),
        "updated_at": row.updated_at.isoformat(),
    }


def _refresh_embedding(row: Memory) -> None:
    provider = get_embedding_provider()
    vector = provider.embed(row.content)
    row.embedding = vector
    row.embedding_model = provider.name if vector else ""
    row.save(update_fields=["embedding", "embedding_model", "updated_at"])


def _block_source_turns(row: Memory) -> None:
    if row.turn_id:
        ConversationTurn.objects.filter(pk=row.turn_id, session__user_id=row.user_id).update(
            search_blocked=True
        )
    if row.session_id and row.content:
        ConversationTurn.objects.filter(
            session_id=row.session_id,
            session__user_id=row.user_id,
            content__icontains=row.content,
        ).update(search_blocked=True)


class DjangoMemoryStore:
    def remember(self, user_id: str | None, record: MemoryRecord) -> MemoryRecord:
        if not user_id:
            raise MemoryAuthRequired("未登录时不能写入长期记忆。")
        sensitivity = record.sensitivity if record.sensitivity != "normal" else classify_sensitivity(record.content)
        if sensitivity == "secret":
            raise ValueError("这类内容不会写入记忆。")
        status = record.status or "active"
        if sensitivity == "sensitive" and record.source == "extracted" and status != "pending":
            status = "pending"
        row = Memory.objects.create(
            user_id=user_id,
            kind=record.kind or "fact",
            content=record.content.strip(),
            source=record.source or "user_explicit",
            status=status,
            sensitivity=sensitivity,
            session_id=record.session_id or "",
            turn_id=record.turn_id or "",
            pinned=record.pinned,
            do_not_mention=record.do_not_mention,
        )
        _refresh_embedding(row)
        self._refresh_profile(user_id)
        return record_from_row(row)

    def recall(self, user_id: str | None, query: str) -> list[MemoryRecord]:
        if not user_id:
            return []
        settings = get_or_create_settings(user_id)
        if not settings.recall_enabled:
            return []
        rows = get_memory_index().search(user_id, query)
        now = timezone.now()
        Memory.objects.filter(pk__in=[row.pk for row in rows]).update(last_recalled_at=now)
        return [record_from_row(row) for row in rows if not row.do_not_mention]

    def forget(self, user_id: str | None, memory_id: str) -> None:
        if not user_id:
            raise MemoryAuthRequired("未登录时不能删除记忆。")
        try:
            row = Memory.objects.get(pk=memory_id, user_id=user_id)
        except (Memory.DoesNotExist, ValueError, TypeError) as exc:
            raise MemoryNotFound("没有这条记忆。") from exc
        row.status = "forgotten"
        row.save(update_fields=["status", "updated_at"])
        _block_source_turns(row)
        self._refresh_profile(user_id)

    def list_memories(self, user_id: str, include_forgotten: bool = False) -> list[Memory]:
        rows = Memory.objects.filter(user_id=user_id)
        if not include_forgotten:
            rows = rows.exclude(status="forgotten")
        return list(rows)

    def update_memory(self, user_id: str, memory_id: str, **fields) -> Memory:
        row = Memory.objects.get(pk=memory_id, user_id=user_id)
        allowed = {"content", "kind", "pinned", "do_not_mention", "status"}
        for key, value in fields.items():
            if key in allowed and value is not None:
                setattr(row, key, value)
        if "content" in fields and fields["content"] is not None:
            row.source = "user_edit"
            row.sensitivity = classify_sensitivity(row.content)
        row.save()
        _refresh_embedding(row)
        self._refresh_profile(user_id)
        return row

    def confirm_pending(self, user_id: str, memory_id: str, accept: bool) -> Memory:
        row = Memory.objects.get(pk=memory_id, user_id=user_id, status="pending")
        row.status = "active" if accept else "forgotten"
        row.save(update_fields=["status", "updated_at"])
        if not accept:
            _block_source_turns(row)
        self._refresh_profile(user_id)
        return row

    def profile_text(self, user_id: str) -> str:
        rows = Memory.objects.filter(
            user_id=user_id,
            status="active",
            kind__in=["profile", "constraint"],
        ).order_by("-pinned", "-updated_at")
        lines = [row.content.strip() for row in rows if row.content.strip()]
        text = "\n".join(lines)
        return text[:1200]

    def _refresh_profile(self, user_id: str) -> None:
        # Profile is assembled at read time from active profile/constraint rows.
        return None


def get_memory_store() -> DjangoMemoryStore:
    return DjangoMemoryStore()
