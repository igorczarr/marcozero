"""PRISMA Research Core v1.1 — Modelos ORM (Parte 2: Claims, Decisoes, Experimentos & Outbox)."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    text,
)

from database.models import Base
import database.research_core_models  # noqa: F401 - garante Base + rc_projects/rc_evidence_units antes


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class RcClaim(Base):
    __tablename__ = "rc_claims"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    claim_code = Column(String(20), nullable=False)
    kind = Column(String(40), nullable=False)
    pillar = Column(String(30), nullable=False, server_default="persona")
    statement = Column(Text, nullable=False)
    epistemic_level = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, server_default="hypothesis")
    confidence_aux = Column(Float, nullable=False, server_default="0.5")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)
    __table_args__ = (
        CheckConstraint("status IN ('accepted','hypothesis','rejected','needs_review')", name="ck_rc_claims_status"),
        UniqueConstraint("study_id", "claim_code", name="uq_rc_claims_study_code"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", name="uq_rc_claims_id_t_p_s"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_claims_study", ondelete="CASCADE"),
        Index("ix_rc_claims_t_p_s", "tenant_id", "project_id", "study_id"),
    )


class RcClaimEvidenceUnit(Base):
    __tablename__ = "rc_claim_evidence_units"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    claim_id = Column(Integer, nullable=False)
    evidence_unit_id = Column(Integer, nullable=False)
    role = Column(String(16), nullable=False)
    is_primary = Column(Boolean, nullable=False, server_default="false")
    weight = Column(Float, nullable=False, server_default="1.0")
    __table_args__ = (
        CheckConstraint("role IN ('support','counter')", name="ck_rc_claim_ev_role"),
        UniqueConstraint("claim_id", "evidence_unit_id", name="uq_rc_claim_ev_pair"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", "role", name="uq_rc_claim_ev_id_t_p_s_role"),
        ForeignKeyConstraint(["claim_id", "tenant_id", "project_id", "study_id"], ["rc_claims.id", "rc_claims.tenant_id", "rc_claims.project_id", "rc_claims.study_id"], name="fk_rc_claim_ev_claim", ondelete="CASCADE"),
        ForeignKeyConstraint(["evidence_unit_id", "tenant_id", "project_id", "study_id"], ["rc_evidence_units.id", "rc_evidence_units.tenant_id", "rc_evidence_units.project_id", "rc_evidence_units.study_id"], name="fk_rc_claim_ev_unit", ondelete="RESTRICT"),
        Index("uq_rc_claim_single_primary_support", "claim_id", unique=True, sqlite_where=text("is_primary = 1 AND role = 'support'"), postgresql_where=text("is_primary = true AND role = 'support'")),
    )


class RcCounterEvidence(Base):
    __tablename__ = "rc_counter_evidence"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    claim_evidence_unit_id = Column(Integer, nullable=False, unique=True)
    expected_role = Column(String(16), nullable=False, server_default="counter")
    contradiction_type = Column(String(40), nullable=False)
    severity = Column(String(16), nullable=False, server_default="medium")
    resolution_status = Column(String(24), nullable=False, server_default="unresolved")
    resolution_notes = Column(Text, nullable=True)
    resolved_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("expected_role = 'counter'", name="ck_rc_counter_role"),
        CheckConstraint("contradiction_type IN ('segment_exception','negative_case','price_resistance','method_limit')", name="ck_rc_counter_type"),
        CheckConstraint("severity IN ('low','medium','high','blocking')", name="ck_rc_counter_sev"),
        CheckConstraint("resolution_status IN ('unresolved','reconciled','refutes_claim')", name="ck_rc_counter_res"),
        ForeignKeyConstraint(["claim_evidence_unit_id", "tenant_id", "project_id", "study_id", "expected_role"], ["rc_claim_evidence_units.id", "rc_claim_evidence_units.tenant_id", "rc_claim_evidence_units.project_id", "rc_claim_evidence_units.study_id", "rc_claim_evidence_units.role"], name="fk_rc_counter_claim_ev", ondelete="CASCADE"),
    )


class RcCitationReview(Base):
    __tablename__ = "rc_citation_reviews"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    claim_id = Column(Integer, nullable=False)
    evidence_unit_id = Column(Integer, nullable=False)
    reviewer_kind = Column(String(24), nullable=False)
    reviewer_id = Column(String(80), nullable=False)
    verdict = Column(String(24), nullable=False)
    rationale = Column(Text, nullable=False)
    reviewed_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("verdict IN ('supported','partially_supported','not_supported','contradicted')", name="ck_rc_cit_verdict"),
        ForeignKeyConstraint(["claim_id", "tenant_id", "project_id", "study_id"], ["rc_claims.id", "rc_claims.tenant_id", "rc_claims.project_id", "rc_claims.study_id"], name="fk_rc_cit_claim", ondelete="CASCADE"),
        ForeignKeyConstraint(["evidence_unit_id", "tenant_id", "project_id", "study_id"], ["rc_evidence_units.id", "rc_evidence_units.tenant_id", "rc_evidence_units.project_id", "rc_evidence_units.study_id"], name="fk_rc_cit_unit", ondelete="CASCADE"),
    )


class RcHypothesis(Base):
    __tablename__ = "rc_hypotheses"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    hypothesis_code = Column(String(24), nullable=False)
    claim_id = Column(Integer, nullable=True)
    statement = Column(Text, nullable=False)
    falsification_criteria = Column(Text, nullable=False)
    epistemic_level = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, server_default="open")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("status IN ('open','testing','supported','refuted')", name="ck_rc_hyp_status"),
        UniqueConstraint("study_id", "hypothesis_code", name="uq_rc_hyp_study_code"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", name="uq_rc_hyp_id_t_p_s"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_hyp_study", ondelete="CASCADE"),
        ForeignKeyConstraint(["claim_id", "tenant_id", "project_id", "study_id"], ["rc_claims.id", "rc_claims.tenant_id", "rc_claims.project_id", "rc_claims.study_id"], name="fk_rc_hyp_claim", ondelete="SET NULL"),
    )


class RcDecision(Base):
    __tablename__ = "rc_decisions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    decision_code = Column(String(24), nullable=False)
    title = Column(String(240), nullable=False)
    statement = Column(Text, nullable=False)
    owner_role = Column(String(80), nullable=False)
    impact_level = Column(String(16), nullable=False)
    reversibility = Column(String(16), nullable=False)
    epistemic_ceiling = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, server_default="proposed")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("impact_level IN ('low','medium','high')", name="ck_rc_dec_impact"),
        CheckConstraint("reversibility IN ('reversible','costly','irreversible')", name="ck_rc_dec_rev"),
        CheckConstraint("status IN ('proposed','approved','needs_review','superseded')", name="ck_rc_dec_status"),
        UniqueConstraint("study_id", "decision_code", name="uq_rc_dec_study_code"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", name="uq_rc_dec_id_t_p_s"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_dec_study", ondelete="CASCADE"),
    )


class RcDecisionClaim(Base):
    __tablename__ = "rc_decision_claims"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    decision_id = Column(Integer, nullable=False)
    claim_id = Column(Integer, nullable=False)
    __table_args__ = (
        UniqueConstraint("decision_id", "claim_id", name="uq_rc_dec_claim_pair"),
        ForeignKeyConstraint(["decision_id", "tenant_id", "project_id", "study_id"], ["rc_decisions.id", "rc_decisions.tenant_id", "rc_decisions.project_id", "rc_decisions.study_id"], name="fk_rc_dc_decision", ondelete="CASCADE"),
        ForeignKeyConstraint(["claim_id", "tenant_id", "project_id", "study_id"], ["rc_claims.id", "rc_claims.tenant_id", "rc_claims.project_id", "rc_claims.study_id"], name="fk_rc_dc_claim", ondelete="CASCADE"),
    )


class RcExperiment(Base):
    __tablename__ = "rc_experiments"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    experiment_code = Column(String(24), nullable=False)
    hypothesis_id = Column(Integer, nullable=True)
    decision_id = Column(Integer, nullable=True)
    design_type = Column(String(32), nullable=False)
    analysis_unit = Column(String(80), nullable=False)
    control_group_desc = Column(Text, nullable=True)
    randomization_method = Column(String(80), nullable=True)
    population_criteria = Column(Text, nullable=False)
    target_sample_n = Column(Integer, nullable=False)
    sample_rationale = Column(Text, nullable=False)
    baseline_value = Column(Float, nullable=True)
    mde_value = Column(Float, nullable=True)
    statistical_power = Column(Float, nullable=True)
    alpha_level = Column(Float, nullable=True)
    primary_metric_name = Column(String(120), nullable=False)
    metric_unit = Column(String(40), nullable=False)
    metric_denominator = Column(String(80), nullable=False)
    observation_window_days = Column(Integer, nullable=False)
    success_threshold_operator = Column(String(4), nullable=False)
    success_threshold_value = Column(Float, nullable=False)
    pre_analysis_plan_uri = Column(String(400), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    deviations_log = Column(Text, nullable=True)
    status = Column(String(24), nullable=False, server_default="planned")
    __table_args__ = (
        CheckConstraint("design_type IN ('pilot_test','controlled_experiment','observational')", name="ck_rc_exp_design"),
        CheckConstraint("success_threshold_operator IN ('>=','<=','>','<')", name="ck_rc_exp_op"),
        UniqueConstraint("study_id", "experiment_code", name="uq_rc_exp_study_code"),
        UniqueConstraint("id", "tenant_id", "project_id", "study_id", name="uq_rc_exp_id_t_p_s"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_exp_study", ondelete="CASCADE"),
        ForeignKeyConstraint(["hypothesis_id", "tenant_id", "project_id", "study_id"], ["rc_hypotheses.id", "rc_hypotheses.tenant_id", "rc_hypotheses.project_id", "rc_hypotheses.study_id"], name="fk_rc_exp_hyp", ondelete="SET NULL"),
        ForeignKeyConstraint(["decision_id", "tenant_id", "project_id", "study_id"], ["rc_decisions.id", "rc_decisions.tenant_id", "rc_decisions.project_id", "rc_decisions.study_id"], name="fk_rc_exp_dec", ondelete="SET NULL"),
        Index("ix_rc_experiments_t_p_s", "tenant_id", "project_id", "study_id"),
    )


class RcExperimentResult(Base):
    __tablename__ = "rc_experiment_results"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    experiment_id = Column(Integer, nullable=False)
    observed_sample_n = Column(Integer, nullable=False)
    metric_value = Column(Float, nullable=False)
    metric_unit = Column(String(40), nullable=False)
    metric_denominator = Column(String(80), nullable=False)
    baseline_value = Column(Float, nullable=True)
    outcome = Column(String(20), nullable=False)
    proof_evidence_unit_id = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    recorded_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("observed_sample_n >= 0", name="ck_rc_exp_res_sample"),
        CheckConstraint("outcome IN ('validated','refuted','inconclusive')", name="ck_rc_exp_res_outcome"),
        CheckConstraint("outcome <> 'validated' OR (proof_evidence_unit_id IS NOT NULL AND observed_sample_n > 0)", name="ck_rc_exp_res_proof"),
        ForeignKeyConstraint(["experiment_id", "tenant_id", "project_id", "study_id"], ["rc_experiments.id", "rc_experiments.tenant_id", "rc_experiments.project_id", "rc_experiments.study_id"], name="fk_rc_exp_res_exp", ondelete="CASCADE"),
        ForeignKeyConstraint(["proof_evidence_unit_id", "tenant_id", "project_id", "study_id"], ["rc_evidence_units.id", "rc_evidence_units.tenant_id", "rc_evidence_units.project_id", "rc_evidence_units.study_id"], name="fk_rc_exp_res_proof", ondelete="RESTRICT"),
    )


class RcLegacyUnbackedClaim(Base):
    __tablename__ = "rc_legacy_unbacked_claims"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    legacy_claim_id = Column(Integer, nullable=False)
    statement = Column(Text, nullable=False)
    origin_table = Column(String(60), nullable=False, server_default="prisma_claims")
    quarantine_reason = Column(String(120), nullable=False, server_default="zero_evidence_units")
    triage_status = Column(String(24), nullable=False, server_default="quarantined")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    __table_args__ = (
        CheckConstraint("triage_status IN ('quarantined','promoted','discarded')", name="ck_rc_legacy_triage"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_legacy_study", ondelete="CASCADE"),
    )


class RcProjectionOutbox(Base):
    __tablename__ = "rc_projection_outbox"
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, nullable=False)
    project_id = Column(Integer, nullable=False)
    study_id = Column(Integer, nullable=False)
    aggregate_type = Column(String(40), nullable=False)
    aggregate_id = Column(Integer, nullable=False)
    target_table = Column(String(60), nullable=False)
    payload_json = Column(JSON, nullable=False, default=dict)
    status = Column(String(20), nullable=False, server_default="pending")
    retry_count = Column(Integer, nullable=False, server_default="0")
    last_error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    synced_at = Column(DateTime(timezone=True), nullable=True)
    __table_args__ = (
        CheckConstraint("status IN ('pending','synced','failed')", name="ck_rc_outbox_status"),
        ForeignKeyConstraint(["study_id", "tenant_id", "project_id"], ["persona_studies.id", "persona_studies.tenant_id", "persona_studies.project_id"], name="fk_rc_outbox_study", ondelete="CASCADE"),
        Index("ix_rc_projection_outbox_t_p_s", "tenant_id", "project_id", "study_id"),
    )
