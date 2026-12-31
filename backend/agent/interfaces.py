"""Agent runtime contracts.

The runtime owns the turn loop: assemble context, call a model provider,
inspect tool calls, ask permission, execute, and persist the result.
No vendor SDK belongs in this interface.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from conversation.interfaces import ConversationTurn
from identity.interfaces import CompanionPersona, UserIdentity
from memory.interfaces import MemoryRecord
from tools.interfaces import ToolSpec


@dataclass(frozen=True)
class ModelRequest:
    persona: CompanionPersona
    user: UserIdentity
    history: tuple[ConversationTurn, ...]
    memories: tuple[MemoryRecord, ...]
    tools: tuple[ToolSpec, ...]
    user_message: str


@dataclass(frozen=True)
class ModelResponse:
    text: str
    tool_calls: tuple[dict, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class TurnResult:
    session_id: str
    reply: str
    stub: bool
    detail: str


class ModelProvider(Protocol):
    def complete(self, request: ModelRequest) -> ModelResponse:
        """Return the next model action. No provider is configured in this pass."""


class AgentRuntime(Protocol):
    def run_turn(self, session_id: str, user_message: str) -> TurnResult:
        """Run one conversation turn through the stubbed modules."""
