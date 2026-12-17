"""
MARCO ZERO — Coletor de Pesquisa Secundária Qualificada (`Classe C`: OpenAlex + IBGE + Sebrae).

Fornece fundamentação científica, estatística oficial e relatórios setoriais
separados dos sinais digitais públicos (`Classe D`).
"""
from __future__ import annotations

import logging
import os
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests

from modules.prisma_engine.collectors.base import Collector, RawSignal

logger = logging.getLogger("prisma.collectors.secondary_research")


def reconstruct_openalex_abstract(inverted_index: Optional[Dict[str, List[int]]]) -> str:
    """Reconstrói o resumo contínuo a partir de `abstract_inverted_index` da API OpenAlex."""
    if not isinstance(inverted_index, dict) or not inverted_index:
        return ""
    pos_words: List[Tuple[int, str]] = []
    for word, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue
        for pos in positions:
            try:
                pos_words.append((int(pos), str(word)))
            except Exception:
                continue
    pos_words.sort(key=lambda pair: pair[0])
    return " ".join(w for _pos, w in pos_words).strip()


class SecondaryResearchCollector(Collector):
    source = "secondary_research"
    territory = "mercado"

    def __init__(self, http_get: Optional[Callable[..., Any]] = None, **kwargs: Any):
        super().__init__(**kwargs)
        self._http_get = http_get or requests.get

    def _collect_openalex(self, query: str, limit: int) -> List[RawSignal]:
        signals: List[RawSignal] = []
        try:
            resp = self._http_get(
                "https://api.openalex.org/works",
                params={"search": query, "per-page": max(3, min(limit, 10)), "sort": "cited_by_count:desc"},
                headers={"User-Agent": "MarcoZeroResearch/2.0 (mailto:research@marcozero.ai)"},
                timeout=12,
            )
            if getattr(resp, "status_code", 0) != 200:
                return []
            works = (resp.json() or {}).get("results") or []
            for w in works:
                title = str(w.get("display_name") or w.get("title") or "").strip()
                abstract = reconstruct_openalex_abstract(w.get("abstract_inverted_index"))
                year = w.get("publication_year")
                cited = int(w.get("cited_by_count") or 0)
                doi = str(w.get("doi") or w.get("id") or "https://openalex.org").strip()
                if not title:
                    continue
                body = f"{title} ({year or 's.d.'}, {cited} citações): {abstract}" if abstract else f"{title} ({year or 's.d.'}, {cited} citações)."
                signals.append(
                    RawSignal(
                        platform="openalex",
                        territory="mercado",
                        source_url=doi,
                        source_title=f"OpenAlex · {title[:150]}",
                        query=query,
                        text=body[:480],
                        lang=str(w.get("language") or "en")[:12],
                        published_at=str(year) if year else None,
                        engagement=min(100, max(25, cited // 5 + 25)),
                        evidence_type="criterio",
                        context="Literatura científica peer-reviewed (OpenAlex · Classe C)",
                        licence_basis="secondary_academic_open_access",
                        signal_class="competitor_offer",
                        evidence_class="C_secondary",
                        epistemic_level="E1_observed",
                        meta={"cited_by_count": cited, "publication_year": year},
                    )
                )
        except Exception as exc:
            logger.debug("[secondary_research] OpenAlex falhou em '%s': %s", query, exc)
        return signals

    def _collect_ibge(self, query: str, limit: int) -> List[RawSignal]:
        signals: List[RawSignal] = []
        try:
            resp = self._http_get(
                "https://servicodados.ibge.gov.br/api/v3/noticias/",
                params={"busca": query, "qtd": max(2, min(limit, 6))},
                timeout=10,
            )
            if getattr(resp, "status_code", 0) != 200:
                return []
            items = (resp.json() or {}).get("items") or []
            for it in items:
                title = str(it.get("titulo") or "").strip()
                intro = str(it.get("introducao") or "").strip()
                link = str(it.get("link") or "https://www.ibge.gov.br").strip()
                pub = str(it.get("data_publicacao") or "")[:10] or None
                if len(intro) < 20:
                    continue
                signals.append(
                    RawSignal(
                        platform="ibge",
                        territory="mercado",
                        source_url=link,
                        source_title=f"IBGE · {title[:150]}",
                        query=query,
                        text=f"{title}: {intro}"[:480],
                        lang="pt",
                        published_at=pub,
                        engagement=45,
                        evidence_type="criterio",
                        context="Estatística/pesquisa oficial pública (IBGE · Classe C)",
                        licence_basis="secondary_official_public_data",
                        signal_class="competitor_offer",
                        evidence_class="C_secondary",
                        epistemic_level="E1_observed",
                    )
                )
        except Exception as exc:
            logger.debug("[secondary_research] IBGE falhou em '%s': %s", query, exc)
        return signals

    def _collect_sebrae_serper(self, query: str, limit: int) -> List[RawSignal]:
        api_key = os.getenv("SERPER_API_KEY", "").strip()
        if not api_key or "PYTEST_CURRENT_TEST" in os.environ:
            return []
        signals: List[RawSignal] = []
        try:
            resp = requests.post(
                "https://google.serper.dev/search",
                headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
                json={
                    "q": f"(site:sebrae.com.br OR site:agenciasebrae.com.br) {query}",
                    "gl": "br",
                    "hl": "pt-br",
                    "num": max(3, min(limit, 8)),
                },
                timeout=10,
            )
            if resp.status_code != 200:
                return []
            for r in (resp.json() or {}).get("organic") or []:
                link = str(r.get("link") or "").strip()
                title = str(r.get("title") or "").strip()
                snippet = str(r.get("snippet") or "").strip()
                if "sebrae" in link.lower() and len(snippet) >= 25:
                    signals.append(
                        RawSignal(
                            platform="sebrae",
                            territory="mercado",
                            source_url=link,
                            source_title=f"Sebrae · {title[:150]}",
                            query=query,
                            text=f"{title}: {snippet}"[:480],
                            lang="pt",
                            engagement=42,
                            evidence_type="criterio",
                            context="Estudo setorial público (Sebrae · Classe C)",
                            licence_basis="secondary_official_public_data",
                            signal_class="competitor_offer",
                            evidence_class="C_secondary",
                            epistemic_level="E1_observed",
                        )
                    )
        except Exception as exc:
            logger.debug("[secondary_research] Sebrae Serper falhou em '%s': %s", query, exc)
        return signals

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        half = max(3, limit // 2)
        signals: List[RawSignal] = []
        signals.extend(self._collect_ibge(query, half))
        signals.extend(self._collect_sebrae_serper(query, half))
        signals.extend(self._collect_openalex(query, half))
        deg = None if signals else "secondary_research_empty"
        return signals[:limit], deg
