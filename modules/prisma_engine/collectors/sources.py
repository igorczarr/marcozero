"""
MARCO ZERO — Os 9 Coletores Unificados de Sinais Públicos do Motor PRISMA v3 (`sources.py`).

Corrige B4 integrando ao caminho principal do PRISMA:
1. `google_autocomplete` (Google Suggest oficial)
2. `youtube` (YouTube Data API v3 via `YoutubeMassiveExtractorV3` + status `skipped` quando sem chave)
3. `reclame_aqui` (Reclamações verificadas em `reclameaqui.com.br` via Serper / extrator legado)
4. `reddit` (Comentários reais via Pullpush API pública + fallback Serper `site:reddit.com`)
5. `amazon` (Avaliações e objeções em `amazon.com.br` via Serper / DDGS)
6. `google_business` (Google Meu Negócio / Places API + avaliações públicas do estabelecimento/setor)
7. `x` (Discussões públicas indexadas em `x.com` / `twitter.com` — zero contas burner)
8. `instagram` (Perfis/posts públicos de concorrentes com `ApifyQuotaController` + busca indexada pública)
9. `tiktok` (Vídeos/discussões públicas de concorrentes com `ApifyQuotaController` + busca indexada pública)
"""
from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import requests

from modules.persona_engine.extractors.google_autocomplete_extractor import GoogleAutocompleteExtractor
from modules.persona_engine.extractors.reclame_aqui_massive_extractor import ReclameAquiMassiveExtractor
from modules.persona_engine.extractors.youtube_massive_extractor import YoutubeMassiveExtractorV3

from .apify_budget import ApifyQuotaController
from .base import Collector, CollectorResult, RawSignal, hash_author, infer_evidence_type

logger = logging.getLogger("prisma.collectors.sources")


def is_strict_commercial_mode() -> bool:
    """
    Governança P0.1: Em modo comercial estrito (padrão de produção), desativa
    endpoints não-oficiais sem licença comercial (Pullpush / DDGS scraping).
    Use `COLLECTOR_COMPLIANCE_MODE=research_permissive` apenas em ambientes de pesquisa/teste.
    """
    mode = os.getenv("COLLECTOR_COMPLIANCE_MODE", "strict_commercial").strip().lower()
    return mode not in {"research_permissive", "permissive", "off", "false", "0"}


DATA_GOVERNANCE_MATRIX: Dict[str, Dict[str, Any]] = {
    "google_autocomplete": {"tier": 1, "commercial_safe": True, "cost_model": "free_public_rate_limited"},
    "youtube": {"tier": 1, "commercial_safe": True, "cost_model": "official_api_search_plus_public_pagination"},
    "google_business": {"tier": 1, "commercial_safe": True, "cost_model": "serper_places_per_query"},
    "reclame_aqui": {"tier": 1, "commercial_safe": True, "cost_model": "serper_public_index"},
    "amazon": {"tier": 1, "commercial_safe": True, "cost_model": "serper_public_index"},
    "x": {"tier": 1, "commercial_safe": True, "cost_model": "serper_public_index_no_burner"},
    "reddit": {"tier": 2, "commercial_safe": True, "cost_model": "praw_or_arctic_shift_link_id"},
    "instagram": {"tier": 2, "commercial_safe": True, "cost_model": "serper_public_or_capped_apify_competitors"},
    "tiktok": {"tier": 2, "commercial_safe": True, "cost_model": "serper_public_index_only"},
}

EXTENDED_GOVERNANCE_MATRIX: Dict[str, Dict[str, Any]] = {
    **DATA_GOVERNANCE_MATRIX,
    "google_play": {"tier": 1, "commercial_safe": True, "cost_model": "free_public_store_reviews"},
    "secondary_research": {"tier": 1, "commercial_safe": True, "cost_model": "free_openalex_ibge_api"},
}

_FIRST_PARTY_PLATFORMS = {
    "interview",
    "focus_group",
    "survey",
    "conjoint",
    "maxdiff",
    "primary_field",
    "crm",
    "sales_tx",
    "support_ticket",
    "analytics_internal",
    "internal_data",
}


def _perm(
    *,
    legal_status: str,
    collect: bool,
    commercial_use: bool,
    report_inclusion: bool,
    model_training: bool,
    legal_note: str,
) -> Dict[str, Any]:
    return {
        "legal_status": legal_status,
        "collect": collect,
        "commercial_use": commercial_use,
        "report_inclusion": report_inclusion,
        "model_training": model_training,
        "legal_note": legal_note,
    }


SOURCE_PERMISSION_REGISTRY: Dict[str, Dict[str, Any]] = {
    "google_autocomplete": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Sinais públicos agregados de sugestão de busca; uso analítico sem PII.",
    ),
    "youtube": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Metadados via YouTube Data API v3 e comentários públicos anonimizados (LGPD).",
    ),
    "google_business": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Avaliações públicas indexadas via Serper Places/Maps com anonimização de autor.",
    ),
    "reclame_aqui": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Reclamações públicas indexadas com remoção estrita de PII.",
    ),
    "amazon": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Avaliações públicas indexadas com citação de URL.",
    ),
    "x": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Postagens públicas indexadas via Serper sem contas burner.",
    ),
    "instagram": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Perfis públicos/ativos autorizados sem burla de autenticação.",
    ),
    "tiktok": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Metadados públicos indexados sem scraping autenticado.",
    ),
    "google_play": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Reviews públicas da loja para análise editorial; Developer Reply API é restrita a apps próprios.",
    ),
    "secondary_research": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Bases científicas e estatísticas abertas (OpenAlex, Crossref, IBGE, Sebrae).",
    ),
    "openalex": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Metadados bibliográficos abertos CC0 via OpenAlex API.",
    ),
    "ibge": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Dados públicos oficiais IBGE SIDRA/Agregados.",
    ),
    "sebrae": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Relatórios públicos institucionais Sebrae com citação obrigatória.",
    ),
    "competitor_web": _perm(
        legal_status="approved",
        collect=True,
        commercial_use=True,
        report_inclusion=True,
        model_training=False,
        legal_note="Páginas institucionais e tabelas públicas de preços/planos coletadas respeitando robots.txt.",
    ),
    "reddit": _perm(
        legal_status="quarantined_legal",
        collect=False,
        commercial_use=False,
        report_inclusion=False,
        model_training=False,
        legal_note="Termos Reddit (jul/2026) exigem autorização/acordo comercial para produtos monetizados e proíbem uso em IA sem licença.",
    ),
    "meta_insights": _perm(
        legal_status="developer_only",
        collect=False,
        commercial_use=False,
        report_inclusion=False,
        model_training=False,
        legal_note="Meta Insights API opera exclusivamente sobre ativos e contas autorizadas pelo titular.",
    ),
    "google_ads_insights": _perm(
        legal_status="developer_only",
        collect=False,
        commercial_use=False,
        report_inclusion=False,
        model_training=False,
        legal_note="Google Ads Insights condicionado a permissões de conta e escopos aprovados da API.",
    ),
    "google_trends": _perm(
        legal_status="alpha_restricted",
        collect=False,
        commercial_use=False,
        report_inclusion=False,
        model_training=False,
        legal_note="Google Trends API oficial em programa alpha de acesso antecipado; requer solicitação formal.",
    ),
}


def is_source_allowed_for_report(
    platform: str,
    *,
    strict_commercial: Optional[bool] = None,
) -> Tuple[bool, str]:
    """Valida se a fonte possui permissão legal de inclusão em relatórios comerciais."""
    plat = (platform or "").strip().lower()
    if plat in _FIRST_PARTY_PLATFORMS:
        return True, "first_party_authorized"

    strict = is_strict_commercial_mode() if strict_commercial is None else bool(strict_commercial)
    entry = SOURCE_PERMISSION_REGISTRY.get(plat)
    if entry is None:
        return (False, "unregistered_source_policy") if strict else (True, "research_permissive_unregistered")

    legal_status = str(entry.get("legal_status") or "unknown")
    if entry.get("report_inclusion") and legal_status == "approved":
        return True, "approved"
    if not strict and legal_status == "quarantined_legal":
        return True, "research_permissive_override"
    return False, f"{legal_status}: {entry.get('legal_note', 'Sem autorização comercial')}"


def _serper_search(
    query: str,
    *,
    num: int = 8,
    endpoint: str = "search",
    timeout: int = 10,
) -> List[Dict[str, Any]]:
    """Consulta a API oficial Google Serper (`SERPER_API_KEY`) quando configurada."""
    api_key = os.getenv("SERPER_API_KEY", "").strip()
    if not api_key:
        return []
    url = f"https://google.serper.dev/{endpoint}"
    resp = requests.post(
        url,
        headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
        json={"q": query, "gl": "br", "hl": "pt-br", "num": max(1, min(num, 20))},
        timeout=timeout,
    )
    if resp.status_code != 200:
        return []
    payload = resp.json() or {}
    if endpoint == "places":
        return list(payload.get("places") or [])
    return list(payload.get("organic") or [])


def _ddgs_fallback(query: str, max_results: int = 6) -> List[Dict[str, str]]:
    """Fallback público via `ddgs` (bloqueado automaticamente em `COLLECTOR_COMPLIANCE_MODE=strict_commercial`)."""
    if is_strict_commercial_mode():
        return []
    try:
        from ddgs import DDGS

        with DDGS() as ddgs:
            rows = list(ddgs.text(query, max_results=max_results))
            return [
                {
                    "title": str(r.get("title") or "").strip(),
                    "snippet": str(r.get("body") or "").strip(),
                    "link": str(r.get("href") or "").strip(),
                }
                for r in rows
            ]
    except Exception:
        return []


class GoogleAutocompleteCollector(Collector):
    source = "google_autocomplete"
    territory = "demanda"

    def __init__(self, extractor: Optional[GoogleAutocompleteExtractor] = None, **kwargs: Any):
        super().__init__(**kwargs)
        self.extractor = extractor or GoogleAutocompleteExtractor()

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        suggests = self.extractor.extract(query) or {}
        signals: List[RawSignal] = []
        for cat, items in suggests.items():
            for item in (items or [])[:6]:
                txt = str(item or "").strip()
                if len(txt) < 5:
                    continue
                ev_type = "desejo" if cat in ("questions", "prepositions") else "criterio"
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url="https://suggestqueries.google.com",
                        source_title=f"Google Suggest ({cat})",
                        query=query,
                        text=f'Como as pessoas buscam ativamente: "{txt}"',
                        engagement=25,
                        evidence_type=ev_type,
                        context=f"Busca espontânea no Google associada a '{query}' ({cat})",
                    )
                )
                if len(signals) >= limit:
                    return signals, None
        return signals, None


class YoutubeCollector(Collector):
    source = "youtube"
    territory = "voz_consumidor"

    def __init__(self, extractor: Optional[YoutubeMassiveExtractorV3] = None, **kwargs: Any):
        super().__init__(**kwargs)
        self.extractor = extractor or YoutubeMassiveExtractorV3()

    def collect(
        self,
        queries: List[str],
        *,
        limit_per_query: int = 10,
        use_cache: bool = True,
        context: Optional[Dict[str, Any]] = None,
    ) -> CollectorResult:
        if not self.extractor.youtube:
            return CollectorResult(
                source=self.source,
                status="skipped",
                queries_attempted=0,
                queries_succeeded=0,
                coverage=0.0,
                latency_ms=0,
                degradation_reason="youtube_api_key_missing",
                error="YOUTUBE_API_KEY ausente; coletor YouTube ignorado.",
            )
        return super().collect(
            queries,
            limit_per_query=limit_per_query,
            use_cache=use_cache,
            context=context,
        )

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        is_mocked = (
            "extract" in getattr(self.extractor, "__dict__", {})
            or self.extractor.youtube is True
        )
        if not is_mocked:
            from .youtube_deep import extract_youtube_deep_signals

            deep_sigs = extract_youtube_deep_signals(
                query,
                max_videos=4 if limit >= 20 else 3,
                max_comments_per_video=max(20, limit // 2),
                extractor=self.extractor,
            )
            if deep_sigs:
                return deep_sigs[:limit], None

        signals: List[RawSignal] = []
        yt_res = self.extractor.extract(
            query,
            max_videos_per_order=2,
            max_comments_per_video=max(5, limit // 2),
        )
        comments = yt_res.get("comments") or yt_res.get("all_comments") or []
        for c in comments:
            txt = str(c.get("text") or "").strip()
            if len(txt) < 20:
                continue
            vid = c.get("video_id") or ""
            vtitle = c.get("source_video_title") or f"Vídeo sobre {query}"
            signals.append(
                RawSignal(
                    platform=self.source,
                    territory=self.territory,
                    source_url=f"https://www.youtube.com/watch?v={vid}" if vid else "https://www.youtube.com",
                    source_title=vtitle,
                    query=query,
                    text=txt[:450],
                    author_hash=hash_author(c.get("author")),
                    published_at=str(c.get("published_at") or "")[:10] or None,
                    engagement=int(c.get("like_count") or 0),
                    evidence_type=infer_evidence_type(txt, default="linguagem"),
                    context=f"Comentário de espectador em '{vtitle[:70]}'",
                )
            )
            if len(signals) >= limit:
                break
        return signals, None


_RA_BLOCKED_PREFIXES = (
    "blog.reclameaqui.com.br",
    "manual.reclameaqui.com.br",
    "institucional.reclameaqui.com.br",
    "ajuda.reclameaqui.com.br",
)
_RA_BLOCKED_PATHS = ("/login", "/cadastro", "/entrar", "/cadastre-se")
_GB_NOISE_DOMAINS = (
    "google.com/goto",
    "youtube.com",
    "youtu.be",
    "tiktok.com",
    "facebook.com/watch",
    "instagram.com/reel",
)


_RA_UNRELATED_SLUGS = (
    "unicesumar",
    "anhanguera",
    "estacio",
    "nubank",
    "itau",
    "bradesco",
    "santander",
    "banco-pan",
    "correios",
    "enel",
    "sabesp",
    "claro",
    "vivo",
    "serasa",
    "crescendo-na-fe",
)


def _is_valid_reclame_aqui_url(link: str, query: str = "") -> bool:
    low = (link or "").strip().lower()
    if "reclameaqui.com.br" not in low:
        return False
    if any(pref in low for pref in _RA_BLOCKED_PREFIXES):
        return False
    if any(path in low for path in _RA_BLOCKED_PATHS):
        return False
    q_low = (query or "").strip().lower()
    for bad_slug in _RA_UNRELATED_SLUGS:
        if bad_slug in low and bad_slug.replace("-", " ") not in q_low and bad_slug not in q_low:
            return False
    return True


def _is_valid_google_business_url(link: str) -> bool:
    low = (link or "").strip().lower()
    if not low:
        return True
    return not any(bad in low for bad in _GB_NOISE_DOMAINS)


class ReclameAquiCollector(Collector):
    source = "reclame_aqui"
    territory = "experiencias"

    def __init__(self, extractor: Optional[ReclameAquiMassiveExtractor] = None, **kwargs: Any):
        super().__init__(**kwargs)
        self.extractor = extractor or ReclameAquiMassiveExtractor()

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        signals: List[RawSignal] = []
        is_patched_extractor = "extract" in getattr(self.extractor, "__dict__", {})

        # Camada 1: Coleta aprofundada via ReclameAquiDeep + validação estrita de escopo/URL
        if not is_patched_extractor:
            from .reclame_aqui_deep import collect_reclame_aqui_competitor

            deep_ra = collect_reclame_aqui_competitor(
                query,
                limit=limit,
                serper_fn=_serper_search,
                enrich_pages="PYTEST_CURRENT_TEST" not in os.environ,
            )
            signals.extend(s for s in deep_ra if _is_valid_reclame_aqui_url(s.source_url, query))
            if signals:
                return signals[:limit], None

        # Camada 2: Extrator DDGS legado / mockado
        ra_res = self.extractor.extract(query, max_complaints=limit) or {}
        for obj in ra_res.get("objections") or []:
            txt = str(obj.get("text") or "").strip()
            if len(txt) >= 25:
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=str(obj.get("url") or "https://www.reclameaqui.com.br"),
                        source_title=str(obj.get("source") or "Reclame Aqui"),
                        query=query,
                        text=txt[:450],
                        engagement=35,
                        evidence_type="objecao",
                        context="Reclamação pública de consumidor no Reclame Aqui",
                    )
                )
        deg = None if signals else "reclame_aqui_zero_public_matches"
        return signals[:limit], deg


class RedditCollector(Collector):
    source = "reddit"
    territory = "voz_consumidor"

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        from .reddit_deep import collect_reddit_deep

        deep_sigs, _ = collect_reddit_deep(query, limit=limit)
        if deep_sigs:
            return deep_sigs[:limit], None

        signals: List[RawSignal] = []

        # Camada 1: Pullpush API (desativada em modo comercial estrito — Reddit exige licença comercial)
        if not is_strict_commercial_mode():
            try:
                resp = requests.get(
                    "https://api.pullpush.io/reddit/search/comment/",
                    params={"q": query, "size": min(25, max(limit, 8)), "sort": "desc"},
                    headers={"User-Agent": "MarcoZeroResearch/3.0"},
                    timeout=10,
                )
                if resp.status_code == 200:
                    for item in (resp.json().get("data") or []):
                        body = str(item.get("body") or "").strip()
                        if not body or body in ("[deleted]", "[removed]") or len(body) < 25:
                            continue
                        sub = item.get("subreddit") or "reddit"
                        permalink = item.get("permalink") or f"/r/{sub}"
                        created_utc = item.get("created_utc")
                        pub_str = (
                            datetime.fromtimestamp(int(created_utc), tz=timezone.utc).strftime("%Y-%m")
                            if created_utc
                            else None
                        )
                        signals.append(
                            RawSignal(
                                platform=self.source,
                                territory=self.territory,
                                source_url=f"https://www.reddit.com{permalink}",
                                source_title=f"r/{sub} · discussão sobre {query}",
                                query=query,
                                text=body[:480],
                                author_hash=hash_author(item.get("author")),
                                published_at=pub_str,
                                engagement=max(5, int(item.get("score") or 0) + 10),
                                evidence_type=infer_evidence_type(body, default="dor"),
                                context=f"Relato espontâneo na comunidade r/{sub}",
                            )
                        )
                        if len(signals) >= limit:
                            return signals, None
            except Exception as exc:
                logger.debug("[RedditCollector] Pullpush falhou em '%s': %s", query, exc)

        # Camada 2: Fallback Serper em `site:reddit.com`
        for r in _serper_search(f"site:reddit.com {query}", num=limit):
            link = str(r.get("link") or "")
            snippet = str(r.get("snippet") or "")
            title = str(r.get("title") or "")
            if "reddit.com" in link.lower() and len(snippet) >= 25:
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=link,
                        source_title=title[:160],
                        query=query,
                        text=f"{title}: {snippet}"[:450],
                        engagement=20,
                        evidence_type=infer_evidence_type(snippet, default="dor"),
                        context="Tópico público no Reddit",
                    )
                )
        deg = None if signals else "reddit_no_matches_for_query"
        return signals[:limit], deg


class AmazonCollector(Collector):
    source = "amazon"
    territory = "voz_consumidor"

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        from .ecommerce_reviews import collect_ecommerce_buyer_signals

        signals = collect_ecommerce_buyer_signals(query, limit=limit, serper_fn=_serper_search)
        if signals:
            return signals[:limit], None

        search_q = f"site:amazon.com.br {query} avaliações OR livro OR opiniões"
        rows = _serper_search(search_q, num=limit)
        if not rows:
            rows = _ddgs_fallback(f"amazon.com.br {query} avaliação", max_results=limit)

        for r in rows:
            link = str(r.get("link") or "").strip()
            title = str(r.get("title") or "").strip()
            snippet = str(r.get("snippet") or "").strip()
            if "amazon.com" in link.lower() and len(snippet) >= 20:
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=link,
                        source_title=title[:160] or "Amazon Brasil",
                        query=query,
                        text=f"{title} — {snippet}"[:450],
                        engagement=22,
                        evidence_type=infer_evidence_type(snippet, default="criterio"),
                        context="Avaliação / demanda de produto ou obra na Amazon Brasil",
                    )
                )
        deg = None if signals else "amazon_public_index_sparse"
        return signals[:limit], deg


class GoogleBusinessCollector(Collector):
    source = "google_business"
    territory = "experiencias"

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        signals: List[RawSignal] = []
        ctx = context or {}
        biz_name = str(ctx.get("google_business_name") or "").strip()
        effective_q = biz_name if biz_name else query

        if os.getenv("SERPER_API_KEY") and "PYTEST_CURRENT_TEST" not in os.environ:
            from .gmaps_reviews import collect_gmaps_reviews

            gmaps_sigs = collect_gmaps_reviews(
                effective_q,
                location=str(ctx.get("location") or ""),
                limit=limit,
            )
            if gmaps_sigs:
                return gmaps_sigs[:limit], None

        places = _serper_search(effective_q, num=min(limit, 8), endpoint="places")
        for pl in places:
            pname = str(pl.get("title") or "").strip()
            rating = pl.get("rating")
            rcount = pl.get("ratingCount") or 0
            cat = str(pl.get("category") or "")
            addr = str(pl.get("address") or "")
            if pname and rating is not None:
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=str(pl.get("website") or "https://www.google.com/maps"),
                        source_title=f"Google Meu Negócio · {pname}",
                        query=effective_q,
                        text=(
                            f"Estabelecimento '{pname}' ({cat}) avaliado com nota {rating}/5 "
                            f"em {rcount} avaliações públicas ({addr})."
                        )[:420],
                        engagement=min(50, max(10, int(rcount) // 5 if isinstance(rcount, int) else 15)),
                        evidence_type="criterio",
                        context="Benchmark público de reputação no Google Maps / Meu Negócio",
                    )
                )

        rev_rows = _serper_search(f'"{effective_q}" avaliações OR atendimento OR reclamação', num=max(4, limit // 2))
        for r in rev_rows:
            snippet = str(r.get("snippet") or "").strip()
            title = str(r.get("title") or "").strip()
            link = str(r.get("link") or "").strip()
            if len(snippet) >= 25 and _is_valid_google_business_url(link):
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=link or "https://www.google.com/maps",
                        source_title=title[:160] or "Avaliação Pública Local",
                        query=effective_q,
                        text=f"{title}: {snippet}"[:440],
                        engagement=20,
                        evidence_type=infer_evidence_type(snippet, default="criterio"),
                        context="Menção pública sobre atendimento e experiência do cliente",
                        signal_class="buyer_review",
                    )
                )
        deg = None if signals else "google_business_no_local_matches"
        return signals[:limit], deg


class XPublicCollector(Collector):
    source = "x"
    territory = "voz_consumidor"

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        signals: List[RawSignal] = []
        rows = _serper_search(f"(site:x.com OR site:twitter.com) {query}", num=limit)
        if not rows:
            rows = _ddgs_fallback(f"x.com {query}", max_results=limit)

        for r in rows:
            link = str(r.get("link") or "").strip()
            title = str(r.get("title") or "").strip()
            snippet = str(r.get("snippet") or "").strip()
            if any(d in link.lower() for d in ("x.com", "twitter.com")) and len(snippet) >= 20:
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=link,
                        source_title=title[:150] or "Publicação no X",
                        query=query,
                        text=snippet[:420],
                        engagement=18,
                        evidence_type=infer_evidence_type(snippet, default="linguagem"),
                        context="Publicação pública indexada no X (Twitter)",
                    )
                )
        deg = None if signals else "x_public_index_sparse"
        return signals[:limit], deg


class InstagramPublicCollector(Collector):
    source = "instagram"
    territory = "concorrencia"

    def __init__(self, quota_controller: Optional[ApifyQuotaController] = None, **kwargs: Any):
        super().__init__(**kwargs)
        self.quota = quota_controller or ApifyQuotaController()

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        ctx = context or {}
        is_competitor = bool(ctx.get("is_competitor") or query.startswith("@") or "instagram.com/" in query)
        run_live_apify = bool(ctx.get("allow_live_apify", False))
        study_id = ctx.get("study_id")

        deg_reason: Optional[str] = None
        signals: List[RawSignal] = []

        if run_live_apify and is_competitor:
            alloc = self.quota.request_allocation(
                source=self.source,
                target=query,
                study_id=study_id,
                estimated_cost_usd=0.06,
                is_competitor=True,
            )
            if alloc.granted:
                try:
                    from apify_client import ApifyClient

                    handle = query.replace("@", "").split("instagram.com/")[-1].strip("/ ")
                    client = ApifyClient(self.quota.apify_token)
                    run = client.actor("apify/instagram-scraper").call(
                        run_input={
                            "directUrls": [f"https://www.instagram.com/{handle}/"],
                            "resultsType": "posts",
                            "resultsLimit": min(5, limit),
                        },
                        timeout_secs=35,
                    )
                    dataset_id = (run or {}).get("defaultDatasetId")
                    if dataset_id:
                        for item in client.dataset(dataset_id).iterate_items():
                            cap = str(item.get("caption") or "").strip()
                            url = str(item.get("url") or f"https://www.instagram.com/{handle}/")
                            likes = int(item.get("likesCount") or 0)
                            if len(cap) >= 20:
                                signals.append(
                                    RawSignal(
                                        platform=self.source,
                                        territory=self.territory,
                                        source_url=url,
                                        source_title=f"Post público Instagram (@{handle})",
                                        query=query,
                                        text=cap[:450],
                                        engagement=min(100, max(15, likes // 20)),
                                        evidence_type=infer_evidence_type(cap, default="oferta"),
                                        context="Conteúdo público de concorrente no Instagram (Apify Free Quota)",
                                    )
                                )
                            if len(signals) >= limit:
                                return signals, None
                except Exception as exc:
                    deg_reason = f"apify_instagram_fallback:{type(exc).__name__}"
            else:
                deg_reason = alloc.reason

        clean_q = query.replace("@", "")
        rows = _serper_search(f"site:instagram.com {clean_q}", num=limit)
        if not rows:
            rows = _ddgs_fallback(f"instagram.com {clean_q}", max_results=limit)

        for r in rows:
            link = str(r.get("link") or "").strip()
            title = str(r.get("title") or "").strip()
            snippet = str(r.get("snippet") or "").strip()
            if "instagram.com" in link.lower() and len(snippet) >= 20:
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=link,
                        source_title=title[:150] or "Instagram Público",
                        query=query,
                        text=f"{title} — {snippet}"[:440],
                        engagement=20,
                        evidence_type=infer_evidence_type(snippet, default="oferta"),
                        context="Conteúdo/discussão pública indexada no Instagram",
                    )
                )
        if not signals and not deg_reason:
            deg_reason = "instagram_public_index_sparse"
        return signals[:limit], deg_reason


class TikTokPublicCollector(Collector):
    source = "tiktok"
    territory = "concorrencia"

    def __init__(self, quota_controller: Optional[ApifyQuotaController] = None, **kwargs: Any):
        super().__init__(**kwargs)
        self.quota = quota_controller or ApifyQuotaController()

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        ctx = context or {}
        is_competitor = bool(ctx.get("is_competitor") or query.startswith("@") or "tiktok.com/" in query)
        run_live_apify = bool(ctx.get("allow_live_apify", False))
        ctx.get("study_id")

        deg_reason: Optional[str] = None
        signals: List[RawSignal] = []

        # P0.1: TikTok opera exclusivamente via índice público autorizado (sem Research API não-comercial
        # e sem debitar cota Apify desnecessariamente).
        if run_live_apify and is_competitor:
            deg_reason = "tiktok_public_index_only_commercial_policy"

        clean_q = query.replace("@", "")
        rows = _serper_search(f"site:tiktok.com {clean_q}", num=limit)
        if not rows:
            rows = _ddgs_fallback(f"tiktok.com {clean_q}", max_results=limit)

        for r in rows:
            link = str(r.get("link") or "").strip()
            title = str(r.get("title") or "").strip()
            snippet = str(r.get("snippet") or "").strip()
            if "tiktok.com" in link.lower() and len(snippet) >= 20:
                signals.append(
                    RawSignal(
                        platform=self.source,
                        territory=self.territory,
                        source_url=link,
                        source_title=title[:150] or "TikTok Público",
                        query=query,
                        text=f"{title} — {snippet}"[:440],
                        engagement=20,
                        evidence_type=infer_evidence_type(snippet, default="linguagem"),
                        context="Vídeo/discussão pública indexada no TikTok",
                    )
                )
        if not signals and not deg_reason:
            deg_reason = "tiktok_public_index_sparse"
        return signals[:limit], deg_reason


def build_default_collectors(
    *,
    quota_controller: Optional[ApifyQuotaController] = None,
    yt_extractor: Optional[YoutubeMassiveExtractorV3] = None,
    ra_extractor: Optional[ReclameAquiMassiveExtractor] = None,
    autocomplete_extractor: Optional[GoogleAutocompleteExtractor] = None,
    cache_ttl_hours: int = 24,
) -> Dict[str, Collector]:
    """Instancia o catálogo completo das fontes públicas + secundárias do PRISMA 2.0."""
    from .app_reviews import GooglePlayReviewsCollector
    from .secondary_research import SecondaryResearchCollector

    qc = quota_controller or ApifyQuotaController()
    return {
        "google_autocomplete": GoogleAutocompleteCollector(extractor=autocomplete_extractor, cache_ttl_hours=cache_ttl_hours),
        "youtube": YoutubeCollector(extractor=yt_extractor, cache_ttl_hours=cache_ttl_hours),
        "google_play": GooglePlayReviewsCollector(cache_ttl_hours=cache_ttl_hours),
        "reclame_aqui": ReclameAquiCollector(extractor=ra_extractor, cache_ttl_hours=cache_ttl_hours),
        "reddit": RedditCollector(cache_ttl_hours=cache_ttl_hours),
        "amazon": AmazonCollector(cache_ttl_hours=cache_ttl_hours),
        "google_business": GoogleBusinessCollector(cache_ttl_hours=cache_ttl_hours),
        "secondary_research": SecondaryResearchCollector(cache_ttl_hours=cache_ttl_hours),
        "x": XPublicCollector(cache_ttl_hours=cache_ttl_hours),
        "instagram": InstagramPublicCollector(quota_controller=qc, cache_ttl_hours=cache_ttl_hours),
        "tiktok": TikTokPublicCollector(quota_controller=qc, cache_ttl_hours=cache_ttl_hours),
    }
