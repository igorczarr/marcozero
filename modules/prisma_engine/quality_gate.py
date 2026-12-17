"""
MARCO ZERO — Quality Gate Multidimensional G0-G3 PRISMA 2.0 (`quality_gate.py`).

Substitui a nota única hardcoded (`94 if is_approved else 68`) por avaliação
auditável em 8 dimensões independentes + travas explícitas (`G0`..`G3`).
Uma média bonita jamais mascara uma falha crítica de escopo ou integridade.
"""
from __future__ import annotations

from typing import Any, Dict, Optional, Sequence

from modules.prisma_engine.collectors.base import infer_evidence_class, infer_signal_class


def _clamp100(val: float) -> int:
    return int(round(max(0.0, min(100.0, float(val)))))


def evaluate_multidimensional_quality_gate(
    *,
    briefing: Dict[str, Any],
    evidences: Sequence[Any],
    research_charter: Dict[str, Any],
    lake_summary: Optional[Dict[str, Any]] = None,
    claims: Optional[Sequence[Any]] = None,
    evidence_graph: Optional[Dict[str, Any]] = None,
    experiments: Optional[Sequence[Dict[str, Any]]] = None,
    has_red_team: bool = False,
    red_team_survival_rate: Optional[float] = None,
    krippendorff_alpha: Optional[float] = None,
) -> Dict[str, Any]:
    """Calcula as 8 dimensões independentes e define o portão G0/G1/G2/G3."""
    evs = list(evidences or [])
    total_ev = len(evs)
    lake = lake_summary or {}
    charter = research_charter or {}
    scope = charter.get("scope_divergence") or {}
    modality = str(charter.get("modality") or "market_scan")

    # Extrai contagens reais das evidências
    platforms: set[str] = set()
    classes_present: set[str] = set()
    buyer_or_voice = 0
    contextual_fallback_cnt = 0

    for ev in evs:
        if isinstance(ev, dict):
            plat = str(ev.get("platform") or "web").strip().lower()
            terr = str(ev.get("territory") or "").strip().lower()
            basis = str(ev.get("licence_basis") or "").strip().lower()
            ev_cls = str(ev.get("evidence_class") or infer_evidence_class(plat, basis))
            sig_cls = str(ev.get("signal_class") or infer_signal_class(plat, terr))
        else:
            plat = str(getattr(ev, "platform", None) or "web").strip().lower()
            terr = str(getattr(ev, "territory", None) or "").strip().lower()
            basis = str(getattr(ev, "licence_basis", None) or "").strip().lower()
            ev_cls = str(getattr(ev, "evidence_class", None) or infer_evidence_class(plat, basis))
            sig_cls = str(getattr(ev, "signal_class", None) or infer_signal_class(plat, terr))

        platforms.add(plat)
        classes_present.add(ev_cls)
        if sig_cls in ("buyer_review", "spontaneous_voice", "competitor_offer"):
            buyer_or_voice += 1
        if basis == "contextual_market_baseline":
            contextual_fallback_cnt += 1

    # 1. Escopo (CRÍTICA)
    scope_align = float(scope.get("scope_alignment_score") if scope.get("scope_alignment_score") is not None else 1.0)
    scope_divergent = bool(scope.get("divergent", False)) or scope_align < 0.60
    scope_score = _clamp100(scope_align * 100.0)
    dim_escopo = {
        "dimension": "escopo",
        "label": "Escopo & Aderência de Mercado",
        "critical": True,
        "score": scope_score,
        "passed": not scope_divergent,
        "formula": "round(scope_alignment_score * 100)",
        "detail": "; ".join(scope.get("reasons") or []) or "Oferta do briefing alinhada ao mercado pesquisado.",
    }

    # 2. Integridade (CRÍTICA)
    bronze_cnt = int(lake.get("bronze_count") or total_ev or 1)
    foreign_removed = int(lake.get("foreign_lang_removed") or 0)
    fallback_ratio = (contextual_fallback_cnt / total_ev) if total_ev > 0 else 1.0
    non_pt_retained = sum(
        1 for ev in evs
        if str((ev.get("lang") if isinstance(ev, dict) else getattr(ev, "lang", "pt")) or "pt").lower() not in ("pt", "en", "es")
    )
    integrity_raw = 100.0 - (fallback_ratio * 60.0) - (min(0.5, non_pt_retained / max(1, total_ev)) * 80.0)
    if total_ev < 5:
        integrity_raw = min(integrity_raw, 40.0)
    integrity_passed = (total_ev >= 5) and (fallback_ratio <= 0.50) and (non_pt_retained == 0)
    dim_integridade = {
        "dimension": "integridade",
        "label": "Integridade & Isolamento de Dados",
        "critical": True,
        "score": _clamp100(integrity_raw),
        "passed": integrity_passed,
        "formula": "100 - 60*fallback_ratio - 80*unknown_lang_ratio",
        "detail": f"fallback={contextual_fallback_cnt}/{total_ev}, foreign_filtered={foreign_removed}/{bronze_cnt}.",
    }

    # 3. Pertinência (CRÍTICA)
    pert_ratio = (buyer_or_voice / total_ev) if total_ev > 0 else 0.0
    pert_passed = (total_ev >= 10) and (pert_ratio >= 0.30)
    dim_pertinencia = {
        "dimension": "pertinencia",
        "label": "Pertinência da Amostra Real vs. Busca",
        "critical": True,
        "score": _clamp100(min(100.0, pert_ratio * 115.0)),
        "passed": pert_passed,
        "formula": "min(100, (buyer_review + spontaneous_voice + competitor_offer) / total * 115)",
        "detail": f"{buyer_or_voice}/{total_ev} evidências além de autocomplete/busca ({round(pert_ratio*100, 1)}%).",
    }

    # 4. Cobertura
    n_sources = len(platforms)
    n_classes = len(classes_present)
    cov_score = _clamp100(min(70.0, (n_sources / 5.0) * 70.0) + min(30.0, (n_classes / 3.0) * 30.0))
    dim_cobertura = {
        "dimension": "cobertura",
        "label": "Cobertura Multi-Fonte & Multimétodo",
        "critical": False,
        "score": cov_score,
        "passed": n_sources >= 3 and total_ev >= 10,
        "formula": "min(70, sources/5*70) + min(30, classes/3*30)",
        "detail": f"{n_sources} fonte(s) distintas, {n_classes} classe(s) A-D ({', '.join(sorted(classes_present))}).",
    }

    # 5. Consistência
    alpha = float(krippendorff_alpha) if krippendorff_alpha is not None else 0.65
    cons_score = _clamp100(alpha * 100.0)
    dim_consistencia = {
        "dimension": "consistencia",
        "label": "Consistência de Codificação",
        "critical": False,
        "score": cons_score,
        "passed": alpha >= 0.60,
        "formula": "round(krippendorff_alpha * 100) [default=0.65 antes do Anexo H]",
        "detail": f"alpha={round(alpha, 3)} (mede consistência interna, não representatividade).",
    }

    # 6. Corroboração
    cl_list = list(claims or [])
    if cl_list:
        multi_src = sum(
            1 for c in cl_list
            if int((c.get("n_sources") if isinstance(c, dict) else getattr(c, "n_sources", 0)) or 0) >= 2
        )
        corr_rate = multi_src / len(cl_list)
        rt_bonus = 20.0 * float(red_team_survival_rate if red_team_survival_rate is not None else (0.5 if has_red_team else 0.0))
        corr_score = _clamp100(corr_rate * 80.0 + rt_bonus)
    else:
        corr_score = _clamp100(min(60.0, n_sources * 15.0))
    dim_corroboracao = {
        "dimension": "corroboracao",
        "label": "Corroboração Independente & Contra-Evidências",
        "critical": False,
        "score": corr_score,
        "passed": corr_score >= 60,
        "formula": "80*(claims_with_>=2_sources/claims) + 20*red_team_survival",
        "detail": f"{len(cl_list)} claims avaliados; red_team={'sim' if has_red_team else 'pendente'}.",
    }

    # 7. Validade
    eg = evidence_graph or {}
    chain_ratio = float(eg.get("chain_integrity_ratio") if eg.get("chain_integrity_ratio") is not None else (0.75 if total_ev >= 10 else 0.35))
    primary_bonus = 20.0 if ("A_primary" in classes_present or "B_internal" in classes_present) else 0.0
    val_score = _clamp100(chain_ratio * 80.0 + primary_bonus)
    dim_validade = {
        "dimension": "validade",
        "label": "Validade Inferencial & Cadeia do Grafo",
        "critical": False,
        "score": val_score,
        "passed": val_score >= 60 and not scope_divergent,
        "formula": "80*chain_integrity_ratio + 20*(has_A_or_B_class)",
        "detail": f"Modalidade={modality}; integridade da cadeia={round(chain_ratio, 2)}.",
    }

    # 8. Aplicabilidade
    exps = list(experiments or [])
    has_testable_exp = any(bool(e.get("hypothesis") and e.get("metric")) for e in exps if isinstance(e, dict))
    has_mech = bool((briefing or {}).get("unique_mechanism"))
    app_score = _clamp100((50.0 if has_testable_exp else 20.0) + (30.0 if has_mech else 0.0) + (20.0 if total_ev >= 10 else 0.0))
    dim_aplicabilidade = {
        "dimension": "aplicabilidade",
        "label": "Aplicabilidade & Experimentos Testáveis",
        "critical": False,
        "score": app_score,
        "passed": has_testable_exp and app_score >= 65,
        "formula": "50*(testable_experiments) + 30*(unique_mechanism) + 20*(evidences>=10)",
        "detail": f"{len(exps)} experimento(s) com hipótese + critério de medição declarados.",
    }

    dimensions = [
        dim_escopo,
        dim_integridade,
        dim_pertinencia,
        dim_cobertura,
        dim_consistencia,
        dim_corroboracao,
        dim_validade,
        dim_aplicabilidade,
    ]
    critical_failures = [d for d in dimensions if d["critical"] and not d["passed"]]

    # Nota composta explícita (limitada a 49 se houver qualquer bloqueio crítico G0)
    raw_weighted = sum(d["score"] for d in dimensions) / len(dimensions)
    if critical_failures or total_ev < 10:
        gate_level = "G0_BLOCKED"
        overall_score = min(49, _clamp100(raw_weighted))
        status_v1 = "BLOQUEADO_G0"
        notes = (
            "BLOQUEIO CRÍTICO G0: falha em critério eliminatório ("
            + ", ".join(d["dimension"] for d in critical_failures)
            + "). Estudo retido como diagnóstico preliminar; proibido publicar como conclusivo."
        )
    elif "A_primary" in classes_present and dim_corroboracao["score"] >= 70 and dim_validade["score"] >= 75:
        gate_level = "G3_DECISION_VALIDATED"
        overall_score = _clamp100(raw_weighted)
        status_v1 = "APROVADO_G3"
        notes = "VALIDAÇÃO DECISÓRIA G3: estudo sustenta decisões dentro dos limites testados com evidência Classe A."
    elif modality != "market_scan" and dim_cobertura["score"] >= 65 and dim_corroboracao["score"] >= 65 and dim_validade["score"] >= 65:
        gate_level = "G2_CORROBORATED"
        overall_score = _clamp100(raw_weighted)
        status_v1 = "APROVADO_G2"
        notes = "ANÁLISE CORROBORADA G2: hipóteses sustentadas por múltiplas fontes independentes."
    else:
        gate_level = "G1_EXPLORATORY"
        overall_score = min(79, _clamp100(raw_weighted))
        status_v1 = "EXPLORATORIO_G1"
        notes = (
            "NÍVEL G1 EXPLORATÓRIO: dimensões críticas aprovadas, mas estudo baseado em sinais secundários/digitais "
            "(market_scan) — recomendações dependem de validação com compradores (Classe A)."
        )

    return {
        "gate_version": "PRISMA-2.0-G0G3",
        "gate_level": gate_level,
        "status": status_v1,
        "score": overall_score,
        "modality": modality,
        "formula": "mean(8 dimensions); capped at <=49 when any critical dimension fails (G0) or <=79 in G1 exploratory",
        "blocking_reasons": [f"{d['dimension']}: {d['detail']}" for d in critical_failures],
        "dimensions": dimensions,
        "checks": [
            {"rule": d["label"], "passed": d["passed"], "score": d["score"], "detail": d["detail"]}
            for d in dimensions
        ],
        "notes": notes,
    }
