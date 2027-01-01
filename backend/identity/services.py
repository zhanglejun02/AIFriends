"""Resolve the signed-in Django user. Persona stays a stable companion draft."""

from __future__ import annotations

from identity.interfaces import CompanionPersona, UserIdentity

COMPANION_PERSONA = CompanionPersona(
    name="怡怡",
    role="私人同伴",
    style="软软的，有点小脾气，记得你在意的事",
    constraints=(
        "不假装已经记住尚未写入的内容",
        "调用有副作用的工具前先征求同意",
        "敏感内容写入长期记忆前先征求同意",
    ),
)


class DjangoIdentityService:
    def __init__(self, request=None):
        self.request = request

    def current_user(self) -> UserIdentity:
        user = getattr(self.request, "user", None)
        if user is not None and getattr(user, "is_authenticated", False):
            return UserIdentity(
                user_id=str(user.pk),
                display_name=user.get_username(),
                authenticated=True,
            )
        return UserIdentity(
            user_id=None,
            display_name="未登录",
            authenticated=False,
        )

    def companion_persona(self) -> CompanionPersona:
        return COMPANION_PERSONA


def get_identity_service(request=None) -> DjangoIdentityService:
    return DjangoIdentityService(request)
