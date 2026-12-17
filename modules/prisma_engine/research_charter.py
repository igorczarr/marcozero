"""
MARCO ZERO — PRISMA Research Charter, Detecção de Divergência de Escopo & AAPOR 2026 (`research_charter.py`).

Garante honestidade metodológica antes de qualquer conclusão:
1. Detecta divergência entre a oferta real do briefing e a taxonomia atribuída.
2. Classifica a modalidade honesta (`market_scan`, `full_intelligence`, `validated_intelligence`, `continuous_intelligence`).
3. Emite o bloco de transparência metodológica AAPOR 2026 + suficiência qualitativa (Malterud et al., 2016).
"""
from __future__ import annotations

import unicodedata
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence

from modules.prisma_engine.collectors.base import infer_evidence_class, infer_signal_class

_OPS_TRIGGERS = (
    "crm",
    "gestao",
    "estrutura empresarial",
    "estruturacao operacional",
    "white label",
    "white-label",
    "planilha",
    "projetos",
    "tarefas",
    "financeiro",
    "processos",
)
_BRANDING_SLUGS = ("branding", "posicionamento", "copywriting", "social_media", "identidade_visual")


def _norm(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(text or ""))
    return nfkd.encode("ascii", "ignore").decode("ascii").lower().strip()


def detect_scope_divergence(
    briefing: Dict[str, Any],
    resolved_taxonomy: Dict[str, Any],
    harvest_plan_dict: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Audita coerência entre a oferta real no briefing e o subnicho classificado."""
    b = briefing or {}
    tax = resolved_taxonomy or {}
    sub_slug = _norm(tax.get("subniche_slug") or b.get("subniche_slug") or "")
    sub_name = str(tax.get("subniche_name") or b.get("subniche_name") or "").strip()
    desc_corpus = _norm(
        " ".join(
            [
                str(b.get("business_description") or ""),
                str(b.get("unique_mechanism") or ""),
                " ".join(str(k) for k in (b.get("keywords") or [])[:15]),
            ]
        )
    )
    intent_detected = str((harvest_plan_dict or {}).get("intent_detected") or "")
    reasons: List[str] = []
    score = 1.0

    ops_hits = sum(1 for tok in _OPS_TRIGGERS if tok in desc_corpus)
    is_ops_offer = intent_detected == "ops_crm_pme" or ops_hits >= 3
    is_branding_tax = any(tag in sub_slug for tag in _BRANDING_SLUGS) or "branding" in _norm(sub_name)

    if is_ops_offer and is_branding_tax:
        score = 0.25
        reasons.append(
            f"Oferta descreve estruturação operacional/CRM/financeiro ({ops_hits} marcadores), "
            f"mas o subnicho resolvido foi '{sub_slug or sub_name}' (branding/copy)."
        )
    elif sub_slug in ("", "outro", "geral") and not (harvest_plan_dict or {}).get("pain_queries"):
        score = 0.55
        reasons.append("Subnicho genérico sem plano de queries ancorado na oferta.")
    elif not sub_slug and not desc_corpus:
        score = 0.45
        reasons.append("Briefing insuficiente para verificar alinhamento de escopo.")

    # Checa se há divergência com termos reais do SEO / Meta Ads quando disponíveis
    seo_base = _norm((harvest_plan_dict or {}).get("seo_base_term") or "")
    if seo_base and is_branding_tax and is_ops_offer:
        reasons.append(
            "Query Planner desacoplou buscas para a oferta operacional, mas a taxonomia oficial requer correção para validação G2."
        )

    return {
        "divergent": bool(score < 0.60),
        "scope_alignment_score": round(score, 3),
        "resolved_subniche_slug": sub_slug or "nao_resolvido",
        "detected_intent": intent_detected or ("ops_crm_pme" if is_ops_offer else "aligned_briefing"),
        "reasons": reasons,
    }


def determine_study_modality(
    evidence_classes_present: Sequence[str],
    *,
    has_quant_experiment: bool = False,
    is_continuous: bool = False,
) -> str:
    """Classifica honestamente o nível empírico do estudo sem superestimar coleta digital."""
    cls_set = {str(c).strip() for c in evidence_classes_present if str(c).strip()}
    if is_continuous:
        return "continuous_intelligence"
    if "A_primary" in cls_set and has_quant_experiment:
        return "validated_intelligence"
    if "A_primary" in cls_set or "B_internal" in cls_set:
        return "full_intelligence"
    return "market_scan"


def _evaluate_information_power(
    *,
    total_evidences: int,
    independent_sources: int,
    classes_present: Sequence[str],
    scope_divergent: bool,
) -> Dict[str, Any]:
    """Critério de suficiência qualitativa baseado em Malterud et al. (2016) — Information Power."""
    cls_set = set(classes_present)
    if scope_divergent:
        status = "insufficient_scope_mismatch"
        rationale = "Amostra não pode ser declarada suficiente enquanto houver divergência de escopo."
    elif "A_primary" in cls_set and independent_sources >= 3 and total_evidences >= 30:
        status = "high"
        rationale = "Combina evidência primária direcionada (Classe A) com múltiplas fontes digitais/secundárias."
    elif total_evidences >= 40 and independent_sources >= 3:
        status = "exploratory_moderate"
        rationale = (
            "Volume exploratório digital satisfatório, porém ainda sem validação primária (entrevistas/surveys Classe A) "
            "para confirmar disposição de pagamento e adoção."
        )
    else:
        status = "low_preliminary"
        rationale = "Amostra inicial restrita; adequada apenas para formular hipóteses preliminares."

    return {
        "framework": "Malterud_et_al_2016_Information_Power",
        "status": status,
        "sample_size": total_evidences,
        "independent_sources": independent_sources,
        "rationale": rationale,
    }


def build_research_charter(
    *,
    briefing: Dict[str, Any],
    resolved_taxonomy: Dict[str, Any],
    evidences: Sequence[Any],
    collector_runs: Sequence[Dict[str, Any]],
    lake_summary: Dict[str, Any],
    harvest_plan_dict: Optional[Dict[str, Any]] = None,
    has_quant_experiment: bool = False,
    is_continuous: bool = False,
) -> Dict[str, Any]:
    """Constroi o Research Charter formal + AAPOR 2026 Disclosure do estudo PRISMA."""
    b = briefing or {}
    scope_check = detect_scope_divergence(b, resolved_taxonomy, harvest_plan_dict)

    class_counts: Counter[str] = Counter()
    signal_class_counts: Counter[str] = Counter()
    platform_counts: Counter[str] = Counter()
    lang_counts: Counter[str] = Counter()

    for ev in evidences or []:
        if isinstance(ev, dict):
            plat = str(ev.get("platform") or "web")
            terr = str(ev.get("territory") or "")
            basis = str(ev.get("licence_basis") or "")
            ev_cls = str(ev.get("evidence_class") or infer_evidence_class(plat, basis))
            sig_cls = str(ev.get("signal_class") or infer_signal_class(plat, terr))
            lg = str(ev.get("lang") or "pt")
        else:
            plat = str(getattr(ev, "platform", None) or "web")
            terr = str(getattr(ev, "territory", None) or "")
            basis = str(getattr(ev, "licence_basis", None) or "")
            ev_cls = str(getattr(ev, "evidence_class", None) or infer_evidence_class(plat, basis))
            sig_cls = str(getattr(ev, "signal_class", None) or infer_signal_class(plat, terr))
            lg = str(getattr(ev, "lang", None) or "pt")
        class_counts[ev_cls] += 1
        signal_class_counts[sig_cls] += 1
        platform_counts[plat] += 1
        lang_counts[lg] += 1

    modality = determine_study_modality(
        list(class_counts.keys()),
        has_quant_experiment=has_quant_experiment,
        is_continuous=is_continuous,
    )
    info_power = _evaluate_information_power(
        total_evidences=len(evidences or []),
        independent_sources=len(platform_counts),
        classes_present=list(class_counts.keys()),
        scope_divergent=scope_check["divergent"],
    )

    not_researched: List[str] = []
    if "A_primary" not in class_counts:
        not_researched.append("Pesquisa primária com compradores reais (entrevistas em profundidade, survey ou MaxDiff/Conjoint).")
    if "B_internal" not in class_counts:
        not_researched.append("Dados internos transacionais/CRM do cliente (CAC, retenção real, margem de implantação).")
    if "C_secondary" not in class_counts:
        not_researched.append("Pesquisa secundária científica/estatística formal (OpenAlex, IBGE, Sebrae) acoplada ao Ledger.")
    if platform_counts.get("meta_ads_library", 0) == 0 and platform_counts.get("reclame_aqui", 0) == 0:
        not_researched.append("Evidências diretas de oferta paga e fricção pós-compra de concorrentes diretos.")

    return {
        "charter_version": "PRISMA-2.0",
        "decision_question": (
            f"O que vender, para qual segmento de demanda, com qual mecanismo comprovável e "
            f"por qual arquitetura de crescimento para '{b.get('study_name') or 'o negócio'}'?"
        ),
        "target_market": {
            "market_type": b.get("target_market_type") or "B2C/B2B",
            "geo_scope": b.get("geo_scope") or b.get("city") or "Brasil",
            "price_range": b.get("price_range") or "nao_informado",
        },
        "modality": modality,
        "scope_divergence": scope_check,
        "evidence_classes": dict(class_counts),
        "signal_classes": dict(signal_class_counts),
        "information_power": info_power,
        "what_was_not_researched": not_researched,
        "aapor_disclosure": {
            "standard": "AAPOR-2026-Adapted-Market-Intelligence",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "population_studied": "Sinais públicos digitais anonimizados em PT-BR aderentes ao escopo da oferta"
            if "A_primary" not in class_counts
            else "Amostra mista de pesquisa primária (Classe A) e sinais digitais/secundários",
            "sample_n": len(evidences or []),
            "sources_breakdown": dict(platform_counts),
            "languages_retained": dict(lang_counts),
            "foreign_lang_filtered": int((lake_summary or {}).get("foreign_lang_removed") or 0),
            "collectors_executed": [
                {
                    "source": r.get("source"),
                    "status": r.get("status"),
                    "items": r.get("items_collected"),
                    "cache_hit": bool(r.get("cache_hit")),
                }
                for r in (collector_runs or [])
            ],
            "ai_usage_declaration": (
                "IA utilizada para codificação assistida, síntese estruturada e geração de hipóteses rotuladas "
                "(E3/E4), proibida de simular respondentes humanos em substituição à Classe A."
            ),
            "lgpd_compliance": "Dados públicos tratados segundo princípios da LGPD/ANPD com anonimização de PII e respeito a robots.txt.",
        },
    }
