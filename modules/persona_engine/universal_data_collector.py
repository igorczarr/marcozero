"""
MARCO ZERO - Coletor Universal de Evidências de Persona (VoC v3.1 — Blindado & Cacheado).

Fontes suportadas com isolamento de falhas por fonte:
- Amazon Reviews (dores e elogios literais de compradores no nicho)
- YouTube (BR, EN, ES — comentários, vídeos mais vistos, tags e manchetes)
- Reddit (debates e perguntas reais em comunidades)
- X / Twitter (opiniões, queixas e tendências em tempo real)
- Reclame Aqui (objeções e frustrações críticas no Brasil)
- Google Business Reviews (avaliações reais de negócios)
- Google Autocomplete / SEO & Google Trends (intenção de busca)
- Audience Intelligence (interesses, rotina e referências)

Garantias de Engenharia (Fase 0):
1. Falha, bloqueio ou timeout em 1 fonte nunca derruba o Estudo de Persona.
2. Diagnóstico transparente por fonte (`source_diagnostics`) com status, contagem e latência.
3. Cache de Inteligência por Nicho (`NicheIntelligenceCache`) com anonimização LGPD e modos `express` vs `deep`.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

from modules.persona_engine.niche_cache import NicheIntelligenceCache

logger = logging.getLogger("marco_zero.persona.collector")


class UniversalDataCollector:
    def __init__(
        self,
        output_dir: str,
        cache: Optional[NicheIntelligenceCache] = None,
        lazy_init: bool = True,
    ):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.cache = cache or NicheIntelligenceCache()

        # Extratores carregados sob demanda (ou injetáveis em testes)
        self.yt_extractor = None
        self.ra_extractor = None
        self.gmb_extractor = None
        self.autocomplete = None
        self.trends = None
        self.keyword_localizer = None
        self.audience_intel = None
        self.amazon_extractor = None
        self.reddit_extractor = None
        self.x_extractor = None

        if not lazy_init:
            self._init_default_extractors()

    def _safe_instantiate(self, import_path: str, class_name: str) -> Any:
        try:
            module = __import__(import_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            return cls()
        except Exception as exc:
            logger.warning("[UniversalDataCollector] Extrator %s indisponível: %s", class_name, exc)
            return None

    def _init_default_extractors(self) -> None:
        if self.yt_extractor is None:
            self.yt_extractor = self._safe_instantiate(
                "modules.persona_engine.extractors.youtube_massive_extractor",
                "YoutubeMassiveExtractorV3",
            )
        if self.ra_extractor is None:
            self.ra_extractor = self._safe_instantiate(
                "modules.persona_engine.extractors.reclame_aqui_massive_extractor",
                "ReclameAquiMassiveExtractor",
            )
        if self.gmb_extractor is None:
            self.gmb_extractor = self._safe_instantiate(
                "modules.persona_engine.extractors.google_business_extractor",
                "GoogleBusinessExtractor",
            )
        if self.autocomplete is None:
            self.autocomplete = self._safe_instantiate(
                "modules.persona_engine.extractors.google_autocomplete_extractor",
                "GoogleAutocompleteExtractor",
            )
        if self.trends is None:
            self.trends = self._safe_instantiate(
                "modules.persona_engine.extractors.google_autocomplete_extractor",
                "GoogleTrendsExtractor",
            )
        if self.keyword_localizer is None:
            self.keyword_localizer = self._safe_instantiate(
                "modules.persona_engine.extractors.keyword_localizer",
                "KeywordLocalizer",
            )
        if self.audience_intel is None:
            self.audience_intel = self._safe_instantiate(
                "modules.persona_engine.extractors.audience_intelligence_extractor",
                "AudienceIntelligenceExtractor",
            )
        if self.amazon_extractor is None:
            self.amazon_extractor = self._safe_instantiate(
                "modules.persona_engine.extractors.amazon_reviews_extractor",
                "AmazonReviewsExtractor",
            )
        if self.reddit_extractor is None:
            self.reddit_extractor = self._safe_instantiate(
                "modules.persona_engine.extractors.reddit_extractor",
                "RedditExtractor",
            )
        if self.x_extractor is None:
            self.x_extractor = self._safe_instantiate(
                "modules.persona_engine.extractors.x_extractor",
                "XExtractor",
            )

    @staticmethod
    def _run_source(
        diagnostics: Dict[str, Dict[str, Any]],
        source_name: str,
        enabled: bool,
        fn: Callable[[], int],
    ) -> int:
        if not enabled:
            diagnostics[source_name] = {
                "status": "skipped",
                "items_collected": 0,
                "duration_ms": 0,
                "error": None,
            }
            return 0

        t0 = time.perf_counter()
        try:
            count = int(fn() or 0)
            elapsed_ms = int((time.perf_counter() - t0) * 1000)
            diagnostics[source_name] = {
                "status": "ok" if count > 0 else "empty",
                "items_collected": count,
                "duration_ms": elapsed_ms,
                "error": None,
            }
            return count
        except Exception as exc:
            elapsed_ms = int((time.perf_counter() - t0) * 1000)
            logger.warning("[UniversalDataCollector] Fonte '%s' falhou isoladamente: %s", source_name, exc)
            diagnostics[source_name] = {
                "status": "failed",
                "items_collected": 0,
                "duration_ms": elapsed_ms,
                "error": str(exc)[:300],
            }
            return 0

    def _write_study_file(self, study_name: str, master_data: Dict[str, Any]) -> str:
        safe_slug = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in study_name.lower().replace(" ", "_"))
        filename = f"UNIVERSAL_data_{safe_slug or 'estudo'}.json"
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(master_data, fh, ensure_ascii=False, indent=2)
        return filepath

    def collect(self, study_name: str, config: Dict[str, Any]) -> str:
        """
        Coleta V3.1: Multi-plataforma, isolada contra falhas, auditável e com cache de nicho.
        """
        mode = str(config.get("mode", "deep")).lower()
        if mode not in ("express", "deep"):
            mode = "deep"
        use_cache = bool(config.get("use_cache", True))
        force_refresh = bool(config.get("force_refresh", False))
        keywords_pt: List[str] = [k.strip() for k in (config.get("keywords") or []) if str(k).strip()]
        if not keywords_pt:
            keywords_pt = [study_name]

        # 0. Verifica Cache de Inteligência de Nicho (anonimizado LGPD)
        if use_cache and not force_refresh:
            cached_payload = self.cache.get(study_name, keywords_pt, mode=mode)
            if cached_payload:
                logger.info("[UniversalDataCollector] Cache HIT para '%s' (mode=%s)", study_name, mode)
                return self._write_study_file(study_name, cached_payload)

        self._init_default_extractors()

        platforms = config.get("platforms", {}) or {}
        is_express = mode == "express"
        kw_slice = keywords_pt[:2] if is_express else keywords_pt

        diagnostics: Dict[str, Dict[str, Any]] = {}
        master_data: Dict[str, Any] = {
            "metadata": {
                "study_name": study_name,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "version": "3.1",
                "mode": mode,
                "cache_hit": False,
                "keywords_pt": keywords_pt,
            },
            "source_diagnostics": diagnostics,
            "youtube_br": {"comments": [], "most_viewed": [], "most_relevant": [], "top_tags": [], "top_headlines": []},
            "youtube_en": {"comments": [], "most_viewed": [], "most_relevant": [], "top_tags": [], "top_headlines": []},
            "youtube_es": {"comments": [], "most_viewed": [], "most_relevant": [], "top_tags": [], "top_headlines": []},
            "amazon_reviews": [],
            "reddit_comments": [],
            "x_comments": [],
            "reclame_aqui_complaints": [],
            "google_business_reviews": {},
            "audience_intelligence": {},
            "search_intent": {},
            "trends": {},
            "keyword_localization": {},
        }

        # ETAPA 0: Localização de Keywords (PT -> EN, ES) com isolamento
        keywords_en: List[str] = []
        keywords_es: List[str] = []
        if self.keyword_localizer is not None and not is_express:
            try:
                localized = self.keyword_localizer.get_all_search_queries(keywords_pt) or {}
                master_data["keyword_localization"] = localized
                keywords_en = localized.get("en", []) or []
                keywords_es = localized.get("es", []) or []
            except Exception as exc:
                logger.warning("[UniversalDataCollector] KeywordLocalizer falhou (seguindo só em PT): %s", exc)

        # ETAPA 1: YouTube (BR + opcional EN/ES no modo deep)
        yt_enabled = bool(platforms.get("youtube", True)) and self.yt_extractor is not None

        def _collect_yt_br() -> int:
            yt_br = self.yt_extractor.extract_multi(kw_slice, language="pt", market="BR") or {}
            comments = yt_br.get("all_comments", yt_br.get("comments", [])) or []
            master_data["youtube_br"] = {
                "comments": comments,
                "most_viewed": yt_br.get("most_viewed", []),
                "most_relevant": yt_br.get("most_relevant", []),
                "top_tags": yt_br.get("top_tags", []),
                "top_headlines": yt_br.get("top_headlines", []),
            }
            return len(comments)

        self._run_source(diagnostics, "youtube_br", yt_enabled, _collect_yt_br)

        def _collect_yt_en() -> int:
            yt_en = self.yt_extractor.extract_multi(keywords_en, language="en", market="US") or {}
            comments = yt_en.get("all_comments", yt_en.get("comments", [])) or []
            master_data["youtube_en"] = {
                "comments": comments,
                "most_viewed": yt_en.get("most_viewed", []),
                "most_relevant": yt_en.get("most_relevant", []),
                "top_tags": yt_en.get("top_tags", []),
                "top_headlines": yt_en.get("top_headlines", []),
            }
            return len(comments)

        self._run_source(diagnostics, "youtube_en", yt_enabled and bool(keywords_en) and not is_express, _collect_yt_en)

        def _collect_yt_es() -> int:
            yt_es = self.yt_extractor.extract_multi(keywords_es, language="es", market="MX") or {}
            comments = yt_es.get("all_comments", yt_es.get("comments", [])) or []
            master_data["youtube_es"] = {
                "comments": comments,
                "most_viewed": yt_es.get("most_viewed", []),
                "most_relevant": yt_es.get("most_relevant", []),
                "top_tags": yt_es.get("top_tags", []),
                "top_headlines": yt_es.get("top_headlines", []),
            }
            return len(comments)

        self._run_source(diagnostics, "youtube_es", yt_enabled and bool(keywords_es) and not is_express, _collect_yt_es)

        # ETAPA 2: Amazon Reviews (livros e produtos do nicho — ouro de VoC)
        amazon_enabled = bool(platforms.get("amazon", True)) and self.amazon_extractor is not None

        def _collect_amazon() -> int:
            collected: List[Dict[str, Any]] = []
            prod_limit = 2 if is_express else 3
            rev_limit = 6 if is_express else 10
            for kw in kw_slice:
                res = self.amazon_extractor.extract(kw, products_limit=prod_limit, reviews_per_product=rev_limit)
                if isinstance(res, dict):
                    for bucket_key in ("reviews", "objections", "pains", "praises", "all_reviews"):
                        items = res.get(bucket_key)
                        if isinstance(items, list):
                            for it in items:
                                if isinstance(it, dict):
                                    entry = dict(it)
                                    entry.setdefault("keyword", kw)
                                    entry.setdefault("bucket", bucket_key)
                                    collected.append(entry)
                elif isinstance(res, list):
                    collected.extend(it for it in res if isinstance(it, dict))
            master_data["amazon_reviews"] = collected
            return len(collected)

        self._run_source(diagnostics, "amazon_reviews", amazon_enabled, _collect_amazon)

        # ETAPA 3: Reddit (debates orgânicos do nicho)
        reddit_enabled = bool(platforms.get("reddit", True)) and self.reddit_extractor is not None

        def _collect_reddit() -> int:
            target_count = 30 if is_express else 120
            res = self.reddit_extractor.extract(
                niche=study_name,
                keywords=kw_slice,
                target_count=target_count,
            )
            items = res if isinstance(res, list) else (res.get("comments", []) if isinstance(res, dict) else [])
            master_data["reddit_comments"] = [it for it in items if isinstance(it, dict)]
            return len(master_data["reddit_comments"])

        self._run_source(diagnostics, "reddit", reddit_enabled, _collect_reddit)

        # ETAPA 4: X / Twitter (opiniões e queixas em tempo real)
        x_enabled = bool(platforms.get("x", True)) and self.x_extractor is not None

        def _collect_x() -> int:
            target_count = 20 if is_express else 80
            res = self.x_extractor.extract(
                keywords=kw_slice,
                target_count=target_count,
            )
            items = res if isinstance(res, list) else (res.get("comments", []) if isinstance(res, dict) else [])
            master_data["x_comments"] = [it for it in items if isinstance(it, dict)]
            return len(master_data["x_comments"])

        self._run_source(diagnostics, "x", x_enabled, _collect_x)

        # ETAPA 5: Reclame Aqui
        ra_enabled = bool(platforms.get("reclame_aqui", True)) and self.ra_extractor is not None

        def _collect_ra() -> int:
            max_comp = 10 if is_express else 30
            for kw in kw_slice:
                ra_data = self.ra_extractor.extract(kw, max_complaints=max_comp)
                if isinstance(ra_data, dict) and isinstance(ra_data.get("objections"), list):
                    master_data["reclame_aqui_complaints"].extend(ra_data["objections"])
            return len(master_data["reclame_aqui_complaints"])

        self._run_source(diagnostics, "reclame_aqui", ra_enabled, _collect_ra)

        # ETAPA 6: Google Business Reviews
        gmb_enabled = (
            bool(platforms.get("google_business", True))
            and bool(config.get("google_business_name"))
            and self.gmb_extractor is not None
        )

        def _collect_gmb() -> int:
            gmb_input = config.get("google_business_name")
            gmb_data = self.gmb_extractor.extract(gmb_input, max_reviews=25 if is_express else 50) or {}
            master_data["google_business_reviews"] = gmb_data
            return len(gmb_data.get("all_reviews_flat", []) or [])

        self._run_source(diagnostics, "google_business", gmb_enabled, _collect_gmb)

        # ETAPA 7: Audience Intelligence
        ai_enabled = bool(platforms.get("audience_intelligence", True)) and self.audience_intel is not None and not is_express

        def _collect_audience_intel() -> int:
            audience_data = self.audience_intel.extract_all(kw_slice) or {}
            master_data["audience_intelligence"] = audience_data
            return len(audience_data) if isinstance(audience_data, dict) else 0

        self._run_source(diagnostics, "audience_intelligence", ai_enabled, _collect_audience_intel)

        # ETAPA 8: Google Autocomplete (SEO) & Trends
        trends_enabled = bool(platforms.get("trends", True)) and (
            self.autocomplete is not None or self.trends is not None
        )

        def _collect_seo_trends() -> int:
            total_signals = 0
            for kw in kw_slice:
                if self.autocomplete is not None:
                    ac = self.autocomplete.extract(kw)
                    master_data["search_intent"][kw] = ac
                    if isinstance(ac, (list, dict)):
                        total_signals += len(ac)
                if self.trends is not None:
                    tr = self.trends.extract(kw)
                    master_data["trends"][kw] = tr
                    if isinstance(tr, (list, dict)):
                        total_signals += len(tr)
            return total_signals

        self._run_source(diagnostics, "seo_and_trends", trends_enabled, _collect_seo_trends)

        # Consolidação de totais e salvamento em cache (somente se houve coleta real)
        total_items = sum(d.get("items_collected", 0) for d in diagnostics.values())
        sources_ok = [name for name, d in diagnostics.items() if d.get("status") == "ok"]
        sources_failed = [name for name, d in diagnostics.items() if d.get("status") == "failed"]
        master_data["metadata"]["total_items_collected"] = total_items
        master_data["metadata"]["sources_ok"] = sources_ok
        master_data["metadata"]["sources_failed"] = sources_failed

        if use_cache and total_items > 0:
            try:
                cache_key = self.cache.put(study_name, keywords_pt, master_data, mode=mode)
                master_data["metadata"]["cache_key"] = cache_key
            except Exception as exc:
                logger.warning("[UniversalDataCollector] Falha ao gravar cache de nicho: %s", exc)

        filepath = self._write_study_file(study_name, master_data)
        logger.info(
            "[UniversalDataCollector] Estudo '%s' (%s): %s itens coletados | ok=%s | failed=%s",
            study_name,
            mode,
            total_items,
            sources_ok,
            sources_failed,
        )
        return filepath
