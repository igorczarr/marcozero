"""
MARCO ZERO — Orquestrador Principal `MarketIntelEngine` (`modules/prisma_intel/engine.py` — S4).

Unifica:
1. Pré-Estudo Macro + Micro (`PrismaSubnicheDossier`).
2. Descoberta e Teardown Hormozi de **>= 8 concorrentes** + Wayback CDX + persistência relacional.
3. ABSA em 6 aspectos + Sobrevivência de Anúncios (Kaplan-Meier) + Outliers Normalizados (**Swipe Vivo**).
4. Campo de Lacuna (`gap-field`) com **>= 3 White-Spaces bilaterais** + SWOT/ERRC quantificados +
   CEPs ponderados (`frequência × intensidade × gap_score`) + recomendações de oferta para `sales_cycles.py`.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaModelRegistry

from .absa_and_survival import (
    compute_competitor_absa,
    compute_kaplan_meier_ad_survival,
    detect_outliers_and_sync_live_swipe,
)
from .competitors_and_teardowns import discover_and_teardown_competitors
from .gap_field import concise_phrase, compute_demand_supply_gap_field, quantify_swot_and_errc

logger = logging.getLogger("prisma.intel.engine")

MARKET_INTEL_VERSION = "prisma-market-intel-4.0"


class MarketIntelEngine:
    """Motor quantitativo de Inteligência Competitiva, Oceano Azul e Swipe Vivo (S4)."""

    def __init__(self, db: Optional[Session] = None):
        self.db = db

    def analyze(
        self,
        *,
        tenant_id: int,
        subniche_resolution: Dict[str, Any],
        pre_study: Dict[str, Any],
        briefing: Dict[str, Any],
        evidences: Sequence[Any],
        persona_v2: Dict[str, Any],
        enable_live_wayback: bool = False,
    ) -> Dict[str, Any]:
        sub_name = str(subniche_resolution.get("subniche_name") or briefing.get("study_name") or "Mercado").strip()
        mech = str(briefing.get("unique_mechanism") or "Método Proprietário").strip()

        # 1. Descoberta e Teardown de >= 8 concorrentes completos
        competitors = discover_and_teardown_competitors(
            self.db,
            tenant_id=tenant_id,
            subniche_name=sub_name,
            pre_study=pre_study,
            briefing=briefing,
            evidences=evidences,
            enable_live_wayback=enable_live_wayback,
        )

        # 2. ABSA nos 6 aspectos comerciais (evidência + prior do Subnicho)
        absa = compute_competitor_absa(
            evidences,
            prior_matrix=pre_study.get("absa_pain_matrix"),
        )

        # 3. Curva Kaplan-Meier de sobrevivência de anúncios & Outliers Normalizados -> Swipe Vivo
        ad_survival = compute_kaplan_meier_ad_survival(competitors)
        outliers = detect_outliers_and_sync_live_swipe(
            self.db,
            tenant_id=tenant_id,
            subniche_name=sub_name,
            evidences=evidences,
            competitors=competitors,
        )

        # 4. Gap-Field Demanda × Oferta -> >= 3 White-Spaces com evidência bilateral
        gap_res = compute_demand_supply_gap_field(
            subniche_name=sub_name,
            briefing=briefing,
            pre_study=pre_study,
            evidences=evidences,
            persona_v2=persona_v2,
            competitors=competitors,
            absa=absa,
        )
        white_spaces = gap_res["white_spaces"]

        # 5. SWOT & ERRC+ Quantificados
        swot_errc = quantify_swot_and_errc(
            subniche_name=sub_name,
            briefing=briefing,
            pre_study=pre_study,
            absa=absa,
            white_spaces=white_spaces,
            competitors=competitors,
        )

        # 6. CEPs Ponderados (`frequência × intensidade × gap_score`) combinando Subnicho + White-Spaces
        weighted_ceps = self._build_weighted_ceps(
            sub_name=sub_name,
            brand_name=str(briefing.get("owner_name") or briefing.get("study_name") or "nossa marca"),
            pre_study=pre_study,
            white_spaces=white_spaces,
            persona_v2=persona_v2,
        )

        # 7. Recomendações de Oferta (Bônus, Garantia e Ancoragem) para `sales_cycles.py` & `Meu Negócio`
        offer_recommendations = self._build_offer_recommendations(
            sub_name=sub_name,
            mech=mech,
            pre_study=pre_study,
            absa=absa,
            white_spaces=white_spaces,
        )

        # 8. Projeta opções de posicionamento v1 (`fase_s.positioning_options`) diretamente dos White-Spaces descobertos!
        positioning_options_v1 = self._build_white_space_positioning_options(
            sub_name=sub_name,
            mech=mech,
            white_spaces=white_spaces,
        )

        market_v2 = {
            "model_version": MARKET_INTEL_VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "taxonomy": subniche_resolution,
            "pre_study_status": pre_study.get("status", "seeded_prior"),
            "competitors_count": len(competitors),
            "competitors": competitors,
            "absa": absa,
            "ad_survival": ad_survival,
            "outliers": outliers,
            "gap_field": {
                "hhi_concentration": gap_res["hhi_concentration"],
                "market_concentration_label": gap_res["market_concentration_label"],
                "red_ocean_excesses": gap_res["red_ocean_excesses"],
            },
            "white_spaces": white_spaces,
            "sophistication_stage": gap_res["sophistication_stage"],
            "swot": swot_errc["swot"],
            "errc": swot_errc["errc"],
            "category_entry_points": weighted_ceps,
            "offer_recommendations": offer_recommendations,
        }

        if self.db is not None:
            try:
                self.db.add(
                    PrismaModelRegistry(
                        name="market_gap_field_intel",
                        version=MARKET_INTEL_VERSION,
                        niche=sub_name[:120],
                        metrics_json={
                            "competitors_count": len(competitors),
                            "white_spaces_count": len(white_spaces),
                            "top_gap_score": white_spaces[0]["gap_score"] if white_spaces else 0.0,
                            "sophistication_stage": gap_res["sophistication_stage"],
                            "hhi": gap_res["hhi_concentration"],
                        },
                        artifact_path="modules/prisma_intel/engine.py",
                        is_active=True,
                    )
                )
                self.db.flush()
            except Exception:
                pass

        return {
            "market": market_v2,
            "v1_fase_s_enrichment": {
                "positioning_options": positioning_options_v1,
                "errc_matrix": swot_errc["errc"],
                "category_entry_points": weighted_ceps,
                "opportunity_cards": [
                    {
                        "title": ws["title"][:120],
                        "description": ws["blue_ocean_angle"],
                        "score": int(round(ws["gap_score"] * 100)),
                        "action": f"Atacar {ws['code']} com prova bilateral ({', '.join(ws['bilateral_proof']['demand_evidence_codes'][:2])}).",
                        "cited_evidences": ws["bilateral_proof"]["demand_evidence_codes"][:3],
                    }
                    for ws in white_spaces[:3]
                ],
            },
        }

    @staticmethod
    def _build_weighted_ceps(
        *,
        sub_name: str,
        brand_name: str,
        pre_study: Dict[str, Any],
        white_spaces: Sequence[Dict[str, Any]],
        persona_v2: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        ceps: List[Dict[str, Any]] = []
        seen: set[str] = set()

        # Primeiro entram os CEPs derivados diretamente dos White-Spaces de maior `gap_score`!
        for ws in white_spaces[:4]:
            label = f"Quando o cliente busca: {ws['title'][:150]}"
            key = label.lower()[:60]
            if key in seen:
                continue
            seen.add(key)
            w = round(min(0.99, 0.55 * float(ws["gap_score"]) + 0.45 * float(ws["demand_density"])), 3)
            ceps.append({
                "code": f"CEP-{len(ceps) + 1:02d}",
                "cep": label,
                "trigger": ws["bilateral_proof"]["demand_side"],
                "mental_availability": f"Associar {brand_name} imediatamente ao Oceano Azul {ws['code']}",
                "weight": w,
                "gap_score": ws["gap_score"],
                "white_space_code": ws["code"],
            })

        # Complementa com os CEPs canônicos do Pré-Estudo do Subnicho
        for raw_c in (pre_study.get("canonical_ceps") or []):
            if not isinstance(raw_c, dict) or not raw_c.get("cep"):
                continue
            key = str(raw_c["cep"]).lower()[:60]
            if key in seen:
                continue
            seen.add(key)
            base_w = round(float(raw_c.get("weight") or 0.72), 3)
            ceps.append({
                "code": f"CEP-{len(ceps) + 1:02d}",
                "cep": str(raw_c["cep"]),
                "trigger": str(raw_c.get("trigger") or raw_c["cep"]),
                "mental_availability": f"Ser lembrado primeiro em {sub_name}",
                "weight": base_w,
                "gap_score": round(base_w * 0.85, 3),
                "white_space_code": None,
            })

        ceps.sort(key=lambda c: float(c.get("weight") or 0.5), reverse=True)
        for i, c in enumerate(ceps[:8], start=1):
            c["code"] = f"CEP-{i:02d}"
        return ceps[:8]

    @staticmethod
    def _build_offer_recommendations(
        *,
        sub_name: str,
        mech: str,
        pre_study: Dict[str, Any],
        absa: Dict[str, Dict[str, Any]],
        white_spaces: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        bg = pre_study.get("common_bonuses_guarantees") or {}
        macro_ctx = pre_study.get("macro_context") or {}
        top_pain_aspect = max(
            absa.items(),
            key=lambda kv: float(kv[1].get("net_dissatisfaction") or 0.0),
        )[0] if absa else "confianca"

        bonus_by_aspect = {
            "suporte": f"Canal prioritário de acompanhamento nos primeiros 30 dias do '{mech}'",
            "confianca": f"Diagnóstico/Simulação prévia documentada antes da etapa principal de '{mech}'",
            "prazo": "Mapa de Quick-Win de 7 dias para destravar o primeiro resultado tangível",
            "resultado": "Checklist auditável de marcos de evolução etapa por etapa",
            "preco": "Calculadora de custo invisível da inação vs. retorno da solução",
            "bonus_entregaveis": f"Kit de implementação prática exclusivo para {sub_name}",
        }

        bonuses_list = [
            bonus_by_aspect.get(top_pain_aspect, f"Diagnóstico inicial de {mech}"),
            *(bg.get("common_bonuses") or [])[:2],
        ]
        return {
            "recommended_sales_cycle": macro_ctx.get("default_sales_cycle", "consultivo"),
            "typical_price_bands": pre_study.get("typical_price_bands") or [],
            "high_leverage_bonuses": bonuses_list,
            "recommended_bonuses": bonuses_list,
            "recommended_guarantee": (bg.get("ethical_guarantees") or ["Garantia clara de processo e entregáveis contratados"])[0],
            "regulatory_guardrail": macro_ctx.get("regulatory_body", "CDC / CONAR"),
            "primary_white_space_hook": white_spaces[0]["blue_ocean_angle"] if white_spaces else "",
        }

    @staticmethod
    def _build_white_space_positioning_options(
        *,
        sub_name: str,
        mech: str,
        white_spaces: Sequence[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        options: List[Dict[str, Any]] = []
        labels = [
            "Opção A · Oceano Azul Primário (Maior Lacuna Demanda × Oferta)",
            "Opção B · Contraste Anti-Oceano Vermelho",
            "Opção C · Domínio de Implementação & Segurança",
        ]
        short_mech = concise_phrase(mech, 70, "Mecanismo Proprietário")
        for idx, ws in enumerate(white_spaces[:3]):
            d_codes = ws["bilateral_proof"]["demand_evidence_codes"]
            s_codes = ws["bilateral_proof"]["supply_evidence_codes"]
            cited = list(dict.fromkeys(d_codes + s_codes))[:4]
            options.append({
                "name": f"{labels[idx]} — {concise_phrase(ws['title'], 58)}",
                "thesis": ws["blue_ocean_angle"],
                "trade_offs": f"Recusar clientes que buscam atalhos amadores do Oceano Vermelho em {sub_name}.",
                "right_to_win": f"{short_mech} ({ws['code']} · Gap Score {round(ws['gap_score'] * 100)}%)",
                "attractiveness": round(min(9.9, 7.8 + ws["gap_score"] * 2.0), 1),
                "cited_evidences": cited,
                "white_space_code": ws["code"],
            })
        return options
