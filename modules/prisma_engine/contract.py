"""
MARCO ZERO — Contrato Tipado `PrismaDossierV2` e Adaptador `project_to_v1` (S1).

Preserva 100% de compatibilidade com os consumidores v1 (`fase_p..fase_a`), enquanto tipa
formalmente o Claim Ledger, o relatório de confiança (`confidence_report`) e os blocos v2.
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

from modules.prisma_engine.dossier_store import project_to_v1


class ClaimSummarySchema(BaseModel):
    id: Optional[int] = None
    code: str
    kind: str
    pillar: str = "persona"
    text: str
    client_belief_text: Optional[str] = None
    verdict: Optional[str] = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    status: Literal["accepted", "hypothesis", "rejected"] = "hypothesis"
    n_evidences: int = 0
    n_sources: int = 0
    evidence_codes: List[str] = Field(default_factory=list)
    counter_evidence_codes: List[str] = Field(default_factory=list)
    red_team_status: str = "pending"
    human_verdict: Optional[str] = None
    epistemic_level: str = "E4_hypothesis"
    evidence_classes: List[str] = Field(default_factory=list)


class ConfidenceReportSchema(BaseModel):
    schema_version: int = 2
    total_claims: int = 0
    accepted_claims: int = 0
    hypothesis_claims: int = 0
    client_hypotheses_tested: int = 0
    avg_claim_confidence: float = 0.0
    evidence_count: int = 0
    independent_sources_count: int = 0
    saturation_reached: bool = False
    marginal_novelty_tail: Optional[float] = None
    split_half: Optional[float] = None
    specificity_score: Optional[float] = None
    krippendorff_alpha: Optional[float] = None
    backtest_auc: Optional[float] = None
    claims_support_rate: Optional[float] = None
    red_team_survival_rate: Optional[float] = None
    human_review_status: str = "automated"
    collector_coverage: float = 0.0
    limitations: List[str] = Field(default_factory=list)


class PrismaDossierV2(BaseModel):
    schema_version: int = 2
    briefing_summary: Dict[str, Any] = Field(default_factory=dict)
    stats: Dict[str, Any] = Field(default_factory=dict)

    # Blocos v1 congelados (garantidos em qualquer saída)
    fase_p: Dict[str, Any] = Field(default_factory=dict)
    fase_r: Dict[str, Any] = Field(default_factory=dict)
    fase_i: Dict[str, Any] = Field(default_factory=dict)
    fase_s: Dict[str, Any] = Field(default_factory=dict)
    fase_m: Dict[str, Any] = Field(default_factory=dict)
    fase_a: Dict[str, Any] = Field(default_factory=dict)

    # Extensões v2 (aditivas em shadow mode)
    persona: Dict[str, Any] = Field(default_factory=dict)
    market: Dict[str, Any] = Field(default_factory=dict)
    international: Dict[str, Any] = Field(default_factory=dict)
    brand_system: Dict[str, Any] = Field(default_factory=dict)
    copy_profile: Dict[str, Any] = Field(default_factory=dict)
    annex_h: Dict[str, Any] = Field(default_factory=dict)
    claims: List[ClaimSummarySchema] = Field(default_factory=list)
    confidence_report: ConfidenceReportSchema = Field(default_factory=ConfidenceReportSchema)

    def to_v1_compatible_dict(self, base_payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Mescla o contrato v2 sobre o payload v1 sem remover nenhuma chave preexistente."""
        merged = dict(base_payload or {})
        dumped = self.model_dump()
        for key, val in dumped.items():
            if key in ("fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a", "briefing_summary", "stats"):
                if not merged.get(key) and val:
                    merged[key] = val
            else:
                merged[key] = val
        return project_to_v1(merged)
