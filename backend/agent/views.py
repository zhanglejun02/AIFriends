from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from agent.stubs import get_agent_runtime, get_model_provider
from conversation.store import get_conversation_store
from identity.services import get_identity_service
from memory.store import get_memory_store, get_or_create_settings
from tools.stubs import get_tool_registry


def _module(name: str, ready: bool, detail: str) -> dict:
    return {"module": name, "ready": ready, "stub": not ready, "detail": detail}


@api_view(["GET"])
@permission_classes([AllowAny])
def agent_status(request):
    identity = get_identity_service(request)
    persona = identity.companion_persona()
    user = identity.current_user()
    settings = None
    if user.authenticated and user.user_id:
        current = get_or_create_settings(user.user_id)
        settings = {
            "auto_learn": current.auto_learn,
            "recall_enabled": current.recall_enabled,
        }
    memories = get_memory_store().list_memories(user.user_id) if user.user_id else []
    return Response(
        {
            "product": "AIFriends",
            "ready": False,
            "stub": True,
            "detail": "登录、会话和记忆已经可以保存。模型调用还没有接通。",
            "persona": {
                "name": persona.name,
                "role": persona.role,
                "style": persona.style,
            },
            "user": {
                "user_id": user.user_id,
                "display_name": user.display_name,
                "authenticated": user.authenticated,
            },
            "memory_settings": settings,
            "modules": [
                _module("identity", True, "可以注册和登录。未登录时会话不会保存。"),
                _module("conversation", True, "已登录时会保存会话和消息。"),
                _module("memory", True, "可以记住、检索、删除和导出。模型自动学习要等模型接通。"),
                _module("tools", False, "工具注册表为空。"),
                _module("permissions", False, "有副作用的调用会被拒绝，审批界面尚未接通。"),
                _module("agent", False, "运行时会保存这一轮并检索记忆，但还没有模型提供方。"),
            ],
            "counts": {
                "sessions": len(get_conversation_store().list_sessions(user.user_id)),
                "memories": len([item for item in memories if item.status == "active"]),
                "tools": len(get_tool_registry().list_tools()),
            },
            "provider": get_model_provider().__class__.__name__,
            "runtime": get_agent_runtime().__class__.__name__,
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def agent_turn(request):
    session_id = str(request.data.get("session_id") or "draft")
    user_message = str(request.data.get("message") or "").strip()
    if not user_message:
        return Response({"detail": "message is required"}, status=400)

    user = get_identity_service(request).current_user()
    result = get_agent_runtime().run_turn(session_id, user_message, user_id=user.user_id)
    return Response(
        {
            "session_id": result.session_id,
            "reply": result.reply,
            "stub": result.stub,
            "detail": result.detail,
            "persisted": result.persisted,
            "memories": [
                {
                    "memory_id": item.memory_id,
                    "kind": item.kind,
                    "content": item.content,
                    "source": item.source,
                }
                for item in result.memories
            ],
        }
    )
