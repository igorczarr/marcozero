"""
MARCO ZERO — Orquestrador `InternationalRadarEngine` (`modules/prisma_intel/international_engine.py` — S5).

Combina:
1. Arbitragem Internacional Multilíngue (`EN`/`ES`/`ASIA`) + Defasagem de Difusão + Tropicalização Regulatória.
2. Sazonalidade Preditiva de 12 Meses + Teste de Tendência de Mann-Kendall + Janelas Contra-Sazonais.
3. Registro auditável no `PrismaModelRegistry`.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional, Sequence

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaModelRegistry

from .international_arbitrage import generate_international_opportunity_briefs
from .seasonality_trends import compute_predictive_seasonality_and_bursts

INTERNATIONAL_RADAR_VERSION = "prisma-intl-radar-5.0"


class InternationalRadarEngine:
    """Motor S5 de Radar Internacional, Difusão Temporal e Sazonalidade Preditiva."""

    def __init__(self, db: Optional[Session] = None):
        self.db = db

    def analyze(
        self,
        *,
        subniche_resolution: Dict[str, Any],
        pre_study: Dict[str, Any],
        briefing: Dict[str, Any],
        market_v2: Dict[str, Any],
        evidences: Sequence[Any],
    ) -> Dict[str, Any]:
        macro_slug = str(
            subniche_resolution.get("macro_slug")
            or pre_study.get("macro_slug")
            or briefing.get("macro_niche_slug")
            or "b2b_gestao_marketing"
        ).strip()
        sub_name = str(
            subniche_resolution.get("subniche_name")
            or pre_study.get("subniche_name")
            or briefing.get("study_name")
            or "Mercado Especializado"
        ).strip()

        arb = generate_international_opportunity_briefs(
            macro_slug=macro_slug,
            subniche_name=sub_name,
            pre_study=pre_study,
            briefing=briefing,
            market_v2=market_v2,
            evidences=evidences,
        )
        seasonality = compute_predictive_seasonality_and_bursts(
            macro_slug=macro_slug,
            subniche_name=sub_name,
            evidences=evidences,
        )

        payload = {
            "model_version": INTERNATIONAL_RADAR_VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "macro_slug": macro_slug,
            "subniche_name": sub_name,
            "briefs_count": len(arb["briefs"]),
            "briefs": arb["briefs"],
            "diffusion_summary": arb["diffusion_summary"],
            "multilingual_signals_count": arb["multilingual_signals_count"],
            "multilingual_highlights": arb["multilingual_highlights"],
            "seasonality": seasonality,
        }

        if self.db is not None:
            try:
                self.db.add(
                    PrismaModelRegistry(
                        name="international_arbitrage_and_seasonality",
                        version=INTERNATIONAL_RADAR_VERSION,
                        niche=sub_name[:120],
                        metrics_json={
                            "briefs_count": len(arb["briefs"]),
                            "avg_lag_months": arb["diffusion_summary"]["average_brazil_lag_months"],
                            "top_arbitrage_score": arb["diffusion_summary"]["top_arbitrage_score"],
                            "mann_kendall_direction": seasonality["trend_test"]["direction"],
                            "peak_months": seasonality["peak_months"],
                        },
                        artifact_path="modules/prisma_intel/international_engine.py",
                        is_active=True,
                    )
                )
                self.db.flush()
            except Exception:
                pass

        return payload
