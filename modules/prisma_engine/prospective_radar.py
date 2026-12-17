"""
PRISMA 2.0 — Radar Prospectivo em 3 Níveis (`prospective_radar.py`).
Conecta sinais de mercado (D01/D03), sinais tecnológicos/regulatórios (D01) e
sinais fracos/horizontes estratégicos (D01/D15) a gatilhos objetivos de re-execução.
"""

from __future__ import annotations

from typing import Any, Dict, List

from .specialists.contracts import evidence_field


def build_prospective_radar(
    *,
    briefing: Dict[str, Any],
    evidences: List[Any],
    domains_i_iii: Dict[str, Any] | None = None,
    domains_iv_v: Dict[str, Any] | None = None,
    lake_summary: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Constrói radar prospectivo em 3 níveis (L1 Mercado, L2 Tech/Regulatório, L3 Estratégico)."""
    d1_dims = ((domains_i_iii or {}).get("domain_i_market") or {}).get("dimensions") or {}
    d01 = d1_dims.get("D01") or {}
    d03 = d1_dims.get("D03") or {}
    d15 = (((domains_iv_v or {}).get("domain_v_growth") or {}).get("dimensions") or {}).get("D15") or {}

    comp_profiles = ((d03.get("five_groups") or {}).get("concorrentes_diretos") or [])
    friction_signals = d03.get("reputation_and_friction_signals") or []
    weak_signals = d01.get("weak_signals") or []
    horizons = d01.get("foresight_horizons") or {}

    # L1 — Mercado & Competitivo
    l1_signals: List[Dict[str, Any]] = []
    for comp in comp_profiles[:5]:
        if not isinstance(comp, dict):
            continue
        l1_signals.append(
            {
                "entity": str(comp.get("name") or "Concorrente"),
                "signal": str(comp.get("headline") or comp.get("url") or "Movimento observado em SERP"),
                "pricing_mentions": comp.get("pricing_mentions") or [],
                "epistemic_level": str(comp.get("epistemic_level") or "E1_observed"),
            }
        )
    for fr in friction_signals[:3]:
        l1_signals.append(
            {
                "entity": "Fricção competitiva observada",
                "signal": str(fr.get("excerpt") or "")[:180],
                "source_url": fr.get("source_url"),
                "epistemic_level": "E1_observed",
            }
        )

    # L2 — Tecnológico & Regulatório
    l2_keywords = ("ia", "automacao", "automação", "lgpd", "conar", "whatsapp", "api", "fiscal", "nota fiscal")
    l2_signals: List[Dict[str, Any]] = []
    for ev in evidences:
        excerpt = str(evidence_field(ev, "excerpt", "") or "")
        low = excerpt.lower()
        if any(k in low for k in l2_keywords):
            l2_signals.append(
                {
                    "code": str(evidence_field(ev, "code", "") or ""),
                    "platform": str(evidence_field(ev, "platform", "") or ""),
                    "excerpt": excerpt[:180],
                    "epistemic_level": "E1_observed",
                }
            )
            if len(l2_signals) >= 5:
                break

    # L3 — Estratégico & Sinais Fracos
    l3_items = [
        {
            "axis": str(ws.get("axis") or "Sinal Fraco"),
            "signal": str(ws.get("signal") or "")[:180],
            "epistemic_level": str(ws.get("epistemic_level") or "E1_observed"),
        }
        for ws in weak_signals[:5]
        if isinstance(ws, dict)
    ]

    city = str(briefing.get("cidade") or briefing.get("regiao") or "mercado alvo")
    triggers = [
        {
            "trigger_id": "RADAR-TRG-01",
            "condition": f"Concorrente direto em {city} alterar preço/garantia ou surgir substituto relevante na SERP.",
            "action": "Re-executar D03 (Inteligência Competitiva) e revisar F_arquitetura_oferta em D14.",
            "epistemic_level": "E4_hypothesis",
        },
        {
            "trigger_id": "RADAR-TRG-02",
            "condition": "Experimento causal em D15 marcado como 'refuted' no Decision Learning Loop.",
            "action": "Propagar revisão no Evidence Graph e reavaliar posicionamento/hipótese em D10–D11.",
            "epistemic_level": "E1_observed",
        },
        {
            "trigger_id": "RADAR-TRG-03",
            "condition": "Mudança regulatória (LGPD/CONAR/tributária) ou quebra de API afetando fluxo operacional.",
            "action": "Re-executar D01 (Regulatório/Tecnológico) e atualizar comunicação autorizada em D14.",
            "epistemic_level": "E4_hypothesis",
        },
    ]

    return {
        "version": "prisma_2.0_prospective_radar",
        "levels": {
            "L1_mercado_competitivo": {
                "title": "Nível 1 — Movimentos de Mercado, Preço & Reputação",
                "signals": l1_signals,
                "count": len(l1_signals),
                "epistemic_level": "E1_observed" if l1_signals else "E5_unknown",
            },
            "L2_tecnologico_regulatorio": {
                "title": "Nível 2 — Tecnologia, Automação, LGPD & Regulação",
                "signals": l2_signals,
                "count": len(l2_signals),
                "epistemic_level": "E1_observed" if l2_signals else "E5_unknown",
            },
            "L3_estrategico_sinais_fracos": {
                "title": "Nível 3 — Sinais Fracos & Antecipação 12/24/36m",
                "weak_signals": l3_items,
                "foresight_horizons": horizons,
                "experiments_monitored": len(d15.get("causal_experiments_plan") or []),
                "epistemic_level": "E4_hypothesis",
            },
        },
        "review_cadence": {
            "L1_cadence": "Quinzenal",
            "L2_cadence": "Mensal",
            "L3_cadence": "Trimestral",
        },
        "alert_triggers": triggers,
        "corpus_footprint": lake_summary or {},
    }
