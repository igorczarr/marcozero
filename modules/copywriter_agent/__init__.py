"""MARCO ZERO — Motor do Copywriter Dedicado por Cliente (Fase 3)."""

from modules.copywriter_agent.agent_service import CopywriterAgentService
from modules.copywriter_agent.context_assembler import assemble_client_context
from modules.copywriter_agent.guardrails import audit_and_sanitize_copy
from modules.copywriter_agent.retrieval import retrieve_supporting_signals

__all__ = [
    "assemble_client_context",
    "retrieve_supporting_signals",
    "audit_and_sanitize_copy",
    "CopywriterAgentService",
]
