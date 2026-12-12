"""MARCO ZERO — Motor do Raio-X REAL (demonstração enxuta do PRISMA).

Fluxo: Memória Viva do subnicho (dossiê + Data Lake silver) -> coleta pontual local (Serper/YouTube/Autocomplete +
fetch público ético) -> fusão -> PersonaMLEngine (somente VoC) + MarketIntelEngine -> concorrentes locais do Google Maps
com scraping ético de suas páginas -> payload auditável com códigos de evidência [E001..].
"""
from __future__ import annotations

import logging
import os
import re
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from modules.prisma_engine.collectors import RawSignal, build_default_collectors
from modules.prisma_engine.collectors.client_instagram_apify import capture_client_instagram
from modules.prisma_engine.collectors.meta_ads_apify import capture_meta_ad_library
from modules.prisma_engine.collectors.public_fetch import (
    PublicFetcher,
    enrich_signals_with_pages,
    fetch_competitor_home_promises,
)
from modules.prisma_engine.collectors.seo_serp_collector import collect_seo_and_serp
from modules.prisma_engine.collectors.sources import _serper_search
from modules.prisma_engine.lake import PrismaDataLake, detect_language_fast
from modules.prisma_engine.subniche_memory import load_subniche_pre_study
from modules.prisma_engine.taxonomy import CANONICAL_MACROS
from modules.prisma_intel.engine import MarketIntelEngine
from modules.prisma_ml.engine import PersonaMLEngine

logger = logging.getLogger("prisma.xray_engine")

SCRAPE_ENRICHED_SOURCES = {"reclame_aqui", "reddit", "amazon", "x"}
MIN_SIGNALS_FOR_FULL_ANALYSIS = 12
SYNTHETIC_HOST_SUFFIXES = (".example.org", ".example.com", ".global.org", ".public.org", ".test")
RECLAME_AQUI_BOILERPLATE = (
    "lista de reclamações",
    "quer saber os principais motivos de reclamações",
    "saiba se a empresa",
    "confira as últimas reclamações",
)

ProgressCb = Callable[[str, int], None]


def humanize_label(raw: str) -> str:
    s = (raw or "").strip()
    if "," in s:
        s = s.split(",", 1)[0].strip()
    if "&" in s and len(s) > 36:
        s = s.split("&", 1)[0].strip()
    return s[:48].rstrip() or "serviços especializados"


def _norm(text: str) -> str:
    n = unicodedata.normalize("NFKD", (text or "").strip().lower())
    return re.sub(r"[^a-z0-9\s]+", " ", n.encode("ascii", "ignore").decode("ascii")).strip()


def _match_canonical_subniche(segment: str, macro_slug: Optional[str] = None) -> Tuple[Optional[str], Optional[str], List[str]]:
    """Prioriza resolução contra os 148 subnichos canônicos antes de cair em `learned_custom`."""
    q = _norm(segment)
    if not q:
        return macro_slug, None, []
    q_toks = {t for t in q.split() if len(t) >= 3}
    best_score = 0.0
    best_match: Tuple[Optional[str], Optional[str], List[str]] = (macro_slug, None, [])
    for macro in CANONICAL_MACROS:
        m_slug = str(macro.get("slug") or "")
        if macro_slug and macro_slug != "outro" and m_slug != macro_slug:
            continue
        for sub in macro.get("subniches") or ():
            if not isinstance(sub, (tuple, list)) or len(sub) < 2:
                continue
            s_slug = str(sub[0])
            s_name = str(sub[1])
            aliases = [str(a) for a in (sub[2] if len(sub) > 2 else [])]
            cand_texts = [s_name] + aliases
            for idx, ct in enumerate(cand_texts):
                cn = _norm(ct)
                if not cn:
                    continue
                if q == cn:
                    return m_slug, s_slug, aliases
                score = 0.0
                if q in cn or cn in q:
                    score = 0.92 if idx == 0 else 0.88
                else:
                    c_toks = {t for t in cn.split() if len(t) >= 3}
                    if q_toks and c_toks:
                        inter = len(q_toks & c_toks)
                        if inter >= 1:
                            recall = inter / len(q_toks)
                            prec = inter / len(c_toks)
                            score = 0.65 * recall + 0.35 * prec
                if score > best_score:
                    best_score = score
                    best_match = (m_slug, s_slug, aliases)
    if best_score >= 0.72:
        return best_match
    return macro_slug, None, []


def _get_canonical_aliases(macro_slug: str, subniche_slug: str) -> List[str]:
    for macro in CANONICAL_MACROS:
        if macro.get("slug") == macro_slug:
            for sub in macro.get("subniches") or ():
                if isinstance(sub, (tuple, list)) and sub[0] == subniche_slug and len(sub) > 2:
                    return [str(a) for a in sub[2]]
    return []


def _is_synthetic(sig: RawSignal) -> bool:
    host = re.sub(r"^https?://", "", sig.source_url or "").split("/")[0].lower()
    return host.endswith(SYNTHETIC_HOST_SUFFIXES)


def _is_boilerplate_signal(sig: RawSignal) -> bool:
    if sig.platform != "reclame_aqui":
        return False
    low = (sig.text or "").lower()
    # Só descarta se for página pura de listagem genérica sem relato específico
    return any(b in low for b in RECLAME_AQUI_BOILERPLATE) and not sig.meta.get("page_excerpt")


_ES_EXTRA_RE = re.compile(
    r"\b(gracias|creo|son\s+pocos|tienes|tener|dientes|sonrisa|mi|tus|buena|mordida|precio|hace|muy|pero|porque\s+no|tambien|también|hermosa|saludos|hola|encanta)\b",
    re.IGNORECASE,
)
_ES_STRONG_WORDS = ("gracias", "creo que", "son pocos", "mi dentista", "tus dientes", "buena mordida", "sonrisa", "saludos")


def is_portuguese_signal(sig: RawSignal) -> bool:
    """Mantém apenas sinais em português (ou buscas/fichas locais BR), descartando comentários em ES/EN."""
    if sig.platform in ("google_autocomplete", "google_business", "google_seo", "google_ads", "google_paa"):
        return True
    txt = str(sig.text or "").strip()
    if not txt:
        return False
    lang = detect_language_fast(txt)
    if lang != "pt":
        return False
    low = txt.lower()
    if not any(ch in low for ch in ("ã", "õ", "ç")):
        if any(sw in low for sw in _ES_STRONG_WORDS):
            return False
        es_hits = len(_ES_EXTRA_RE.findall(low))
        if es_hits >= 2 and not any(w in low for w in ("você", "voce", "não", "nao", "está", "fazer")):
            return False
    return True


def _is_voc_signal(ev: Dict[str, Any]) -> bool:
    """Mantém no PersonaMLEngine apenas falas de clientes/buscas, excluindo fichas de estabelecimentos do Maps."""
    plat = str(ev.get("platform") or "")
    txt = str(ev.get("excerpt") or "")
    if plat == "google_business" and txt.startswith("Estabelecimento '"):
        return False
    return True


def _queries_for(source: str, base: str, city: str, aliases: List[str], *, dense: bool = True) -> List[str]:
    a1 = aliases[0] if aliases else base
    a2 = aliases[1] if len(aliases) > 1 else a1
    if not dense:
        return {
            "google_autocomplete": [base, a1] if a1.lower() != base.lower() else [base, f"{base} {city}"],
            "youtube": [f"{base} vale a pena", f"{a1} experiência"],
            "reclame_aqui": [f"{base} reclamação -inurl:lista-reclamacoes", f"{a1} problema"],
            "reddit": [f"{base} vale a pena", f"{a1} experiência"],
            "amazon": [base, a2] if a2.lower() != base.lower() else [base],
            "x": [f"{base} OR {a1}", f"{base} atendimento"],
            "google_business": [f"{base} {city}"],
        }[source]
    return {
        "google_autocomplete": list(dict.fromkeys([base, a1, a2, f"{base} {city}"])),
        "youtube": list(dict.fromkeys([f"{base} vale a pena", f"{a1} experiência", f"{a2} arrependimento"]))[:3],
        "reclame_aqui": list(dict.fromkeys([f"{base} reclamação -inurl:lista-reclamacoes", f"{a1} reclamação -inurl:lista-reclamacoes", f"{a2} problema", f"{base} insatisfação"])),
        "reddit": list(dict.fromkeys([f"{base} vale a pena", f"{a1} experiência", f"{a2} preço", base])),
        "amazon": list(dict.fromkeys([base, a1, a2, f"livro {base}"])),
        "x": list(dict.fromkeys([f"{base} OR {a1}", f"{base} atendimento", f"{a1} arrependimento", f"{base} caro"])),
        "google_business": [f"{base} {city}"],
    }[source]


def _collect_youtube_deep(queries: List[str]) -> List[RawSignal]:
    """Extração densa de comentários reais no YouTube Data API v3 (quando rodando ao vivo)."""
    from modules.persona_engine.extractors.youtube_massive_extractor import YoutubeMassiveExtractorV3

    ext = YoutubeMassiveExtractorV3()
    if not ext.youtube:
        return []
    out: List[RawSignal] = []
    for q in queries[:3]:
        res = ext.extract(q, language="pt", market="BR", max_videos_per_order=5, max_comments_per_video=40)
        for c in (res.get("all_comments") or [])[:160]:
            txt = str(c.get("text") or "").strip()
            if len(txt) < 18:
                continue
            vid = str(c.get("video_id") or "")
            sig = RawSignal(
                platform="youtube",
                territory="voz_consumidor",
                source_url=f"https://www.youtube.com/watch?v={vid}" if vid else "https://www.youtube.com",
                source_title=str(c.get("source_video_title") or "YouTube")[:160],
                query=q,
                text=txt[:480],
                engagement=max(8, int(c.get("like_count") or 0) + 10),
                evidence_type="dor",
                context=f"Comentário público no YouTube sobre '{q}'",
            )
            if is_portuguese_signal(sig):
                out.append(sig)
    return out


def _collect_autocomplete_deep(queries: List[str]) -> List[RawSignal]:
    """Extração completa de intenções de busca no Google Autocomplete."""
    from modules.persona_engine.extractors.google_autocomplete_extractor import GoogleAutocompleteExtractor

    ext = GoogleAutocompleteExtractor()
    out: List[RawSignal] = []
    seen: set[str] = set()
    for q in queries[:4]:
        suggests = ext.extract(q) or {}
        for cat, items in suggests.items():
            for item in (items or []):
                txt = str(item or "").strip()
                if len(txt) < 6 or txt.lower() in seen:
                    continue
                seen.add(txt.lower())
                out.append(
                    RawSignal(
                        platform="google_autocomplete",
                        territory="demanda",
                        source_url="https://suggestqueries.google.com",
                        source_title=f"Google Suggest ({cat})",
                        query=q,
                        text=f'Como as pessoas buscam ativamente: "{txt}"',
                        engagement=25,
                        evidence_type="desejo" if cat in ("questions", "prepositions") else "criterio",
                        context=f"Busca espontânea no Google associada a '{q}' ({cat})",
                    )
                )
    return out


def _load_or_build_gold_seo_ads(
    lake: PrismaDataLake,
    *,
    macro_slug: str,
    sub_slug: str,
    base: str,
    aliases: List[str],
    city: str,
    fetcher: PublicFetcher,
    seo_fn: Optional[Callable[..., Tuple[Dict[str, Any], List[RawSignal]]]],
    meta_ads_fn: Optional[Callable[..., Tuple[Dict[str, Any], List[RawSignal]]]],
    force_refresh: bool = False,
) -> Tuple[Dict[str, Any], Dict[str, Any], List[RawSignal]]:
    """Carrega/grava dossiê SEO + Meta Ad Library na camada Gold (TTL 7 dias) para reutilização."""
    gold_file = lake.lake_dir / "gold" / f"macro={macro_slug}" / f"sub={sub_slug}" / "seo_and_ads.json"
    if not force_refresh and seo_fn is None and meta_ads_fn is None and gold_file.exists():
        try:
            env = json.loads(gold_file.read_text(encoding="utf-8"))
            ts = datetime.fromisoformat(env["cached_at"])
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) - ts < timedelta(days=7):
                cached_sigs = [RawSignal.from_dict(s) for s in (env.get("signals") or [])]
                return env.get("seo_dossier") or {}, env.get("meta_ads") or {}, cached_sigs
        except Exception:
            pass

    a1 = aliases[0] if aliases else base
    run_seo = seo_fn or (lambda: collect_seo_and_serp(base=base, aliases=aliases, city=city, fetcher=fetcher))
    run_ads = meta_ads_fn or (lambda: capture_meta_ad_library([base, a1], count=50, cache_dir=lake.lake_dir / "_collector_cache"))

    with ThreadPoolExecutor(max_workers=2) as pool:
        f_seo = pool.submit(run_seo)
        f_ads = pool.submit(run_ads)
        seo_dossier, seo_sigs = f_seo.result()
        meta_ads, ad_sigs = f_ads.result()

    all_sigs = list(seo_sigs) + list(ad_sigs)
    if "PYTEST_CURRENT_TEST" not in os.environ and (seo_dossier or meta_ads.get("captured")):
        try:
            gold_file.parent.mkdir(parents=True, exist_ok=True)
            gold_file.write_text(
                json.dumps(
                    {
                        "cached_at": datetime.now(timezone.utc).isoformat(),
                        "seo_dossier": seo_dossier,
                        "meta_ads": meta_ads,
                        "signals": [s.to_dict() for s in all_sigs],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except Exception as exc:
            logger.warning("Aviso ao gravar seo_and_ads Gold: %s", exc)
    return seo_dossier, meta_ads, all_sigs


def _local_competitors(base: str, city: str, own_name: str, limit: int = 6) -> List[Dict[str, Any]]:
    """Concorrentes REAIS da praça via Google Maps/Meu Negócio (Serper Places)."""
    own = re.sub(r"\W+", "", own_name.lower())
    out: List[Dict[str, Any]] = []
    try:
        for pl in _serper_search(f"{base} {city}", num=12, endpoint="places"):
            name = str(pl.get("title") or "").strip()
            if not name or (own and own in re.sub(r"\W+", "", name.lower())):
                continue
            out.append(
                {
                    "name": name,
                    "rating": pl.get("rating"),
                    "reviews": pl.get("ratingCount") or 0,
                    "category": pl.get("category") or "",
                    "address": pl.get("address") or "",
                    "website": pl.get("website") or "",
                    "source": "Google Meu Negócio",
                }
            )
            if len(out) >= limit:
                break
    except Exception as exc:  # pragma: no cover
        logger.warning("Places falhou: %s", exc)
    return out


def run_real_xray(
    db: Session,
    *,
    segment: str,
    business_name: str,
    city: str,
    handle_or_url: Optional[str] = None,
    assets_dir: Optional[Path] = None,
    dense: bool = True,
    macro_slug: Optional[str] = None,
    subniche_slug: Optional[str] = None,
    progress: Optional[ProgressCb] = None,
    lake: Optional[PrismaDataLake] = None,
    collectors: Optional[Dict[str, Any]] = None,
    fetcher: Optional[PublicFetcher] = None,
    places_fn: Optional[Callable[[str, str, str], List[Dict[str, Any]]]] = None,
    instagram_fn: Optional[Callable[..., Dict[str, Any]]] = None,
    seo_fn: Optional[Callable[..., Tuple[Dict[str, Any], List[RawSignal]]]] = None,
    meta_ads_fn: Optional[Callable[..., Tuple[Dict[str, Any], List[RawSignal]]]] = None,
) -> Dict[str, Any]:
    t0 = time.monotonic()
    notify = progress or (lambda _msg, _pct: None)
    lake = lake or PrismaDataLake()
    pub_fetcher = fetcher or PublicFetcher()

    # 1. Memória Viva (priorizando catálogo canônico 16x148) ---------------------------------
    notify("Carregando a memória viva do subnicho…", 8)
    matched_macro, matched_sub, aliases = (macro_slug, subniche_slug, [])
    if not subniche_slug or subniche_slug == "outro":
        m_can, s_can, aliases = _match_canonical_subniche(segment, macro_slug=macro_slug)
        if s_can:
            matched_macro, matched_sub = m_can, s_can

    loaded = load_subniche_pre_study(
        db,
        macro_slug=matched_macro,
        subniche_slug=matched_sub,
        custom_label=segment,
        fallback_niche_text=segment,
    )
    resolved = loaded.get("resolved") or {}
    pre = loaded.get("pre_study") or {}
    eff_macro = str(resolved.get("macro_slug") or matched_macro or "b2b_gestao_marketing")
    sub_slug = str(resolved.get("subniche_slug") or "")
    sub_name = str(pre.get("subniche_name") or segment)
    if not aliases:
        aliases = _get_canonical_aliases(eff_macro, sub_slug)
    base = humanize_label(segment if len(segment.strip()) >= 4 else sub_name)
    warm = [
        s for s in lake.read_niche_silver(sub_slug, limit=900 if dense else 80)
        if not _is_synthetic(s) and not _is_boilerplate_signal(s) and is_portuguese_signal(s)
    ]

    # 2. Coleta pontual + profunda (7 fontes + SEO/SERP + Meta Ad Library + Apify Instagram) -
    notify("Coletando sinais PT-BR, SEO do Google, Meta Ads e Instagram…", 20)
    cols = collectors or build_default_collectors()
    is_live_dense = dense and collectors is None and len(warm) < 450
    sources = [s for s in ("google_autocomplete", "youtube", "reclame_aqui", "reddit", "amazon", "x", "google_business") if s in cols]
    if is_live_dense:
        # YouTube e Autocomplete rodam em modo massivo dedicado (sem cap de 6 por categoria)
        sources = [s for s in sources if s not in ("youtube", "google_autocomplete")]
    lim_q = 20 if dense else 6

    def _run(src: str):
        try:
            return src, cols[src].collect(
                _queries_for(src, base, city, aliases, dense=dense),
                limit_per_query=lim_q,
                use_cache=True,
                context={},
            )
        except Exception as exc:
            logger.warning("Coletor %s falhou: %s", src, exc)
            return src, None

    fresh: List[RawSignal] = []
    source_report: List[Dict[str, Any]] = []
    ig_capture_fn = instagram_fn or capture_client_instagram
    ig_future = None
    yt_future = None
    ac_future = None
    gold_future = None

    with ThreadPoolExecutor(max_workers=9) as pool:
        if handle_or_url and handle_or_url.strip():
            ig_future = pool.submit(ig_capture_fn, handle_or_url, assets_dir=assets_dir)
        if is_live_dense:
            yt_future = pool.submit(_collect_youtube_deep, _queries_for("youtube", base, city, aliases, dense=True))
            ac_future = pool.submit(_collect_autocomplete_deep, _queries_for("google_autocomplete", base, city, aliases, dense=True))
        if dense or seo_fn is not None or meta_ads_fn is not None:
            gold_future = pool.submit(
                _load_or_build_gold_seo_ads,
                lake,
                macro_slug=eff_macro,
                sub_slug=sub_slug,
                base=base,
                aliases=aliases,
                city=city,
                fetcher=pub_fetcher,
                seo_fn=seo_fn,
                meta_ads_fn=meta_ads_fn,
            )

        for src, res in pool.map(_run, sources):
            if res is None:
                source_report.append({"source": src, "status": "error", "items": 0, "cache_hit": False, "reason": "exception"})
                continue
            valid_sigs = [
                s for s in res.signals
                if not _is_synthetic(s) and not _is_boilerplate_signal(s) and is_portuguese_signal(s)
            ]
            fresh.extend(valid_sigs)
            source_report.append(
                {
                    "source": src,
                    "status": res.status,
                    "items": len(valid_sigs),
                    "cache_hit": res.cache_hit,
                    "reason": res.degradation_reason or res.error or "",
                }
            )

        if yt_future is not None:
            yt_sigs = yt_future.result()
            fresh.extend(yt_sigs)
            source_report.append({"source": "youtube", "status": "ok" if yt_sigs else "degraded", "items": len(yt_sigs), "cache_hit": False, "reason": ""})
        if ac_future is not None:
            ac_sigs = ac_future.result()
            fresh.extend(ac_sigs)
            source_report.append({"source": "google_autocomplete", "status": "ok" if ac_sigs else "degraded", "items": len(ac_sigs), "cache_hit": False, "reason": ""})
        if gold_future is not None:
            seo_dossier, meta_ads, gold_sigs = gold_future.result()
            valid_gold = [s for s in gold_sigs if is_portuguese_signal(s)]
            fresh.extend(valid_gold)
            source_report.append({"source": "google_seo_serp", "status": "ok" if seo_dossier.get("total_organic_results") else "degraded", "items": len([s for s in valid_gold if s.platform.startswith("google_")]), "cache_hit": False, "reason": ""})
            source_report.append({"source": "meta_ads_library", "status": "ok" if meta_ads.get("captured") else "degraded", "items": int(meta_ads.get("total_ads") or 0), "cache_hit": False, "reason": str(meta_ads.get("reason") or "")})
        else:
            seo_dossier, meta_ads = {}, {"captured": False, "total_ads": 0, "ads": []}
        client_instagram = ig_future.result() if ig_future else {"captured": False, "reason": "handle_nao_informado"}

    notify("Lendo páginas públicas (respeitando robots.txt)…", 42)
    scrape_targets = [s for s in fresh if s.platform in SCRAPE_ENRICHED_SOURCES]
    fetch_telemetry = enrich_signals_with_pages(scrape_targets, pub_fetcher, max_pages=12 if dense else 6)
    for s in scrape_targets:
        extra = str(s.meta.get("page_excerpt") or "")
        if extra:
            s.text = f"{s.text} {extra[:480]}".strip()

    # 3. Fusão + Flywheel -------------------------------------------------------------------
    notify("Fundindo com a base do subnicho…", 56)
    merged: Dict[str, RawSignal] = {s.content_hash: s for s in warm}
    new_count = 0
    for s in fresh:
        if s.content_hash not in merged:
            new_count += 1
        merged[s.content_hash] = s
    signals = sorted(merged.values(), key=lambda s: s.engagement, reverse=True)[: (1200 if dense else 80)]
    if fresh and sub_slug and "PYTEST_CURRENT_TEST" not in os.environ:
        try:
            lake._merge_into_niche_silver(sub_slug, fresh)
        except Exception as exc:
            logger.warning("Flywheel silver falhou: %s", exc)

    fresh_hashes = {f.content_hash for f in fresh}
    evidence = [
        {
            "code": f"E{i:03d}",
            "platform": s.platform,
            "url": s.source_url,
            "title": s.source_title,
            "excerpt": s.text[:500],
            "type": s.evidence_type,
            "origin": "praça agora" if s.content_hash in fresh_hashes else "memória do subnicho",
        }
        for i, s in enumerate(signals, start=1)
    ]

    # 4. Concorrentes locais reais (Google Maps) + scraping ético dos sites -----------------
    notify("Mapeando concorrentes reais no Google Maps…", 68)
    get_places = places_fn or _local_competitors
    local_comp = get_places(base, city, business_name, 15 if dense else 6) if places_fn is None else get_places(base, city, business_name)
    comp_scrape_stats = fetch_competitor_home_promises(local_comp, pub_fetcher, max_sites=8 if dense else 4)
    if any(comp_scrape_stats.values()):
        fetch_telemetry["competitor_sites"] = comp_scrape_stats

    # 5. Motores reais (PersonaML recebe até 300 sinais VoC puros para velocidade + precisão)
    notify("Rodando persona, mercado e concorrência…", 80)
    briefing = {"study_name": sub_name, "geo_scope": city, "audience_geo": city, "business_description": segment}
    persona: Dict[str, Any] = {}
    market: Dict[str, Any] = {}
    engine_errors: List[str] = []

    all_ev_dicts = [
        {
            "code": e["code"],
            "text": e["excerpt"],
            "platform": e["platform"],
            "source_title": e["title"],
            "source_url": e["url"],
            "evidence_type": e["type"],
            "weight": 20,
        }
        for e in evidence
    ]
    voc_ev_dicts = [ev for ev in all_ev_dicts if _is_voc_signal({"platform": ev["platform"], "excerpt": ev["text"]})]
    if len(voc_ev_dicts) < 4:
        voc_ev_dicts = all_ev_dicts
    voc_ml_sample = voc_ev_dicts[:300]
    market_ml_sample = all_ev_dicts[:300]

    if len(voc_ml_sample) >= 4:
        try:
            persona = PersonaMLEngine(db=None, lake=lake).analyze(
                evidences=voc_ml_sample, briefing=briefing, persist_evidence_emotions=False, register_model_run=False
            )
        except Exception as exc:
            engine_errors.append(f"persona_ml: {exc}")
        try:
            market = MarketIntelEngine(db=None).analyze(
                tenant_id=0,
                subniche_resolution={"subniche_name": sub_name, **resolved},
                pre_study=pre,
                briefing=briefing,
                evidences=market_ml_sample,
                persona_v2=(persona.get("persona") or {}),
            )
        except Exception as exc:
            engine_errors.append(f"market_intel: {exc}")

    persona_v2 = persona.get("persona") or {}
    market_v2 = market.get("market") or {}
    status_counts = {s["source"]: s["status"] for s in source_report}
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(time.monotonic() - t0, 1),
        "subniche": {
            "slug": sub_slug,
            "macro_slug": eff_macro,
            "name": sub_name,
            "label": base,
            "macro": (pre.get("macro_context") or {}).get("macro_name") or "",
            "status": pre.get("status"),
            "sophistication_stage": market_v2.get("sophistication_stage") or pre.get("schwartz_sophistication_stage"),
            "regulatory_body": (pre.get("macro_context") or {}).get("regulatory_body"),
            "price_bands": pre.get("typical_price_bands") or [],
            "porter_summary": (pre.get("macro_context") or {}).get("porter_five_forces") or "",
            "red_ocean": pre.get("red_ocean_promises") or [],
            "bonuses_guarantees": pre.get("common_bonuses_guarantees") or {},
        },
        "memory": {
            "warm_signals": len(warm),
            "new_signals_from_praca": new_count,
            "total_used": len(signals),
            "voc_signals_used": len(voc_ev_dicts),
            "studies_contributed": pre.get("studies_contributed_count", 0),
        },
        "sources": source_report,
        "page_reading": fetch_telemetry,
        "client_instagram": client_instagram,
        "seo_dossier": seo_dossier,
        "meta_ads": meta_ads,
        "evidence": evidence,
        "persona": persona_v2,
        "copy_profile": persona.get("copy_profile") or {},
        "market": market_v2,
        "local_competitors": local_comp,
        "engine_errors": engine_errors,
        "data_quality": "full" if len(voc_ev_dicts) >= MIN_SIGNALS_FOR_FULL_ANALYSIS and persona_v2 else "limited",
        "sources_ok": [k for k, v in status_counts.items() if v in ("ok", "partial")],
    }


def export_raw_corpus(study: Dict[str, Any], output_path: Path) -> Path:
    """Persiste o Arquivo Bruto completo (sinais [E001..], Instagram do cliente, Maps e ML) para auditoria."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    raw_bundle = {
        "schema": "marco_zero_raw_corpus_v1",
        "generated_at": study.get("generated_at"),
        "elapsed_s": study.get("elapsed_s"),
        "subniche": study.get("subniche"),
        "memory": study.get("memory"),
        "sources": study.get("sources"),
        "page_reading": study.get("page_reading"),
        "client_instagram": study.get("client_instagram"),
        "seo_dossier": study.get("seo_dossier"),
        "meta_ads": study.get("meta_ads"),
        "local_competitors": study.get("local_competitors"),
        "evidence": study.get("evidence"),
        "persona_ml": study.get("persona"),
        "market_intel": study.get("market"),
        "engine_errors": study.get("engine_errors"),
    }
    output_path.write_text(json.dumps(raw_bundle, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return output_path
