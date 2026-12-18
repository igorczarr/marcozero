"""
Domain III Specialist — Inteligência de Marca & Negócio (D07–D09).
D07: Diagnóstico Interno & Brand Reality Gap (Pretensão vs Percepção vs Entrega).
D08: Percepção & Patrimônio de Marca (Keller CBBE + Ativos Distintivos).
D09: Produto, Oferta & Mechanism Evidence Ledger (literatura C_secondary vs prova proprietária).
"""

from __future__ import annotations

from typing import Any, Dict, List

from modules.prisma_engine.collectors.base import infer_evidence_class

from .contracts import (
    SpecialistOutput,
    StageGateCheck,
    evaluate_specialist_stage_gate,
    evidence_field,
)


def _build_d07_brand_reality_gap(
    briefing: Dict[str, Any],
    brand_system: Dict[str, Any],
    evidences: List[Any],
) -> Dict[str, Any]:
    declared_promise = str(briefing.get("oferta") or briefing.get("promessa") or "Oferta declarada no briefing")
    declared_bio = str(briefing.get("bio") or brand_system.get("positioning_statement") or "")
    has_public_proof = any(
        str(evidence_field(ev, "evidence_type", "")).lower() in ("prova", "case", "experiencia")
        for ev in evidences
    )
    coherence_conflict = bool(
        declared_bio
        and "marketing" in declared_bio.lower()
        and any(tok in declared_promise.lower() for tok in ("crm", "gestao", "operacional", "erp", "financeiro"))
    )

    gap_rows = [
        {
            "dimension": "Clareza de Categoria & Posicionamento",
            "pretensao_empresa": declared_promise[:160],
            "percepcao_publica": "Bio/discurso externo aponta para Marketing enquanto oferta entrega Operação/CRM."
            if coherence_conflict
            else "Aguardando aferição direta de percepção externa (E5_unknown).",
            "evidencia_entrega": "Conflito discursivo detectado entre bio e escopo da oferta"
            if coherence_conflict
            else "Documentado no briefing interno (B_internal)",
            "epistemic_level": "E1_observed" if coherence_conflict else "E5_unknown",
        },
        {
            "dimension": "Confiança & Prova Pública",
            "pretensao_empresa": "Autoridade consultiva e implantação confiável",
            "percepcao_publica": "Desconhecido — sem pesquisa de lembrança espontânea ou estimulada (E5_unknown)",
            "evidencia_entrega": "Provas observadas no corpus" if has_public_proof else "Casos documentados ausentes (E5_unknown)",
            "epistemic_level": "E2_corroborated" if has_public_proof else "E5_unknown",
        },
    ]

    constructs_11 = [
        {"construct": "identidade_pretendida", "status": "Documentada no briefing interno", "epistemic_level": "E1_observed" if declared_promise else "E5_unknown"},
        {"construct": "percepcao_atual", "status": "Desconhecido — sem aferição direta com mercado", "epistemic_level": "E5_unknown"},
        {"construct": "associacoes_espontaneas", "status": "Desconhecido — requer survey top-of-mind Classe A", "epistemic_level": "E5_unknown"},
        {"construct": "associacoes_estimuladas", "status": "Desconhecido — requer teste estimulado Classe A", "epistemic_level": "E5_unknown"},
        {"construct": "reconhecimento", "status": "Desconhecido — sem pesquisa de reconhecimento", "epistemic_level": "E5_unknown"},
        {"construct": "relevancia", "status": "Desconhecido — sem pesquisa com decisores", "epistemic_level": "E5_unknown"},
        {"construct": "diferenciacao", "status": "Conflito bio vs oferta detectado" if coherence_conflict else "Diferenciação percebida não aferida", "epistemic_level": "E1_observed" if coherence_conflict else "E5_unknown"},
        {"construct": "confianca", "status": "Desconhecido — requer avaliação com compradores", "epistemic_level": "E5_unknown"},
        {"construct": "qualidade_percebida", "status": "Provas parciais no corpus" if has_public_proof else "Desconhecido — sem avaliação de clientes", "epistemic_level": "E2_corroborated" if has_public_proof else "E5_unknown"},
        {"construct": "razoes_preferencia", "status": "Desconhecido — requer entrevistas de ganho/perda", "epistemic_level": "E5_unknown"},
        {"construct": "experiencia_real_entrega", "status": "Provas observadas" if has_public_proof else "Desconhecido — sem dados Classe B/A de entrega", "epistemic_level": "E2_corroborated" if has_public_proof else "E5_unknown"},
    ]

    return {
        "dimension_code": "D07",
        "title": "Diagnóstico Interno & Brand Reality Gap",
        "brand_reality_gap_table": gap_rows,
        "brand_diagnostic_11_constructs": constructs_11,
        "coherence_conflict_detected": coherence_conflict,
    }


def _build_d08_cbbe(briefing: Dict[str, Any], brand_system: Dict[str, Any]) -> Dict[str, Any]:
    brand_name = str(briefing.get("brand_name") or briefing.get("cliente") or "Marca analisada")
    return {
        "dimension_code": "D08",
        "title": "Percepção & Patrimônio de Marca (Keller CBBE)",
        "brand_name": brand_name,
        "cbbe_metrics": {
            "conhecimento_espontaneo": {"value": None, "epistemic_level": "E5_unknown", "note": "Requer survey primário Classe A."},
            "conhecimento_estimulado": {"value": None, "epistemic_level": "E5_unknown", "note": "Requer teste de reconhecimento com compradores."},
            "qualidade_percebida": {"value": None, "epistemic_level": "E5_unknown", "note": "Sem amostra primária suficiente."},
            "disposicao_premio_preco": {"value": None, "epistemic_level": "E5_unknown", "note": "Validar via MaxDiff/Conjoint ou oferta real."},
        },
        "distinctive_assets_audit": {
            "verbal_identity": brand_system.get("voice_pillars") or [],
            "visual_system": brand_system.get("visual_codes") or [],
            "recognition_validated": False,
            "epistemic_level": "E4_hypothesis",
        },
    }


def _build_d09_product_and_mechanism(
    briefing: Dict[str, Any],
    evidences: List[Any],
    research_charter: Dict[str, Any],
) -> Dict[str, Any]:
    secondary_refs = [
        {
            "code": str(evidence_field(ev, "code", "")),
            "platform": str(evidence_field(ev, "platform", "")),
            "source_url": str(evidence_field(ev, "source_url", "")),
            "excerpt": str(evidence_field(ev, "excerpt", ""))[:200],
        }
        for ev in evidences
        if infer_evidence_class(
            str(evidence_field(ev, "platform", "") or ""),
            str(evidence_field(ev, "licence_basis", "") or ""),
        )
        == "C_secondary"
    ]

    mechanism_name = str(briefing.get("mecanismo") or briefing.get("diferencial") or "Mecanismo de entrega em validação")
    ticket = briefing.get("ticket_medio") or briefing.get("preco")

    mechanism_ledger = {
        "ledger_title": "Evidence-Based Mechanism Ledger",
        "claimed_mechanism": mechanism_name[:200],
        "scientific_literature_refs_class_c": secondary_refs[:6],
        "proprietary_proof_available": False,
        "epistemic_separation_rule": (
            "Referências acadêmicas/setoriais Classe C explicam o princípio geral, mas NÃO comprovam "
            "eficácia exclusiva ou superioridade comercial sem teste comparativo da oferta."
        ),
        "allowed_claims_status": "E4_hypothesis (somente linguagem de proposta testável; proibidas garantias absolutas).",
        "epistemic_level": "E3_inferred" if secondary_refs else "E4_hypothesis",
    }

    unit_economics = {
        "reference_ticket": ticket if ticket is not None else "E5_unknown",
        "implementation_cost_hours": {"value": None, "epistemic_level": "E5_unknown"},
        "onboarding_scope_limits": "E5_unknown — definir horas de implantação, nº de fluxos, usuários e suporte.",
        "customization_risk_note": "Sem teto claro de personalização, entregas consultivas comprometem margem.",
        "modality": (research_charter or {}).get("modality") or "market_scan",
    }

    return {
        "dimension_code": "D09",
        "title": "Produto, Oferta & Mechanism Evidence Ledger",
        "mechanism_ledger": mechanism_ledger,
        "offer_unit_economics": unit_economics,
    }


def run_domain3_brand_specialist(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    brand_system: Dict[str, Any],
    research_charter: Dict[str, Any],
    upstream_gate: StageGateCheck | None = None,
) -> SpecialistOutput:
    """Executa D07–D09 garantindo distinção entre pretensão de marca, literatura e prova própria."""
    d07 = _build_d07_brand_reality_gap(briefing, brand_system, evidences)
    d08 = _build_d08_cbbe(briefing, brand_system)
    d09 = _build_d09_product_and_mechanism(briefing, evidences, research_charter)

    extra_warnings = []
    if d07["coherence_conflict_detected"]:
        extra_warnings.append("Conflito detectado entre posicionamento declarado/bio e oferta operacional.")

    gate = evaluate_specialist_stage_gate(
        gate_id="GATE_DOMAIN_III_BRAND",
        research_charter=research_charter,
        evidence_count=len(evidences),
        upstream_gate=upstream_gate,
        min_direct_signals=10,
        extra_warnings=extra_warnings,
    )
    refs = [str(evidence_field(ev, "code", "")) for ev in evidences[:25] if evidence_field(ev, "code", "")]
    return SpecialistOutput(
        domain_id="DOMINIO_III",
        domain_title="Inteligência de Marca & Negócio (D07–D09)",
        dimensions={"D07": d07, "D08": d08, "D09": d09},
        stage_gate=gate,
        evidence_refs=refs,
    )
