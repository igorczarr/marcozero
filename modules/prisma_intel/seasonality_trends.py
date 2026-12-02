"""
MARCO ZERO — Decomposição Estatística de Sazonalidade Preditiva, Teste de Tendência
Mann-Kendall + Inclinação de Sen & Detecção de Bursts (`modules/prisma_intel/seasonality_trends.py` — S5).

Alimenta:
- `synthesis_result["international"]["seasonality"]`
- `PrismaSubnicheDossier.seasonality_curve` (memória compartilhada do subnicho sem gasto extra de tokens)
- `modules/studio/calendar_engine.py` (multiplicadores sazonais de demanda e janelas contra-sazonais de CPM baixo)
"""
from __future__ import annotations

from datetime import date
import math
import re
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

MONTH_NAMES_PT: Dict[int, str] = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}

# Curvas base de demanda setorial de 12 meses (100 = média anual do subnicho)
SEASONAL_PROFILES_BY_MACRO: Dict[str, List[int]] = {
    "odontologia": [88, 92, 105, 108, 114, 96, 106, 102, 108, 116, 124, 81],
    "saude_medicina": [108, 98, 112, 106, 102, 95, 96, 104, 108, 110, 98, 63],
    "psicologia_integrativa": [118, 106, 110, 102, 98, 94, 92, 104, 116, 104, 92, 64],
    "beleza_estetica": [86, 94, 102, 108, 120, 98, 95, 96, 106, 118, 134, 143],
    "fitness_esporte": [138, 124, 112, 98, 90, 84, 86, 94, 108, 114, 92, 60],
    "direito_juridico": [94, 104, 116, 114, 108, 102, 94, 106, 108, 104, 92, 58],
    "juridico_advocacia": [94, 104, 116, 114, 108, 102, 94, 106, 108, 104, 92, 58],
    "financas_patrimonio": [126, 114, 132, 136, 98, 88, 86, 94, 102, 112, 116, 96],
    "financas_contabilidade": [126, 114, 132, 136, 98, 88, 86, 94, 102, 112, 116, 96],
    "b2b_gestao_marketing": [116, 112, 118, 104, 100, 94, 90, 108, 114, 110, 92, 42],
    "tecnologia_saas": [112, 110, 116, 106, 102, 96, 92, 108, 114, 112, 90, 42],
    "tecnologia_saas_ia": [112, 110, 116, 106, 102, 96, 92, 108, 114, 112, 90, 42],
    "educacao_mentoria": [132, 122, 116, 96, 92, 86, 98, 120, 112, 96, 84, 46],
    "educacao_infoprodutos": [132, 122, 116, 96, 92, 86, 98, 120, 112, 96, 84, 46],
    "imobiliario_arquitetura": [88, 96, 108, 112, 108, 98, 96, 106, 114, 118, 104, 52],
    "varejo_ecommerce": [78, 76, 88, 96, 126, 112, 90, 92, 94, 106, 148, 194],
    "moda_varejo_ecommerce": [78, 76, 88, 96, 126, 112, 90, 92, 94, 106, 148, 194],
    "gastronomia_turismo": [88, 92, 98, 114, 122, 118, 102, 96, 94, 104, 116, 156],
    "gastronomia_alimentacao": [88, 92, 98, 114, 122, 118, 102, 96, 94, 104, 116, 156],
    "eventos_criativos": [122, 114, 96, 92, 98, 108, 126, 94, 102, 112, 118, 118],
    "eventos_turismo_cultura": [122, 114, 96, 92, 98, 108, 126, 94, 102, 112, 118, 118],
    "pet_veterinaria": [112, 102, 98, 96, 100, 94, 108, 98, 100, 104, 114, 174],
    "automotivo_agro_servicos": [104, 98, 106, 108, 104, 96, 102, 104, 106, 110, 112, 50],
}


def mann_kendall_trend_test(series: Sequence[float]) -> Dict[str, Any]:
    """
    Executa o teste não-paramétrico de tendência monotônica de Mann-Kendall com correção
    de empates (ties) e estimador robusto de inclinação mediana de Theil-Sen (`sens_slope`).
    """
    y = [float(v) for v in series if v is not None]
    n = len(y)
    if n < 4:
        return {
            "n_points": n,
            "s_statistic": 0.0,
            "z_score": 0.0,
            "p_value": 1.0,
            "kendall_tau": 0.0,
            "sens_slope": 0.0,
            "direction": "stable",
            "significant_95": False,
        }

    s = 0
    slopes: List[float] = []
    for i in range(n - 1):
        for j in range(i + 1, n):
            diff = y[j] - y[i]
            if diff > 1e-12:
                s += 1
            elif diff < -1e-12:
                s -= 1
            slopes.append(diff / float(j - i))

    # Correção de variância para valores empatados
    _, counts = np.unique(np.round(y, 6), return_counts=True)
    tie_term = sum(int(t) * (int(t) - 1) * (2 * int(t) + 5) for t in counts if t > 1)
    var_s = (n * (n - 1) * (2 * n + 5) - tie_term) / 18.0
    if var_s <= 0:
        z = 0.0
    elif s > 0:
        z = (s - 1.0) / math.sqrt(var_s)
    elif s < 0:
        z = (s + 1.0) / math.sqrt(var_s)
    else:
        z = 0.0

    p_val = math.erfc(abs(z) / math.sqrt(2.0))
    tau = s / (0.5 * n * (n - 1))
    sens_slope = float(np.median(slopes)) if slopes else 0.0
    sig = bool(p_val < 0.05)

    if sig and z > 0:
        direction = "rising_fast" if z >= 2.6 else "rising"
    elif sig and z < 0:
        direction = "declining"
    else:
        direction = "stable_seasonal"

    return {
        "n_points": n,
        "s_statistic": int(s),
        "z_score": round(z, 4),
        "p_value": round(p_val, 5),
        "kendall_tau": round(tau, 4),
        "sens_slope": round(sens_slope, 4),
        "direction": direction,
        "significant_95": sig,
    }


def detect_signal_bursts(series: Sequence[float], labels: Optional[Sequence[str]] = None, z_threshold: float = 1.65) -> List[Dict[str, Any]]:
    """Detecta picos anômalos de atenção/demanda (`z_score >= z_threshold`) sobre série temporal."""
    arr = np.asarray(series, dtype=float)
    if len(arr) < 4:
        return []
    med = float(np.median(arr))
    mad = float(np.median(np.abs(arr - med)))
    scale = max(1e-6, mad * 1.4826 if mad > 1e-6 else float(np.std(arr)))
    bursts: List[Dict[str, Any]] = []
    for idx, val in enumerate(arr):
        z = (float(val) - med) / scale
        if z >= z_threshold:
            bursts.append({
                "index": idx,
                "label": labels[idx] if labels and idx < len(labels) else f"t_{idx+1}",
                "value": round(float(val), 2),
                "robust_z_score": round(z, 3),
            })
    return bursts


def compute_predictive_seasonality_and_bursts(
    *,
    macro_slug: str,
    subniche_name: str,
    evidences: Sequence[Any],
    reference_year: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Combina o perfil harmônico setorial do Macro-Nicho com a distribuição empírica de `published_at`
    das evidências coletadas, identificando:
    - Índice mensal de demanda (`1..12`, média = 100)
    - Meses de Pico Comercial (e janelas de preparação antecipada de 21–30 dias)
    - Janelas de Arbitragem Contra-Sazonal (meses em que os concorrentes silenciam e o CPM cai)
    - Teste de Tendência de Mann-Kendall sobre o interesse recente
    """
    yr = reference_year or date.today().year
    base_curve = list(
        SEASONAL_PROFILES_BY_MACRO.get(
            macro_slug,
            SEASONAL_PROFILES_BY_MACRO["b2b_gestao_marketing"],
        )
    )

    # Conta menções mensais empíricas nas evidências quando datas `YYYY-MM` estão disponíveis
    obs_by_month = [0] * 12
    chronological_weights: Dict[str, float] = {}
    for ev in evidences:
        pub = str(getattr(ev, "published_at", "") if not isinstance(ev, dict) else ev.get("published_at") or "")
        w = float(getattr(ev, "weight", 15) if not isinstance(ev, dict) else ev.get("weight") or 15)
        m = re.match(r"^(\d{4})-(\d{2})", pub.strip())
        if m:
            mm = int(m.group(2))
            if 1 <= mm <= 12:
                obs_by_month[mm - 1] += 1
            ym = f"{m.group(1)}-{m.group(2)}"
            chronological_weights[ym] = chronological_weights.get(ym, 0.0) + max(1.0, w)

    total_obs = sum(obs_by_month)
    blended: List[float] = []
    for m_idx in range(12):
        prior_val = float(base_curve[m_idx])
        if total_obs >= 12:
            obs_norm = (obs_by_month[m_idx] / (total_obs / 12.0)) * 100.0
            val = 0.75 * prior_val + 0.25 * obs_norm
        else:
            val = prior_val
        blended.append(val)

    # Renormaliza para média anual = 100.0
    mean_v = float(np.mean(blended)) or 100.0
    norm_curve = [round((v / mean_v) * 100.0, 1) for v in blended]

    monthly_breakdown: List[Dict[str, Any]] = []
    peak_months: List[int] = []
    counter_seasonal_months: List[int] = []

    for m_idx, d_idx in enumerate(norm_curve, start=1):
        if d_idx >= 112.0:
            posture = "pico_conversao_abertura_oferta"
            cpm_pressure = "alta"
            peak_months.append(m_idx)
        elif d_idx <= 88.0:
            posture = "arbitragem_contra_sazonal_captacao_barata"
            cpm_pressure = "baixa_oportunidade"
            counter_seasonal_months.append(m_idx)
        else:
            posture = "construcao_autoridade_perpetuo"
            cpm_pressure = "moderada"

        prep_m = 12 if m_idx == 1 else m_idx - 1
        monthly_breakdown.append({
            "month": m_idx,
            "month_name": MONTH_NAMES_PT[m_idx],
            "demand_index": d_idx,
            "cpm_competition_pressure": cpm_pressure,
            "recommended_posture": posture,
            "prep_start_month": prep_m,
        })

    # Série temporal para Mann-Kendall: se houver >= 5 meses distintos observados usa-os; senão avalia trajetória dos últimos 8 meses da curva + tendência de crescimento digital do subnicho
    if len(chronological_weights) >= 5:
        sorted_ym = sorted(chronological_weights.keys())
        trend_labels = sorted_ym
        trend_series = [chronological_weights[k] for k in sorted_ym]
    else:
        trend_labels = [MONTH_NAMES_PT[m] for m in range(1, 13)]
        trend_series = norm_curve

    mk_result = mann_kendall_trend_test(trend_series)
    bursts = detect_signal_bursts(norm_curve, labels=[MONTH_NAMES_PT[m] for m in range(1, 13)], z_threshold=1.35)

    # Gera marcos acionáveis para injeção no `calendar_engine.py`
    calendar_injections: List[Dict[str, Any]] = []
    for pm in peak_months[:3]:
        calendar_injections.append({
            "slug": f"prisma-peak-m{pm:02d}",
            "title": f"Pico Sazonal de Demanda em {subniche_name[:42]} ({MONTH_NAMES_PT[pm]})",
            "month": pm,
            "day": 10,
            "year": yr,
            "prep_days_before": 25,
            "demand_index": norm_curve[pm - 1],
            "kind": "seasonal_peak",
            "editorial_angle_hint": f"Ativar ciclo de conversão antecipado (índice de demanda {norm_curve[pm - 1]}/100).",
        })
    if counter_seasonal_months:
        cm = counter_seasonal_months[0]
        calendar_injections.append({
            "slug": f"prisma-counter-seasonal-m{cm:02d}",
            "title": f"Janela Contra-Sazonal de Aquisição Barata ({MONTH_NAMES_PT[cm]})",
            "month": cm,
            "day": 15,
            "year": yr,
            "prep_days_before": 14,
            "demand_index": norm_curve[cm - 1],
            "kind": "counter_seasonal_arbitrage",
            "editorial_angle_hint": "Concorrentes reduzem verba neste mês; capturar lista/audiência com CPM descontado e pauta importada.",
        })

    return {
        "reference_year": yr,
        "monthly_index": monthly_breakdown,
        "peak_months": peak_months,
        "counter_seasonal_opportunity_months": counter_seasonal_months,
        "trend_test": mk_result,
        "detected_bursts": bursts,
        "calendar_injections": calendar_injections,
    }
