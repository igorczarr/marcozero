"""
Domain I Specialist — Inteligência do Mercado (D01–D03).
D01: Inteligência Macroambiental (PESTEL 7 dimensões + Foresight 12/24/36 meses + sinais fracos).
D02: Estrutura & Dinâmica de Mercado (5 Forças de Porter + TAM/SAM/SOM estritamente ancorado).
D03: Inteligência Competitiva (5 grupos incluindo não-consumo + fichas concorrentes sem fabricação).
"""

from __future__ import annotations

from typing import Any, Dict, List

from .contracts import (
    SpecialistOutput,
    StageGateCheck,
    evaluate_specialist_stage_gate,
    evidence_field,
)

_PESTEL_DIMENSIONS = (
    ("economica", "Econômica", ("custo", "preço", "credito", "caixa", "orcamento", "faturamento", "investimento")),
    ("sociocultural", "Sociocultural", ("habito", "tempo", "equipe", "cultura", "atendimento", "confianca")),
    ("demografica", "Demográfica", ("pme", "pequena empresa", "autonomo", "empreendedor", "local", "regional")),
    ("tecnologica", "Tecnológica", ("sistema", "crm", "ia", "whatsapp", "planilha", "automacao", "software")),
    ("regulatoria", "Regulatória", ("lgpd", "nota fiscal", "fiscal", "conar", "tribut", "lei", "regulacao")),
    ("ambiental", "Ambiental / ESG", ("sustent", "papel", "digitalizacao", "energia", "residuo")),
    ("cultural", "Cultural & Códigos", ("profissionaliz", "artesanal", "controle", "improviso", "gestao")),
)


def _build_d01_macro(evidences: List[Any], briefing: Dict[str, Any]) -> Dict[str, Any]:
    pestel_rows: List[Dict[str, Any]] = []
    weak_signals: List[Dict[str, Any]] = []

    for key, label, keywords in _PESTEL_DIMENSIONS:
        matched_refs: List[str] = []
        matched_excerpts: List[str] = []
        for ev in evidences:
            excerpt = str(evidence_field(ev, "excerpt", "") or "")
            low = excerpt.lower()
            if any(kw in low for kw in keywords):
                code = str(evidence_field(ev, "code", "") or "")
                if code:
                    matched_refs.append(code)
                if len(matched_excerpts) < 2:
                    matched_excerpts.append(excerpt[:180])
        epistemic = "E2_corroborated" if len(matched_refs) >= 3 else ("E1_observed" if matched_refs else "E5_unknown")
        pestel_rows.append(
            {
                "axis": key,
                "label": label,
                "evidence_count": len(matched_refs),
                "evidence_refs": matched_refs[:6],
                "sample_signals": matched_excerpts,
                "epistemic_level": epistemic,
            }
        )
        if 1 <= len(matched_refs) <= 2:
            weak_signals.append(
                {
                    "axis": label,
                    "signal": matched_excerpts[0] if matched_excerpts else "",
                    "evidence_refs": matched_refs,
                    "epistemic_level": "E1_observed",
                }
            )

    cidade = str(briefing.get("cidade") or briefing.get("regiao") or "Brasil")
    return {
        "dimension_code": "D01",
        "title": "Inteligência Macroambiental (PESTEL + Foresight)",
        "pestel_matrix": pestel_rows,
        "weak_signals": weak_signals[:5],
        "foresight_horizons": {
            "12_meses": {
                "hypothesis": f"Pressão por eficiência operacional e substituição de controles informais em {cidade}.",
                "epistemic_level": "E4_hypothesis",
                "indicators_to_watch": ["Taxa de adoção de ferramentas digitais em PMEs", "Custo de aquisição local"],
            },
            "24_meses": {
                "hypothesis": "Comoditização de software genérico desloca valor para implantação guiada e adaptação operacional.",
                "epistemic_level": "E4_hypothesis",
                "indicators_to_watch": ["Churn em SaaS self-service sem onboarding", "Ticket médio de consultoria"],
            },
            "36_meses": {
                "hypothesis": "Automação assistida por agentes reduz barreira técnica mas amplia exigência de governança de dados.",
                "epistemic_level": "E4_hypothesis",
                "indicators_to_watch": ["Exigências de conformidade LGPD em PMEs", "Ofertas white-label regionais"],
            },
        },
    }


def _build_d02_structure(
    briefing: Dict[str, Any],
    evidences: List[Any],
    enrichment_v2: Dict[str, Any],
) -> Dict[str, Any]:
    seo = (enrichment_v2 or {}).get("seo") or {}
    ads = (enrichment_v2 or {}).get("meta_ads") or {}
    total_organic = int(seo.get("total_organic_results") or 0)
    ads_count = int(ads.get("active_ads_count") or 0)

    porter_forces = [
        {
            "force": "Rivalidade entre concorrentes existentes",
            "status": "Observado parcial via SERP/Ads" if (total_organic or ads_count) else "Desconhecido",
            "signals_count": total_organic + ads_count,
            "epistemic_level": "E1_observed" if (total_organic or ads_count) else "E5_unknown",
        },
        {
            "force": "Produtos e serviços substitutos",
            "status": "Planilhas, WhatsApp, cadernos, ERPs prontos e consultorias generalistas",
            "epistemic_level": "E3_inferred",
        },
        {
            "force": "Poder de barganha dos compradores",
            "status": "Alto na faixa de PMEs sensíveis a custo de mudança e tempo de equipe",
            "epistemic_level": "E3_inferred",
        },
        {
            "force": "Poder de barganha dos fornecedores",
            "status": "Dependência de stack subjacente (APIs, SaaS base ou infraestrutura cloud)",
            "epistemic_level": "E3_inferred",
        },
        {
            "force": "Ameaça de novos entrantes",
            "status": "Baixa barreira técnica aparente; barreira real está em distribuição e implantação",
            "epistemic_level": "E4_hypothesis",
        },
    ]

    tam_sam_som = {
        "tam": {"value": None, "status": "E5_unknown", "reason": "Sem série secundária primária (IBGE/CNJ/CNAE) validada para o recorte completo neste ciclo."},
        "sam": {"value": None, "status": "E5_unknown", "reason": "Requer recorte regional explícito e universo de empresas elegíveis por porte/CNAE."},
        "som": {"value": None, "status": "E5_unknown", "reason": "Depende de capacidade de entrega, CAC observado e canal comercial validado."},
        "guardrail": "Regra PRISMA 2.0: TAM/SAM/SOM sem fonte e denominador explícito permanecem E5_unknown.",
    }
    return {
        "dimension_code": "D02",
        "title": "Estrutura e Dinâmica de Mercado (Economia da Categoria)",
        "category_definition": str(briefing.get("niche") or briefing.get("oferta") or "Categoria em definição"),
        "porter_five_forces": porter_forces,
        "tam_sam_som": tam_sam_som,
        "corpus_evidence_count": len(evidences),
    }


def _build_d03_competitive(
    briefing: Dict[str, Any],
    evidences: List[Any],
    market_v2: Dict[str, Any],
    enrichment_v2: Dict[str, Any],
) -> Dict[str, Any]:
    seo = (enrichment_v2 or {}).get("seo") or {}
    pages = seo.get("top_pages_analyzed") or []
    competitor_dossiers: List[Dict[str, Any]] = []

    for page in pages[:8]:
        if not isinstance(page, dict):
            continue
        competitor_dossiers.append(
            {
                "name": str(page.get("domain") or page.get("serp_title") or "Concorrente SERP"),
                "group": "direto_ou_seo_organico",
                "url": str(page.get("url") or ""),
                "serp_position": page.get("position"),
                "headline": str(page.get("h1") or page.get("page_title") or page.get("serp_title") or "")[:160],
                "pricing_mentions": page.get("pricing_mentions") or [],
                "has_guarantee_hint": bool(page.get("has_guarantee_hint")),
                "scrape_status": str(page.get("scrape_status") or "unknown"),
                "epistemic_level": "E1_observed",
            }
        )

    ra_reviews = [
        {
            "source_url": str(evidence_field(ev, "source_url", "")),
            "excerpt": str(evidence_field(ev, "excerpt", ""))[:220],
            "code": str(evidence_field(ev, "code", "")),
        }
        for ev in evidences
        if str(evidence_field(ev, "platform", "")).lower() in ("reclame_aqui", "google_business")
    ]

    five_groups = {
        "concorrentes_diretos": competitor_dossiers,
        "concorrentes_indiretos": list(market_v2.get("indirect_competitors") or []),
        "produtos_substitutos": ["Planilhas manuais", "WhatsApp operacional", "ERPs generalistas", "Consultoria avulsa"],
        "novos_entrantes": list(market_v2.get("new_entrants") or []),
        "alternativas_nao_consumo": [
            {
                "behavior": "Manter operação informal sem contratação de sistema nem consultoria",
                "trigger_to_leave": str(briefing.get("dor_principal") or "Perda de controle / retrabalho operacional"),
                "epistemic_level": "E3_inferred",
            }
        ],
    }

    return {
        "dimension_code": "D03",
        "title": "Inteligência Competitiva (5 Grupos & Mercado Substituto)",
        "five_groups": five_groups,
        "reputation_and_friction_signals": ra_reviews[:8],
        "competitors_observed_count": len(competitor_dossiers),
    }


def run_domain1_market_specialist(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    market_v2: Dict[str, Any],
    enrichment_v2: Dict[str, Any],
    research_charter: Dict[str, Any],
    upstream_gate: StageGateCheck | None = None,
) -> SpecialistOutput:
    """Executa D01–D03 com verificação de divergência de escopo antes de liberar o Domínio II."""
    d01 = _build_d01_macro(evidences, briefing)
    d02 = _build_d02_structure(briefing, evidences, enrichment_v2)
    d03 = _build_d03_competitive(briefing, evidences, market_v2, enrichment_v2)

    gate = evaluate_specialist_stage_gate(
        gate_id="GATE_DOMAIN_I_MARKET",
        research_charter=research_charter,
        evidence_count=len(evidences),
        upstream_gate=upstream_gate,
        min_direct_signals=12,
        extra_warnings=(
            ["Competidores orgânicos insuficientes (< 3 páginas válidas)."]
            if d03["competitors_observed_count"] < 3
            else []
        ),
    )

    refs = [str(evidence_field(ev, "code", "")) for ev in evidences[:25] if evidence_field(ev, "code", "")]
    return SpecialistOutput(
        domain_id="DOMINIO_I",
        domain_title="Inteligência do Mercado (D01–D03)",
        dimensions={"D01": d01, "D02": d02, "D03": d03},
        stage_gate=gate,
        evidence_refs=refs,
    )
