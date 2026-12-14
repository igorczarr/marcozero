"""Modelos canônicos aditivos do Marco Zero 2.0 (Sprint T1 / Fase 10).

Regra de Governança (Brand Memory):
- ``origin`` ('declared' | 'observed' | 'inferred') é separado de
  ``validation_status`` ('pending' | 'approved' | 'rejected' | 'superseded').
- Registros com ``origin='inferred'`` entram sempre como ``pending`` e não
  podem sobrescrever silenciosamente verdades ``declared``/``approved``.
- ``CopilotActionLog.idempotency_key`` tem constraint UNIQUE para impedir
  execução duplicada sob timeout/retry.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)

from database.models import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class BrandMemoryEntry(Base):
    """Bloco governado de conhecimento da marca (8 blocos canônicos)."""

    __tablename__ = "brand_memory_entries"
    __table_args__ = (
        Index(
            "ix_brand_memory_entries_lookup",
            "tenant_id",
            "block",
            "field_key",
            "validation_status",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(
        Integer,
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    block = Column(String(40), nullable=False)
    field_key = Column(String(80), nullable=False)
    value_json = Column(JSON, nullable=False, default=dict)
    origin = Column(String(20), nullable=False, default="declared")
    validation_status = Column(String(20), nullable=False, default="pending")
    confidence_level = Column(String(20), nullable=False, default="preliminary")
    confidence_reason = Column(Text, nullable=True)
    evidence_ids_json = Column(JSON, nullable=False, default=list)
    owner_user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    version = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        onupdate=_utcnow,
    )


class BrandMemoryRevision(Base):
    """Histórico imutável (append-only) das alterações da Brand Memory."""

    __tablename__ = "brand_memory_revisions"
    __table_args__ = (
        Index(
            "ix_brand_memory_revisions_lookup",
            "tenant_id",
            "entry_id",
            "created_at",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(
        Integer,
        ForeignKey("brand_memory_entries.id", ondelete="CASCADE"),
        nullable=False,
    )
    tenant_id = Column(
        Integer,
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
    )
    version = Column(Integer, nullable=False)
    previous_value_json = Column(JSON, nullable=True)
    new_value_json = Column(JSON, nullable=False)
    previous_status = Column(String(20), nullable=True)
    new_status = Column(String(20), nullable=False)
    actor_user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    change_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)


class BrandDecision(Base):
    """Decisão estratégica rastreável ligando evidências à execução."""

    __tablename__ = "brand_decisions"
    __table_args__ = (
        Index(
            "ix_brand_decisions_lookup",
            "tenant_id",
            "status",
            "review_date",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(
        Integer,
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
    )
    title = Column(String(200), nullable=False)
    objective = Column(Text, nullable=True)
    rationale = Column(Text, nullable=True)
    evidence_ids_json = Column(JSON, nullable=False, default=list)
    horizon_mix_json = Column(JSON, nullable=False, default=dict)
    success_criteria = Column(Text, nullable=True)
    review_date = Column(DateTime(timezone=True), nullable=True)
    owner_user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    status = Column(String(20), nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        onupdate=_utcnow,
    )


class CopilotActionLog(Base):
    """Log auditável e idempotente de ações executadas via Copilot."""

    __tablename__ = "copilot_action_logs"
    __table_args__ = (
        Index(
            "ix_copilot_action_logs_actor",
            "tenant_id",
            "actor_user_id",
            "authorized_at",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    idempotency_key = Column(String(64), unique=True, nullable=False)
    tenant_id = Column(
        Integer,
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
    )
    actor_user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    risk_level = Column(Integer, nullable=False, default=1)
    operation_type = Column(String(60), nullable=False)
    preview_payload_json = Column(JSON, nullable=False, default=dict)
    diff_before_after_json = Column(JSON, nullable=False, default=dict)
    result_payload_json = Column(JSON, nullable=False, default=dict)
    status = Column(String(20), nullable=False, default="pending")
    revert_reference_json = Column(JSON, nullable=False, default=dict)
    authorized_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)


class BrandHealthSnapshot(Base):
    """Leitura explicável de saúde (Cat. A) e desempenho (Cat. B) da marca."""

    __tablename__ = "brand_health_snapshots"
    __table_args__ = (
        Index("ix_brand_health_snapshots_lookup", "tenant_id", "computed_at"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(
        Integer,
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
    )
    computed_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    window_days = Column(Integer, nullable=False, default=30)
    health_dimensions_json = Column(JSON, nullable=False, default=dict)
    performance_dimensions_json = Column(JSON, nullable=False, default=dict)
    insufficient_reasons_json = Column(JSON, nullable=False, default=dict)
    source_tags_json = Column(JSON, nullable=False, default=dict)
