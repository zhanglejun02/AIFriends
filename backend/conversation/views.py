from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from conversation.stubs import get_conversation_store


@api_view(["GET"])
@permission_classes([AllowAny])
def conversation_status(request):
    sessions = get_conversation_store().list_sessions(user_id=None)
    return Response(
        {
            "module": "conversation",
            "ready": False,
            "stub": True,
            "detail": "会话存储尚未接通。列表为空，发送消息不会写入数据库，也不会调用模型。",
            "sessions": [
                {"session_id": item.session_id, "title": item.title} for item in sessions
            ],
        }
    )
