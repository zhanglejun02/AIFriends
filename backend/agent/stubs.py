"""Stub model provider and runtime.

The provider refuses every call. The runtime assembles context from the other
stubs and returns an honest 'not wired' result instead of a fake reply.
"""

from __future__ import annotations

from agent.interfaces import ModelRequest, ModelResponse, TurnResult
from conversation.stubs import get_conversation_store
from identity.stubs import get_identity_service
from memory.stubs import get_memory_store
from tools.stubs import get_tool_registry


class ModelProviderNotConfigured(RuntimeError):
    """Raised when code tries to call a model before a provider is configured."""


class UnconfiguredModelProvider:
    def complete(self, request: ModelRequest) -> ModelResponse:
        raise ModelProviderNotConfigured(
            "No model provider is configured. This skeleton does not call a vendor API."
        )


class StubAgentRuntime:
    def __init__(self, provider: UnconfiguredModelProvider | None = None):
        self.provider = provider or UnconfiguredModelProvider()

    def run_turn(self, session_id: str, user_message: str) -> TurnResult:
        identity = get_identity_service()
        conversation = get_conversation_store()
        memory = get_memory_store()
        tools = get_tool_registry()

        user = identity.current_user()
        session = conversation.get_session(session_id)
        history = session.turns if session else ()
        memories = tuple(memory.recall(user.user_id, user_message))
        available_tools = tuple(tools.list_tools())

        request = ModelRequest(
            persona=identity.companion_persona(),
            user=user,
            history=history,
            memories=memories,
            tools=available_tools,
            user_message=user_message,
        )
        try:
            self.provider.complete(request)
        except ModelProviderNotConfigured as exc:
            return TurnResult(
                session_id=session_id,
                reply="",
                stub=True,
                detail="对话运行时尚未接通，这条消息没有发给模型。",
            )
        raise RuntimeError("Stub runtime must not return a model reply.")


def get_model_provider() -> UnconfiguredModelProvider:
    return UnconfiguredModelProvider()


def get_agent_runtime() -> StubAgentRuntime:
    return StubAgentRuntime(provider=get_model_provider())
