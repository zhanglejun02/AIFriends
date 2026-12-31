from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from agent.stubs import get_agent_runtime, get_model_provider
from conversation.stubs import get_conversation_store
from identity.stubs import get_identity_service
from memory.stubs import get_memory_store
from tools.stubs import get_tool_registry


def _module(name: str, detail: str) -> dict:
    return {"module": name, "ready": False, "stub": True, "detail": detail}


@api_view(["GET"])
@permission_classes([AllowAny])
def agent_status(request):
    identity = get_identity_service()
    persona = identity.companion_persona()
    user = identity.current_user()
    return Response(
        {
            "product": "AIFriends",
            "ready": False,
            "stub": True,
            "detail": "个人助手骨架已就位。对话、记忆、工具和模型调用都还没有接通。",
            "persona": {
                "name": persona.name,
                "role": persona.role,
                "style": persona.style,
            },
            "user": {
                "display_name": user.display_name,
                "authenticated": user.authenticated,
            },
            "modules": [
                _module("identity", "登录尚未接通，人设仍是本地草稿。"),
                _module("conversation", "会话不会保存，消息不会发给模型。"),
                _module("memory", "没有写入或检索。"),
                _module("tools", "工具注册表为空。"),
                _module("permissions", "有副作用的调用会被拒绝，审批界面尚未接通。"),
                _module("agent", "运行时只组装上下文，不调用任何模型提供方。"),
            ],
            "counts": {
                "sessions": len(get_conversation_store().list_sessions(user.user_id)),
                "memories": len(get_memory_store().recall(user.user_id, "")),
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

    result = get_agent_runtime().run_turn(session_id, user_message)
    return Response(
        {
            "session_id": result.session_id,
            "reply": result.reply,
            "stub": result.stub,
            "detail": result.detail,
        },
        status=503,
    )
