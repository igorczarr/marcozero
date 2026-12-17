"""
MARCO ZERO — Orquestrador de Corpus Vertical em Escala (`corpus_harvester.py`).

Executa coleta massiva em lote sobre fontes Tier 1 (`youtube_deep`, `google_play`,
`reddit_deep`, `secondary_research`) com isolamento de falha por fonte, filtro rigoroso
de idioma (PT-BR para D_digital, PT/EN para C_secondary acadêmico) e persistência
incremental na partição Silver do DuckDB/Parquet (`vertical_id`).
"""
from __future__ import annotations

import logging
import time
from typing import Any, Callable, Dict, List, Optional

from modules.prisma_engine.collectors.app_reviews import GooglePlayReviewsCollector
from modules.prisma_engine.collectors.base import RawSignal
from modules.prisma_engine.collectors.ecommerce_reviews import collect_ecommerce_buyer_signals
from modules.prisma_engine.collectors.gmaps_reviews import collect_gmaps_reviews
from modules.prisma_engine.collectors.query_planner import HarvestQueryPlan
from modules.prisma_engine.collectors.reclame_aqui_deep import collect_reclame_aqui_competitor
from modules.prisma_engine.collectors.reddit_deep import collect_reddit_deep
from modules.prisma_engine.collectors.secondary_research import SecondaryResearchCollector
from modules.prisma_engine.collectors.youtube_deep import extract_youtube_deep_signals
from modules.prisma_engine.lake import PrismaDataLake, clean_bronze_to_silver

logger = logging.getLogger("prisma.corpus_harvester")

_SCALE_10K_PME_APPS = [
    "Omie",
    "Conta Azul",
    "Bling",
    "ClickUp",
    "Trello",
    "Asana",
    "Notion",
    "RD Station",
    "Agendor",
    "Ploomes",
    "Tiny ERP",
    "Granatum",
    "Nibo",
    "WhatsApp Business",
    "Google Sheets",
    "Pipefy",
    "GestãoClick",
    "vhsys",
    "Meu Negócio",
    "PagBank",
    "Mercado Pago",
]


def harvest_vertical_corpus(
    plan: HarvestQueryPlan,
    *,
    target_volume: int = 5000,
    lake: Optional[PrismaDataLake] = None,
    max_youtube_videos_per_query: int = 5,
    max_comments_per_video: int = 120,
    reviews_per_app: int = 250,
    reddit_limit_per_query: int = 60,
    include_secondary: bool = True,
    include_commercial: bool = False,
    scale_10k: bool = False,
    use_cache: bool = True,
    yt_fn: Optional[Callable[..., List[RawSignal]]] = None,
    gplay_collector: Optional[GooglePlayReviewsCollector] = None,
    reddit_fn: Optional[Callable[..., Any]] = None,
    secondary_collector: Optional[SecondaryResearchCollector] = None,
    ra_fn: Optional[Callable[..., List[RawSignal]]] = None,
    ecom_fn: Optional[Callable[..., List[RawSignal]]] = None,
    gmaps_fn: Optional[Callable[..., List[RawSignal]]] = None,
) -> Dict[str, Any]:
    """Coleta e consolida um corpus vertical multi-fonte no Data Lake Silver."""
    t0 = time.perf_counter()
    target_lake = lake or PrismaDataLake()
    digital_signals: List[RawSignal] = []
    secondary_signals: List[RawSignal] = []
    telemetry: Dict[str, Dict[str, Any]] = {}

    # 1. Google Play Reviews (buyer_review · D_digital · altíssimo volume PT-BR)
    t_gp = time.perf_counter()
    gp_col = gplay_collector or GooglePlayReviewsCollector(max_apps_per_query=2, cache_ttl_hours=24)
    if scale_10k:
        gp_pool = list(plan.competitor_queries) + list(_SCALE_10K_PME_APPS) + list(plan.pain_queries[:4])
        gp_queries = list(dict.fromkeys(gp_pool))[:26]
        effective_reviews_per_app = max(reviews_per_app, 800)
    else:
        gp_queries = list(dict.fromkeys(plan.competitor_queries + plan.pain_queries[:2]))[:6]
        effective_reviews_per_app = reviews_per_app
    gp_collected: List[RawSignal] = []
    try:
        gp_res = gp_col.collect(
            gp_queries,
            limit_per_query=effective_reviews_per_app,
            use_cache=use_cache,
        )
        gp_collected = list(gp_res.signals or [])
        digital_signals.extend(gp_collected)
        telemetry["google_play"] = {
            "status": gp_res.status,
            "collected": len(gp_collected),
            "latency_ms": int((time.perf_counter() - t_gp) * 1000),
        }
    except Exception as exc:
        telemetry["google_play"] = {"status": "error", "collected": 0, "error": str(exc)[:160]}

    # 2. YouTube Profundo (spontaneous_voice · D_digital · paginado via youtube_comment_downloader)
    t_yt = time.perf_counter()
    yt_runner = yt_fn or extract_youtube_deep_signals
    yt_collected: List[RawSignal] = []
    yt_errs = 0
    yt_max_q = 8 if scale_10k else 5
    for q in plan.pain_queries[:yt_max_q]:
        if len(digital_signals) >= target_volume:
            break
        try:
            sigs = yt_runner(
                q,
                max_videos=max_youtube_videos_per_query,
                max_comments_per_video=max_comments_per_video,
            )
            yt_collected.extend(sigs or [])
            digital_signals.extend(sigs or [])
        except Exception as exc:
            yt_errs += 1
            logger.debug("[corpus_harvester] youtube falhou em '%s': %s", q, exc)
    telemetry["youtube_deep"] = {
        "status": "ok" if yt_collected else ("error" if yt_errs else "empty"),
        "collected": len(yt_collected),
        "latency_ms": int((time.perf_counter() - t_yt) * 1000),
    }

    # 3. Reddit Profundo BR (PRAW + Serper->Arctic Shift link_id)
    t_rd = time.perf_counter()
    rd_runner = reddit_fn or collect_reddit_deep
    rd_collected: List[RawSignal] = []
    rd_max_q = 5 if scale_10k else 3
    for q in plan.pain_queries[:rd_max_q]:
        if len(digital_signals) >= target_volume:
            break
        try:
            sigs, _ = rd_runner(q, limit=reddit_limit_per_query)
            rd_collected.extend(sigs or [])
            digital_signals.extend(sigs or [])
        except Exception as exc:
            logger.debug("[corpus_harvester] reddit falhou em '%s': %s", q, exc)
    telemetry["reddit_deep"] = {
        "status": "ok" if rd_collected else "partial",
        "collected": len(rd_collected),
        "latency_ms": int((time.perf_counter() - t_rd) * 1000),
    }

    # 4. Pesquisa Secundária Qualificada (Classe C: OpenAlex + IBGE + Sebrae)
    if include_secondary:
        t_sec = time.perf_counter()
        sec_col = secondary_collector or SecondaryResearchCollector(cache_ttl_hours=24)
        sec_queries = list(dict.fromkeys(plan.pain_queries[:2] + [plan.seo_base_term]))[:3]
        try:
            sec_res = sec_col.collect(sec_queries, limit_per_query=10, use_cache=True)
            secondary_signals = list(sec_res.signals or [])
            telemetry["secondary_research"] = {
                "status": sec_res.status,
                "collected": len(secondary_signals),
                "latency_ms": int((time.perf_counter() - t_sec) * 1000),
            }
        except Exception as exc:
            telemetry["secondary_research"] = {"status": "error", "collected": 0, "error": str(exc)[:160]}

    # 5. Fontes Comerciais Tier 2/3 (Reclame Aqui Deep, E-commerce ML/Amazon, Google Maps)
    if include_commercial:
        t_comm = time.perf_counter()
        ra_runner = ra_fn or collect_reclame_aqui_competitor
        ecom_runner = ecom_fn or collect_ecommerce_buyer_signals
        gmaps_runner = gmaps_fn or collect_gmaps_reviews
        comm_collected: List[RawSignal] = []

        for comp in (plan.competitor_queries or [])[:4]:
            try:
                comm_collected.extend(ra_runner(comp, limit=5, vertical_id=plan.vertical_id) or [])
            except Exception as exc:
                logger.debug("[corpus_harvester] reclame_aqui_deep falhou em '%s': %s", comp, exc)

        for eq in (plan.pain_queries[:2] or [plan.seo_base_term]):
            try:
                comm_collected.extend(ecom_runner(eq, limit=6, vertical_id=plan.vertical_id) or [])
            except Exception as exc:
                logger.debug("[corpus_harvester] ecommerce_reviews falhou em '%s': %s", eq, exc)

        for lq in (plan.local_queries[:2] or [plan.seo_base_term]):
            try:
                comm_collected.extend(gmaps_runner(lq, limit=6, vertical_id=plan.vertical_id) or [])
            except Exception as exc:
                logger.debug("[corpus_harvester] gmaps_reviews falhou em '%s': %s", lq, exc)

        digital_signals.extend(comm_collected)
        telemetry["commercial_tier_2_3"] = {
            "status": "ok" if comm_collected else "empty",
            "collected": len(comm_collected),
            "latency_ms": int((time.perf_counter() - t_comm) * 1000),
        }

    # Limpeza Silver separando filtro PT-BR estrito para D_digital vs PT/EN acadêmico para C_secondary
    for sig in digital_signals + secondary_signals:
        if not sig.vertical_id:
            sig.vertical_id = plan.vertical_id

    silver_digital, dig_stats = clean_bronze_to_silver(digital_signals, allowed_langs=("pt",))
    silver_secondary, sec_stats = clean_bronze_to_silver(secondary_signals, allowed_langs=("pt", "en"))

    all_silver = silver_digital + silver_secondary
    if all_silver:
        target_lake._merge_into_niche_silver(plan.vertical_id, all_silver)

    lake_stats = target_lake.query_niche_silver_summary(plan.vertical_id)
    return {
        "vertical_id": plan.vertical_id,
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "telemetry": telemetry,
        "cleaning": {
            "digital_bronze": dig_stats.get("bronze_count", 0),
            "digital_silver_pt": dig_stats.get("silver_count", 0),
            "digital_foreign_removed": dig_stats.get("foreign_lang_removed", 0),
            "secondary_silver": sec_stats.get("silver_count", 0),
        },
        "lake_summary": lake_stats,
    }
