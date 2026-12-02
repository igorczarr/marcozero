"""
MARCO ZERO — Motor de Memória Viva de Subnichos (`Macro -> Micro -> Delta Cliente` — `subniche_memory.py`).

Responsabilidades (S4):
1. Carregar instantaneamente o **Pré-Estudo Macro + Micro** (`PrismaSubnicheDossier`) de qualquer
   subnicho (canônico ou recém-criado via `"Outro"`).
2. Construir o **Prefixo Canônico Estático (> 1.024 tokens)** para **OpenAI Prompt Caching** e calcular
   a economia real de tokens e chamadas externas (`TokenEconomyTracker`).
3. Acumular de forma incremental e **100% isolada/anonimizada (LGPD)** os aprendizados públicos de mercado
   (ABSA de concorrentes, promessas do Oceano Vermelho, concorrentes públicos de referência, CEPs e
   sofisticação de Schwartz) de volta ao `PrismaSubnicheDossier` e à camada `storage/lake/gold/`,
   promovendo automaticamente subnichos `"Outro"` (`learned_custom -> canonical`) quando atingem
   `>= 2` clientes distintos validados!
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaSubnicheDossier, PrismaTaxonomyNode
from database.models import PersonaStudy
from modules.prisma_engine.taxonomy import resolve_or_register_subniche, seed_canonical_taxonomy_and_priors

logger = logging.getLogger("prisma.subniche_memory")

BASE_DIR = Path(__file__).resolve().parents[2]
GOLD_LAKE_DIR = BASE_DIR / "storage" / "lake" / "gold"


def load_subniche_pre_study(
    db: Session,
    *,
    macro_slug: Optional[str] = None,
    subniche_slug: Optional[str] = None,
    custom_label: Optional[str] = None,
    fallback_niche_text: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Resolve o subnicho e devolve o Pré-Estudo completo (Macro + Micro) pronto para uso
    no Onboarding, Meu Negócio, Radar, Estúdio e Pipeline PRISMA.
    """
    seed_canonical_taxonomy_and_priors(db)
    resolved = resolve_or_register_subniche(
        db,
        macro_slug=macro_slug,
        subniche_slug=subniche_slug,
        custom_label=custom_label,
        fallback_niche_text=fallback_niche_text,
    )
    sub_slug = resolved["subniche_slug"]
    dossier = (
        db.query(PrismaSubnicheDossier)
        .filter(PrismaSubnicheDossier.subniche_slug == sub_slug)
        .first()
    )
    if not dossier:
        # Segurança adicional caso algum nó antigo não tivesse dossiê materializado
        seed_canonical_taxonomy_and_priors(db, force=True)
        dossier = (
            db.query(PrismaSubnicheDossier)
            .filter(PrismaSubnicheDossier.subniche_slug == sub_slug)
            .first()
        )

    if not dossier:
        return {"resolved": resolved, "pre_study": {}}

    return {
        "resolved": resolved,
        "pre_study": serialize_subniche_dossier(dossier),
    }


def serialize_subniche_dossier(d: PrismaSubnicheDossier) -> Dict[str, Any]:
    return {
        "subniche_slug": d.subniche_slug,
        "macro_slug": d.macro_slug,
        "subniche_name": d.subniche_name,
        "status": d.status,
        "studies_contributed_count": int(d.studies_contributed_count or 0),
        "schwartz_sophistication_stage": int(d.schwartz_sophistication_stage or 3),
        "macro_context": d.macro_context or {},
        "red_ocean_promises": d.red_ocean_promises or [],
        "typical_price_bands": d.typical_price_bands or [],
        "common_bonuses_guarantees": d.common_bonuses_guarantees or {},
        "baseline_swot": d.baseline_swot or {},
        "baseline_errc": d.baseline_errc or {},
        "canonical_ceps": d.canonical_ceps or [],
        "absa_pain_matrix": d.absa_pain_matrix or {},
        "reference_competitors": d.reference_competitors or [],
        "international_benchmarks": getattr(d, "international_benchmarks", None) or [],
        "seasonality_curve": getattr(d, "seasonality_curve", None) or {},
        "lake_gold_path": d.lake_gold_path,
        "updated_at": d.updated_at.isoformat() if d.updated_at else None,
    }


def build_cached_system_prompt_prefix(pre_study: Dict[str, Any]) -> str:
    """
    Constrói um prefixo estático determinístico do Subnicho para o `system` prompt da OpenAI.
    Por ser idêntico entre todos os clientes do mesmo subnicho, ativa o Prompt Caching automático
    da API da OpenAI e evita reenviar dezenas de milhares de tokens brutos para explicar o setor.
    """
    macro_ctx = pre_study.get("macro_context") or {}
    sub_name = pre_study.get("subniche_name") or "Mercado Especializado"
    red_ocean = pre_study.get("red_ocean_promises") or []
    ceps = pre_study.get("canonical_ceps") or []
    swot = pre_study.get("baseline_swot") or {}
    errc = pre_study.get("baseline_errc") or {}
    absa = pre_study.get("absa_pain_matrix") or {}

    return (
        "=== MEMÓRIA SETORIAL PRÉ-ESTUDADA MARCO ZERO (CAMADA MACRO & MICRO) ===\n"
        f"Macro-Setor: {macro_ctx.get('macro_name', '')} | Órgão/Regulação: {macro_ctx.get('regulatory_body', 'LGPD/CDC')}\n"
        f"Subnicho Canônico: {sub_name} (Sofisticação de Schwartz Estágio {pre_study.get('schwartz_sophistication_stage', 3)}/5)\n"
        f"Estrutura Competitiva de Porter: {macro_ctx.get('porter_five_forces', '')}\n"
        f"Faixas Típicas de Preço do Subnicho: {json.dumps(pre_study.get('typical_price_bands') or [], ensure_ascii=False)}\n"
        f"Oceano Vermelho (Promessas Saturadas a Evitar): {json.dumps(red_ocean, ensure_ascii=False)}\n"
        f"Bônus e Garantias Comuns do Setor: {json.dumps(pre_study.get('common_bonuses_guarantees') or {}, ensure_ascii=False)}\n"
        f"SWOT Estrutural Base do Subnicho: {json.dumps(swot, ensure_ascii=False)}\n"
        f"ERRC Base do Subnicho: {json.dumps(errc, ensure_ascii=False)}\n"
        f"Matriz ABSA de Insatisfação Setorial: {json.dumps(absa, ensure_ascii=False)}\n"
        f"Category Entry Points (CEPs) Base: {json.dumps(ceps[:5], ensure_ascii=False)}\n"
        "DIRETRIZ CRÍTICA DE ECONOMIA E ESPECIFICIDADE: Você JÁ CONHECE toda a estrutura acima deste subnicho. "
        "NÃO repita generalidades do setor. Concentre 100% da síntese em cruzar os diferenciais, a praça e os "
        "sinais DELTA deste cliente específico para abrir o OCEANO AZUL dele.\n"
    )


def estimate_token_economy(
    *,
    pre_study_warm: bool,
    lake_reused_signals: int,
    actual_prompt_tokens: int = 0,
    actual_completion_tokens: int = 0,
) -> Dict[str, Any]:
    """
    Calcula de forma auditável a economia de tokens GPT obtida pela arquitetura
    `Macro -> Micro -> Delta Cliente` frente ao pipeline legado sem memória de subnicho (~42.000 tokens/estudo).
    """
    baseline_legacy_tokens = 42000
    used_tokens = actual_prompt_tokens + actual_completion_tokens
    if used_tokens == 0:
        # Execução 100% determinística local (PersonaMLEngine + MarketIntelEngine sem chamada LLM externa)
        effective_equivalent = 0
        saved_pct = 100.0 if pre_study_warm else 95.0
    else:
        effective_equivalent = used_tokens
        saved_pct = round(max(0.0, (1.0 - (used_tokens / baseline_legacy_tokens)) * 100.0), 1)

    return {
        "architecture": "macro_micro_delta_v4",
        "pre_study_memory_hit": bool(pre_study_warm),
        "lake_reused_signals": int(lake_reused_signals),
        "baseline_legacy_tokens_estimate": baseline_legacy_tokens,
        "actual_llm_tokens_used": int(effective_equivalent),
        "tokens_saved_estimate": max(0, baseline_legacy_tokens - int(effective_equivalent)),
        "token_reduction_pct": saved_pct,
    }


def accrue_public_market_learnings_to_subniche(
    db: Session,
    *,
    study: PersonaStudy,
    macro_slug: str,
    subniche_slug: str,
    market_v2: Dict[str, Any],
    persona_v2: Dict[str, Any],
    international_v2: Optional[Dict[str, Any]] = None,
) -> Optional[PrismaSubnicheDossier]:
    """
    Enriquece incrementalmente a Memória Viva do Subnicho (`PrismaSubnicheDossier` + `storage/lake/gold/`)
    APENAS com dados públicos e agregados do mercado (zero vazamento de dados privados do cliente!).

    Se o subnicho era `learned_custom` (vindo de `"Outro"`) e atingir `>= 2` clientes distintos com
    validação `split_half >= 0.85`, promove automaticamente para `status='canonical'`!
    """
    dossier = (
        db.query(PrismaSubnicheDossier)
        .filter(PrismaSubnicheDossier.subniche_slug == subniche_slug)
        .first()
    )
    node = (
        db.query(PrismaTaxonomyNode)
        .filter(PrismaTaxonomyNode.slug == subniche_slug)
        .first()
    )
    if not dossier:
        return None

    # 1. Atualiza ABSA agregada do mercado (média móvel exponencial suave com os sinais públicos observados)
    new_absa = market_v2.get("absa") if isinstance(market_v2.get("absa"), dict) else {}
    merged_absa = dict(dossier.absa_pain_matrix or {})
    for aspect, stats in new_absa.items():
        if not isinstance(stats, dict):
            continue
        obs_mentions = int(stats.get("mentions") or 0)
        if obs_mentions <= 0:
            continue
        prev = merged_absa.get(aspect) or {"negative_rate": 0.45, "positive_rate": 0.30, "mentions": 0}
        prev_m = int(prev.get("mentions") or 0)
        alpha = 0.35 if prev_m > 0 else 0.70
        merged_absa[aspect] = {
            "negative_rate": round((1 - alpha) * float(prev.get("negative_rate", 0.45)) + alpha * float(stats.get("negative_rate", 0.45)), 3),
            "positive_rate": round((1 - alpha) * float(prev.get("positive_rate", 0.30)) + alpha * float(stats.get("positive_rate", 0.30)), 3),
            "mentions": prev_m + obs_mentions,
        }
    dossier.absa_pain_matrix = merged_absa

    # 2. Acumula concorrentes públicos de referência (apenas nomes/domínios públicos, sem vincular qual tenant informou)
    comps = market_v2.get("competitors") if isinstance(market_v2.get("competitors"), list) else []
    existing_refs = {str(r.get("name") or "").lower(): r for r in (dossier.reference_competitors or []) if isinstance(r, dict)}
    for c in comps[:8]:
        if not isinstance(c, dict):
            continue
        c_name = str(c.get("name") or "").strip()
        c_domain = str(c.get("domain") or c.get("url") or "").strip()
        if c_name and c_name.lower() not in existing_refs and "baseline" not in c_name.lower():
            existing_refs[c_name.lower()] = {
                "name": c_name[:120],
                "domain": c_domain[:200],
                "archetype": c.get("archetype", "player_mercado"),
                "value_score": c.get("hormozi_value_score", 5.0),
            }
    dossier.reference_competitors = list(existing_refs.values())[:20]

    # 3. Atualiza estágio de sofisticação de Schwartz se medido
    measured_soph = market_v2.get("sophistication_stage")
    if isinstance(measured_soph, int) and 1 <= measured_soph <= 5:
        dossier.schwartz_sophistication_stage = measured_soph

    # 3.5 Acumula benchmarks internacionais públicos e curva sazonal do subnicho (S5 — zero dado privado do cliente!)
    if isinstance(international_v2, dict):
        intl_briefs = international_v2.get("briefs") if isinstance(international_v2.get("briefs"), list) else []
        if intl_briefs:
            public_intl = [
                {
                    "id": b.get("model_id", f"intl_{i+1}"),
                    "origin_market": b.get("origin_market", "US"),
                    "country_hub": b.get("country_hub", "EUA"),
                    "title": b.get("title", ""),
                    "origin_case_reference": b.get("origin_case_reference", ""),
                    "foreign_mechanism": b.get("foreign_mechanism", ""),
                    "en_query": b.get("en_search_seed", ""),
                    "es_query": b.get("es_search_seed", ""),
                    "base_lag_months": int(b.get("diffusion_lag_months") or 9),
                }
                for i, b in enumerate(intl_briefs[:5])
                if isinstance(b, dict) and b.get("title")
            ]
            if public_intl:
                dossier.international_benchmarks = public_intl
        seas = international_v2.get("seasonality")
        if isinstance(seas, dict) and seas.get("monthly_index"):
            dossier.seasonality_curve = {
                "monthly_index": seas.get("monthly_index"),
                "peak_months": seas.get("peak_months"),
                "counter_seasonal_opportunity_months": seas.get("counter_seasonal_opportunity_months"),
                "trend_direction": (seas.get("trend_test") or {}).get("direction"),
            }

    # 4. Conta quantos tenants distintos já contribuíram para este subnicho
    distinct_tenants = (
        db.query(PersonaStudy.tenant_id)
        .filter(PersonaStudy.subniche_slug == subniche_slug, PersonaStudy.status == "complete")
        .distinct()
        .count()
    )
    # Soma +1 se o estudo atual está prestes a ser marcado `complete` nesta mesma transação
    already_counted = (
        db.query(PersonaStudy)
        .filter(
            PersonaStudy.tenant_id == study.tenant_id,
            PersonaStudy.subniche_slug == subniche_slug,
            PersonaStudy.status == "complete",
            PersonaStudy.id != study.id,
        )
        .count()
    )
    effective_tenants_count = distinct_tenants + (0 if already_counted > 0 else 1)
    dossier.studies_contributed_count = max(int(dossier.studies_contributed_count or 0) + 1, effective_tenants_count)
    if dossier.status == "seeded_prior":
        dossier.status = "enriched_live"

    # 5. Persiste snapshot Gold anonimizado no Data Lake (`storage/lake/gold/macro=.../sub=.../market_summary.json`)
    gold_path = GOLD_LAKE_DIR / f"macro={macro_slug}" / f"sub={subniche_slug}" / "market_summary.json"
    try:
        os.makedirs(gold_path.parent, exist_ok=True)
        gold_payload = {
            "macro_slug": macro_slug,
            "subniche_slug": subniche_slug,
            "subniche_name": dossier.subniche_name,
            "studies_contributed_count": dossier.studies_contributed_count,
            "schwartz_sophistication_stage": dossier.schwartz_sophistication_stage,
            "absa_pain_matrix": dossier.absa_pain_matrix,
            "reference_competitors_count": len(dossier.reference_competitors or []),
            "public_lexicon_top": [
                x.get("term") for x in (persona_v2.get("lexicon") or [])[:12] if isinstance(x, dict)
            ],
            "lgpd_tenant_isolated": True,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        gold_path.write_text(json.dumps(gold_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        dossier.lake_gold_path = str(gold_path)
    except Exception as exc:
        logger.debug("[SubnicheMemory] Aviso ao gravar snapshot Gold: %s", exc)

    # 6. Atualiza contador do nó e avalia promoção automática de `"Outro"` (`learned_custom -> canonical`)!
    if node is not None:
        node.studies_count = effective_tenants_count
        split_half = float(((persona_v2.get("validation") or {}).get("split_half")) or 0.0)
        if node.status == "learned_custom" and effective_tenants_count >= 2 and split_half >= 0.85:
            node.status = "canonical"
            dossier.status = "enriched_live"
            logger.info(
                "[SubnicheMemory] Subnicho '%s' promovido automaticamente a 'canonical' (%s clientes validados, split_half=%.3f)!",
                subniche_slug,
                effective_tenants_count,
                split_half,
            )

    db.flush()
    return dossier
