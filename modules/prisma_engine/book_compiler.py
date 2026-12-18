"""
PRISMA 2.0 — Compilador do Strategic Intelligence Book (4 Peças · 11 Partes).
Une o Research Charter, Quality Gate G0–G3, os 5 Domínios (D01–D15), o Radar Prospectivo,
o Evidence Graph e o Decision Loop em um documento único e auditável (zero "dossiê", ADR-04).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from modules.prisma_engine.prospective_radar import build_prospective_radar
from modules.prisma_engine.specialists.orchestrator import run_all_five_domains_pipeline


def _part(
    number: int,
    roman: str,
    title: str,
    dimensions_covered: List[str],
    epistemic_cap: str,
    summary: str,
    content: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        "part_number": number,
        "roman": roman,
        "title": title,
        "dimensions_covered": dimensions_covered,
        "epistemic_cap": epistemic_cap,
        "summary": summary,
        "content": content,
    }


def _collect_c_refs(evidences: List[Any]) -> List[Dict[str, Any]]:
    refs: List[Dict[str, Any]] = []
    for ev in evidences or []:
        plat = str(getattr(ev, "platform", "") or "").lower()
        if plat in ("openalex", "crossref", "ibge", "sebrae", "secondary_research"):
            refs.append(
                {
                    "code": str(getattr(ev, "code", "") or ""),
                    "platform": plat,
                    "title": str(getattr(ev, "source_title", "") or ""),
                    "url": str(getattr(ev, "source_url", "") or ""),
                    "excerpt": str(getattr(ev, "excerpt", "") or "")[:240],
                }
            )
    return refs[:15]


def build_strategic_intelligence_book(
    study: Any,
    tenant: Any,
    evidences: List[Any],
    *,
    lake_summary: Optional[Dict[str, Any]] = None,
    decision_summary: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Compila as 4 Peças e 11 Partes Editoriais do Strategic Intelligence Book PRISMA 2.0."""
    syn = study.synthesis_result if isinstance(getattr(study, "synthesis_result", None), dict) else {}
    briefing = syn.get("briefing_summary") or {}
    if not isinstance(briefing, dict):
        briefing = {}
    briefing.setdefault("brand_name", getattr(tenant, "name", None) or "VRTICE")
    briefing.setdefault("oferta", getattr(study, "business_description", None) or getattr(study, "study_name", ""))
    briefing.setdefault("mecanismo", getattr(study, "unique_mechanism", None) or "")

    charter = syn.get("research_charter") or {}
    audit = syn.get("audit") or {}
    qgate = audit.get("quality_gate") or {}

    d13 = syn.get("domains_i_iii")
    d45 = syn.get("domains_iv_v")
    if not d13 or not d45:
        all5 = run_all_five_domains_pipeline(
            briefing=briefing,
            evidences=list(evidences or []),
            persona_v2=syn.get("persona") or {},
            market_v2=syn.get("market") or {},
            brand_system=syn.get("brand_system") or {},
            enrichment_v2=syn.get("enrichment_v2") or {},
            research_charter=charter,
            domain2_deep_output=syn.get("domain2_deep_output"),
        )
        d13 = d13 or all5.get("domains_i_iii") or {}
        d45 = d45 or all5.get("domains_iv_v") or {}

    radar = syn.get("prospective_radar") or build_prospective_radar(
        briefing=briefing,
        evidences=list(evidences or []),
        domains_i_iii=d13,
        domains_iv_v=d45,
        lake_summary=lake_summary,
    )

    dom1 = (d13 or {}).get("domain_i_market") or {}
    dom2 = (d13 or {}).get("domain_ii_human") or {}
    dom3 = (d13 or {}).get("domain_iii_brand") or {}
    dom4 = (d45 or {}).get("domain_iv_strategy") or {}
    dom5 = (d45 or {}).get("domain_v_growth") or {}

    d1_dims = dom1.get("dimensions") or {}
    d2_dims = dom2.get("dimensions") or {}
    d3_dims = dom3.get("dimensions") or {}
    d4_dims = dom4.get("dimensions") or {}
    d5_dims = dom5.get("dimensions") or {}

    stage_gates = {
        "director": ((d13 or {}).get("research_director_gate") or {}),
        "D1": dom1.get("stage_gate") or {},
        "D2": dom2.get("stage_gate") or {},
        "D3": dom3.get("stage_gate") or {},
        "D4": dom4.get("stage_gate") or {},
        "D5": dom5.get("stage_gate") or {},
    }

    corpus_info = lake_summary or charter.get("lake_summary") or {"total": len(evidences or [])}
    corpus_total = int(corpus_info.get("total") or corpus_info.get("total_records") or len(evidences or []))

    # Peça 1 — Executive Intelligence Brief
    pos_alts = (d4_dims.get("D11") or {}).get("positioning_alternatives") or []
    opps = (d4_dims.get("D10") or {}).get("opportunities") or []
    exps = (d5_dims.get("D15") or {}).get("causal_experiments_plan") or []
    priority_decisions = [
        {
            "decision_code": "DEC-01",
            "title": str((opps[0] if opps else {}).get("title") or "Validar oferta modular e escopo de implantação"),
            "rationale": "Proteger margem operacional dos 20% sob medida antes de escalar aquisição.",
            "epistemic_level": str((opps[0] if opps else {}).get("epistemic_level") or "E4_hypothesis"),
            "validation_experiment": str((exps[0] if exps else {}).get("experiment_code") or "EXP-01"),
        },
        {
            "decision_code": "DEC-02",
            "title": str((pos_alts[0] if pos_alts else {}).get("title") or "Definir categoria de referência operacional"),
            "rationale": "Separar posicionamento de estruturação operacional/CRM do discurso genérico de marketing.",
            "epistemic_level": str((pos_alts[0] if pos_alts else {}).get("epistemic_level") or "E3_inferred"),
            "validation_experiment": str((exps[1] if len(exps) > 1 else {}).get("experiment_code") or "EXP-02"),
        },
        {
            "decision_code": "DEC-03",
            "title": "Executar pesquisa primária Classe A (8–12 entrevistas + MaxDiff de oferta)",
            "rationale": "Elevar o estudo de market_scan (G1) para inteligência validada comercialmente (G2/G3).",
            "epistemic_level": "E4_hypothesis",
            "validation_experiment": "CLASS-A-INTERVIEWS",
        },
    ]

    risks = list((charter.get("what_was_not_researched") or [])[:5])
    if not risks:
        risks = ["Ausência de entrevistas primárias com decisores (Classe A) e telemetria real de funil/churn (Classe B)."]

    piece_01 = {
        "title": "01 · Executive Intelligence Brief",
        "research_charter": charter,
        "quality_gate": qgate,
        "stage_gates": stage_gates,
        "priority_decisions": priority_decisions,
        "critical_risks_and_gaps": risks,
    }

    # Peça 2 — Strategic Intelligence Book (11 Partes Editoriais)
    parts = [
        _part(1, "I", "Executive Intelligence & Diagnóstico de Escopo", ["Research Charter", "Quality Gate"],
              str((stage_gates["director"]).get("epistemic_cap") or "E3_inferred"),
              f"Modalidade '{charter.get('modality', 'market_scan')}' sobre {corpus_total} registros do corpus vertical e {len(evidences or [])} evidências indexadas.",
              {"priority_decisions": priority_decisions, "quality_gate": qgate, "scope_divergence": charter.get("scope_divergence") or {}}),
        _part(2, "II", "Market & Category Economics (PESTEL, Porter & Foresight)", ["D01", "D02"],
              str((stage_gates["D1"]).get("epistemic_cap") or "E3_inferred"),
              "Análise macroambiental em 7 dimensões, cenários 12/24/36m e estrutura econômica sem TAM/SAM fabricado.",
              {"D01": d1_dims.get("D01") or {}, "D02": d1_dims.get("D02") or {}}),
        _part(3, "III", "Human & Customer Intelligence (VoC, Segmentação & Jornada JTBD)", ["D04", "D05", "D06"],
              str((stage_gates["D2"]).get("epistemic_cap") or "E3_inferred"),
              "Voz em 9 camadas com separação estrita busca/espontânea/compra, zero Big Five comercial e objeções auditáveis.",
              {"D04": d2_dims.get("D04") or {}, "D05": d2_dims.get("D05") or {}, "D06": d2_dims.get("D06") or {}}),
        _part(4, "IV", "Brand Identity, CBBE & Brand Reality Gap", ["D07", "D08"],
              str((stage_gates["D3"]).get("epistemic_cap") or "E3_inferred"),
              "Confronto entre pretensão de marca, percepção externa e evidências de entrega + lacunas CBBE (E5_unknown).",
              {"D07": d3_dims.get("D07") or {}, "D08": d3_dims.get("D08") or {}}),
        _part(5, "V", "Competitive Intelligence & Non-Consumption Alternatives", ["D03"],
              str((stage_gates["D1"]).get("epistemic_cap") or "E3_inferred"),
              "Cinco grupos competitivos (diretos, indiretos, substitutos, entrantes e não-consumo) + atritos em Reclame Aqui/Maps.",
              {"D03": d1_dims.get("D03") or {}, "seo_enrichment": (syn.get("enrichment_v2") or {}).get("seo") or {}}),
        _part(6, "VI", "Product, Offer & Mechanism Evidence Ledger", ["D09"],
              str((stage_gates["D3"]).get("epistemic_cap") or "E3_inferred"),
              "Separação entre literatura secundária Classe C e prova proprietária + economia unitária de implantação.",
              {"D09": d3_dims.get("D09") or {}}),
        _part(7, "VII", "Strategic Positioning, Opportunities & Category Entry Points", ["D10", "D11"],
              str((stage_gates["D4"]).get("epistemic_cap") or "E3_inferred"),
              "Oportunidades em 6 pilares + ERRC, 2 alternativas de posicionamento em 8 decisões e CEPs Ehrenberg-Bass.",
              {"D10": d4_dims.get("D10") or {}, "D11": d4_dims.get("D11") or {}}),
        _part(8, "VIII", "Narrative, Category & Community Architecture", ["D12"],
              str((stage_gates["D4"]).get("epistemic_cap") or "E3_inferred"),
              "Arquitetura narrativa em 7 elementos + comunidade fundamentada em Muniz & O'Guinn sem polêmica artificial.",
              {"D12": d4_dims.get("D12") or {}}),
        _part(9, "IX", "Growth Strategy & Multichannel Go-to-Market", ["D13"],
              str((stage_gates["D5"]).get("epistemic_cap") or "E4_hypothesis"),
              "Distribuição multicanal (além de redes sociais) alinhada ao ticket consultivo e parcerias B2B.",
              {"D13": d5_dims.get("D13") or {}}),
        _part(10, "X", "Integrated Marketing Execution Blueprint", ["D14"],
              str((stage_gates["D5"]).get("epistemic_cap") or "E4_hypothesis"),
              "Blocos A–F de execução, governança em 4 classes para Olavo e parâmetros experimentais 60/40 e 50/50 (ADR-05).",
              {"D14": d5_dims.get("D14") or {}}),
        _part(11, "XI", "Measurement, Causal Experimentation & Prospective Foresight", ["D15", "Radar"],
              str((stage_gates["D5"]).get("epistemic_cap") or "E4_hypothesis"),
              "Horizontes H1–H3, experimentos randomizados/holdout com baseline E5_unknown e Radar Prospectivo em 3 níveis.",
              {"D15": d5_dims.get("D15") or {}, "prospective_radar": radar}),
    ]

    # Peça 3 — Evidence & Methodology Annex
    ev_index = [
        {
            "code": str(getattr(ev, "code", "") or f"E{idx:03d}"),
            "platform": str(getattr(ev, "platform", "") or ""),
            "territory": str(getattr(ev, "territory", "") or ""),
            "evidence_type": str(getattr(ev, "evidence_type", "") or ""),
            "source_url": str(getattr(ev, "source_url", "") or ""),
            "excerpt": str(getattr(ev, "excerpt", "") or "")[:240],
        }
        for idx, ev in enumerate(list(evidences or [])[:80], start=1)
    ]

    corpus_audit_manifest = syn.get("corpus_audit") or (lake_summary if isinstance(lake_summary, dict) and "by_relevance_tier" in lake_summary else None)
    piece_03 = {
        "title": "03 · Evidence & Methodology Annex",
        "corpus_summary": corpus_info,
        "corpus_audit_manifest": corpus_audit_manifest or {},
        "aapor_disclosure": charter.get("aapor_disclosure") or {},
        "what_was_not_researched": charter.get("what_was_not_researched") or [],
        "epistemic_legend": {
            "E1_observed": "Fato diretamente registrado na fonte verificável",
            "E2_corroborated": "Padrão sustentado por fontes independentes e contra-evidências checadas",
            "E3_inferred": "Interpretação analítica condicional",
            "E4_hypothesis": "Hipótese ou parâmetro inicial ainda não testado em campo",
            "E5_unknown": "Informação ausente ou lacuna de pesquisa aberta",
        },
        "evidence_sample_index": ev_index,
        "scientific_references_class_c": _collect_c_refs(list(evidences or [])),
    }

    # Peça 4 — Strategic Intelligence Cockpit State
    eg_sum = dict(syn.get("evidence_graph") or {})
    for k in ("by_node_type", "by_edge_type", "orphan_decisions_count", "isolated_nodes_count", "contradicted_claims_count", "chain_integrity_ratio", "decision_lineage"):
        eg_sum.setdefault(k, {} if k in ("by_node_type", "by_edge_type", "decision_lineage") else 0)
    piece_04 = {
        "title": "04 · Strategic Intelligence Cockpit",
        "evidence_graph_summary": eg_sum,
        "prospective_radar": radar,
        "decision_learning_summary": decision_summary or {},
        "lineage": {
            "study_id": getattr(study, "id", None),
            "parent_study_id": getattr(study, "parent_study_id", None),
            "schema_version": getattr(study, "schema_version", 2),
        },
    }

    return {
        "version": "prisma_2.1_strategic_book",
        "metadata": {
            "study_id": getattr(study, "id", None),
            "parent_study_id": getattr(study, "parent_study_id", None),
            "client_name": str(getattr(tenant, "name", None) or briefing.get("brand_name") or "Cliente"),
            "social_handle": str(getattr(tenant, "social_handle", None) or ""),
            "vertical_slug": str(getattr(study, "subniche_slug", None) or ""),
            "subniche_name": str(getattr(study, "custom_niche_label", None) or getattr(tenant, "niche", None) or ""),
            "modality": str(charter.get("modality") or "market_scan"),
            "gate_level": str(qgate.get("gate_level") or "G1_EXPLORATORY"),
            "corpus_total_records": corpus_total,
            "evidences_indexed_count": len(evidences or []),
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
        "piece_01_executive_brief": piece_01,
        "piece_02_strategic_book": {"title": "02 · Strategic Intelligence Book", "parts": parts},
        "piece_03_evidence_annex": piece_03,
        "piece_04_cockpit_state": piece_04,
    }
