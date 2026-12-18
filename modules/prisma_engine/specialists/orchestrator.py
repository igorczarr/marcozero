"""
PRISMA 2.0 Specialists Orchestrator — Domínios I a III (D01–D09).
Encadeia:
  Research Director Gate (scope_divergence / modality)
    -> Domain I Market Specialist (D01–D03)
    -> Domain II Human Specialist (D04–D06)
    -> Domain III Brand & Offer Specialist (D07–D09)
Propagando StageGateChecks para impedir conclusões definitivas em estudos enviesados.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from .contracts import (
    DomainsItoIIIBundle,
    DomainsIVtoVBundle,
    StageGateCheck,
    evaluate_specialist_stage_gate,
)
from .domain1_market import run_domain1_market_specialist
from .domain2_human import run_domain2_human_specialist
from .domain3_brand import run_domain3_brand_specialist
from .domain4_strategy import run_domain4_strategy_specialist
from .domain5_growth import run_domain5_growth_specialist


def _summarize_epistemic_levels(domains: List[Dict[str, Any]]) -> Dict[str, int]:
    counter: Counter[str] = Counter()

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            lvl = node.get("epistemic_level")
            if isinstance(lvl, str) and lvl:
                counter[lvl] += 1
            for v in node.values():
                _walk(v)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    for d in domains:
        _walk(d)
    return dict(counter)


def run_domains_i_to_iii_pipeline(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    persona_v2: Dict[str, Any] | None = None,
    market_v2: Dict[str, Any] | None = None,
    brand_system: Dict[str, Any] | None = None,
    enrichment_v2: Dict[str, Any] | None = None,
    research_charter: Dict[str, Any] | None = None,
    domain2_deep_output: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Executa a cadeia de especialistas Domínio I -> II -> III e retorna bundle serializável."""
    safe_charter = research_charter or {}
    director_gate = evaluate_specialist_stage_gate(
        gate_id="GATE_RESEARCH_DIRECTOR",
        research_charter=safe_charter,
        evidence_count=len(evidences),
        min_direct_signals=12,
    )

    dom1 = run_domain1_market_specialist(
        briefing=briefing or {},
        evidences=evidences,
        market_v2=market_v2 or {},
        enrichment_v2=enrichment_v2 or {},
        research_charter=safe_charter,
        upstream_gate=director_gate,
    )
    dom2 = run_domain2_human_specialist(
        briefing=briefing or {},
        evidences=evidences,
        persona_v2=persona_v2 or {},
        research_charter=safe_charter,
        upstream_gate=dom1.stage_gate,
        domain2_deep_output=domain2_deep_output,
    )
    dom3 = run_domain3_brand_specialist(
        briefing=briefing or {},
        evidences=evidences,
        brand_system=brand_system or {},
        research_charter=safe_charter,
        upstream_gate=dom2.stage_gate,
    )

    gates = [director_gate, dom1.stage_gate, dom2.stage_gate, dom3.stage_gate]
    if any(g.status == "blocked" for g in gates):
        global_status = "blocked"
    elif any(g.status == "warning" for g in gates):
        global_status = "exploratory_only"
    else:
        global_status = "ready"

    epistemic_summary = _summarize_epistemic_levels(
        [dom1.dimensions, dom2.dimensions, dom3.dimensions]
    )

    bundle = DomainsItoIIIBundle(
        research_director_gate=director_gate,
        domain1_market=dom1,
        domain2_human=dom2,
        domain3_brand=dom3,
        global_status=global_status,
        epistemic_summary=epistemic_summary,
    )
    return bundle.to_dict()


def _gate_from_dict(raw: Dict[str, Any] | None) -> StageGateCheck | None:
    if not isinstance(raw, dict) or not raw.get("gate_id"):
        return None
    return StageGateCheck(
        gate_id=str(raw.get("gate_id")),
        status=str(raw.get("status") or "warning"),
        blocking_reasons=list(raw.get("blocking_reasons") or []),
        warnings=list(raw.get("warnings") or []),
        epistemic_cap=str(raw.get("epistemic_cap") or "E4_hypothesis"),
    )


def run_domains_iv_to_v_pipeline(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    domains_i_iii: Dict[str, Any] | None = None,
    market_v2: Dict[str, Any] | None = None,
    brand_system: Dict[str, Any] | None = None,
    research_charter: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Executa a cadeia Domínio IV (D10–D12) -> Domínio V (D13–D15) propagando o gate do Domínio III."""
    safe_d13 = domains_i_iii or {}
    safe_charter = research_charter or {}
    upstream_d3 = _gate_from_dict((safe_d13.get("domain_iii_brand") or {}).get("stage_gate"))

    dom4 = run_domain4_strategy_specialist(
        briefing=briefing or {},
        evidences=evidences,
        domains_i_iii=safe_d13,
        market_v2=market_v2 or {},
        brand_system=brand_system or {},
        research_charter=safe_charter,
        upstream_gate=upstream_d3,
    )
    dom5 = run_domain5_growth_specialist(
        briefing=briefing or {},
        evidences=evidences,
        domains_i_iii=safe_d13,
        domain4_strategy=dom4.dimensions,
        research_charter=safe_charter,
        upstream_gate=dom4.stage_gate,
    )

    gates = [dom4.stage_gate, dom5.stage_gate]
    if any(g.status == "blocked" for g in gates):
        global_status = "blocked"
    elif any(g.status == "warning" for g in gates):
        global_status = "exploratory_only"
    else:
        global_status = "ready"

    ep_summary = _summarize_epistemic_levels([dom4.dimensions, dom5.dimensions])
    bundle = DomainsIVtoVBundle(
        domain4_strategy=dom4,
        domain5_growth=dom5,
        global_status=global_status,
        epistemic_summary=ep_summary,
    )
    return bundle.to_dict()


def run_all_five_domains_pipeline(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    persona_v2: Dict[str, Any] | None = None,
    market_v2: Dict[str, Any] | None = None,
    brand_system: Dict[str, Any] | None = None,
    enrichment_v2: Dict[str, Any] | None = None,
    research_charter: Dict[str, Any] | None = None,
    domain2_deep_output: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Executa os 5 Domínios (D01–D15) em cadeia stage-gated completa."""
    d13 = run_domains_i_to_iii_pipeline(
        briefing=briefing,
        evidences=evidences,
        persona_v2=persona_v2,
        market_v2=market_v2,
        brand_system=brand_system,
        enrichment_v2=enrichment_v2,
        research_charter=research_charter,
        domain2_deep_output=domain2_deep_output,
    )
    d45 = run_domains_iv_to_v_pipeline(
        briefing=briefing,
        evidences=evidences,
        domains_i_iii=d13,
        market_v2=market_v2,
        brand_system=brand_system,
        research_charter=research_charter,
    )
    combined_status = (
        "blocked"
        if "blocked" in (d13.get("global_status"), d45.get("global_status"))
        else ("exploratory_only" if "exploratory_only" in (d13.get("global_status"), d45.get("global_status")) else "ready")
    )
    return {
        "version": "prisma_2.0_all_domains",
        "global_status": combined_status,
        "domains_i_iii": d13,
        "domains_iv_v": d45,
    }
