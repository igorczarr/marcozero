"""PEMEE — Modelos ORM SQLAlchemy (Etapa 3: Motor de Estudo — Passo 02)."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)

from database.models import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class PemeeParticipant(Base):
    __tablename__ = "pemee_participants"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    pseudonym = Column(String(120), nullable=False)
    segment_hint = Column(String(200), nullable=False, default="")
    recruitment_channel = Column(String(120), nullable=False, default="")
    lgpd_consent_ref = Column(String(200), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_participants_scope"),
        UniqueConstraint("tenant_id", "project_id", "pseudonym", name="uq_pemee_participants_pseudonym"),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_participants_project",
        ),
        Index("ix_pemee_participants_scope", "tenant_id", "project_id"),
    )


class PemeeCodedObservation(Base):
    __tablename__ = "pemee_coded_observations"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    observation_id = Column(String(64), nullable=False)
    dimension = Column(String(80), nullable=False)
    code_label = Column(String(120), nullable=False)
    coder_id = Column(String(80), nullable=False)
    codebook_version = Column(String(32), nullable=False, default="1.0")
    notes = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "project_id", "observation_id", "dimension", "code_label", "coder_id",
            name="uq_pemee_coded_obs_dedup",
        ),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_coded_obs_project",
        ),
        ForeignKeyConstraint(
            ["observation_id", "tenant_id", "project_id"],
            ["pemee_observations.id", "pemee_observations.tenant_id", "pemee_observations.project_id"],
            ondelete="CASCADE",
            name="fk_pemee_coded_obs_observation",
        ),
        Index("ix_pemee_coded_obs_scope", "tenant_id", "project_id"),
    )


class PemeeClaim(Base):
    __tablename__ = "pemee_claims"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    deliverable_id = Column(String(64), nullable=False, default="01_consumer_intelligence")
    statement = Column(Text, nullable=False)
    knowledge_state = Column(String(24), nullable=False)
    supporting_observation_ids = Column(JSON, nullable=False, default=list)
    independent_source_ids = Column(JSON, nullable=False, default=list)
    limitations = Column(Text, nullable=False, default="")
    is_critical = Column(Boolean, nullable=False, default=False)
    human_reviewed = Column(Boolean, nullable=False, default=False)
    reviewed_by = Column(String(120), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_notes = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_claims_scope"),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_claims_project",
        ),
        CheckConstraint(
            "knowledge_state IN ('observed','corroborated','inferred','hypothesis','unknown')",
            name="ck_pemee_claims_state",
        ),
        CheckConstraint(
            "NOT human_reviewed OR (reviewed_by IS NOT NULL AND length(trim(reviewed_by)) > 0)",
            name="ck_pemee_claims_reviewed_by",
        ),
        Index("ix_pemee_claims_scope", "tenant_id", "project_id"),
    )


class PemeeCounterclaim(Base):
    __tablename__ = "pemee_counterclaims"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    claim_id = Column(String(64), nullable=False)
    observation_id = Column(String(64), nullable=False)
    contradiction_type = Column(String(80), nullable=False)
    severity = Column(String(24), nullable=False, default="medium")
    resolution_notes = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_counterclaims_project",
        ),
        ForeignKeyConstraint(
            ["claim_id", "tenant_id", "project_id"],
            ["pemee_claims.id", "pemee_claims.tenant_id", "pemee_claims.project_id"],
            ondelete="CASCADE",
            name="fk_pemee_counterclaims_claim",
        ),
        ForeignKeyConstraint(
            ["observation_id", "tenant_id", "project_id"],
            ["pemee_observations.id", "pemee_observations.tenant_id", "pemee_observations.project_id"],
            ondelete="CASCADE",
            name="fk_pemee_counterclaims_observation",
        ),
        CheckConstraint(
            "severity IN ('low','medium','high','critical')",
            name="ck_pemee_counterclaims_severity",
        ),
        Index("ix_pemee_counterclaims_scope", "tenant_id", "project_id"),
    )


class PemeeSegment(Base):
    __tablename__ = "pemee_segments"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    name = Column(String(200), nullable=False)
    defining_needs = Column(JSON, nullable=False, default=list)
    buying_circumstances = Column(JSON, nullable=False, default=list)
    alternatives_used = Column(JSON, nullable=False, default=list)
    decision_unit_roles = Column(JSON, nullable=False, default=list)
    willingness_to_pay_notes = Column(Text, nullable=False, default="")
    strategy_impact_note = Column(Text, nullable=False, default="")
    evidence_basis = Column(String(40), nullable=False, default="secondary_and_1p")
    limitations = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_segments_scope"),
        UniqueConstraint("tenant_id", "project_id", "name", name="uq_pemee_segments_name"),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_segments_project",
        ),
        Index("ix_pemee_segments_scope", "tenant_id", "project_id"),
    )


class PemeeJobToBeDone(Base):
    __tablename__ = "pemee_jtbds"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    segment_id = Column(String(64), nullable=False)
    trigger_circumstance = Column(Text, nullable=False)
    desired_progress = Column(Text, nullable=False)
    push_forces = Column(JSON, nullable=False, default=list)
    pull_forces = Column(JSON, nullable=False, default=list)
    habit_forces = Column(JSON, nullable=False, default=list)
    anxiety_forces = Column(JSON, nullable=False, default=list)
    supporting_observation_ids = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_jtbds_project",
        ),
        ForeignKeyConstraint(
            ["segment_id", "tenant_id", "project_id"],
            ["pemee_segments.id", "pemee_segments.tenant_id", "pemee_segments.project_id"],
            ondelete="CASCADE",
            name="fk_pemee_jtbds_segment",
        ),
        Index("ix_pemee_jtbds_scope", "tenant_id", "project_id"),
    )
