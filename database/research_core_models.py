"""PRISMA Research Core v1.1 — Modelos ORM (Parte 1: Projetos, Fontes, Snapshots, Evidencias & Codificacao)."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any

from sqlalchemy import (
    CheckConstraint, Column, DateTime, Float, ForeignKey, ForeignKeyConstraint,
    Index, Integer, JSON, String, Text, UniqueConstraint,
)
from sqlalchemy.types import TypeDecorator, UserDefinedType

from database.models import Base, PersonaStudy


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class _PgVectorType(UserDefinedType):
    cache_ok = True

    def __init__(self, dim: int = 1536) -> None:
        self.dim = dim

    def get_col_spec(self, **kw: Any) -> str:
        return f"vector({self.dim})"


class PgVectorText(TypeDecorator):
    """Compila `vector(1536)` no PostgreSQL e `TEXT` JSON no SQLite sem exigir pacote externo."""

    impl = Text
    cache_ok = True

    def __init__(self, dim: int = 1536) -> None:
        super().__init__()
        self.dim = dim

    def load_dialect_impl(self, dialect: Any) -> Any:
        if dialect.name == "postgresql":
            return dialect.type_descriptor(_PgVectorType(self.dim))
        return dialect.type_descriptor(Text())

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, str):
            return value
        vec = [float(x) for x in value]
        if dialect.name == "postgresql":
            return "[" + ",".join(f"{x:.8g}" for x in vec) + "]"
        return json.dumps(vec)

    def process_result_value(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, (list, tuple)):
            return [float(x) for x in value]
        s = str(value).strip()
        if not s:
            return None
        if s.startswith("[") and s.endswith("]"):
            return [float(x) for x in json.loads(s)]
        return json.loads(s)


class RcProject(Base):
    __tablename__ = "rc_projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    slug = Column(String(120), nullable=False)
    name = Column(String(220), nullable=False)
    niche_slug = Column(String(120), nullable=True)
    status = Column(String(24), nullable=False, server_default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    __table_args__ = (
        CheckConstraint("status IN ('active','paused','archived')", name="ck_rc_projects_status"),
        UniqueConstraint("tenant_id", "slug", name="uq_rc_projects_tenant_slug"),
        UniqueConstraint("id", "tenant_id", name="uq_rc_projects_id_tenant"),
    )


class RcIndependenceGroup(Base):
    __tablename__ = "rc_independence_groups"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    group_key = Column(String(160), nullable=False)
    entity_label = Column(String(220), nullable=False)
    platform = Column(String(40), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        UniqueConstraint("project_id", "group_key", name="uq_rc_ind_groups_proj_key"),
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_rc_ind_groups_id_t_p"),
        ForeignKeyConstraint(["project_id", "tenant_id"], ["rc_projects.id", "rc_projects.tenant_id"], name="fk_rc_ind_groups_proj", ondelete="CASCADE"),
    )


class RcConsentRecord(Base):
    __tablename__ = "rc_consent_records"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    consent_code = Column(String(64), nullable=False)
    consent_version = Column(String(32), nullable=False)
    controller_name = Column(String(180), nullable=False)
    processor_name = Column(String(180), nullable=False)
    purpose_scope = Column(Text, nullable=False)
    granted_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(24), nullable=False, server_default="active")
    __table_args__ = (
        CheckConstraint("status IN ('active','revoked','expired')", name="ck_rc_consent_status"),
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_rc_consent_id_t_p"),
        UniqueConstraint("project_id", "consent_code", name="uq_rc_consent_proj_code"),
        ForeignKeyConstraint(["project_id", "tenant_id"], ["rc_projects.id", "rc_projects.tenant_id"], name="fk_rc_consent_proj", ondelete="CASCADE"),
    )


class RcCodingRun(Base):
    __tablename__ = "rc_coding_runs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    coder_id = Column(String(80), nullable=False)
    coder_kind = Column(String(24), nullable=False)
    reliability_tier = Column(String(24), nullable=False)
    model_version = Column(String(80), nullable=True)
    prompt_hash = Column(String(64), nullable=True)
    taxonomy_version = Column(String(30), nullable=False)
    config_json = Column(JSON, nullable=False, default=dict)
    input_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("coder_kind IN ('lexical','tfidf_loo','llm_a','llm_b','human')", name="ck_rc_coding_runs_kind"),
        CheckConstraint("reliability_tier IN ('machine_machine','human_machine','human_human')", name="ck_rc_coding_runs_tier"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", name="uq_rc_coding_runs_id_t_p_s"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_coding_runs_study", ondelete="CASCADE"),
    )


class RcSource(Base):
    __tablename__ = "rc_sources"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    independence_group_id = Column(Integer, nullable=False)
    origin_class = Column(String(32), nullable=False)
    medium = Column(String(40), nullable=False)
    platform = Column(String(40), nullable=False)
    source_url = Column(Text, nullable=True)
    source_title = Column(String(300), nullable=False)
    legal_basis = Column(String(40), nullable=False)
    consent_record_id = Column(Integer, nullable=True)
    permission_status = Column(String(24), nullable=False, server_default="pending_review")
    license_terms = Column(String(120), nullable=False)
    retention_days = Column(Integer, nullable=False, server_default="365")
    retention_expires_at = Column(DateTime(timezone=True), nullable=True)
    privacy_tier = Column(String(20), nullable=False, server_default="pseudonymized")
    participant_pseudonym = Column(String(80), nullable=True)
    segment_tag = Column(String(60), nullable=True)
    pii_redacted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("origin_class IN ('primary_research','internal_operational','secondary_institutional','public_web')", name="ck_rc_sources_origin"),
        CheckConstraint("medium IN ('interview_transcript','survey','crm_export','pdf_report','app_review','forum_post','web_page','experiment_log')", name="ck_rc_sources_medium"),
        CheckConstraint("legal_basis IN ('consent','legitimate_interest','contract_execution','legal_obligation','public_manifest_data','anonymized_statistical')", name="ck_rc_sources_legal_basis"),
        CheckConstraint("permission_status IN ('pending_review','approved_internal','approved_commercial','restricted','quarantined','revoked')", name="ck_rc_sources_perm"),
        CheckConstraint("retention_days > 0", name="ck_rc_sources_retention"),
        CheckConstraint("privacy_tier IN ('raw_pii','pseudonymized','anonymized')", name="ck_rc_sources_privacy"),
        CheckConstraint("legal_basis <> 'consent' OR consent_record_id IS NOT NULL", name="ck_rc_sources_consent_req"),
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_rc_sources_id_t_p"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", name="uq_rc_sources_id_t_p_s"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_sources_study", ondelete="CASCADE"),
        ForeignKeyConstraint(["independence_group_id", "tenant_id", "project_id"], ["rc_independence_groups.id", "rc_independence_groups.tenant_id", "rc_independence_groups.project_id"], name="fk_rc_sources_ind_group", ondelete="RESTRICT"),
        ForeignKeyConstraint(["consent_record_id", "tenant_id", "project_id"], ["rc_consent_records.id", "rc_consent_records.tenant_id", "rc_consent_records.project_id"], name="fk_rc_sources_consent", ondelete="RESTRICT"),
        Index("ix_rc_sources_t_p_s", "tenant_id", "project_id", "study_id"),
    )


class RcSourceSnapshot(Base):
    __tablename__ = "rc_source_snapshots"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    source_id = Column(Integer, nullable=False)
    content_sha256 = Column(String(64), nullable=False)
    artifact_uri = Column(String(500), nullable=True)
    mime_type = Column(String(80), nullable=False)
    extractor_engine = Column(String(30), nullable=False)
    extractor_version = Column(String(40), nullable=True)
    raw_char_count = Column(Integer, nullable=False, server_default="0")
    erasure_status = Column(String(20), nullable=False, server_default="active")
    erased_at = Column(DateTime(timezone=True), nullable=True)
    captured_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("extractor_engine IN ('docling','json_direct','markdown_direct','collector')", name="ck_rc_snapshots_engine"),
        CheckConstraint("erasure_status IN ('active','erased')", name="ck_rc_snapshots_erasure"),
        UniqueConstraint("source_id", "content_sha256", name="uq_rc_snapshots_src_sha"),
        UniqueConstraint("id", "tenant_id", "project_id", name="uq_rc_snapshots_id_t_p"),
        ForeignKeyConstraint(["source_id", "tenant_id", "project_id"], ["rc_sources.id", "rc_sources.tenant_id", "rc_sources.project_id"], name="fk_rc_snapshots_src", ondelete="CASCADE"),
        Index("ix_rc_source_snapshots_project_sha", "project_id", "content_sha256"),
    )


class RcEvidenceUnit(Base):
    __tablename__ = "rc_evidence_units"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    source_id = Column(Integer, nullable=False)
    snapshot_id = Column(Integer, nullable=False)
    independence_group_id = Column(Integer, nullable=False)
    unit_code = Column(String(24), nullable=False)
    excerpt_anonymized = Column(Text, nullable=False)
    speaker_role = Column(String(40), nullable=True)
    segment_tag = Column(String(60), nullable=True)
    span_locator_json = Column(JSON, nullable=False, default=dict)
    directness = Column(String(24), nullable=False, server_default="direct_evidence")
    relevance_tier = Column(String(24), nullable=False, server_default="core_b2b")
    exclusion_reason = Column(String(80), nullable=True)
    epistemic_level = Column(String(20), nullable=False, server_default="E1_observed")
    duplicate_cluster_id = Column(String(64), nullable=True)
    embedding = Column(PgVectorText(1536), nullable=True)
    embedding_model = Column(String(64), nullable=True)
    embedding_generated_at = Column(DateTime(timezone=True), nullable=True)
    content_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("directness IN ('direct_evidence','indirect_proxy','adjacent_benchmark')", name="ck_rc_ev_directness"),
        CheckConstraint("relevance_tier IN ('core_b2b','adjacent_benchmark','excluded','quarantine')", name="ck_rc_ev_relevance"),
        CheckConstraint("embedding IS NULL OR (embedding_model = 'text-embedding-3-small' AND embedding_generated_at IS NOT NULL)", name="ck_rc_ev_embedding_meta"),
        UniqueConstraint("study_id", "unit_code", name="uq_rc_ev_study_code"),
        UniqueConstraint("snapshot_id", "content_hash", name="uq_rc_ev_snap_hash"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", name="uq_rc_ev_id_t_p_s"),
        ForeignKeyConstraint(["source_id", "tenant_id", "project_id", "study_id"], ["rc_sources.id", "rc_sources.tenant_id", "rc_sources.project_id", "rc_sources.study_id"], name="fk_rc_ev_source", ondelete="CASCADE"),
        ForeignKeyConstraint(["snapshot_id", "tenant_id", "project_id"], ["rc_source_snapshots.id", "rc_source_snapshots.tenant_id", "rc_source_snapshots.project_id"], name="fk_rc_ev_snapshot", ondelete="CASCADE"),
        ForeignKeyConstraint(["independence_group_id", "tenant_id", "project_id"], ["rc_independence_groups.id", "rc_independence_groups.tenant_id", "rc_independence_groups.project_id"], name="fk_rc_ev_ind_group", ondelete="RESTRICT"),
        Index("ix_rc_evidence_units_t_p_s", "tenant_id", "project_id", "study_id"),
    )


class RcCodedSignal(Base):
    __tablename__ = "rc_coded_signals"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    coding_run_id = Column(Integer, nullable=False)
    evidence_unit_id = Column(Integer, nullable=False)
    voc_plane = Column(String(32), nullable=False)
    jtbd_dimension = Column(String(40), nullable=True)
    score_auxiliary = Column(Float, nullable=False, server_default="0.0")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        UniqueConstraint("coding_run_id", "evidence_unit_id", name="uq_rc_coded_run_unit"),
        ForeignKeyConstraint(["coding_run_id", "tenant_id", "project_id", "study_id"], ["rc_coding_runs.id", "rc_coding_runs.tenant_id", "rc_coding_runs.project_id", "rc_coding_runs.study_id"], name="fk_rc_coded_run", ondelete="CASCADE"),
        ForeignKeyConstraint(["evidence_unit_id", "tenant_id", "project_id", "study_id"], ["rc_evidence_units.id", "rc_evidence_units.tenant_id", "rc_evidence_units.project_id", "rc_evidence_units.study_id"], name="fk_rc_coded_unit", ondelete="CASCADE"),
        Index("ix_rc_coded_signals_t_p_s", "tenant_id", "project_id", "study_id"),
    )


class RcSignalAdjudication(Base):
    __tablename__ = "rc_signal_adjudications"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    evidence_unit_id = Column(Integer, nullable=False)
    taxonomy_version = Column(String(30), nullable=False)
    resolved_voc_plane = Column(String(32), nullable=False)
    adjudicated_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    rationale = Column(Text, nullable=False)
    adjudicated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("length(rationale) >= 10", name="ck_rc_adj_rationale_len"),
        UniqueConstraint("evidence_unit_id", "taxonomy_version", name="uq_rc_adj_unit_tax"),
        ForeignKeyConstraint(["evidence_unit_id", "tenant_id", "project_id", "study_id"], ["rc_evidence_units.id", "rc_evidence_units.tenant_id", "rc_evidence_units.project_id", "rc_evidence_units.study_id"], name="fk_rc_adj_unit", ondelete="CASCADE"),
    )


if not any(fk.name == "fk_persona_studies_project_tenant" for fk in PersonaStudy.__table__.foreign_key_constraints):
    PersonaStudy.__table__.append_constraint(
        ForeignKeyConstraint(["project_id", "tenant_id"], ["rc_projects.id", "rc_projects.tenant_id"], name="fk_persona_studies_project_tenant", ondelete="RESTRICT", use_alter=True)
    )
