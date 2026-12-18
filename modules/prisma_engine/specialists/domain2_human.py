"""
Domain II Specialist — Inteligência Humana (D04–D06).
D04: Voz do Consumidor & Etnografia (9 camadas + separação estrita search/spontaneous/buyer + zero Big Five).
D05: Segmentação & Arquitetura de Demanda (7 critérios Salminen; clusters < 15 sinais viram E4_hypothesis).
D06: Psicologia da Decisão & Jornada de Compra (Forces of Progress JTBD + Fichas Auditáveis de Objeção).
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Optional

from modules.prisma_engine.collectors.base import infer_signal_class
from modules.prisma_engine.voc_classifier import build_voc_matrix_and_claims, classify_objection_eligibility

from .contracts import (
    SpecialistOutput,
    StageGateCheck,
    evaluate_specialist_stage_gate,
    evidence_field,
)


def _split_language_planes(evidences: List[Any]) -> Dict[str, Any]:
    buckets: Dict[str, List[Dict[str, Any]]] = {
        "search_intent": [],
        "spontaneous_voice": [],
        "buyer_review": [],
        "competitor_offer": [],
    }
    for ev in evidences:
        platform = str(evidence_field(ev, "platform", "") or "")
        territory = str(evidence_field(ev, "territory", "") or "")
        sclass = infer_signal_class(platform, territory)
        buckets.setdefault(sclass, []).append(
            {
                "code": str(evidence_field(ev, "code", "") or ""),
                "platform": platform,
                "excerpt": str(evidence_field(ev, "excerpt", "") or "")[:200],
            }
        )
    return {
        "linguagem_busca_autocomplete": {"count": len(buckets["search_intent"]), "samples": buckets["search_intent"][:5]},
        "linguagem_espontanea_comunidades": {"count": len(buckets["spontaneous_voice"]), "samples": buckets["spontaneous_voice"][:5]},
        "linguagem_compra_avaliacoes": {"count": len(buckets["buyer_review"]), "samples": buckets["buyer_review"][:5]},
        "discurso_oferta_concorrente": {"count": len(buckets["competitor_offer"]), "samples": buckets["competitor_offer"][:5]},
    }


def _build_d04_voc(
    evidences: List[Any],
    persona_v2: Dict[str, Any],
    briefing: Dict[str, Any],
    voc_matrix: Dict[str, Any],
) -> Dict[str, Any]:
    planes = _split_language_planes(evidences)
    buyer_count = planes["linguagem_compra_avaliacoes"]["count"]
    epistemic_base = "E2_corroborated" if buyer_count >= 5 else "E3_inferred"

    unspoken = persona_v2.get("unspoken") or {}
    narrative_arc = persona_v2.get("narrative_arc") or {}
    emotions = persona_v2.get("emotions") or []

    nine_layers = {
        "situacao": str(briefing.get("contexto") or persona_v2.get("identity") or "Operação comercial ou gestão em crescimento"),
        "problema_manifesto": str(briefing.get("dor_principal") or "Desorganização operacional e dependência de controles manuais"),
        "problema_latente": unspoken.get("latent_pains") or ["Custo invisível de retrabalho e falta de previsibilidade"],
        "consequencia": narrative_arc.get("consequence") or "Perda de tempo do gestor e gargalos de entrega",
        "impacto_emocional": emotions[:4] if isinstance(emotions, list) else [],
        "impacto_social": unspoken.get("social_fears") or ["Receio de parecer amador diante de clientes e sócios"],
        "solucao_atual": "WhatsApp, planilhas e controles fragmentados",
        "desejo": str(briefing.get("desejo_principal") or "Operação previsível e escalável"),
        "disposicao_mudanca": {
            "epistemic_level": "E4_hypothesis" if buyer_count < 5 else epistemic_base,
            "note": "Disposição a pagar exige validação comercial em entrevistas/proposta real (Classe A).",
        },
    }

    return {
        "dimension_code": "D04",
        "title": "Voz do Consumidor & Etnografia (9 Camadas + 8 Planos VoC)",
        "nine_layer_model": nine_layers,
        "language_planes": planes,
        "voc_eight_planes": voc_matrix.get("eight_planes") or {},
        "coding_reliability": voc_matrix.get("coding_reliability") or {},
        "objection_audit": voc_matrix.get("objection_audit") or {},
        "big_five_excluded": True,
        "psychometrics_policy": "Big Five inferido de rastro digital excluído da segmentação comercial conforme ADR PRISMA 2.0.",
        "contradictions_observed": unspoken.get("contradictions") or [],
    }


def _build_d05_segmentation(evidences: List[Any], persona_v2: Dict[str, Any]) -> Dict[str, Any]:
    raw_clusters = persona_v2.get("subpersonas") or []
    segments: List[Dict[str, Any]] = []
    total = max(1, len(evidences))

    for idx, cl in enumerate(raw_clusters[:6]):
        if not isinstance(cl, dict):
            continue
        size = int(cl.get("sample_size") or cl.get("count") or 0)
        epistemic = "E2_corroborated" if size >= 15 else "E4_hypothesis"
        status_label = "Segmento corroborado" if size >= 15 else "Hipótese exploratória (< 15 evidências diretas)"
        segments.append(
            {
                "segment_id": f"SEG-{idx:02d}",
                "name": str(cl.get("name") or f"Segmento {idx + 1}"),
                "sample_size": size,
                "share_pct": round((size / total) * 100, 1) if size else None,
                "epistemic_level": epistemic,
                "status_label": status_label,
                "salminen_criteria": {
                    "identificabilidade": bool(cl.get("trigger") or cl.get("name")),
                    "relevancia": bool(cl.get("pain") or cl.get("need")),
                    "dimensao_economica": "E5_unknown",
                    "acessibilidade": "E4_hypothesis",
                    "resposta_diferencial": "E4_hypothesis",
                    "viabilidade_margem": "E5_unknown",
                    "potencial_estrategico": "E4_hypothesis",
                },
            }
        )

    if not segments:
        segments.append(
            {
                "segment_id": "SEG-00",
                "name": "Segmento inicial exploratório",
                "sample_size": len(evidences),
                "epistemic_level": "E4_hypothesis",
                "status_label": "Sem clusterização validada suficiente; requer validação com especialistas.",
            }
        )

    return {
        "dimension_code": "D05",
        "title": "Segmentação & Arquitetura de Demanda (Critérios Salminen)",
        "segments": segments,
        "minimum_cluster_threshold": 15,
    }


def _build_objection_cards(evidences: List[Any], briefing: Dict[str, Any]) -> List[Dict[str, Any]]:
    literal_obs = [
        ev
        for ev in evidences
        if str(evidence_field(ev, "evidence_type", "")).lower() in ("objecao", "barreira", "medo", "duvida")
    ]
    cards: List[Dict[str, Any]] = []
    for ev in literal_obs:
        excerpt = str(evidence_field(ev, "excerpt", "") or evidence_field(ev, "text", "") or "")
        plat = str(evidence_field(ev, "platform", "") or "")
        tier = str(evidence_field(ev, "relevance_tier", "") or "core_b2b")
        elig = classify_objection_eligibility(
            {
                "relevance_tier": tier,
                "platform": plat,
                "evidence_type": str(evidence_field(ev, "evidence_type", "") or ""),
                "text": excerpt,
                "source_title": str(evidence_field(ev, "source_title", "") or ""),
            }
        )
        if not elig["eligible"]:
            continue
        idx = len(cards) + 1
        cards.append(
            {
                "card_id": f"OBJ-{idx:02d}",
                "evidence_code": str(evidence_field(ev, "code", "") or f"E{idx:03d}"),
                "claim": excerpt[:140],
                "literal_quote": excerpt[:280],
                "source_url": str(evidence_field(ev, "source_url", "") or ""),
                "platform": plat,
                "fact_or_inference": elig["objection_basis"],
                "epistemic_level": elig["epistemic_level"],
                "status": "Observada literalmente na fonte" if elig["epistemic_level"] == "E1_observed" else elig["reason"],
            }
        )
        if len(cards) >= 5:
            break
    if not cards:
        default_obj = str(briefing.get("objecoes") or "Receio de custo, adoção difícil e retrabalho na troca de ferramenta")
        cards.append(
            {
                "card_id": "OBJ-01",
                "claim": default_obj[:160],
                "literal_quote": None,
                "source_url": None,
                "platform": "briefing_synthesis",
                "fact_or_inference": "briefing_hypothesis",
                "epistemic_level": "E4_hypothesis",
                "status": "Hipótese estratégica sem citação literal suficiente no corpus — testar em entrevistas.",
            }
        )
    return cards


def _build_d06_decision_journey(evidences: List[Any], briefing: Dict[str, Any]) -> Dict[str, Any]:
    plat_counter = Counter(str(evidence_field(ev, "platform", "") or "desconhecido") for ev in evidences)
    objection_cards = _build_objection_cards(evidences, briefing)
    return {
        "dimension_code": "D06",
        "title": "Psicologia da Decisão & Jornada de Compra (JTBD Forces)",
        "forces_of_progress": {
            "push_problema_atual": str(briefing.get("dor_principal") or "Gargalos operacionais recorrentes"),
            "pull_solucao_desejada": str(briefing.get("desejo_principal") or "Previsibilidade e economia de tempo"),
            "ansiedade_mudanca": [c["claim"] for c in objection_cards[:3]],
            "habito_inercia": ["Continuar com planilhas/WhatsApp por familiaridade"],
            "epistemic_level": "E3_inferred",
        },
        "buying_committee": {
            "decisor_economico": "Sócio / Diretor / Proprietário",
            "usuario_final": "Equipe operacional / atendimento / comercial",
            "bloqueador_tipico": "Resistência à mudança de rotina ou custo recorrente",
            "epistemic_level": "E4_hypothesis",
        },
        "objection_cards": objection_cards,
        "observed_touchpoint_sources": dict(plat_counter.most_common(8)),
    }


def run_domain2_human_specialist(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    persona_v2: Dict[str, Any],
    research_charter: Dict[str, Any],
    upstream_gate: StageGateCheck | None = None,
    domain2_deep_output: Optional[Dict[str, Any]] = None,
) -> SpecialistOutput:
    """Executa D04–D06 mantendo separação rígida entre 8 planos VoC, fala espontânea e compra."""
    voc_matrix = build_voc_matrix_and_claims(evidences)
    d04 = _build_d04_voc(evidences, persona_v2, briefing, voc_matrix)
    d05 = _build_d05_segmentation(evidences, persona_v2)
    d06 = _build_d06_decision_journey(evidences, briefing)

    if isinstance(domain2_deep_output, dict) and domain2_deep_output:
        d04.update({
            "needs_map": domain2_deep_output.get("needs_map") or [],
            "pains_triad": domain2_deep_output.get("pains_triad") or {},
            "language_architecture": domain2_deep_output.get("language_architecture") or {},
            "current_alternatives": domain2_deep_output.get("current_alternatives") or [],
        })
        d05.update({
            "behavioral_segments": domain2_deep_output.get("behavioral_segments") or [],
            "jtbd_by_segment": domain2_deep_output.get("jtbd_by_segment") or [],
        })
        d06.update({
            "buying_circumstances": domain2_deep_output.get("buying_circumstances") or [],
            "switching_barriers": domain2_deep_output.get("switching_barriers") or [],
            "selection_criteria": domain2_deep_output.get("selection_criteria") or [],
            "traceable_objections": domain2_deep_output.get("traceable_objections") or [],
            "commercial_hypotheses": domain2_deep_output.get("commercial_hypotheses") or [],
            "primary_validation_plan": domain2_deep_output.get("primary_validation_plan") or {},
            "synthesis_mode": domain2_deep_output.get("synthesis_mode") or "openai_validated",
            "audit_report": domain2_deep_output.get("audit_report") or {},
        })

    buyer_signals = d04["language_planes"]["linguagem_compra_avaliacoes"]["count"]
    extra_warnings = []
    if buyer_signals < 3:
        extra_warnings.append(
            f"Baixa concentração de linguagem comercial direta ({buyer_signals} buyer_review); evitar conclusões definitivas de preço."
        )

    gate = evaluate_specialist_stage_gate(
        gate_id="GATE_DOMAIN_II_HUMAN",
        research_charter=research_charter,
        evidence_count=len(evidences),
        upstream_gate=upstream_gate,
        min_direct_signals=12,
        extra_warnings=extra_warnings,
    )
    refs = [str(evidence_field(ev, "code", "")) for ev in evidences[:25] if evidence_field(ev, "code", "")]
    return SpecialistOutput(
        domain_id="DOMINIO_II",
        domain_title="Inteligência Humana (D04–D06)",
        dimensions={"D04": d04, "D05": d05, "D06": d06},
        stage_gate=gate,
        evidence_refs=refs,
    )
