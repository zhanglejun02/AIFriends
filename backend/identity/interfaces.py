"""Identity and persona contracts.

Identity answers who the user is. Persona answers who the companion is.
These stay separate so memory growth cannot silently rewrite the companion.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class UserIdentity:
    user_id: str | None
    display_name: str
    authenticated: bool


@dataclass(frozen=True)
class CompanionPersona:
    name: str
    role: str
    style: str
    constraints: tuple[str, ...]


class IdentityService(Protocol):
    def current_user(self) -> UserIdentity:
        """Return the signed-in user, or an anonymous placeholder."""

    def companion_persona(self) -> CompanionPersona:
        """Return the stable companion persona for this user."""
