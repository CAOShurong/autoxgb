"""Structured errors an agent can act on."""

from __future__ import annotations

from typing import Any


class GovernanceError(ValueError):
    """A refused action with a stable ``code``, details and suggested next actions.

    ``to_dict()`` gives the payload the MCP tools return, so an agent can branch on
    ``error.code`` instead of parsing the message.
    """

    code = "GOVERNANCE_ERROR"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
        next_actions: list[str] | None = None,
    ) -> None:
        super().__init__(message)
        if code is not None:
            self.code = code
        self.message = message
        self.details = details or {}
        self.next_actions = next_actions or []

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": False,
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
                "next_actions": self.next_actions,
            },
        }
