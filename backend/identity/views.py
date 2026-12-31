from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from identity.stubs import get_identity_service


@api_view(["GET"])
@permission_classes([AllowAny])
def identity_status(request):
    service = get_identity_service()
    user = service.current_user()
    persona = service.companion_persona()
    return Response(
        {
            "module": "identity",
            "ready": False,
            "stub": True,
            "detail": "登录尚未接通。当前返回匿名占位身份和固定人设草稿。",
            "user": {
                "user_id": user.user_id,
                "display_name": user.display_name,
                "authenticated": user.authenticated,
            },
            "persona": {
                "name": persona.name,
                "role": persona.role,
                "style": persona.style,
                "constraints": list(persona.constraints),
            },
        }
    )
