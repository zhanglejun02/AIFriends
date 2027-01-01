"""Runtime that persists signed-in turns and memories.

The model provider still refuses every call. Explicit remember / forget /
list commands are handled locally so memory can work before a model is wired.
"""

from __future__ import annotations

from agent.commands import parse_memory_command
from agent.interfaces import ModelRequest, ModelResponse, TurnResult
from conversation.interfaces import ConversationTurn
from conversation.store import get_conversation_store
from identity.interfaces import UserIdentity
from identity.services import COMPANION_PERSONA
from memory.interfaces import MemoryRecord
from memory.store import classify_sensitivity, get_memory_store, get_or_create_settings
from tools.stubs import get_tool_registry


class ModelProviderNotConfigured(RuntimeError):
    """Raised when code tries to call a model before a provider is configured."""


class UnconfiguredModelProvider:
    def complete(self, request: ModelRequest) -> ModelResponse:
        raise ModelProviderNotConfigured(
            "No model provider is configured. This skeleton does not call a vendor API."
        )


def _kind_for(content: str) -> str:
    if any(token in content for token in ("喜欢", "偏好", "称呼", "叫我")):
        return "profile"
    if any(token in content for token in ("不要", "别再", "不能")):
        return "constraint"
    return "fact"


class DjangoAgentRuntime:
    def __init__(self, provider: UnconfiguredModelProvider | None = None):
        self.provider = provider or UnconfiguredModelProvider()

    def run_turn(self, session_id: str, user_message: str, user_id: str | None = None) -> TurnResult:
        conversation = get_conversation_store()
        memory = get_memory_store()
        tools = get_tool_registry()
        persona = COMPANION_PERSONA
        user = UserIdentity(
            user_id=user_id,
            display_name=user_id or "未登录",
            authenticated=bool(user_id),
        )

        if not user_id:
            return TurnResult(
                session_id=session_id or "draft",
                reply="",
                stub=True,
                detail="未登录时可以聊，但这句话没有保存，也不会写入记忆。登录后，会话和记忆才会留下来。",
                persisted=False,
            )

        session = conversation.get_session(session_id, user_id=user_id)
        if session is None:
            session = conversation.create_session(user_id)
        session = conversation.append_turn(
            session.session_id,
            ConversationTurn(role="user", content=user_message),
        )
        user_turn = session.turns[-1]
        command = parse_memory_command(user_message)
        recalled = tuple(memory.recall(user_id, user_message))
        settings = get_or_create_settings(user_id)
        source_turns = ()
        if settings.recall_enabled:
            source_turns = tuple(
                conversation.search_turns(
                    user_id,
                    user_message,
                    exclude_turn_id=user_turn.turn_id,
                )
            )

        if command:
            reply = self._handle_command(memory, user_id, command, session.session_id, user_turn.turn_id)
            conversation.append_turn(
                session.session_id,
                ConversationTurn(role="assistant", content=reply),
            )
            return TurnResult(
                session_id=session.session_id,
                reply=reply,
                stub=True,
                detail="这条是记忆操作的确认，没有发给模型。",
                persisted=True,
                memories=tuple(memory.recall(user_id, "")),
            )

        request = ModelRequest(
            persona=persona,
            user=user,
            history=session.turns,
            memories=recalled,
            tools=tuple(tools.list_tools()),
            user_message=user_message,
            profile=memory.profile_text(user_id),
            source_turns=source_turns,
        )
        try:
            response = self.provider.complete(request)
        except ModelProviderNotConfigured:
            detail = "这句话已经记下。模型还没有接通，所以 mori 暂时不能生成回复。"
            if recalled:
                remembered = "；".join(item.content for item in recalled[:3])
                detail = f"我记得：{remembered}。{detail}"
            elif source_turns:
                detail = f"以前的聊天里有相关原文。{detail}"
            return TurnResult(
                session_id=session.session_id,
                reply="",
                stub=True,
                detail=detail,
                persisted=True,
                memories=recalled,
            )

        conversation.append_turn(
            session.session_id,
            ConversationTurn(role="assistant", content=response.text),
        )
        return TurnResult(
            session_id=session.session_id,
            reply=response.text,
            stub=False,
            detail="",
            persisted=True,
            memories=recalled,
        )

    def _handle_command(self, memory, user_id, command, session_id, turn_id) -> str:
        action, payload = command
        if action == "list":
            rows = memory.list_memories(user_id)
            active = [row.content for row in rows if row.status == "active"]
            if not active:
                return "我这边还没有记下长期记忆。"
            return "我记得这些：\n" + "\n".join(f"- {item}" for item in active)
        if action == "remember":
            if not payload:
                return "你想让我记住什么？再说具体一点。"
            record = memory.remember(
                user_id,
                MemoryRecord(
                    memory_id="",
                    kind=_kind_for(payload),
                    content=payload,
                    source="user_explicit",
                    sensitivity=classify_sensitivity(payload),
                    session_id=session_id,
                    turn_id=turn_id or "",
                ),
            )
            if record.sensitivity == "sensitive":
                return f"我记下了，这是你明确让我记住的：{record.content}"
            return f"我记住了：{record.content}"
        matches = [
            row
            for row in memory.list_memories(user_id)
            if row.status == "active" and payload and payload in row.content
        ]
        if not matches:
            recalled = memory.recall(user_id, payload)
            matches = [
                row
                for row in memory.list_memories(user_id)
                if row.status == "active" and row.pk and str(row.pk) in {item.memory_id for item in recalled}
            ]
        if not matches:
            return "我没有找到对应的记忆。"
        for row in matches:
            memory.forget(user_id, str(row.pk))
        return "我已经忘掉这件事。相关原文不会再被检索，你打开那段聊天仍能看见。"


def get_model_provider() -> UnconfiguredModelProvider:
    return UnconfiguredModelProvider()


def get_agent_runtime() -> DjangoAgentRuntime:
    return DjangoAgentRuntime(provider=get_model_provider())
