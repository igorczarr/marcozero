"""Pacote canônico do Copilot Contextual v2 (Preview -> Execute Idempotente -> Undo)."""
from __future__ import annotations

from modules.copilot_v2.executor import (
    execute_operation,
    get_operation_by_key,
    list_operations,
)
from modules.copilot_v2.handlers import serialize_action_log
from modules.copilot_v2.policy import (
    OPERATION_RISK_LEVEL,
    STRONG_CONFIRMATION_PHRASE,
    CopilotConflictError,
    CopilotPolicyError,
)
from modules.copilot_v2.preview import build_preview
from modules.copilot_v2.undo import undo_operation

__all__ = [
    "OPERATION_RISK_LEVEL",
    "STRONG_CONFIRMATION_PHRASE",
    "CopilotConflictError",
    "CopilotPolicyError",
    "build_preview",
    "execute_operation",
    "get_operation_by_key",
    "list_operations",
    "serialize_action_log",
    "undo_operation",
]
