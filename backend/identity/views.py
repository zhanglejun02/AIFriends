from django.contrib.auth.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from identity.services import get_identity_service


def _tokens_for(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
        "user": {
            "user_id": str(user.pk),
            "display_name": user.get_username(),
            "authenticated": True,
        },
    }


@api_view(["GET"])
@permission_classes([AllowAny])
def identity_status(request):
    service = get_identity_service(request)
    user = service.current_user()
    persona = service.companion_persona()
    return Response(
        {
            "module": "identity",
            "ready": True,
            "stub": False,
            "detail": "已登录时，记忆和会话会绑到当前用户。未登录可以聊，但不会保存。",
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


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    username = str(request.data.get("username") or "").strip()
    password = str(request.data.get("password") or "")
    confirm = str(request.data.get("password_confirm") or "")
    if not username or not password:
        return Response({"detail": "用户名和密码都要填写。"}, status=400)
    if password != confirm:
        return Response({"detail": "两次输入的密码不一致。"}, status=400)
    if User.objects.filter(username=username).exists():
        return Response({"detail": "这个用户名已经有人用了。"}, status=400)
    if len(password) < 8:
        return Response({"detail": "密码至少 8 位。"}, status=400)
    user = User.objects.create_user(username=username, password=password)
    return Response(_tokens_for(user), status=201)


@api_view(["GET"])
@permission_classes([AllowAny])
def me(request):
    service = get_identity_service(request)
    user = service.current_user()
    return Response(
        {
            "user_id": user.user_id,
            "display_name": user.display_name,
            "authenticated": user.authenticated,
        }
    )
