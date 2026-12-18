"""
MARCO ZERO — Quality Gate Multidimensional Não-Compensatório G0–G3 PRISMA 2.1 (`quality_gate.py`).

Impede que uma média alta mascare falhas eliminatórias de escopo, contaminação B2C,
ausência de proveniência, fonte em quarentena legal, dominância de plataforma (>50%)
ou decisões órfãs sem rastreabilidade no Evidence Graph.
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Optional, Sequence

from modules.prisma_engine.collectors.base import infer_evidence_class, infer_signal_class
from modules.prisma_engine.collectors.sources import is_source_allowed_for_report


def _clamp100(val: float) -> int:
    return int(round(max(0.0, min(100.0, float(val)))))


def _ev_get(ev: Any, key: str, default: Any = "") -> Any:
    return ev.get(key, default) if isinstance(ev, dict) else getattr(ev, key, default)


def _promotion_rules_table() -> Dict[str, str]:
    return {
        "G0_BLOCKED": "Bloqueado se houver falha crítica, <10 evidências, excluded>0, quarentena legal ativa, falta de URL, decisão órfã ou dominância >50%.",
        "G1_EXPLORATORY": "Score limitado a <=79: todas as travas G0 limpas; entrega exploratória (market_scan) dependente de validação Classe A.",
        "G2_CORROBORATED": "Exige modalidade != market_scan, Cobertura>=65, Consistência>=67 (alpha>=0.667), Corroboração>=65 e Validade>=65.",
        "G3_DECISION_VALIDATED": "Exige evidência primária Classe A, Consistência>=80, Corroboração>=70 e Validade>=75.",
    }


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
    corpus_audit: Optional[Dict[str, Any]] = None,
    strict_commercial: bool = True,
) -> Dict[str, Any]:
    """Calcula as 8 dimensões independentes não-compensatórias e define o portão G0/G1/G2/G3."""
    evs = list(evidences or [])
    total_ev = len(evs)
    lake = lake_summary or {}
    charter = research_charter or {}
    scope = charter.get("scope_divergence") or {}
    modality = str(charter.get("modality") or "market_scan")
    audit_meta = corpus_audit or {}

    plat_counts: Counter[str] = Counter()
    classes_present: set[str] = set()
    buyer_or_voice = 0
    contextual_fallback_cnt = 0
    excluded_in_active = int(audit_meta.get("excluded_in_selected_sample") or 0)
    adjacent_in_active = 0
    quarantined_in_active = int(audit_meta.get("quarantined_in_selected_sample") or 0)
    missing_provenance_cnt = 0

    for ev in evs:
        plat = str(_ev_get(ev, "platform", "web") or "web").strip().lower()
        terr = str(_ev_get(ev, "territory", "") or "").strip().lower()
        basis = str(_ev_get(ev, "licence_basis", "") or "").strip().lower()
        url = str(_ev_get(ev, "source_url", "") or "").strip()
        rel_tier = str(_ev_get(ev, "relevance_tier", "") or "").strip().lower()
        ev_cls = str(_ev_get(ev, "evidence_class", "") or infer_evidence_class(plat, basis))
        sig_cls = str(_ev_get(ev, "signal_class", "") or infer_signal_class(plat, terr))

        plat_counts[plat] += 1
        classes_present.add(ev_cls)
        if sig_cls in ("buyer_review", "spontaneous_voice", "competitor_offer"):
            buyer_or_voice += 1
        if basis == "contextual_market_baseline":
            contextual_fallback_cnt += 1
        if rel_tier == "excluded":
            excluded_in_active += 1
        elif rel_tier == "adjacent_benchmark":
            adjacent_in_active += 1
        elif rel_tier == "quarantine":
            quarantined_in_active += 1

        allowed_src, _src_reason = is_source_allowed_for_report(plat, strict_commercial=strict_commercial)
        if not allowed_src and rel_tier != "quarantine":
            quarantined_in_active += 1
        if ev_cls not in ("A_primary", "B_internal") and plat not in ("ibge", "sebrae", "google_autocomplete") and not url:
            missing_provenance_cnt += 1

    max_platform_share = round(max(plat_counts.values()) / total_ev, 4) if total_ev > 0 else 0.0
    dom_penalty = bool(strict_commercial and total_ev >= 20 and max_platform_share > 0.50)

    # 1. Escopo (CRÍTICA)
    scope_align = float(scope.get("scope_alignment_score") if scope.get("scope_alignment_score") is not None else 1.0)
    scope_divergent = bool(scope.get("divergent", False)) or scope_align < 0.60
    dim_escopo = {
        "dimension": "escopo", "label": "Escopo & Aderência de Mercado", "critical": True,
        "score": _clamp100(scope_align * 100.0), "passed": not scope_divergent,
        "formula": "round(scope_alignment_score * 100)",
        "detail": "; ".join(scope.get("reasons") or []) or "Oferta do briefing alinhada ao mercado pesquisado.",
    }

    # 2. Integridade (CRÍTICA)
    bronze_cnt = int(lake.get("bronze_count") or total_ev or 1)
    foreign_removed = int(lake.get("foreign_lang_removed") or 0)
    fallback_ratio = (contextual_fallback_cnt / total_ev) if total_ev > 0 else 1.0
    non_pt_retained = sum(1 for ev in evs if str(_ev_get(ev, "lang", "pt") or "pt").lower() not in ("pt", "en", "es"))
    prov_penalty = (missing_provenance_cnt / max(1, total_ev)) * 70.0
    quar_penalty = (quarantined_in_active / max(1, total_ev)) * 80.0
    integrity_raw = 100.0 - (fallback_ratio * 60.0) - (min(0.5, non_pt_retained / max(1, total_ev)) * 80.0) - prov_penalty - quar_penalty
    if total_ev < 5:
        integrity_raw = min(integrity_raw, 40.0)
    integrity_passed = (
        total_ev >= 5 and fallback_ratio <= 0.50 and non_pt_retained == 0
        and missing_provenance_cnt == 0 and quarantined_in_active == 0
    )
    dim_integridade = {
        "dimension": "integridade", "label": "Integridade, Proveniência & Conformidade Legal", "critical": True,
        "score": _clamp100(integrity_raw), "passed": integrity_passed,
        "formula": "100 - penalties(fallback, unknown_lang, missing_url, quarantined_source)",
        "detail": f"fallback={contextual_fallback_cnt}/{total_ev}, sem_url={missing_provenance_cnt}, quarentena={quarantined_in_active}, foreign_filtered={foreign_removed}/{bronze_cnt}.",
    }

    # 3. Pertinência (CRÍTICA)
    pert_ratio = (buyer_or_voice / total_ev) if total_ev > 0 else 0.0
    n_sources = len(plat_counts)
    adj_penalty = min(25.0, (adjacent_in_active / max(1, total_ev)) * 50.0)
    pert_raw = min(100.0, pert_ratio * 115.0) - adj_penalty
    if excluded_in_active > 0:
        pert_raw = min(pert_raw, 45.0)
    elif dom_penalty:
        pert_raw = min(pert_raw, 49.0)
    elif n_sources < 4 or pert_ratio < 0.85 or adjacent_in_active > 0 or quarantined_in_active > 0:
        pert_raw = min(pert_raw, 95.0)
    pert_passed = (total_ev >= 10) and (pert_ratio >= 0.30) and (excluded_in_active == 0) and (not dom_penalty)
    dim_pertinencia = {
        "dimension": "pertinencia", "label": "Pertinência da Amostra Real vs. Busca", "critical": True,
        "score": _clamp100(pert_raw), "passed": pert_passed,
        "formula": "min(100, pert_ratio*115) - adj_penalty; capped<=45 if excluded>0 or <=49 if platform_share>50%",
        "detail": f"{buyer_or_voice}/{total_ev} sinais além de busca; excluded={excluded_in_active}, adjacent={adjacent_in_active}, max_share={round(max_platform_share*100,1)}%.",
    }

    # 4. Cobertura
    n_classes = len(classes_present)
    cov_raw = min(70.0, (n_sources / 5.0) * 70.0) + min(30.0, (n_classes / 3.0) * 30.0)
    if dom_penalty:
        cov_raw = min(cov_raw, 55.0)
    dim_cobertura = {
        "dimension": "cobertura", "label": "Cobertura Multi-Fonte & Multimétodo", "critical": False,
        "score": _clamp100(cov_raw), "passed": n_sources >= 3 and total_ev >= 10 and not dom_penalty,
        "formula": "min(70, sources/5*70) + min(30, classes/3*30) [cap 55 if dominance>50%]",
        "detail": f"{n_sources} fonte(s), {n_classes} classe(s) A-D ({', '.join(sorted(classes_present))}), max_share={round(max_platform_share*100,1)}%.",
    }

    # 5. Consistência (zero default fabricado)
    if krippendorff_alpha is None:
        cons_score, cons_passed = 0, False
        cons_detail = "Não medido (krippendorff_alpha ausente — zero default fabricado)."
    else:
        alpha = float(krippendorff_alpha)
        cons_score, cons_passed = _clamp100(alpha * 100.0), alpha >= 0.667
        cons_detail = f"alpha={round(alpha, 3)} (limiar exploratório>=0.667; mede consistência entre codificadores)."
    dim_consistencia = {
        "dimension": "consistencia", "label": "Consistência de Codificação", "critical": False,
        "score": cons_score, "passed": cons_passed,
        "formula": "round(krippendorff_alpha * 100) [0 if unmeasured]", "detail": cons_detail,
    }

    # 6. Corroboração (zero fallback sem claims)
    cl_list = list(claims or [])
    eg = evidence_graph or {}
    contra_cnt = int(eg.get("contradicted_claims_count") or 0)
    if cl_list:
        multi_src = sum(1 for c in cl_list if int(_ev_get(c, "n_sources", 0) or 0) >= 2)
        corr_rate = multi_src / len(cl_list)
        rt_factor = float(red_team_survival_rate) if red_team_survival_rate is not None else (0.5 if (has_red_team or contra_cnt > 0) else 0.0)
        corr_score = _clamp100(corr_rate * 80.0 + 20.0 * rt_factor)
        corr_passed = corr_score >= 60
        corr_detail = f"{multi_src}/{len(cl_list)} claims com >=2 fontes; contra_evidencias_grafo={contra_cnt}, red_team={'sim' if has_red_team else 'pendente'}."
    else:
        corr_score, corr_passed = 0, False
        corr_detail = "0 claims estruturados (corroboração não medida)."
    dim_corroboracao = {
        "dimension": "corroboracao", "label": "Corroboração Independente & Contra-Evidências", "critical": False,
        "score": corr_score, "passed": corr_passed,
        "formula": "80*(claims_>=2_sources/claims) + 20*counter_or_red_team [0 if no claims]", "detail": corr_detail,
    }

    # 7. Validade
    chain_ratio = float(eg.get("chain_integrity_ratio") or 0.0)
    orphan_decisions = int(eg.get("orphan_decisions_count") or 0)
    primary_bonus = 20.0 if ("A_primary" in classes_present or "B_internal" in classes_present) else 0.0
    orphan_penalty = 30.0 if orphan_decisions > 0 else 0.0
    val_score = _clamp100(chain_ratio * 80.0 + primary_bonus - orphan_penalty)
    dim_validade = {
        "dimension": "validade", "label": "Validade Inferencial & Cadeia do Grafo", "critical": False,
        "score": val_score, "passed": val_score >= 60 and not scope_divergent and orphan_decisions == 0,
        "formula": "80*chain_integrity_ratio + 20*(A_or_B) - 30*(orphan_decisions>0)",
        "detail": f"Modalidade={modality}; chain_ratio={round(chain_ratio, 3)}; decisoes_orfas={orphan_decisions}.",
    }

    # 8. Aplicabilidade
    exps = list(experiments or [])
    has_testable_exp = any(bool(e.get("hypothesis") and (e.get("metric") or e.get("primary_metric"))) for e in exps if isinstance(e, dict))
    has_mech = bool((briefing or {}).get("unique_mechanism") or (briefing or {}).get("mecanismo"))
    app_score = _clamp100((50.0 if has_testable_exp else 20.0) + (30.0 if has_mech else 0.0) + (20.0 if total_ev >= 10 else 0.0))
    dim_aplicabilidade = {
        "dimension": "aplicabilidade", "label": "Aplicabilidade & Experimentos Testáveis", "critical": False,
        "score": app_score, "passed": has_testable_exp and app_score >= 65,
        "formula": "50*(testable_experiments) + 30*(unique_mechanism) + 20*(evidences>=10)",
        "detail": f"{len(exps)} experimento(s) com hipótese + métrica declarados.",
    }

    dimensions = [dim_escopo, dim_integridade, dim_pertinencia, dim_cobertura, dim_consistencia, dim_corroboracao, dim_validade, dim_aplicabilidade]
    critical_failures = [d for d in dimensions if d["critical"] and not d["passed"]]
    blocking_conditions: List[str] = [f"{d['dimension']}: {d['detail']}" for d in critical_failures]
    if total_ev < 10:
        blocking_conditions.append(f"amostra_insuficiente: {total_ev} < 10 evidências")
    if excluded_in_active > 0:
        blocking_conditions.append(f"contaminacao_excluded: {excluded_in_active} registro(s) excluded na amostra ativa")
    if quarantined_in_active > 0:
        blocking_conditions.append(f"quarentena_legal_ativa: {quarantined_in_active} registro(s) em quarentena na amostra ativa")
    if missing_provenance_cnt > 0:
        blocking_conditions.append(f"sem_proveniencia: {missing_provenance_cnt} evidência(s) sem source_url")
    if orphan_decisions > 0:
        blocking_conditions.append(f"decisoes_orfas: {orphan_decisions} decisão(ões) sem evidência/claim no grafo")
    if dom_penalty:
        blocking_conditions.append(f"dominancia_plataforma: {round(max_platform_share*100,1)}% > 50%")

    raw_weighted = sum(d["score"] for d in dimensions) / len(dimensions)
    quality_alerts: List[str] = []
    if not cons_passed:
        quality_alerts.append(
            f"CONSISTENCIA_REPROVADA: {cons_detail} Secoes dependentes de codificacao qualitativa devem permanecer PARTIAL e o estudo nao pode ser promovido a G2."
        )
    if not has_red_team:
        quality_alerts.append("RED_TEAM_PENDENTE: revisao adversarial obrigatoria antes de promocao decisoria.")

    if blocking_conditions:
        gate_level, overall_score, status_v1 = "G0_BLOCKED", min(49, _clamp100(raw_weighted)), "BLOQUEADO_G0"
        notes = "BLOQUEIO CRÍTICO G0 (não-compensatório): " + "; ".join(blocking_conditions[:4])
    elif "A_primary" in classes_present and cons_score >= 80 and corr_score >= 70 and val_score >= 75:
        gate_level, overall_score, status_v1 = "G3_DECISION_VALIDATED", _clamp100(raw_weighted), "APROVADO_G3"
        notes = "VALIDAÇÃO DECISÓRIA G3: estudo sustenta decisões com evidência Classe A e cadeia íntegra."
    elif modality != "market_scan" and dim_cobertura["score"] >= 65 and cons_passed and cons_score >= 67 and corr_score >= 65 and val_score >= 65:
        gate_level, overall_score, status_v1 = "G2_CORROBORATED", _clamp100(raw_weighted), "APROVADO_G2"
        notes = "ANÁLISE CORROBORADA G2: hipóteses sustentadas por múltiplas fontes independentes."
    else:
        gate_level, overall_score, status_v1 = "G1_EXPLORATORY", min(79, _clamp100(raw_weighted)), "EXPLORATORIO_G1"
        notes = "NÍVEL G1 EXPLORATÓRIO: travas G0 limpas, mas baseado em sinais secundários/digitais — decisões dependem de validação Classe A."
        if quality_alerts:
            notes += " | Alertas: " + " ".join(quality_alerts)

    has_class_a = "A_primary" in classes_present
    has_class_b = "B_internal" in classes_present
    meth_level = "VALIDATED" if (cons_score >= 80 and corr_score >= 70 and val_score >= 75) else ("CORROBORATED" if (cons_passed and corr_passed and val_score >= 65) else "EXPLORATORY")
    three_progressions = {
        "methodological_maturity": {
            "level": meth_level,
            "score": overall_score,
            "alpha": round(float(krippendorff_alpha), 3) if krippendorff_alpha is not None else None,
            "detail": f"alpha={round(float(krippendorff_alpha), 3) if krippendorff_alpha is not None else 'não medido'}; cadeia={round(chain_ratio, 3)}.",
        },
        "market_validation": {
            "level": "CORROBORATED" if (has_class_a and corr_passed) else ("IN_FIELD" if has_class_a else "NOT_STARTED"),
            "has_class_a": has_class_a,
            "detail": "Evidências primárias Classe A presentes." if has_class_a else "Sem entrevistas ou surveys Classe A com compradores reais.",
        },
        "commercial_validation": {
            "level": "VALIDATED" if (has_class_b and any(bool(e.get("outcome") == "validated") for e in exps if isinstance(e, dict))) else ("IN_PILOT" if has_class_b else "NOT_STARTED"),
            "has_class_b": has_class_b,
            "detail": "Dados transacionais/pilotos pagos Classe B presentes." if has_class_b else "Sem pilotos pagos Classe B (CAC, horas reais e margem em aberto).",
        },
    }

    return {
        "gate_version": "PRISMA-2.1-G0G3",
        "gate_level": gate_level,
        "status": status_v1,
        "score": overall_score,
        "modality": modality,
        "formula": "non-compensatory mean(8 dimensions); G0<=49 on any blocking condition; G1<=79",
        "blocking_reasons": blocking_conditions,
        "blocking_conditions": blocking_conditions,
        "quality_alerts": quality_alerts,
        "three_progressions": three_progressions,
        "promotion_rules": _promotion_rules_table(),
        "dimensions": dimensions,
        "checks": [{"rule": d["label"], "passed": d["passed"], "score": d["score"], "detail": d["detail"]} for d in dimensions],
        "notes": notes,
    }
