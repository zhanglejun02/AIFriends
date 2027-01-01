import io
import json
import zipfile

from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from conversation.models import ConversationSession
from identity.services import get_identity_service
from memory.interfaces import MemoryRecord
from memory.models import Memory
from memory.store import (
    MemoryAuthRequired,
    MemoryNotFound,
    get_memory_store,
    get_or_create_settings,
    serialize_memory,
)


@api_view(["GET"])
@permission_classes([AllowAny])
def memory_status(request):
    user = get_identity_service(request).current_user()
    recalled = get_memory_store().recall(user.user_id, "")
    settings = None
    if user.authenticated and user.user_id:
        current = get_or_create_settings(user.user_id)
        settings = {
            "auto_learn": current.auto_learn,
            "recall_enabled": current.recall_enabled,
        }
    return Response(
        {
            "module": "memory",
            "ready": True,
            "stub": False,
            "detail": "已登录时可以写入、检索和删除记忆。未登录不会留下任何记忆。",
            "settings": settings,
            "records": [
                {
                    "memory_id": item.memory_id,
                    "kind": item.kind,
                    "content": item.content,
                    "source": item.source,
                    "status": item.status,
                }
                for item in recalled
            ],
        }
    )


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def memory_list(request):
    store = get_memory_store()
    user_id = str(request.user.pk)
    if request.method == "POST":
        content = str(request.data.get("content") or "").strip()
        if not content:
            return Response({"detail": "记忆内容不能为空。"}, status=400)
        record = store.remember(
            user_id,
            MemoryRecord(
                memory_id="",
                kind=str(request.data.get("kind") or "fact"),
                content=content,
                source="user_explicit",
                sensitivity=str(request.data.get("sensitivity") or "normal"),
            ),
        )
        row = Memory.objects.get(pk=record.memory_id)
        return Response(serialize_memory(row), status=201)
    rows = store.list_memories(user_id)
    return Response({"memories": [serialize_memory(row) for row in rows]})


@api_view(["PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def memory_detail(request, memory_id: str):
    store = get_memory_store()
    user_id = str(request.user.pk)
    if request.method == "DELETE":
        try:
            store.forget(user_id, memory_id)
        except MemoryNotFound:
            return Response({"detail": "没有这条记忆。"}, status=404)
        return Response({"ok": True})
    try:
        row = store.update_memory(
            user_id,
            memory_id,
            content=request.data.get("content"),
            kind=request.data.get("kind"),
            pinned=request.data.get("pinned"),
            do_not_mention=request.data.get("do_not_mention"),
        )
    except Memory.DoesNotExist:
        return Response({"detail": "没有这条记忆。"}, status=404)
    return Response(serialize_memory(row))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def memory_confirm(request, memory_id: str):
    accept = bool(request.data.get("accept"))
    try:
        row = get_memory_store().confirm_pending(str(request.user.pk), memory_id, accept)
    except Memory.DoesNotExist:
        return Response({"detail": "没有这条待确认记忆。"}, status=404)
    return Response(serialize_memory(row))


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def memory_settings(request):
    settings = get_or_create_settings(str(request.user.pk))
    if request.method == "PATCH":
        if "auto_learn" in request.data:
            settings.auto_learn = bool(request.data.get("auto_learn"))
        if "recall_enabled" in request.data:
            settings.recall_enabled = bool(request.data.get("recall_enabled"))
        settings.save()
    return Response(
        {
            "auto_learn": settings.auto_learn,
            "recall_enabled": settings.recall_enabled,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def memory_export(request):
    user_id = str(request.user.pk)
    store = get_memory_store()
    settings = get_or_create_settings(user_id)
    memories = [serialize_memory(row) for row in store.list_memories(user_id, include_forgotten=True)]
    sessions = []
    for session in ConversationSession.objects.filter(user_id=user_id).prefetch_related("turns"):
        sessions.append(
            {
                "session_id": str(session.pk),
                "title": session.title,
                "archived": session.archived,
                "turns": [
                    {
                        "turn_id": str(turn.pk),
                        "role": turn.role,
                        "content": turn.content,
                        "search_blocked": turn.search_blocked,
                    }
                    for turn in session.turns.all()
                ],
            }
        )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "README.txt",
            "这是你的 AIFriends 导出。memories.json 是记忆，conversations.json 是聊天记录。\n",
        )
        archive.writestr("memories.json", json.dumps(memories, ensure_ascii=False, indent=2))
        archive.writestr("conversations.json", json.dumps(sessions, ensure_ascii=False, indent=2))
        archive.writestr(
            "profile.json",
            json.dumps(
                {
                    "auto_learn": settings.auto_learn,
                    "recall_enabled": settings.recall_enabled,
                    "profile": store.profile_text(user_id),
                },
                ensure_ascii=False,
                indent=2,
            ),
        )
    response = HttpResponse(buffer.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = 'attachment; filename="aifriends-export.zip"'
    return response
