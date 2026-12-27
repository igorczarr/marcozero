"""PEMEE — Schemas Pydantic v2 do Research Charter e dos 18 objetos centrais com invariantes epistêmicos."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, model_validator

from modules.pemee.constitution import (
    DeliverableId,
    KnowledgeState,
    OfferPerformanceClass,
    PemeeStep,
    SourceAccessPolicy,
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class _ScopedEntity(BaseModel):
    id: str = Field(..., min_length=1)
    tenant_id: int = Field(..., gt=0)
    project_id: str = Field(..., min_length=1)
    created_at: datetime = Field(default_factory=_utcnow)


class ResearchCharter(BaseModel):
    tenant_id: int = Field(..., gt=0)
    project_id: str = Field(..., min_length=1)
    problem_statement: str = Field(..., min_length=5)
    products_and_services: List[str] = Field(default_factory=list)
    revenue_model: str = ""
    pricing_summary: str = ""
    target_audience_scope: str = ""
    geography: str = "Brasil"
    acquisition_channels: List[str] = Field(default_factory=list)
    known_competitors: List[str] = Field(default_factory=list)
    commercial_objectives: List[str] = Field(default_factory=list)
    operational_limits: List[str] = Field(default_factory=list)
    questions: List[str] = Field(default_factory=list)


class ResearchProject(_ScopedEntity):
    name: str
    slug: str
    category: str
    is_pilot: bool = False
    charter: Optional[ResearchCharter] = None
    current_step: PemeeStep = PemeeStep.PESQUISA


class ResearchQuestion(_ScopedEntity):
    question_text: str
    dimension: str
    priority: int = Field(default=1, ge=1, le=5)
    selected_method_ids: List[str] = Field(default_factory=list)


class SourceRecord(_ScopedEntity):
    catalog_source_id: str
    url_or_ref: str
    access_policy: SourceAccessPolicy
    permissions_verified: bool = False
    limitations: str = ""


class SourceSnapshot(_ScopedEntity):
    source_id: str
    content_hash: str
    captured_at: datetime = Field(default_factory=_utcnow)
    surface: str = "general"
    raw_ref: str = ""


class Observation(_ScopedEntity):
    source_id: str
    snapshot_id: str
    excerpt: str = Field(..., min_length=1)
    context_summary: str = ""
    entity_label: str = ""
    observed_at: Optional[datetime] = None
    pseudonymized_author: Optional[str] = None
    knowledge_state: KnowledgeState = KnowledgeState.OBSERVED


class Participant(_ScopedEntity):
    pseudonym: str
    segment_hint: str = ""
    recruitment_channel: str = ""
    lgpd_consent_ref: Optional[str] = None


class CodedObservation(_ScopedEntity):
    observation_id: str
    dimension: str
    code_label: str
    coder_id: str
    codebook_version: str = "1.0"
    notes: str = ""


class Claim(_ScopedEntity):
    deliverable_id: DeliverableId = DeliverableId.CONSUMER_INTELLIGENCE
    statement: str = Field(..., min_length=5)
    knowledge_state: KnowledgeState
    supporting_observation_ids: List[str] = Field(default_factory=list)
    independent_source_ids: List[str] = Field(default_factory=list)
    limitations: str = ""
    is_critical: bool = False
    human_reviewed: bool = False
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    review_notes: str = ""

    @model_validator(mode="after")
    def _enforce_epistemic_support(self) -> "Claim":
        if self.knowledge_state in {KnowledgeState.OBSERVED, KnowledgeState.CORROBORATED}:
            if len(self.supporting_observation_ids) < 1:
                raise ValueError(
                    f"Claim '{self.knowledge_state.value}' exige ao menos 1 observacao de suporte."
                )
        if self.knowledge_state == KnowledgeState.CORROBORATED:
            unique_sources = {s.strip() for s in self.independent_source_ids if s.strip()}
            if len(unique_sources) < 2:
                raise ValueError(
                    "Claim 'corroborated' exige ao menos 2 fontes independentes."
                )
        if self.human_reviewed and not (self.reviewed_by or "").strip():
            raise ValueError("Claim revisada por humano exige 'reviewed_by' preenchido.")
        return self


class Counterclaim(_ScopedEntity):
    claim_id: str
    observation_id: str
    contradiction_type: str
    severity: str = "medium"
    resolution_notes: str = ""


class Segment(_ScopedEntity):
    name: str
    defining_needs: List[str] = Field(default_factory=list)
    buying_circumstances: List[str] = Field(default_factory=list)
    alternatives_used: List[str] = Field(default_factory=list)
    decision_unit_roles: List[str] = Field(default_factory=list)
    willingness_to_pay_notes: str = ""
    strategy_impact_note: str = ""
    evidence_basis: str = "secondary_and_1p"
    limitations: str = ""


class JobToBeDone(_ScopedEntity):
    segment_id: str
    trigger_circumstance: str
    desired_progress: str
    push_forces: List[str] = Field(default_factory=list)
    pull_forces: List[str] = Field(default_factory=list)
    habit_forces: List[str] = Field(default_factory=list)
    anxiety_forces: List[str] = Field(default_factory=list)
    supporting_observation_ids: List[str] = Field(default_factory=list)


class Competitor(_ScopedEntity):
    name: str
    category: str
    website_url: str = ""
    positioning_summary: str = ""
    pricing_summary: str = ""
    funnel_surfaces_audited: List[str] = Field(default_factory=list)
    strengths_observed: List[str] = Field(default_factory=list)
    complaints_observed: List[str] = Field(default_factory=list)


class OfferRecord(_ScopedEntity):
    competitor_id: Optional[str] = None
    offer_name: str
    target_audience: str = ""
    promise: str = ""
    mechanism_description: str = ""
    deliverables: List[str] = Field(default_factory=list)
    price_structure: str = ""
    guarantee_type: str = ""
    bonuses: List[str] = Field(default_factory=list)
    performance_class: OfferPerformanceClass = OfferPerformanceClass.UNKNOWN_RESULT
    verified_evidence_ref: Optional[str] = None
    limitations: str = ""

    @model_validator(mode="after")
    def _enforce_verified_performance_ref(self) -> "OfferRecord":
        if self.performance_class == OfferPerformanceClass.VERIFIED_COMMERCIAL_RESULT:
            if not (self.verified_evidence_ref or "").strip():
                raise ValueError(
                    "OfferRecord com 'verified_commercial_result' exige 'verified_evidence_ref' preenchido."
                )
        return self


class CreativeAsset(_ScopedEntity):
    competitor_id: Optional[str] = None
    offer_id: Optional[str] = None
    surface: str
    format_type: str
    hook: str = ""
    lead: str = ""
    cta: str = ""
    awareness_stage: str = ""
    pattern_status: str = "observed_format"
    source_snapshot_id: Optional[str] = None


class StrategicOption(_ScopedEntity):
    title: str
    description: str
    opportunity_attractiveness: str = Field(..., min_length=1)
    evidence_strength: KnowledgeState
    supporting_claim_ids: List[str] = Field(default_factory=list)
    delivery_feasibility_notes: str = ""
    economic_viability_notes: str = ""
    errc_actions: Dict[str, List[str]] = Field(default_factory=dict)


class DecisionRecord(_ScopedEntity):
    title: str
    strategic_option_id: Optional[str] = None
    objective: str
    success_criteria: str
    supporting_claim_ids: List[str] = Field(default_factory=list)
    rationale_limitations: str = ""
    approved_by: Optional[str] = None

    @model_validator(mode="after")
    def _enforce_decision_traceability(self) -> "DecisionRecord":
        if not self.supporting_claim_ids and not self.rationale_limitations.strip():
            raise ValueError(
                "DecisionRecord exige 'supporting_claim_ids' ou 'rationale_limitations' explicito."
            )
        return self


class ExperimentRecord(_ScopedEntity):
    decision_id: Optional[str] = None
    problem: str
    hypothesis: str
    segment_id: Optional[str] = None
    tested_variable: str
    control_description: str
    primary_metric: str
    guardrail_metrics: List[str] = Field(default_factory=list)
    baseline_value: Optional[float] = None
    minimum_detectable_effect: Optional[float] = None
    sample_size_target: Optional[int] = Field(default=None, ge=1)
    duration_days: Optional[int] = Field(default=None, ge=1)
    is_qualitative_pilot: bool = False


class ExperimentResult(_ScopedEntity):
    experiment_id: str
    observed_metrics: Dict[str, Any] = Field(default_factory=dict)
    incrementality_method: str = "uncontrolled"
    statistical_power_note: str = ""
    conclusion: str = ""
    next_decision: str = ""
    knowledge_state: KnowledgeState = KnowledgeState.OBSERVED
