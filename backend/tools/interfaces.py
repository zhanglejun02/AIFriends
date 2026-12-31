"""Tool registry and permission contracts.

A tool is a capability. Capabilities stay gated: read-only tools can be
pre-authorized later; tools with side effects need an explicit decision.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    side_effects: bool
    parameters: dict[str, Any]


@dataclass(frozen=True)
class PermissionDecision:
    allowed: bool
    reason: str
    requires_user: bool


class PermissionPolicy(Protocol):
    def decide(self, tool: ToolSpec, arguments: dict[str, Any]) -> PermissionDecision:
        """Decide whether this invocation may run."""


class ToolRegistry(Protocol):
    def list_tools(self) -> list[ToolSpec]:
        """Return tools the runtime may describe to a model."""

    def execute(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Run a tool. Stub implementations must refuse."""
