"""
MARCO ZERO — Coletor Profundo do Reddit (PRAW OAuth + Arctic Shift API BR) (`reddit_deep.py`).

Substitui a busca rasa `site:reddit.com` por extração real de posts e árvores de
comentários em comunidades brasileiras relevantes, sem contas burner.
"""
from __future__ import annotations

import logging
import os
import re
import time
from datetime import datetime, timezone
from typing import Any, Callable, List, Optional, Sequence, Tuple

import requests

from modules.prisma_engine.collectors.base import RawSignal, hash_author, infer_evidence_type

logger = logging.getLogger("prisma.collectors.reddit_deep")

DEFAULT_BR_SUBREDDITS: Tuple[str, ...] = (
    "empreendedorismo",
    "MarketingDigitalBR",
    "MicroSaaSBR",
    "investimentos",
    "brdev",
    "brasil",
)
ARCTIC_SHIFT_BASE = "https://arctic-shift.photon-reddit.com/api"
USER_AGENT = "MarcoZeroResearch/2.0 (Strategic Market Intelligence)"
_RE_POST_ID = re.compile(r"reddit\.com/r/([^/]+)/comments/([a-z0-9]+)", re.IGNORECASE)


def _format_utc(ts: Any) -> Optional[str]:
    try:
        if ts is None:
            return None
        return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d")
    except Exception:
        return None


def _collect_via_praw(
    query: str,
    *,
    subreddits: Sequence[str],
    limit: int,
) -> List[RawSignal]:
    cid = os.getenv("REDDIT_CLIENT_ID", "").strip()
    csec = os.getenv("REDDIT_CLIENT_SECRET", "").strip()
    if not cid or not csec:
        return []
    try:
        import praw  # type: ignore

        reddit = praw.Reddit(
            client_id=cid,
            client_secret=csec,
            user_agent=USER_AGENT,
        )
        signals: List[RawSignal] = []
        per_sub = max(5, limit // max(1, len(subreddits)))
        for sub_name in subreddits:
            sub = reddit.subreddit(sub_name)
            for submission in sub.search(query, limit=min(25, per_sub), sort="relevance"):
                title = str(getattr(submission, "title", "") or "").strip()
                body = str(getattr(submission, "selftext", "") or "").strip()
                combined = f"{title} — {body}" if body else title
                if len(combined) >= 24:
                    signals.append(
                        RawSignal(
                            platform="reddit",
                            territory="voz_consumidor",
                            source_url=f"https://www.reddit.com{getattr(submission, 'permalink', '')}",
                            source_title=f"r/{sub_name} · {title[:120]}",
                            query=query,
                            text=combined[:480],
                            author_hash=hash_author(str(getattr(submission, "author", "") or "")),
                            published_at=_format_utc(getattr(submission, "created_utc", None)),
                            engagement=max(5, int(getattr(submission, "score", 0) or 0) + 10),
                            evidence_type=infer_evidence_type(combined, default="dor"),
                            context=f"Relato oficial via PRAW em r/{sub_name}",
                            signal_class="spontaneous_voice",
                            evidence_class="D_digital",
                            epistemic_level="E1_observed",
                        )
                    )
                if len(signals) >= limit:
                    return signals
        return signals
    except Exception as exc:
        logger.debug("[reddit_deep] PRAW indisponível ou falhou: %s", exc)
        return []


def _discover_post_ids_via_serper(
    query: str,
    *,
    subreddits: Sequence[str],
    num: int = 10,
) -> List[Tuple[str, str, str, str]]:
    """Descobre threads BR via Serper (`site:reddit.com/r/...`) retornando `(sub, post_id, url, snippet)`."""
    api_key = os.getenv("SERPER_API_KEY", "").strip()
    if not api_key or "PYTEST_CURRENT_TEST" in os.environ:
        return []
    sub_scope = " OR ".join(f"site:reddit.com/r/{s}" for s in subreddits[:4])
    try:
        resp = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            json={"q": f"({sub_scope}) {query}", "gl": "br", "hl": "pt-br", "num": max(5, min(num, 20))},
            timeout=12,
        )
        if resp.status_code != 200:
            return []
        found: List[Tuple[str, str, str, str]] = []
        seen: set[str] = set()
        for r in (resp.json() or {}).get("organic") or []:
            link = str(r.get("link") or "").strip()
            title = str(r.get("title") or "").strip()
            snippet = str(r.get("snippet") or "").strip()
            m = _RE_POST_ID.search(link)
            if m:
                sub_name, post_id = m.group(1), m.group(2)
                if post_id not in seen:
                    seen.add(post_id)
                    found.append((sub_name, post_id, link, f"{title}: {snippet}"))
        return found
    except Exception as exc:
        logger.debug("[reddit_deep] Serper discovery falhou em '%s': %s", query, exc)
        return []


def _collect_comments_by_link_ids(
    threads: Sequence[Tuple[str, str, str, str]],
    *,
    query: str,
    limit: int,
    get_fn: Optional[Callable[..., Any]] = None,
) -> List[RawSignal]:
    """Busca árvores reais de comentários no Arctic Shift via lookup indexado por `link_id`."""
    http_get = get_fn or requests.get
    headers = {"User-Agent": USER_AGENT}
    signals: List[RawSignal] = []
    seen_ids: set[str] = set()

    for sub_name, post_id, post_url, post_txt in threads:
        if len(signals) >= limit:
            break
        if len(post_txt) >= 24:
            signals.append(
                RawSignal(
                    platform="reddit",
                    territory="voz_consumidor",
                    source_url=post_url,
                    source_title=f"r/{sub_name} · thread",
                    query=query,
                    text=post_txt[:480],
                    engagement=22,
                    evidence_type=infer_evidence_type(post_txt, default="dor"),
                    context=f"Tópico brasileiro em r/{sub_name}",
                    signal_class="spontaneous_voice",
                    evidence_class="D_digital",
                    epistemic_level="E1_observed",
                )
            )
        try:
            resp = http_get(
                f"{ARCTIC_SHIFT_BASE}/comments/search",
                params={"link_id": post_id, "limit": min(40, max(10, limit // max(1, len(threads))))},
                headers=headers,
                timeout=12,
            )
            if getattr(resp, "status_code", 0) == 200:
                comments = (resp.json() or {}).get("data") or []
                for c in comments:
                    cid = str(c.get("id") or "")
                    if cid and cid in seen_ids:
                        continue
                    if cid:
                        seen_ids.add(cid)
                    body = str(c.get("body") or "").strip()
                    if not body or body in ("[deleted]", "[removed]") or len(body) < 24:
                        continue
                    permalink = str(c.get("permalink") or f"/r/{sub_name}/comments/{post_id}/")
                    signals.append(
                        RawSignal(
                            platform="reddit",
                            territory="voz_consumidor",
                            source_url=f"https://www.reddit.com{permalink}",
                            source_title=f"r/{sub_name} · comentário real ({post_id})",
                            query=query,
                            text=body[:480],
                            author_hash=hash_author(c.get("author")),
                            published_at=_format_utc(c.get("created_utc")),
                            engagement=max(5, int(c.get("score") or 0) + 10),
                            evidence_type=infer_evidence_type(body, default="dor"),
                            context=f"Comentário real em thread r/{sub_name} (Arctic Shift link_id)",
                            signal_class="spontaneous_voice",
                            evidence_class="D_digital",
                            epistemic_level="E1_observed",
                        )
                    )
                    if len(signals) >= limit:
                        break
        except Exception as exc:
            logger.debug("[reddit_deep] Arctic Shift link_id=%s falhou: %s", post_id, exc)

        if get_fn is None:
            time.sleep(0.8)

    return signals[:limit]


def _collect_via_arctic_shift(
    query: str,
    *,
    subreddits: Sequence[str],
    limit: int,
    get_fn: Optional[Callable[..., Any]] = None,
) -> List[RawSignal]:
    http_get = get_fn or requests.get
    headers = {"User-Agent": USER_AGENT}
    signals: List[RawSignal] = []
    seen_ids: set[str] = set()
    per_sub = max(10, min(50, limit // max(1, min(len(subreddits), 4))))

    for sub in subreddits:
        if len(signals) >= limit:
            break
        # 1. Posts escopados por subreddit (Arctic Shift exige parâmetro de escopo!)
        try:
            resp = http_get(
                f"{ARCTIC_SHIFT_BASE}/posts/search",
                params={"subreddit": sub, "query": query, "limit": per_sub, "sort": "desc"},
                headers=headers,
                timeout=12,
            )
            if getattr(resp, "status_code", 0) == 200:
                posts = (resp.json() or {}).get("data") or []
                for p in posts:
                    pid = str(p.get("id") or "")
                    if pid in seen_ids:
                        continue
                    seen_ids.add(pid)
                    title = str(p.get("title") or "").strip()
                    selftext = str(p.get("selftext") or "").strip()
                    if selftext in ("[deleted]", "[removed]"):
                        selftext = ""
                    txt = f"{title}: {selftext}" if selftext else title
                    if len(txt) < 24:
                        continue
                    permalink = str(p.get("permalink") or f"/r/{sub}")
                    signals.append(
                        RawSignal(
                            platform="reddit",
                            territory="voz_consumidor",
                            source_url=f"https://www.reddit.com{permalink}",
                            source_title=f"r/{sub} · {title[:120]}",
                            query=query,
                            text=txt[:480],
                            author_hash=hash_author(p.get("author")),
                            published_at=_format_utc(p.get("created_utc")),
                            engagement=max(5, int(p.get("score") or 0) + 10),
                            evidence_type=infer_evidence_type(txt, default="dor"),
                            context=f"Discussão real em r/{sub} (Arctic Shift)",
                            signal_class="spontaneous_voice",
                            evidence_class="D_digital",
                            epistemic_level="E1_observed",
                        )
                    )
                    if len(signals) >= limit:
                        break
        except Exception as exc:
            logger.debug("[reddit_deep] Arctic Shift posts falhou em r/%s: %s", sub, exc)

        if len(signals) >= limit:
            break
        if get_fn is None:
            time.sleep(0.25)

        # 2. Comentários escopados por subreddit + termo
        try:
            c_resp = http_get(
                f"{ARCTIC_SHIFT_BASE}/comments/search",
                params={"subreddit": sub, "body": query, "limit": per_sub, "sort": "desc"},
                headers=headers,
                timeout=12,
            )
            if getattr(c_resp, "status_code", 0) == 200:
                comments = (c_resp.json() or {}).get("data") or []
                for c in comments:
                    cid = str(c.get("id") or "")
                    if cid in seen_ids:
                        continue
                    seen_ids.add(cid)
                    body = str(c.get("body") or "").strip()
                    if not body or body in ("[deleted]", "[removed]") or len(body) < 24:
                        continue
                    permalink = str(c.get("permalink") or f"/r/{sub}")
                    signals.append(
                        RawSignal(
                            platform="reddit",
                            territory="voz_consumidor",
                            source_url=f"https://www.reddit.com{permalink}",
                            source_title=f"r/{sub} · comentário sobre {query}",
                            query=query,
                            text=body[:480],
                            author_hash=hash_author(c.get("author")),
                            published_at=_format_utc(c.get("created_utc")),
                            engagement=max(5, int(c.get("score") or 0) + 10),
                            evidence_type=infer_evidence_type(body, default="dor"),
                            context=f"Comentário espontâneo em r/{sub} (Arctic Shift)",
                            signal_class="spontaneous_voice",
                            evidence_class="D_digital",
                            epistemic_level="E1_observed",
                        )
                    )
                    if len(signals) >= limit:
                        break
        except Exception as exc:
            logger.debug("[reddit_deep] Arctic Shift comments falhou em r/%s: %s", sub, exc)

        if get_fn is None:
            time.sleep(0.25)

    return signals[:limit]


def collect_reddit_deep(
    query: str,
    *,
    limit: int = 60,
    subreddits: Optional[Sequence[str]] = None,
    get_fn: Optional[Callable[..., Any]] = None,
    threads_override: Optional[Sequence[Tuple[str, str, str, str]]] = None,
) -> Tuple[List[RawSignal], Optional[str]]:
    """Coleta relatos e comentários reais do Reddit via PRAW, Serper->Arctic Shift (link_id) e Arctic Shift."""
    subs = tuple(subreddits) if subreddits else DEFAULT_BR_SUBREDDITS
    signals = _collect_via_praw(query, subreddits=subs, limit=limit)
    if len(signals) < limit:
        threads = list(threads_override) if threads_override is not None else _discover_post_ids_via_serper(query, subreddits=subs, num=10)
        if threads:
            rem = limit - len(signals)
            signals.extend(_collect_comments_by_link_ids(threads, query=query, limit=rem, get_fn=get_fn))
    if not signals and threads_override is None:
        rem = limit - len(signals)
        as_sigs = _collect_via_arctic_shift(query, subreddits=subs[:2], limit=rem, get_fn=get_fn)
        signals.extend(as_sigs)
    deg = None if signals else "reddit_deep_no_matches"
    return signals[:limit], deg
