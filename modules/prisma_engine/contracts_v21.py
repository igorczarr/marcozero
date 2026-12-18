"""
PRISMA 2.1 — Contratos Tipados (`StudyBundleV21`, `DomainIIHumanIntelligenceOutputV21`) e JSON Schemas (`contracts_v21.py`).

Define o contrato de entrada estruturada da IA Sintetizadora (`StudyBundleV21`) e o contrato
obrigatório de saída dos 12 entregáveis do Domínio II (`Human & Customer Intelligence`), com
exportação direta para JSON Schema e relatório de auditoria pós-IA.
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

EpistemicLevel = Literal[
    "E1_observed",
    "E2_corroborated",
    "E3_inferred",
    "E4_hypothesis",
    "E5_unknown",
]

VocPlaneName = Literal[
    "necessidade",
    "problema",
    "experiencia",
    "insatisfacao",
    "avaliacao_alternativas",
    "intencao_compra",
    "decisao_compra",
    "pos_compra",
]


class BundleEvidenceItemV21(BaseModel):
    code: str
    platform: str
    territory: str = "voz_consumidor"
    evidence_type: str = "dor"
    voc_plane: str = "problema"
    relevance_tier: str = "core_b2b"
    b2b_category: Optional[str] = None
    objection_basis: str = "inferred_from_usage_friction"
    source_url: str = ""
    source_title: str = ""
    excerpt: str


class BundleClaimItemV21(BaseModel):
    code: str
    kind: str
    text: str
    dominant_voc_plane: str = "problema"
    status: str = "hypothesis"
    epistemic_level: EpistemicLevel = "E3_inferred"
    n_evidences: int = 0
    n_sources: int = 0
    support_evidence_codes: List[str] = Field(default_factory=list)
    counter_evidence_codes: List[str] = Field(default_factory=list)


class StudyBundleV21(BaseModel):
    schema_version: str = "prisma_2.1_study_bundle"
    study_id: Optional[int] = None
    client_name: str = "VRTICE"
    vertical_slug: str = ""
    modality: str = "market_scan"
    briefing: Dict[str, Any] = Field(default_factory=dict)
    corpus_manifest: Dict[str, Any] = Field(default_factory=dict)
    voc_eight_planes: Dict[str, Any] = Field(default_factory=dict)
    coding_reliability: Dict[str, Any] = Field(default_factory=dict)
    eligible_evidences: List[BundleEvidenceItemV21] = Field(default_factory=list)
    adjacent_benchmarks: List[BundleEvidenceItemV21] = Field(default_factory=list)
    claims: List[BundleClaimItemV21] = Field(default_factory=list)
    behavioral_clusters_raw: List[Dict[str, Any]] = Field(default_factory=list)
    evidence_graph_summary: Dict[str, Any] = Field(default_factory=dict)


class NeedItemV21(BaseModel):
    need_id: str
    need: str
    category: str
    priority: Literal["alta", "media", "exploratoria"] = "media"
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E3_inferred"


class BehavioralSegmentV21(BaseModel):
    segment_id: str
    name: str
    profile_summary: str
    operational_context: str
    sample_size: int = 0
    share_pct: Optional[float] = None
    salminen_criteria: Dict[str, Any] = Field(default_factory=dict)
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E4_hypothesis"


class SegmentJTBDV21(BaseModel):
    segment_id: str
    functional_jobs: List[str] = Field(default_factory=list)
    emotional_jobs: List[str] = Field(default_factory=list)
    social_jobs: List[str] = Field(default_factory=list)
    desired_outcomes: List[str] = Field(default_factory=list)
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E3_inferred"


class AttributedItemV21(BaseModel):
    statement: str
    literal_quote: Optional[str] = None
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E3_inferred"


class PainsTriadV21(BaseModel):
    functional_pains: List[AttributedItemV21] = Field(default_factory=list)
    emotional_pains: List[AttributedItemV21] = Field(default_factory=list)
    social_pains: List[AttributedItemV21] = Field(default_factory=list)


class BuyingCircumstanceV21(BaseModel):
    cep_id: str
    trigger_situation: str
    context: str
    urgency_driver: str
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E3_inferred"


class SwitchingBarrierV21(BaseModel):
    barrier: str
    barrier_type: Literal["operacional", "financeira", "psicologica", "suporte_tecnico", "contrato"] = "operacional"
    mechanism: str
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E3_inferred"


class SelectionCriterionV21(BaseModel):
    criterion: str
    importance: Literal["decisiva", "alta", "media"] = "alta"
    how_buyers_evaluate: str
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E3_inferred"


class LanguageArchitectureV21(BaseModel):
    plane_distribution_commentary: str
    spontaneous_lexicon: List[str] = Field(default_factory=list)
    commercial_lexicon: List[str] = Field(default_factory=list)
    usage_vs_buying_distinction: str
    epistemic_level: EpistemicLevel = "E3_inferred"


class TraceableObjectionV21(BaseModel):
    card_id: str
    objection: str
    literal_quote: str
    evidence_code: str
    platform: str
    voc_plane: str
    relevance_tier: str = "core_b2b"
    fact_or_inference: Literal[
        "direct_buying_objection",
        "inferred_from_usage_friction",
        "adjacent_benchmark_hypothesis",
    ] = "inferred_from_usage_friction"
    epistemic_level: EpistemicLevel = "E3_inferred"
    response_hypothesis: str


class CurrentAlternativeV21(BaseModel):
    alternative: str
    category: Literal["nao_consumo_informal", "saas_self_service", "erp_tradicional", "planilha_manual"] = "nao_consumo_informal"
    perceived_strength: str
    operational_friction: str
    evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E3_inferred"


class CommercialHypothesisV21(BaseModel):
    hypothesis_id: str
    statement: str
    supporting_codes: List[str] = Field(default_factory=list)
    counter_evidence_codes: List[str] = Field(default_factory=list)
    epistemic_level: EpistemicLevel = "E4_hypothesis"
    what_would_falsify: str


class PrimaryValidationPlanV21(BaseModel):
    target_interviews: int = 10
    recruitment_profile: str
    interview_blocks: List[str] = Field(default_factory=list)
    anti_bias_rules: List[str] = Field(default_factory=list)
    quant_followup_design: str
    hypotheses_to_test: List[str] = Field(default_factory=list)


class SynthesisAuditReportV21(BaseModel):
    cited_evidence_codes: List[str] = Field(default_factory=list)
    invalid_evidence_codes_removed: List[str] = Field(default_factory=list)
    epistemic_downgrades_applied: List[str] = Field(default_factory=list)
    deliverables_present_count: int = 0
    passed: bool = True


class DomainIIHumanIntelligenceOutputV21(BaseModel):
    needs_map: List[NeedItemV21] = Field(default_factory=list)
    behavioral_segments: List[BehavioralSegmentV21] = Field(default_factory=list)
    jtbd_by_segment: List[SegmentJTBDV21] = Field(default_factory=list)
    pains_triad: PainsTriadV21
    buying_circumstances: List[BuyingCircumstanceV21] = Field(default_factory=list)
    switching_barriers: List[SwitchingBarrierV21] = Field(default_factory=list)
    selection_criteria: List[SelectionCriterionV21] = Field(default_factory=list)
    language_architecture: LanguageArchitectureV21
    traceable_objections: List[TraceableObjectionV21] = Field(default_factory=list)
    current_alternatives: List[CurrentAlternativeV21] = Field(default_factory=list)
    commercial_hypotheses: List[CommercialHypothesisV21] = Field(default_factory=list)
    primary_validation_plan: PrimaryValidationPlanV21
    synthesis_mode: str = "openai_validated"
    audit_report: Optional[SynthesisAuditReportV21] = None


def export_prisma_v21_schemas() -> Dict[str, Any]:
    """Exporta os JSON Schemas oficiais de entrada (StudyBundleV21) e saída (Domínio II)."""
    return {
        "study_bundle_schema": StudyBundleV21.model_json_schema(),
        "domain2_output_schema": DomainIIHumanIntelligenceOutputV21.model_json_schema(),
    }
