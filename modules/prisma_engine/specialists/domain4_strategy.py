"""
Domain IV Specialist — Inteligência Estratégica (D10–D12).
D10: Opportunity Intelligence (6 pilares + Matriz ERRC com guardrail anti-falsa-ausência).
D11: Posicionamento & Category Entry Points (2 alternativas de 8 decisões + CEPs Ehrenberg-Bass).
D12: Narrativa, Categoria & Comunidade (7 elementos + Muniz & O'Guinn).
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


def _clean_clip(text: Any, max_len: int = 240) -> str:
    s = " ".join(str(text or "").split())
    if len(s) <= max_len:
        return s
    cut = s[:max_len].rsplit(" ", 1)[0].rstrip(",;:-")
    return f"{cut}..." if cut else s[:max_len]


def _has_commercial_primary_or_internal(evidences: List[Any], research_charter: Dict[str, Any]) -> bool:
    cls_map = (research_charter or {}).get("evidence_classes") or {}
    if isinstance(cls_map, dict) and (cls_map.get("A_primary", 0) > 0 or cls_map.get("B_internal", 0) > 0):
        return True
    for ev in evidences:
        plat = str(evidence_field(ev, "platform", "") or "")
        lic = str(evidence_field(ev, "licence_basis", "") or "")
        if infer_evidence_class(plat, lic) in ("A_primary", "B_internal"):
            return True
    return False


def _build_d10_opportunities(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    domains_i_iii: Dict[str, Any],
    market_v2: Dict[str, Any],
    research_charter: Dict[str, Any],
) -> Dict[str, Any]:
    has_ab = _has_commercial_primary_or_internal(evidences, research_charter)
    d2_planes = ((domains_i_iii.get("domain_ii_human") or {}).get("dimensions") or {}).get("D04", {}).get("language_planes", {})
    buyer_cnt = int((d2_planes.get("linguagem_compra_avaliacoes") or {}).get("count") or 0)
    spont_cnt = int((d2_planes.get("linguagem_espontanea_comunidades") or {}).get("count") or 0)

    if has_ab:
        val_status = "oportunidade_validada_comercialmente"
        ep_lvl = "E2_corroborated"
    elif buyer_cnt >= 3 and spont_cnt >= 3:
        val_status = "oportunidade_corroborada"
        ep_lvl = "E3_inferred"
    else:
        val_status = "oportunidade_detectada"
        ep_lvl = "E4_hypothesis"

    ev_codes = [str(evidence_field(ev, "code", "")) for ev in evidences[:4] if evidence_field(ev, "code", "")]
    dor = str(briefing.get("dor_principal") or "Sobrecarga com controles fragmentados em planilhas e WhatsApp")
    oferta = str(briefing.get("oferta") or "Estruturação operacional assistida")

    raw_gaps = list(market_v2.get("white_spaces") or [])
    opps: List[Dict[str, Any]] = []
    seeds = [
        {"title": raw_gaps[0].get("title") if raw_gaps and isinstance(raw_gaps[0], dict) else f"Implantação guiada sobre {_clean_clip(dor, 180)}", "type": "produto_e_posicionamento"},
        {"title": raw_gaps[1].get("title") if len(raw_gaps) > 1 and isinstance(raw_gaps[1], dict) else "Transição assistida de planilhas/WhatsApp sem fricção", "type": "oferta_e_onboarding"},
        {"title": "Consolidação de indicadores operacionais para decisão semanal do gestor", "type": "retencao_e_expansao"},
    ]
    for idx, item in enumerate(seeds, start=1):
        opps.append(
            {
                "opportunity_id": f"OPP-{idx:02d}",
                "title": _clean_clip(item["title"], 220),
                "opportunity_type": item["type"],
                "validation_status": val_status,
                "epistemic_level": ep_lvl,
                "six_pillars": {
                    "demanda": {"signal": f"{spont_cnt} relatos espontâneos + {buyer_cnt} sinais comerciais", "epistemic_level": "E1_observed" if (spont_cnt + buyer_cnt) else "E5_unknown"},
                    "insatisfacao": {"signal": "Fricções de suporte, implantação lenta e complexidade em ERPs tradicionais", "epistemic_level": "E3_inferred"},
                    "economia": {"signal": "Disposição de pagamento sem validação Classe A direta" if not has_ab else "Validada por base interna/primária", "epistemic_level": "E4_hypothesis" if not has_ab else "E2_corroborated"},
                    "competicao": {"signal": "Substitutos informais (planilhas/WhatsApp) e SaaS self-service sem onboarding", "epistemic_level": "E3_inferred"},
                    "capacidade": {"signal": f"Aderente à entrega proposta ({_clean_clip(oferta, 180)}) com limite explícito de escopo", "epistemic_level": "E4_hypothesis"},
                    "potencial": {"signal": "Diferenciação por resultado de implantação versus software genérico", "epistemic_level": "E4_hypothesis"},
                },
                "evidence_refs": ev_codes,
            }
        )

    errc_matrix = {
        "eliminar": ["Setup complexo de meses sem acompanhamento", "Promessas absolutas sem linha de base"],
        "reduzir": ["Curva de aprendizado para equipe enxuta", "Retrabalho manual entre WhatsApp e planilhas"],
        "elevar": ["Acompanhamento prático na migração inicial", "Visibilidade de caixa e fluxo operacional"],
        "criar": ["Escopo modular com limites claros de personalização e critério de conclusão"],
        "guardrail": "Regra PRISMA 2.0: A matriz ERRC é hipótese estratégica de diferenciação; NÃO prova ausência de concorrentes nem disposição a pagar.",
        "epistemic_level": "E4_hypothesis",
    }

    return {
        "dimension_code": "D10",
        "title": "Opportunity Intelligence & Matriz ERRC",
        "opportunities": opps,
        "errc_matrix": errc_matrix,
        "commercial_validation_available": has_ab,
    }


def _build_d11_positioning(
    *,
    briefing: Dict[str, Any],
    brand_system: Dict[str, Any],
    domains_i_iii: Dict[str, Any],
    has_primary: bool,
) -> Dict[str, Any]:
    oferta = str(briefing.get("oferta") or "Estruturação operacional de gestão e CRM")
    dor = str(briefing.get("dor_principal") or "Desorganização operacional e controles fragmentados")
    cidade = str(briefing.get("cidade") or briefing.get("regiao") or "PMEs em crescimento")
    d3_conf = (((domains_i_iii.get("domain_iii_brand") or {}).get("dimensions") or {}).get("D07") or {}).get("coherence_conflict_detected")

    alternatives = [
        {
            "option_id": "POS-ALT-A",
            "title": "Arquitetura Operacional Guiada para PMEs",
            "categoria_referencia": "Implantação operacional e organização de gestão empresarial (não apenas agência de marketing)",
            "publico_prioritario": f"Empresas de pequeno porte ({cidade}) presas entre planilhas/WhatsApp e ERPs complexos",
            "problema_central": _clean_clip(dor, 240),
            "proposta_valor": f"{_clean_clip(oferta, 220)} com escopo modular, implantação assistida e indicadores claros",
            "diferenciacao": "União de núcleo padronizado confiável + adequação operacional enxuta dentro de limites contratuais claros",
            "reasons_to_believe": list(brand_system.get("voice_pillars") or ["Evidências do corpus operacional e protocolo verificável"])[:3],
            "sacrificios_estrategicos": ["Não competir por preço de software self-service sem suporte", "Não vender customização ilimitada fora de escopo"],
            "arquitetura_associacoes": ["Ordem operacional", "Previsibilidade", "Implantação sem burocracia"],
            "epistemic_level": "E3_inferred",
        },
        {
            "option_id": "POS-ALT-B",
            "title": "Parceiro de Eficiência Comercial & Fluxo de Receita",
            "categoria_referencia": "Consultoria de implantação de CRM e receita previsível",
            "publico_prioritario": "Operações comerciais que perdem leads e orçamento por falta de cadência no funil",
            "problema_central": "Vazamento de oportunidades no WhatsApp e ausência de acompanhamento de margem",
            "proposta_valor": "Estruturar funil comercial, tarefas e visão financeira em um fluxo único mensurável",
            "diferenciacao": "Foco no gargalo financeiro e de conversão antes de ampliar investimento em mídia",
            "reasons_to_believe": ["Rastreabilidade comercial ponta a ponta"],
            "sacrificios_estrategicos": ["Recusar contas sem processo comercial mínimo ou decisor envolvido"],
            "arquitetura_associacoes": ["Conversão estruturada", "Disciplina comercial", "Controle executivo"],
            "epistemic_level": "E4_hypothesis",
        },
    ]

    cep_lvl = "E2_corroborated" if has_primary else "E4_hypothesis"
    ceps = [
        {"cep_id": "CEP-01", "situacao_compra": "Gestor percebe que perdeu orçamento ou cliente no WhatsApp sem histórico", "gatilho": "Perda concreta de venda ou atraso de entrega", "epistemic_level": cep_lvl},
        {"cep_id": "CEP-02", "situacao_compra": "Fechamento mensal exige dias consolidando planilhas diferentes", "gatilho": "Sobrecarga administrativa do sócio", "epistemic_level": cep_lvl},
        {"cep_id": "CEP-03", "situacao_compra": "Tentativa anterior de ERP/CRM travou por falta de adesão da equipe", "gatilho": "Churn ou subutilização de ferramenta paga", "epistemic_level": cep_lvl},
    ]

    return {
        "dimension_code": "D11",
        "title": "Posicionamento Estratégico & Category Entry Points (Ehrenberg-Bass)",
        "positioning_alternatives": alternatives,
        "category_entry_points": ceps,
        "brand_coherence_alert": bool(d3_conf),
    }


def _build_d12_narrative(briefing: Dict[str, Any], evidences: List[Any]) -> Dict[str, Any]:
    ev_codes = [str(evidence_field(ev, "code", "")) for ev in evidences[:3] if evidence_field(ev, "code", "")]
    return {
        "dimension_code": "D12",
        "title": "Narrativa, Categoria & Comunidade (Muniz & O'Guinn)",
        "seven_elements": {
            "leitura_cultural": "PMEs brasileiras operam no improviso por excesso de ferramentas complexas que ignoram a rotina real do time.",
            "status_quo": "Normalização do 'cada setor em uma planilha' e decisões sem registro centralizado.",
            "tese_mudanca": "Software sozinho não organiza empresa: o ganho vem de processo claro acoplado a ferramentas que a equipe usa de verdade.",
            "visao_futuro": "Negócios locais e enxutos operando com clareza executiva de grande empresa sem burocracia.",
            "inimigo_conceitual": "Complexidade improdutiva (sistemas inchados não adotados vs. improviso crônico em mensagens soltas).",
            "codigos_pertencimento": ["Clareza operacional", "Execução pragmática", "Decisões baseadas em registro"],
            "comunidade": {
                "consciencia_compartilhada": "Gestores que recusam gerenciar o negócio no escuro ou no caos operacional.",
                "rituais_tradicoes": ["Revisão semanal de indicadores operacionais", "Diagnóstico de gargalos sem jargão"],
                "responsabilidade_mutua": "Troca prática de fluxos reais testados entre pares de operação.",
            },
        },
        "anti_hype_guardrail": "Quebra de status quo ancorada estritamente em fricções observadas; proibidas polêmicas artificiais por engajamento.",
        "evidence_refs": ev_codes,
        "epistemic_level": "E3_inferred" if ev_codes else "E4_hypothesis",
    }


def run_domain4_strategy_specialist(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    domains_i_iii: Dict[str, Any],
    market_v2: Dict[str, Any],
    brand_system: Dict[str, Any],
    research_charter: Dict[str, Any],
    upstream_gate: StageGateCheck | None = None,
) -> SpecialistOutput:
    """Executa D10–D12 mantendo travas de validação comercial e de alinhamento de marca."""
    has_ab = _has_commercial_primary_or_internal(evidences, research_charter)
    d10 = _build_d10_opportunities(
        briefing=briefing,
        evidences=evidences,
        domains_i_iii=domains_i_iii,
        market_v2=market_v2,
        research_charter=research_charter,
    )
    d11 = _build_d11_positioning(
        briefing=briefing,
        brand_system=brand_system,
        domains_i_iii=domains_i_iii,
        has_primary=has_ab,
    )
    d12 = _build_d12_narrative(briefing, evidences)

    extra_warnings: List[str] = []
    if not has_ab:
        extra_warnings.append("Oportunidades D10 e CEPs D11 ainda sem validação comercial primária (Classe A/B).")
    if d11["brand_coherence_alert"]:
        extra_warnings.append("Resolver conflito bio/posicionamento detectado em D07 antes de escalar aquisição.")

    gate = evaluate_specialist_stage_gate(
        gate_id="GATE_DOMAIN_IV_STRATEGY",
        research_charter=research_charter,
        evidence_count=len(evidences),
        upstream_gate=upstream_gate,
        min_direct_signals=12,
        extra_warnings=extra_warnings,
    )
    refs = [str(evidence_field(ev, "code", "")) for ev in evidences[:25] if evidence_field(ev, "code", "")]
    return SpecialistOutput(
        domain_id="DOMINIO_IV",
        domain_title="Inteligência Estratégica (D10–D12)",
        dimensions={"D10": d10, "D11": d11, "D12": d12},
        stage_gate=gate,
        evidence_refs=refs,
    )
