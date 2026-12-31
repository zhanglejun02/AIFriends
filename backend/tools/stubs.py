"""Stub tools and permissions. No capability is executable."""

from __future__ import annotations

from typing import Any

from tools.interfaces import PermissionDecision, ToolSpec


class ToolNotReady(RuntimeError):
    """Raised when a caller tries to execute a tool before the registry is wired."""


class StubPermissionPolicy:
    def decide(self, tool: ToolSpec, arguments: dict[str, Any]) -> PermissionDecision:
        if tool.side_effects:
            return PermissionDecision(
                allowed=False,
                reason="有副作用的工具需要用户批准。权限桥尚未接通。",
                requires_user=True,
            )
        return PermissionDecision(
            allowed=False,
            reason="工具层仍是骨架，即使只读工具也不会执行。",
            requires_user=False,
        )


class StubToolRegistry:
    def list_tools(self) -> list[ToolSpec]:
        return []

    def execute(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        raise ToolNotReady("Tool registry is a stub. No tool is executed.")


def get_tool_registry() -> StubToolRegistry:
    return StubToolRegistry()


def get_permission_policy() -> StubPermissionPolicy:
    return StubPermissionPolicy()
