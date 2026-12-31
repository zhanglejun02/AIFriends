"""Stub identity service. Login is not wired; persona is a local placeholder."""

from __future__ import annotations

from identity.interfaces import CompanionPersona, UserIdentity


class StubIdentityService:
    def current_user(self) -> UserIdentity:
        return UserIdentity(
            user_id=None,
            display_name="未登录",
            authenticated=False,
        )

    def companion_persona(self) -> CompanionPersona:
        return CompanionPersona(
            name="阿伴",
            role="私人同伴",
            style="平静、具体、记得你在意的事",
            constraints=(
                "不假装已经记住尚未写入的内容",
                "调用有副作用的工具前先征求同意",
            ),
        )


def get_identity_service() -> StubIdentityService:
    return StubIdentityService()
