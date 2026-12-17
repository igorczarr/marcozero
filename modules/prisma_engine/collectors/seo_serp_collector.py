"""MARCO ZERO — Coletor de SEO / Google SERP & Páginas Mais Bem Ranqueadas (`seo_serp_collector.py`).

Extrai via Serper (`gl=br`, `hl=pt-br`, `num=20`):
1. Resultados orgânicos (sites, páginas de vendas e blogs mais bem ranqueados)
2. Anúncios Google Ads ativos na SERP
3. People Also Ask (perguntas reais do Google)
4. Related Searches (buscas relacionadas)
E faz leitura ética (respeitando `robots.txt` e bloqueios sem bypass) das top 12 páginas únicas
para extrair H1, H2, meta description, CTAs/WhatsApp, contagem de palavras e copy principal.
"""
from __future__ import annotations

import logging
import os
import re
from collections import Counter
from html import unescape
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import urlparse

import requests

from modules.prisma_engine.collectors.base import RawSignal, infer_evidence_type
from modules.prisma_engine.collectors.public_fetch import PublicFetcher, extract_main_text

logger = logging.getLogger("prisma.collectors.seo_serp")


def _full_serper_query(query: str, num: int = 20) -> Dict[str, Any]:
    if "PYTEST_CURRENT_TEST" in os.environ:
        return {}
    api_key = os.getenv("SERPER_API_KEY", "").strip()
    if not api_key:
        return {}
    try:
        resp = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            json={"q": query, "gl": "br", "hl": "pt-br", "num": max(5, min(num, 20))},
            timeout=12,
        )
        return resp.json() if resp.status_code == 200 else {}
    except Exception as exc:
        logger.debug("Serper SEO falhou em '%s': %s", query, exc)
        return {}


def _parse_seo_structure(html: str) -> Dict[str, Any]:
    """Extrai H1, H2s, contagem aproximada de palavras e sinais de conversão (WhatsApp/CTA)."""
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)
    h1 = unescape(re.sub(r"<[^>]+>", " ", h1_m.group(1))).strip() if h1_m else ""
    h1 = re.sub(r"\s+", " ", h1)[:180]

    h2s: List[str] = []
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", html, re.I | re.S):
        txt = unescape(re.sub(r"<[^>]+>", " ", m.group(1)))
        txt = re.sub(r"\s+", " ", txt).strip()
        if 4 <= len(txt) <= 140 and txt not in h2s:
            h2s.append(txt)
        if len(h2s) >= 8:
            break

    low = html.lower()
    has_whatsapp = ("wa.me/" in low) or ("api.whatsapp.com" in low) or ("whatsapp" in low)
    has_cta_schedule = any(w in low for w in ("agendar", "avaliação", "orçamento", "consulta", "falar com"))
    _, body_txt = extract_main_text(html)
    word_count = len(re.findall(r"\w+", body_txt))
    return {
        "h1": h1,
        "h2s": h2s,
        "word_count_sample": word_count,
        "has_whatsapp": has_whatsapp,
        "has_cta": has_cta_schedule,
    }


def collect_seo_and_serp(
    *,
    base: str,
    aliases: List[str],
    city: str,
    fetcher: Optional[PublicFetcher] = None,
    serper_fn: Optional[Callable[[str, int], Dict[str, Any]]] = None,
    max_pages_to_read: int = 12,
) -> Tuple[Dict[str, Any], List[RawSignal]]:
    """Executa estudo real de SERP + SEO + Google Ads + PAA sobre as intenções do subnicho."""
    a1 = aliases[0] if aliases else base
    queries = list(
        dict.fromkeys(
            [
                base,
                f"{a1} preço",
                f"melhor {base}",
                f"{base} {city}",
                f"como funciona {a1}",
                f"{a1} vale a pena",
            ]
        )
    )[:6]

    search_fn = serper_fn or _full_serper_query
    pub_fetcher = fetcher or PublicFetcher()

    signals: List[RawSignal] = []
    organic_pool: List[Dict[str, Any]] = []
    google_ads: List[Dict[str, Any]] = []
    paa_list: List[str] = []
    related_list: List[str] = []
    domain_counter: Counter[str] = Counter()
    seen_urls: set[str] = set()

    for idx_q, q in enumerate(queries):
        data = search_fn(q, 10 if idx_q < 2 else 20) or {}
        for pos, org in enumerate(data.get("organic") or [], start=1):
            link = str(org.get("link") or "").strip()
            title = str(org.get("title") or "").strip()
            snippet = str(org.get("snippet") or "").strip()
            if not link or not title:
                continue
            domain = urlparse(link).netloc.replace("www.", "").lower()
            if domain:
                domain_counter[domain] += 1
            if link not in seen_urls:
                seen_urls.add(link)
                organic_pool.append(
                    {
                        "query": q,
                        "position": int(org.get("position") or pos),
                        "domain": domain,
                        "url": link,
                        "title": title[:160],
                        "snippet": snippet[:280],
                    }
                )
            if len(snippet) >= 20:
                signals.append(
                    RawSignal(
                        platform="google_seo",
                        territory="concorrencia",
                        source_url=link,
                        source_title=f"SERP #{pos} · {domain} · {title[:90]}",
                        query=q,
                        text=f"{title} — {snippet}"[:480],
                        engagement=max(10, 45 - pos * 2),
                        evidence_type="criterio",
                        context=f"Página ranqueada na posição #{pos} do Google para '{q}'",
                    )
                )

        for ad in (data.get("ads") or [])[:6]:
            ad_title = str(ad.get("title") or "").strip()
            ad_desc = str(ad.get("description") or ad.get("snippet") or "").strip()
            ad_link = str(ad.get("link") or "").strip()
            if ad_title and ad_desc:
                ad_dom = urlparse(ad_link).netloc.replace("www.", "").lower() if ad_link else ""
                google_ads.append(
                    {"query": q, "domain": ad_dom, "title": ad_title[:140], "description": ad_desc[:240], "url": ad_link}
                )
                signals.append(
                    RawSignal(
                        platform="google_ads",
                        territory="concorrencia",
                        source_url=ad_link or "https://www.google.com",
                        source_title=f"Google Ads · {ad_dom or ad_title[:50]}",
                        query=q,
                        text=f"Anúncio Google Ads: {ad_title} — {ad_desc}"[:460],
                        engagement=32,
                        evidence_type="anuncio",
                        context=f"Anúncio pago capturado na SERP do Google para '{q}'",
                    )
                )

        for paa in data.get("peopleAlsoAsk") or []:
            pq = str(paa.get("question") or "").strip()
            psnip = str(paa.get("snippet") or "").strip()
            if pq and pq not in paa_list:
                paa_list.append(pq)
                signals.append(
                    RawSignal(
                        platform="google_paa",
                        territory="demanda",
                        source_url=str(paa.get("link") or "https://www.google.com"),
                        source_title="Google · As pessoas também perguntam",
                        query=q,
                        text=f'Dúvida real no Google (PAA): "{pq}"' + (f" ({psnip[:180]})" if psnip else ""),
                        engagement=28,
                        evidence_type=infer_evidence_type(pq, default="criterio"),
                        context=f"Caixa People Also Ask do Google para '{q}'",
                    )
                )

        for rel in data.get("relatedSearches") or []:
            rq = str(rel.get("query") or "").strip()
            if rq and rq not in related_list:
                related_list.append(rq)

    # Leitura ética das top páginas orgânicas (excluindo redes sociais/YouTube/PDFs)
    skip_domains = ("youtube.com", "instagram.com", "facebook.com", "tiktok.com", "linkedin.com", "reclameaqui.com.br")
    top_pages_analyzed: List[Dict[str, Any]] = []
    scrape_stats = {"ok": 0, "blocked": 0, "robots": 0, "error": 0, "skipped": 0}
    candidates = [
        p for p in sorted(organic_pool, key=lambda x: x["position"])
        if not any(sd in p["domain"] for sd in skip_domains) and not p["url"].lower().endswith(".pdf")
    ]
    for page in candidates[:max_pages_to_read]:
        res = pub_fetcher.fetch(page["url"])
        scrape_stats[res.status if res.status in scrape_stats else "error"] += 1
        entry = {
            "position": page["position"],
            "query": page["query"],
            "domain": page["domain"],
            "url": page["url"],
            "serp_title": page["title"],
            "scrape_status": res.status,
        }
        if res.status == "ok":
            low_text = res.text.lower()
            entry["page_title"] = res.title[:160]
            entry["h1"] = res.h1
            entry["h2s"] = res.h2s
            entry["copy_excerpt"] = res.text[:700]
            entry["markdown_excerpt"] = re.sub(r"\s+", " ", res.text).strip()[:900]
            entry["pricing_mentions"] = re.findall(r"R\$\s?[\d.,]+", res.text)[:8]
            entry["has_guarantee_hint"] = any(
                tok in low_text for tok in ("garantia", "reembolso", "sem multa", "cancelamento gratuito")
            )
            entry["has_whatsapp_hint"] = "whatsapp" in low_text
            entry["word_count_sample"] = len(re.findall(r"\w+", res.text))
        top_pages_analyzed.append(entry)

    seo_dossier = {
        "queries_run": queries,
        "total_organic_results": len(organic_pool),
        "top_domains": [{"domain": dom, "appearances": cnt} for dom, cnt in domain_counter.most_common(10)],
        "top_pages_analyzed": top_pages_analyzed,
        "google_ads_observed": google_ads[:15],
        "people_also_ask": paa_list[:20],
        "related_searches": related_list[:20],
        "scrape_telemetry": scrape_stats,
    }
    return seo_dossier, signals
