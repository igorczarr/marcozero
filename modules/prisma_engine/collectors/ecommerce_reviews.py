"""
E-commerce Buyer Signals Collector — PRISMA Harvest 2.0 (Fase 3 / Tier 3).
Coleta dúvidas de pré-compra, avaliações e dores comerciais reais no Mercado Livre
(API pública MLB) e Amazon Brasil (via Serper `site:amazon.com.br`), classificando tudo
como `buyer_review` / `D_digital` / `E1_observed`.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional

from modules.prisma_engine.collectors.base import RawSignal

_MLB_SEARCH_URL = "https://api.mercadolibre.com/sites/MLB/search"
_MLB_QUESTIONS_URL = "https://api.mercadolibre.com/questions/search"


def _default_http_get(url: str, timeout: int = 12) -> Optional[Dict[str, Any]]:
    if "PYTEST_CURRENT_TEST" in os.environ:
        return None
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "OrionPrismaHarvest/2.0 (contact@orion-suite.local)",
            "Accept": "application/json",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        return data if isinstance(data, dict) else None
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return None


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


def collect_mercadolivre_signals(
    query: str,
    *,
    limit: int = 6,
    vertical_id: str = "",
    http_get: Optional[Callable[[str], Optional[Dict[str, Any]]]] = None,
) -> List[RawSignal]:
    """Busca listagens MLB e perguntas públicas de compradores quando acessíveis."""
    clean_q = (query or "").strip()
    if not clean_q:
        return []
    get_json = http_get or _default_http_get
    encoded_q = urllib.parse.quote(clean_q)
    search_data = get_json(f"{_MLB_SEARCH_URL}?q={encoded_q}&limit={min(max(limit, 1), 8)}")
    if not search_data:
        return []

    results = search_data.get("results") or []
    signals: List[RawSignal] = []

    for item in results[: min(limit, 6)]:
        item_id = str(item.get("id") or "").strip()
        title = str(item.get("title") or "").strip()
        permalink = str(item.get("permalink") or "").strip()
        price = item.get("price")
        if not item_id or not title:
            continue

        q_data = get_json(f"{_MLB_QUESTIONS_URL}?item={urllib.parse.quote(item_id)}&api_version=4")
        questions = (q_data or {}).get("questions") or []
        if questions:
            for q_row in questions[:2]:
                q_text = str(q_row.get("text") or "").strip()
                ans = q_row.get("answer") or {}
                a_text = str(ans.get("text") or "").strip() if isinstance(ans, dict) else ""
                if len(q_text) < 12:
                    continue
                full_text = f"Pergunta comprador ({title}): {q_text}"
                if a_text:
                    full_text += f" | Resposta: {a_text[:220]}"
                signals.append(
                    RawSignal(
                        platform="mercado_livre",
                        territory="voz_consumidor",
                        source_url=permalink or f"https://produto.mercadolivre.com.br/{item_id}",
                        source_title=f"MLB Pergunta — {title[:120]}",
                        query=clean_q,
                        text=full_text[:650],
                        engagement=25,
                        evidence_type="duvida",
                        context=f"Pré-compra Mercado Livre (R$ {price})" if price else "Pré-compra Mercado Livre",
                        signal_class="buyer_review",
                        evidence_class="D_digital",
                        epistemic_level="E1_observed",
                        vertical_id=vertical_id,
                    )
                )
        else:
            price_label = f"R$ {price}" if price else "preço não informado"
            signals.append(
                RawSignal(
                    platform="mercado_livre",
                    territory="oferta",
                    source_url=permalink or f"https://produto.mercadolivre.com.br/{item_id}",
                    source_title=title[:180],
                    query=clean_q,
                    text=f"Oferta de referência no Mercado Livre: {title} ({price_label}).",
                    engagement=15,
                    evidence_type="oferta",
                    context="Referência comercial substituta/produto no Mercado Livre",
                    signal_class="competitor_offer",
                    evidence_class="D_digital",
                    epistemic_level="E1_observed",
                    vertical_id=vertical_id,
                )
            )
        if len(signals) >= limit:
            break

    return signals[:limit]


def collect_amazon_signals(
    query: str,
    *,
    limit: int = 6,
    vertical_id: str = "",
    serper_fn: Optional[Callable[[str, int], List[Dict[str, Any]]]] = None,
) -> List[RawSignal]:
    """Busca avaliações e opiniões de livros/soluções na Amazon Brasil via Serper."""
    clean_q = (query or "").strip()
    if not clean_q:
        return []
    search = serper_fn or _default_serper_search
    search_q = f"site:amazon.com.br {clean_q} (dp OR product-reviews OR avaliacoes)"
    rows = search(search_q, num=min(max(limit, 1), 10))
    signals: List[RawSignal] = []

    for r in rows or []:
        link = str(r.get("link") or "").strip()
        title = str(r.get("title") or "").strip()
        snippet = str(r.get("snippet") or "").strip()
        if "amazon.com" not in link.lower() or len(snippet) < 20:
            continue
        signals.append(
            RawSignal(
                platform="amazon",
                territory="voz_consumidor",
                source_url=link,
                source_title=(title[:180] or "Amazon Brasil"),
                query=clean_q,
                text=f"{title}: {snippet}"[:650],
                engagement=20,
                evidence_type="desejo",
                context="Avaliação / intenção comercial na Amazon Brasil",
                signal_class="buyer_review",
                evidence_class="D_digital",
                epistemic_level="E1_observed",
                vertical_id=vertical_id,
            )
        )
        if len(signals) >= limit:
            break
    return signals[:limit]


def collect_ecommerce_buyer_signals(
    query: str,
    *,
    limit: int = 10,
    vertical_id: str = "",
    http_get: Optional[Callable[[str], Optional[Dict[str, Any]]]] = None,
    serper_fn: Optional[Callable[[str, int], List[Dict[str, Any]]]] = None,
) -> List[RawSignal]:
    """Combina sinais comerciais de Mercado Livre e Amazon Brasil com dedupe por URL."""
    half = max(2, limit // 2)
    mlb = collect_mercadolivre_signals(query, limit=half, vertical_id=vertical_id, http_get=http_get)
    amz = collect_amazon_signals(query, limit=limit - len(mlb), vertical_id=vertical_id, serper_fn=serper_fn)
    merged: List[RawSignal] = []
    seen: set[str] = set()
    for sig in [*mlb, *amz]:
        if sig.source_url not in seen:
            seen.add(sig.source_url)
            merged.append(sig)
    return merged[:limit]
