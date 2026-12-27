"""PEMEE — Modelos ORM SQLAlchemy (Etapa 2: Passo 01 + Espionagem Etica de Funis)."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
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


class PemeeProject(Base):
    __tablename__ = "pemee_projects"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    slug = Column(String(120), nullable=False)
    name = Column(String(220), nullable=False)
    category = Column(String(120), nullable=False)
    is_pilot = Column(Boolean, nullable=False, default=False)
    current_step = Column(String(24), nullable=False, default="pesquisa")
    charter_json = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    __table_args__ = (
        UniqueConstraint("tenant_id", "slug", name="uq_pemee_projects_tenant_slug"),
        UniqueConstraint("id", "tenant_id", name="uq_pemee_projects_id_tenant"),
        CheckConstraint(
            "current_step IN ('pesquisa','estudo','modelagem','execucao','aprendizagem')",
            name="ck_pemee_projects_step",
        ),
    )


class PemeeQuestion(Base):
    __tablename__ = "pemee_questions"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    question_text = Column(Text, nullable=False)
    dimension = Column(String(80), nullable=False)
    priority = Column(Integer, nullable=False, default=1)
    selected_method_ids = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_questions_project",
        ),
        CheckConstraint("priority >= 1 AND priority <= 5", name="ck_pemee_questions_priority"),
        Index("ix_pemee_questions_scope", "tenant_id", "project_id"),
    )


class PemeeSource(Base):
    __tablename__ = "pemee_sources"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    catalog_source_id = Column(String(80), nullable=False)
    url_or_ref = Column(Text, nullable=False)
    access_policy = Column(String(40), nullable=False)
    permissions_verified = Column(Boolean, nullable=False, default=False)
    limitations = Column(Text, nullable=False, default="")
    metadata_json = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_sources_scope"),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_sources_project",
        ),
        Index("ix_pemee_sources_scope", "tenant_id", "project_id"),
    )


class PemeeSourceSnapshot(Base):
    __tablename__ = "pemee_source_snapshots"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    source_id = Column(String(64), nullable=False)
    content_hash = Column(String(64), nullable=False)
    captured_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    surface = Column(String(60), nullable=False, default="general")
    capture_mode = Column(String(32), nullable=False, default="manual_ingest")
    http_status = Column(Integer, nullable=True)
    content_type = Column(String(120), nullable=False, default="text/plain")
    raw_ref = Column(Text, nullable=False, default="")
    raw_text = Column(Text, nullable=False, default="")
    extracted_meta_json = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "project_id", "source_id", "content_hash",
            name="uq_pemee_snapshots_dedup",
        ),
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_snapshots_scope"),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_snapshots_project",
        ),
        ForeignKeyConstraint(
            ["source_id", "tenant_id", "project_id"],
            ["pemee_sources.id", "pemee_sources.tenant_id", "pemee_sources.project_id"],
            ondelete="RESTRICT",
            name="fk_pemee_snapshots_source",
        ),
        Index("ix_pemee_snapshots_scope", "tenant_id", "project_id"),
    )


class PemeeObservation(Base):
    __tablename__ = "pemee_observations"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    source_id = Column(String(64), nullable=False)
    snapshot_id = Column(String(64), nullable=False)
    excerpt = Column(Text, nullable=False)
    context_summary = Column(Text, nullable=False, default="")
    entity_label = Column(String(200), nullable=False, default="")
    observed_at = Column(DateTime(timezone=True), nullable=True)
    pseudonymized_author = Column(String(120), nullable=True)
    knowledge_state = Column(String(24), nullable=False, default="observed")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_observations_scope"),
        ForeignKeyConstraint(
            ["source_id", "tenant_id", "project_id"],
            ["pemee_sources.id", "pemee_sources.tenant_id", "pemee_sources.project_id"],
            ondelete="CASCADE",
            name="fk_pemee_observations_source",
        ),
        ForeignKeyConstraint(
            ["snapshot_id", "tenant_id", "project_id"],
            ["pemee_source_snapshots.id", "pemee_source_snapshots.tenant_id", "pemee_source_snapshots.project_id"],
            ondelete="CASCADE",
            name="fk_pemee_observations_snapshot",
        ),
        CheckConstraint(
            "knowledge_state IN ('observed','corroborated','inferred','hypothesis','unknown')",
            name="ck_pemee_observations_state",
        ),
        Index("ix_pemee_observations_scope", "tenant_id", "project_id"),
    )


class PemeeCompetitor(Base):
    __tablename__ = "pemee_competitors"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    name = Column(String(200), nullable=False)
    category = Column(String(120), nullable=False)
    website_url = Column(Text, nullable=False, default="")
    positioning_summary = Column(Text, nullable=False, default="")
    pricing_summary = Column(Text, nullable=False, default="")
    funnel_surfaces_audited = Column(JSON, nullable=False, default=list)
    strengths_observed = Column(JSON, nullable=False, default=list)
    complaints_observed = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_competitors_scope"),
        UniqueConstraint("tenant_id", "project_id", "name", name="uq_pemee_competitors_name"),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_competitors_project",
        ),
        Index("ix_pemee_competitors_scope", "tenant_id", "project_id"),
    )


class PemeeOffer(Base):
    __tablename__ = "pemee_offers"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    competitor_id = Column(String(64), nullable=True)
    source_snapshot_id = Column(String(64), nullable=True)
    offer_name = Column(String(240), nullable=False)
    target_audience = Column(Text, nullable=False, default="")
    promise = Column(Text, nullable=False, default="")
    mechanism_description = Column(Text, nullable=False, default="")
    deliverables = Column(JSON, nullable=False, default=list)
    price_structure = Column(Text, nullable=False, default="")
    guarantee_type = Column(Text, nullable=False, default="")
    bonuses = Column(JSON, nullable=False, default=list)
    performance_class = Column(String(40), nullable=False, default="unknown_result")
    verified_evidence_ref = Column(Text, nullable=True)
    limitations = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_pemee_offers_scope"),
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_offers_project",
        ),
        ForeignKeyConstraint(
            ["competitor_id", "tenant_id", "project_id"],
            ["pemee_competitors.id", "pemee_competitors.tenant_id", "pemee_competitors.project_id"],
            ondelete="SET NULL",
            name="fk_pemee_offers_competitor",
        ),
        ForeignKeyConstraint(
            ["source_snapshot_id", "tenant_id", "project_id"],
            ["pemee_source_snapshots.id", "pemee_source_snapshots.tenant_id", "pemee_source_snapshots.project_id"],
            ondelete="SET NULL",
            name="fk_pemee_offers_snapshot",
        ),
        CheckConstraint(
            "performance_class <> 'verified_commercial_result' OR "
            "(verified_evidence_ref IS NOT NULL AND length(trim(verified_evidence_ref)) > 0)",
            name="ck_pemee_offers_verified_ref",
        ),
        Index("ix_pemee_offers_scope", "tenant_id", "project_id"),
    )


class PemeeCreativeAsset(Base):
    __tablename__ = "pemee_creative_assets"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    competitor_id = Column(String(64), nullable=True)
    offer_id = Column(String(64), nullable=True)
    source_snapshot_id = Column(String(64), nullable=True)
    surface = Column(String(60), nullable=False)
    format_type = Column(String(60), nullable=False)
    hook = Column(Text, nullable=False, default="")
    lead = Column(Text, nullable=False, default="")
    cta = Column(Text, nullable=False, default="")
    awareness_stage = Column(String(60), nullable=False, default="")
    pattern_status = Column(String(40), nullable=False, default="observed_format")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_creatives_project",
        ),
        Index("ix_pemee_creatives_scope", "tenant_id", "project_id"),
    )


class PemeeGateEvaluation(Base):
    __tablename__ = "pemee_gate_evaluations"

    id = Column(String(64), primary_key=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(String(64), nullable=False)
    gate_name = Column(String(60), nullable=False)
    passed = Column(Boolean, nullable=False)
    blocking_failures = Column(JSON, nullable=False, default=list)
    warnings = Column(JSON, nullable=False, default=list)
    checklist_json = Column(JSON, nullable=False, default=dict)
    inventory_summary_json = Column(JSON, nullable=False, default=dict)
    evaluated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "tenant_id"],
            ["pemee_projects.id", "pemee_projects.tenant_id"],
            ondelete="CASCADE",
            name="fk_pemee_gates_project",
        ),
        Index("ix_pemee_gates_scope", "tenant_id", "project_id"),
    )
