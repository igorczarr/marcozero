"""
Google Maps / Places Reviews Collector — PRISMA Harvest 2.0 (Fase 3 / Tier 3).
Coleta avaliações verificáveis de empresas concorrentes/locais via Serper
POST /places -> POST /reviews usando `cid` ou `fid`, filtrando ruído e marcando
como `buyer_review` / `D_digital` / `E1_observed`.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Callable, Dict, List, Optional

from modules.prisma_engine.collectors.base import RawSignal


def _default_serper_post(endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    if "PYTEST_CURRENT_TEST" in os.environ:
        return {}
    api_key = (os.getenv("SERPER_API_KEY") or "").strip()
    if not api_key:
        return {}
    url = f"https://google.serper.dev/{endpoint.lstrip('/')}"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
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
        return data if isinstance(data, dict) else {}
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return {}


def collect_gmaps_reviews(
    query: str,
    *,
    location: str = "",
    limit: int = 10,
    vertical_id: str = "",
    serper_post: Optional[Callable[[str, Dict[str, Any]], Dict[str, Any]]] = None,
) -> List[RawSignal]:
    """
    Descobre estabelecimentos via /places e coleta avaliações via /reviews (cid/fid).
    Respeita gate anti-rede em pytest salvo se `serper_post` for injetado.
    """
    clean_q = (query or "").strip()
    if not clean_q:
        return []
    post_fn = serper_post or _default_serper_post
    place_query = f"{clean_q} {location}".strip() if location else clean_q

    places_data = post_fn("places", {"q": place_query, "gl": "br", "hl": "pt-br", "num": 5})
    places = (places_data or {}).get("places") or []
    if not isinstance(places, list) or not places:
        return []

    signals: List[RawSignal] = []
    seen_texts: set[str] = set()

    for place in places[:4]:
        if len(signals) >= limit:
            break
        title = str(place.get("title") or "").strip()
        address = str(place.get("address") or "").strip()
        rating = place.get("rating")
        rating_count = place.get("ratingCount")
        cid = str(place.get("cid") or "").strip()
        fid = str(place.get("fid") or "").strip()
        website = str(place.get("website") or "").strip()
        place_url = website or (f"https://www.google.com/maps?cid={cid}" if cid else "https://www.google.com/maps")

        rev_payload: Dict[str, Any] = {"gl": "br", "hl": "pt-br"}
        if cid:
            rev_payload["cid"] = cid
        elif fid:
            rev_payload["fid"] = fid
        else:
            rev_payload = {}

        reviews: List[Dict[str, Any]] = []
        if rev_payload:
            rev_data = post_fn("reviews", rev_payload)
            raw_reviews = (rev_data or {}).get("reviews") or []
            if isinstance(raw_reviews, list):
                reviews = raw_reviews

        if reviews:
            for rv in reviews[:4]:
                snippet = str(rv.get("snippet") or rv.get("text") or "").strip()
                stars = rv.get("rating")
                if len(snippet) < 20:
                    continue
                dedupe_key = f"{title}:{snippet[:60].lower()}"
                if dedupe_key in seen_texts:
                    continue
                seen_texts.add(dedupe_key)
                star_txt = f"Nota {stars}/5" if stars is not None else "Avaliação Google Maps"
                ev_type = "objecao" if (isinstance(stars, (int, float)) and stars <= 3) else "experiencia"
                signals.append(
                    RawSignal(
                        platform="google_business",
                        territory="experiencias",
                        source_url=place_url,
                        source_title=f"Google Maps — {title[:140]}",
                        query=clean_q,
                        text=f"[{title} | {star_txt}] {snippet}"[:650],
                        engagement=30,
                        evidence_type=ev_type,
                        context=f"Avaliação de cliente no Google Maps ({address or location or 'Brasil'})",
                        signal_class="buyer_review",
                        evidence_class="D_digital",
                        epistemic_level="E1_observed",
                        vertical_id=vertical_id,
                    )
                )
                if len(signals) >= limit:
                    break
        elif title and (rating is not None or address):
            summary_txt = f"Empresa listada no Google Maps: {title} ({address}). Nota média {rating} ({rating_count or 0} avaliações)."
            if summary_txt not in seen_texts:
                seen_texts.add(summary_txt)
                signals.append(
                    RawSignal(
                        platform="google_business",
                        territory="experiencias",
                        source_url=place_url,
                        source_title=f"Google Maps — {title[:140]}",
                        query=clean_q,
                        text=summary_txt[:650],
                        engagement=int(rating_count or 10) if str(rating_count or "").isdigit() else 10,
                        evidence_type="concorrente",
                        context=f"Presença comercial Google Maps ({address or location or 'Brasil'})",
                        signal_class="competitor_offer",
                        evidence_class="D_digital",
                        epistemic_level="E1_observed",
                        vertical_id=vertical_id,
                    )
                )

    return signals[:limit]
