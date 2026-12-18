"""
MARCO ZERO — Coletor de Avaliações Reais da Google Play (`app_reviews.py`).

Extrai reviews reais em PT-BR (`buyer_review`, Classe D) de aplicativos
concorrentes e substitutos na vertical do estudo, balanceando notas 1–3 estrelas
(dores, falhas de implantação, suporte, preço) e 4–5 estrelas (critérios de valor).
"""
from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Optional, Tuple

from modules.prisma_engine.collectors.base import Collector, RawSignal, hash_author
from modules.prisma_engine.corpus_auditor import classify_app_relevance

logger = logging.getLogger("prisma.collectors.app_reviews")


class GooglePlayReviewsCollector(Collector):
    source = "google_play"
    territory = "experiencias"

    def __init__(
        self,
        *,
        search_fn: Optional[Callable[..., List[Dict[str, Any]]]] = None,
        reviews_fn: Optional[Callable[..., Tuple[List[Dict[str, Any]], Any]]] = None,
        max_apps_per_query: int = 2,
        b2b_only: bool = True,
        include_adjacent: bool = False,
        **kwargs: Any,
    ):
        super().__init__(**kwargs)
        self._search_fn = search_fn
        self._reviews_fn = reviews_fn
        self.max_apps_per_query = max(1, int(max_apps_per_query))
        self.b2b_only = bool(b2b_only)
        self.include_adjacent = bool(include_adjacent)

    def _resolve_apps_with_meta(self, query: str) -> List[Tuple[str, str, Dict[str, Any]]]:
        n_hits = max(self.max_apps_per_query * 4, 8) if self.b2b_only else self.max_apps_per_query
        try:
            if self._search_fn is not None:
                hits = list(self._search_fn(query, lang="pt", country="br", n_hits=n_hits) or [])
            else:
                from google_play_scraper import search  # type: ignore

                hits = list(search(query, lang="pt", country="br", n_hits=n_hits) or [])
        except Exception as exc:
            logger.debug("[app_reviews] search falhou em '%s': %s", query, exc)
            return []

        apps: List[Tuple[str, str, Dict[str, Any]]] = []
        seen: set[str] = set()
        for h in hits:
            aid = str(h.get("appId") or "").strip()
            title = str(h.get("title") or aid).strip()
            if not aid or aid in seen:
                continue
            genre_id = str(h.get("genreId") or h.get("genre") or "").strip()
            rel = classify_app_relevance(app_id=aid, title=title, genre_id=genre_id, query=query)
            tier = str(rel.get("relevance_tier") or "quarantine")
            if self.b2b_only:
                if tier in ("excluded", "quarantine"):
                    continue
                if tier == "adjacent_benchmark" and not self.include_adjacent:
                    continue
            seen.add(aid)
            apps.append((aid, title, rel))
            if len(apps) >= self.max_apps_per_query:
                break
        return apps

    def _resolve_app_ids(self, query: str) -> List[Tuple[str, str]]:
        return [(aid, title) for aid, title, _rel in self._resolve_apps_with_meta(query)]

    def _fetch_app_reviews(self, app_id: str, count_per_bucket: int, score_filter: Optional[int]) -> List[Dict[str, Any]]:
        try:
            collected: List[Dict[str, Any]] = []
            token: Any = None
            page_size = min(max(1, count_per_bucket), 200)
            max_pages = min(5, max(1, (count_per_bucket + 199) // 200))

            for _ in range(max_pages):
                if len(collected) >= count_per_bucket:
                    break
                remaining = count_per_bucket - len(collected)
                batch_count = min(page_size, remaining)
                kwargs: Dict[str, Any] = {
                    "lang": "pt",
                    "country": "br",
                    "count": batch_count,
                    "filter_score_with": score_filter,
                }
                if token is not None:
                    kwargs["continuation_token"] = token

                if self._reviews_fn is not None:
                    res, next_token = self._reviews_fn(app_id, **kwargs)
                else:
                    from google_play_scraper import Sort, reviews  # type: ignore

                    kwargs["sort"] = Sort.MOST_RELEVANT
                    res, next_token = reviews(app_id, **kwargs)

                batch = list(res or [])
                if not batch:
                    break
                collected.extend(batch)
                if next_token is None:
                    break
                token = next_token

            return collected[:count_per_bucket]
        except Exception as exc:
            logger.debug("[app_reviews] reviews falhou em %s (score=%s): %s", app_id, score_filter, exc)
            return []

    def _collect_single_query(
        self,
        query: str,
        limit: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RawSignal], Optional[str]]:
        apps = self._resolve_apps_with_meta(query)
        if not apps:
            return [], "google_play_no_matching_apps"

        signals: List[RawSignal] = []
        seen_texts: set[str] = set()
        per_app_target = max(12, limit // len(apps))

        # Mix: prioriza notas 1, 2, 3 (dores/churn) + 5 (critérios de valor)
        bucket_plan: List[Tuple[Optional[int], int]] = [
            (1, max(4, per_app_target // 4)),
            (2, max(4, per_app_target // 4)),
            (3, max(4, per_app_target // 4)),
            (5, max(4, per_app_target // 4)),
        ]

        for app_id, app_title, rel_info in apps:
            app_url = f"https://play.google.com/store/apps/details?id={app_id}"
            for score_filter, bucket_cnt in bucket_plan:
                raw_revs = self._fetch_app_reviews(app_id, bucket_cnt, score_filter)
                for r in raw_revs:
                    content = str(r.get("content") or "").strip()
                    if len(content) < 20:
                        continue
                    key = f"{app_id}:{content[:100].lower()}"
                    if key in seen_texts:
                        continue
                    seen_texts.add(key)

                    score = int(r.get("score") or score_filter or 3)
                    thumbs = int(r.get("thumbsUpCount") or 0)
                    ev_type = "objecao" if score <= 2 else ("dor" if score == 3 else "criterio")
                    voc_hint = "insatisfacao" if score <= 2 else ("pos_compra" if score == 3 else "experiencia")
                    pub_at = str(r.get("at") or "")[:10] or None
                    eng = thumbs + (25 if score <= 3 else 15)

                    signals.append(
                        RawSignal(
                            platform=self.source,
                            territory=self.territory,
                            source_url=app_url,
                            source_title=f"Google Play · {app_title[:120]} ({score}★)",
                            query=query,
                            text=f"[{app_title} · {score}/5] {content}"[:480],
                            author_hash=hash_author(r.get("userName")),
                            lang="pt",
                            published_at=pub_at,
                            engagement=eng,
                            evidence_type=ev_type,
                            context=f"Avaliação verificada de usuário real do app {app_title} ({score} estrelas)",
                            signal_class="buyer_review",
                            evidence_class="D_digital",
                            epistemic_level="E1_observed",
                            meta={
                                "rating": score,
                                "app_id": app_id,
                                "app_title": app_title,
                                "relevance_tier": rel_info.get("relevance_tier"),
                                "b2b_category": rel_info.get("b2b_category"),
                                "relevance_reason": rel_info.get("reason"),
                                "voc_plane_hint": voc_hint,
                            },
                        )
                    )
                    if len(signals) >= limit:
                        return signals, None

        deg = None if signals else "google_play_empty_reviews"
        return signals[:limit], deg
