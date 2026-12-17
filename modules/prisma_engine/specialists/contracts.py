"""
Contratos e Stage-Gate Checks dos Especialistas PRISMA 2.0 (Domínios I–III).
Garante que falhas de escopo/evidência propaguem bloqueios ou rebaixamento
epistemológico entre domínios em vez de mascarar conclusões frágeis.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class StageGateCheck:
    gate_id: str
    status: str  # "pass" | "warning" | "blocked"
    blocking_reasons: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    epistemic_cap: str = "E2_corroborated"  # Teto máximo autorizado para conclusões deste domínio

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class SpecialistOutput:
    domain_id: str
    domain_title: str
    dimensions: Dict[str, Dict[str, Any]]
    stage_gate: StageGateCheck
    evidence_refs: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "domain_id": self.domain_id,
            "domain_title": self.domain_title,
            "dimensions": self.dimensions,
            "stage_gate": self.stage_gate.to_dict(),
            "evidence_refs": self.evidence_refs,
        }


@dataclass
class DomainsItoIIIBundle:
    research_director_gate: StageGateCheck
    domain1_market: SpecialistOutput
    domain2_human: SpecialistOutput
    domain3_brand: SpecialistOutput
    global_status: str  # "ready" | "exploratory_only" | "blocked"
    epistemic_summary: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": "prisma_2.0_domains_i_iii",
            "research_director_gate": self.research_director_gate.to_dict(),
            "domain_i_market": self.domain1_market.to_dict(),
            "domain_ii_human": self.domain2_human.to_dict(),
            "domain_iii_brand": self.domain3_brand.to_dict(),
            "global_status": self.global_status,
            "epistemic_summary": self.epistemic_summary,
        }


@dataclass
class DomainsIVtoVBundle:
    domain4_strategy: SpecialistOutput
    domain5_growth: SpecialistOutput
    global_status: str  # "ready" | "exploratory_only" | "blocked"
    epistemic_summary: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": "prisma_2.0_domains_iv_v",
            "domain_iv_strategy": self.domain4_strategy.to_dict(),
            "domain_v_growth": self.domain5_growth.to_dict(),
            "global_status": self.global_status,
            "epistemic_summary": self.epistemic_summary,
        }


def evaluate_specialist_stage_gate(
    *,
    gate_id: str,
    research_charter: Dict[str, Any],
    evidence_count: int,
    upstream_gate: StageGateCheck | None = None,
    min_direct_signals: int = 8,
    extra_warnings: List[str] | None = None,
) -> StageGateCheck:
    """Avalia se o domínio atual pode avançar como corroborado, exploratório ou bloqueado."""
    scope_div = (research_charter or {}).get("scope_divergence") or {}
    is_divergent = bool(scope_div.get("divergent"))
    reasons: List[str] = []
    warnings: List[str] = list(extra_warnings or [])

    if is_divergent:
        reasons.extend(scope_div.get("reasons") or ["Divergência crítica entre oferta do briefing e mercado pesquisado."])

    if upstream_gate and upstream_gate.status == "blocked":
        for r in upstream_gate.blocking_reasons:
            if r not in reasons:
                reasons.append(r)

    modality = str((research_charter or {}).get("modality") or "market_scan")
    if modality == "market_scan":
        warnings.append("Estudo em modalidade market_scan (fontes Classe C/D, sem entrevistas primárias Classe A).")

    if evidence_count < min_direct_signals:
        warnings.append(
            f"Amostra reduzida para inferência definitiva ({evidence_count}/{min_direct_signals} sinais diretos)."
        )

    if reasons:
        return StageGateCheck(
            gate_id=gate_id,
            status="blocked",
            blocking_reasons=reasons,
            warnings=warnings,
            epistemic_cap="E4_hypothesis",
        )
    if warnings:
        return StageGateCheck(
            gate_id=gate_id,
            status="warning",
            blocking_reasons=[],
            warnings=warnings,
            epistemic_cap="E3_inferred" if evidence_count >= min_direct_signals else "E4_hypothesis",
        )
    return StageGateCheck(
        gate_id=gate_id,
        status="pass",
        blocking_reasons=[],
        warnings=[],
        epistemic_cap="E2_corroborated",
    )


def evidence_field(ev: Any, name: str, default: Any = "") -> Any:
    """Extrai campo tanto de objeto ORM PrismaEvidence quanto de dict."""
    if isinstance(ev, dict):
        return ev.get(name, default)
    return getattr(ev, name, default)
