"""
Reclame Aqui Deep Collector — PRISMA Harvest 2.0 (Fase 3 / Tier 2).
Coleta sinais comerciais verificáveis (`buyer_review`, `D_digital`, `E1_observed`)
de concorrentes diretos/substitutos no domínio reclameaqui.com.br via Serper +
enriquecimento opcional via PublicFetcher fora de pytest.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Sequence
from urllib.parse import urlparse

from modules.prisma_engine.collectors.base import RawSignal
from modules.prisma_engine.collectors.public_fetch import PublicFetcher

_REJECT_DOMAINS = (
    "wikipedia.org",
    "support.google",
    "youtube.com",
    "youtu.be",
    "tiktok.com",
    "instagram.com",
    "linkedin.com",
    "facebook.com",
    "noticias.",
    "g1.globo",
)


def is_valid_reclame_aqui_complaint_url(url: str) -> bool:
    """Valida se a URL pertence a reclameaqui.com.br e aponta para empresa ou reclamação."""
    low = (url or "").strip().lower()
    if not low.startswith("http"):
        return False
    parsed = urlparse(low)
    host = parsed.netloc.lower()
    if "reclameaqui.com.br" not in host:
        return False
    if any(bad in host for bad in _REJECT_DOMAINS):
        return False
    path = parsed.path.strip("/")
    if not path or path in ("", "empresa", "indices", "sobre", "busca"):
        return False
    return True


def _default_serper_search(query: str, num: int = 8) -> List[Dict[str, Any]]:
    if "PYTEST_CURRENT_TEST" in os.environ:
        return []
    api_key = (os.getenv("SERPER_API_KEY") or "").strip()
    if not api_key:
        return []
    payload = json.dumps({"q": query, "gl": "br", "hl": "pt-br", "num": min(max(num, 1), 10)}).encode("utf-8")
    req = urllib.request.Request(
        "https://google.serper.dev/search",
        data=payload,
        headers={
            "X-API-KEY": api_key,
            "Content-Type": "application/json",
            "User-Agent": "OrionPrismaHarvest/2.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        rows = data.get("organic") or []
        return rows if isinstance(rows, list) else []
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return []


def _extract_snippet_blocks(html_text: str) -> List[str]:
    clean = re.sub(r"\s+", " ", (html_text or "").strip())
    if len(clean) < 40:
        return []
    return [clean[:650]]


def collect_reclame_aqui_competitor(
    competitor: str,
    *,
    limit: int = 8,
    vertical_id: str = "",
    serper_fn: Optional[Callable[[str, int], List[Dict[str, Any]]]] = None,
    fetcher: Optional[PublicFetcher] = None,
    enrich_pages: bool = False,
) -> List[RawSignal]:
    """
    Coleta reclamações e páginas de empresas no Reclame Aqui para um concorrente ou query.
    Não dispara rede ao vivo dentro do pytest salvo se `serper_fn` for injetado.
    """
    comp = (competitor or "").strip()
    if not comp:
        return []
    search = serper_fn or _default_serper_search
    queries = [
        f'site:www.reclameaqui.com.br "{comp}"',
        f"site:www.reclameaqui.com.br {comp} cancelamento OR suporte OR cobranca",
    ]
    seen_urls: set[str] = set()
    signals: List[RawSignal] = []

    for q in queries:
        if len(signals) >= limit:
            break
        try:
            rows = search(q, num=min(limit, 10))
        except Exception:
            rows = []
        for r in rows or []:
            link = str(r.get("link") or "").strip()
            title = str(r.get("title") or "").strip()
            snippet = str(r.get("snippet") or "").strip()
            if not link or link in seen_urls:
                continue
            if not is_valid_reclame_aqui_complaint_url(link):
                continue
            if len(snippet) < 20 and not enrich_pages:
                continue

            body_text = f"{title}: {snippet}".strip(": ")
            if enrich_pages and "PYTEST_CURRENT_TEST" not in os.environ:
                active_fetcher = fetcher or PublicFetcher()
                try:
                    res = active_fetcher.fetch(link, timeout=10)
                    if res.status == "ok" and res.text:
                        blocks = _extract_snippet_blocks(res.text)
                        if blocks:
                            body_text = f"{title} | {blocks[0]}"
                except Exception:
                    pass

            seen_urls.add(link)
            signals.append(
                RawSignal(
                    platform="reclame_aqui",
                    territory="experiencias",
                    source_url=link,
                    source_title=(title[:180] or f"Reclame Aqui — {comp}"),
                    query=comp,
                    text=body_text[:700],
                    engagement=45,
                    evidence_type="objecao",
                    context=f"Reclame Aqui comercial ({comp})",
                    signal_class="buyer_review",
                    evidence_class="D_digital",
                    epistemic_level="E1_observed",
                    vertical_id=vertical_id,
                )
            )
            if len(signals) >= limit:
                break

    return signals[:limit]


def collect_reclame_aqui_batch(
    competitors: Sequence[str],
    *,
    limit_per_competitor: int = 5,
    vertical_id: str = "",
    serper_fn: Optional[Callable[[str, int], List[Dict[str, Any]]]] = None,
) -> List[RawSignal]:
    """Executa coleta em lote para lista de concorrentes diretos/indiretos."""
    all_signals: List[RawSignal] = []
    seen: set[str] = set()
    for comp in competitors:
        batch = collect_reclame_aqui_competitor(
            comp,
            limit=limit_per_competitor,
            vertical_id=vertical_id,
            serper_fn=serper_fn,
        )
        for sig in batch:
            if sig.source_url not in seen:
                seen.add(sig.source_url)
                all_signals.append(sig)
    return all_signals
