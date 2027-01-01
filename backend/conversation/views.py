from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from conversation.store import get_conversation_store
from identity.services import get_identity_service


def _session_payload(session, include_turns: bool = False) -> dict:
    payload = {
        "session_id": session.session_id,
        "title": session.title,
        "archived": session.archived,
    }
    if include_turns:
        payload["turns"] = [
            {
                "turn_id": turn.turn_id,
                "role": turn.role,
                "content": turn.content,
                "search_blocked": turn.search_blocked,
            }
            for turn in session.turns
        ]
    return payload


@api_view(["GET"])
@permission_classes([AllowAny])
def conversation_status(request):
    user = get_identity_service(request).current_user()
    sessions = get_conversation_store().list_sessions(user.user_id)
    return Response(
        {
            "module": "conversation",
            "ready": True,
            "stub": False,
            "detail": "已登录时会保存会话。未登录可以聊，但刷新后不会留下。",
            "sessions": [_session_payload(item) for item in sessions],
        }
    )


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def session_list(request):
    store = get_conversation_store()
    user_id = str(request.user.pk)
    if request.method == "POST":
        title = str(request.data.get("title") or "一段对话")
        session = store.create_session(user_id, title=title)
        return Response(_session_payload(session, include_turns=True), status=201)
    sessions = store.list_sessions(user_id)
    return Response({"sessions": [_session_payload(item) for item in sessions]})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def session_detail(request, session_id: str):
    session = get_conversation_store().get_session(session_id, user_id=str(request.user.pk))
    if session is None:
        return Response({"detail": "没有这段会话。"}, status=404)
    return Response(_session_payload(session, include_turns=True))
