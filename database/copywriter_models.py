"""
MARCO ZERO — Modelos Relacionais do Copywriter Dedicado por Cliente (Fase 3).

Entidades isoladas por `tenant_id`:
- CopywriterThread (`copywriter_threads`): Conversas dedicadas a campanhas/peças de um cliente.
- CopywriterMessage (`copywriter_messages`): Histórico de prompts e entregas 50/50 auditadas.
- CopywriterFeedback (`copywriter_feedbacks`): Feedback real (`approved`, `edited`, `rejected`) para alimentar o StyleMemoryStore.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.engine import Engine
from sqlalchemy.orm import relationship

from database.models import Base

logger = logging.getLogger("marco_zero.copywriter.models")


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CopywriterThread(Base):
    """Thread de copywriting dedicada a um cliente e foco de formato/campanha."""

    __tablename__ = "copywriter_threads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    title = Column(String(255), nullable=False)
    format_focus = Column(String(40), default="reels", nullable=False, index=True)
    campaign_goal = Column(String(255), nullable=True)
    context_snapshot_hash = Column(String(64), nullable=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    messages = relationship(
        "CopywriterMessage",
        back_populates="thread",
        cascade="all, delete-orphan",
        order_by="CopywriterMessage.id",
    )


class CopywriterMessage(Base):
    """Mensagem de usuário ou peça estruturada gerada pelo Agente Copywriter."""

    __tablename__ = "copywriter_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    thread_id = Column(Integer, ForeignKey("copywriter_threads.id", ondelete="CASCADE"), nullable=False, index=True)

    role = Column(String(20), nullable=False, index=True)  # user | assistant
    content = Column(Text, nullable=False)
    format_requested = Column(String(40), nullable=True)

    structured_piece_json = Column(JSON, default=dict, nullable=False)
    cited_evidence_ids = Column(JSON, default=list, nullable=False)
    swipe_refs_json = Column(JSON, default=list, nullable=False)
    guardrail_report_json = Column(JSON, default=dict, nullable=False)

    saved_content_asset_id = Column(Integer, nullable=True, index=True)
    saved_plan_item_id = Column(Integer, nullable=True, index=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    thread = relationship("CopywriterThread", back_populates="messages")
    feedbacks = relationship(
        "CopywriterFeedback",
        back_populates="message",
        cascade="all, delete-orphan",
        order_by="CopywriterFeedback.id",
    )


class CopywriterFeedback(Base):
    """Avaliação e ajustes reais de tom registrados pelo usuário sobre uma peça gerada."""

    __tablename__ = "copywriter_feedbacks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    message_id = Column(Integer, ForeignKey("copywriter_messages.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    verdict = Column(String(20), nullable=False, index=True)  # approved | edited | rejected
    user_diff_notes = Column(Text, nullable=True)
    edited_copy = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    message = relationship("CopywriterMessage", back_populates="feedbacks")


COPYWRITER_TABLES = [
    CopywriterThread.__table__,
    CopywriterMessage.__table__,
    CopywriterFeedback.__table__,
]

_SCHEMA_ENSURED = False


def ensure_copywriter_schema(bind_engine: Engine, force: bool = False) -> None:
    """Cria de forma idempotente as tabelas do Copywriter por Cliente (PostgreSQL e SQLite)."""
    global _SCHEMA_ENSURED
    if _SCHEMA_ENSURED and not force:
        return
    Base.metadata.create_all(bind=bind_engine, tables=COPYWRITER_TABLES)
    _SCHEMA_ENSURED = True
