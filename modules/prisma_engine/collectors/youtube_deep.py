"""
MARCO ZERO — Coletor Profundo de Comentários PT-BR do YouTube (`youtube_deep.py`).

Descobre vídeos relevantes em PT-BR via YouTube Data API v3 (`search` + `videos`),
filtra o idioma do vídeo ANTES de baixar comentários (eliminando vazamento de outros
idiomas na origem) e pagina até centenas de comentários reais via
`youtube-comment-downloader` sem consumir cota de `commentThreads` da API oficial.
"""
from __future__ import annotations

import logging
import os
import re
from typing import Any, Dict, List, Optional

import requests

from modules.persona_engine.extractors.youtube_massive_extractor import YoutubeMassiveExtractorV3
from modules.prisma_engine.collectors.base import RawSignal, hash_author, infer_evidence_type
from modules.prisma_engine.lake import detect_language_fast

logger = logging.getLogger("prisma.collectors.youtube_deep")
_RE_YT_VID = re.compile(r"(?:youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{11})")


def _parse_votes(raw_votes: Any) -> int:
    if isinstance(raw_votes, (int, float)):
        return int(raw_votes)
    s = str(raw_votes or "").strip().lower().replace(",", ".")
    if not s:
        return 0
    try:
        if s.endswith("k") or "mil" in s:
            num = float(s.replace("k", "").replace("mil", "").strip())
            return int(num * 1000)
        return int(float(s))
    except Exception:
        return 0


def _download_comments_via_downloader(video_url: str, max_comments: int) -> List[Dict[str, Any]]:
    """Pagina comentários reais de um vídeo via `youtube_comment_downloader` (custo zero de API)."""
    from youtube_comment_downloader import SORT_BY_POPULAR, YoutubeCommentDownloader  # type: ignore

    downloader = YoutubeCommentDownloader()
    rows: List[Dict[str, Any]] = []
    for item in downloader.get_comments_from_url(video_url, sort_by=SORT_BY_POPULAR):
        txt = str(item.get("text") or "").strip()
        if len(txt) < 18:
            continue
        rows.append(
            {
                "text": txt,
                "author": item.get("author"),
                "like_count": _parse_votes(item.get("votes")),
                "published_at": str(item.get("time_parsed") or item.get("time") or "")[:10] or None,
            }
        )
        if len(rows) >= max_comments:
            break
    return rows


def _discover_videos_via_serper(query: str, max_videos: int) -> List[Dict[str, str]]:
    """Fallback de descoberta de vídeos BR via Serper `/videos` quando a YouTube Search API bate 429."""
    api_key = os.getenv("SERPER_API_KEY", "").strip()
    if not api_key or "PYTEST_CURRENT_TEST" in os.environ:
        return []
    try:
        resp = requests.post(
            "https://google.serper.dev/videos",
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            json={"q": f"{query} brasil", "gl": "br", "hl": "pt-br", "num": max(8, min(max_videos * 2, 20))},
            timeout=12,
        )
        items = ((resp.json() or {}).get("videos") or []) if resp.status_code == 200 else []
        if not items:
            resp2 = requests.post(
                "https://google.serper.dev/search",
                headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
                json={"q": f"site:youtube.com/watch {query}", "gl": "br", "hl": "pt-br", "num": max(8, min(max_videos * 2, 20))},
                timeout=12,
            )
            items = ((resp2.json() or {}).get("organic") or []) if resp2.status_code == 200 else []

        found: List[Dict[str, str]] = []
        seen: set[str] = set()
        for r in items:
            link = str(r.get("link") or "")
            m = _RE_YT_VID.search(link)
            if not m:
                continue
            vid = m.group(1)
            if vid in seen:
                continue
            seen.add(vid)
            found.append(
                {
                    "video_id": vid,
                    "title": str(r.get("title") or "").replace(" - YouTube", "").strip(),
                    "description": str(r.get("snippet") or "").strip(),
                    "discovery_source": "serper_br",
                }
            )
            if len(found) >= max_videos:
                break
        return found
    except Exception as exc:
        logger.debug("[youtube_deep] Serper discovery falhou em '%s': %s", query, exc)
        return []


def extract_youtube_deep_signals(
    query: str,
    *,
    max_videos: int = 8,
    max_comments_per_video: int = 120,
    api_key: Optional[str] = None,
    extractor: Optional[YoutubeMassiveExtractorV3] = None,
    downloader_fn: Optional[Any] = None,
    serper_video_fn: Optional[Any] = None,
) -> List[RawSignal]:
    """Extrai sinais PT-BR paginados de comentários de vídeos relevantes do YouTube."""
    ext = extractor or YoutubeMassiveExtractorV3(api_key=api_key)
    max_v = max(1, min(int(max_videos), 25))

    video_ids: List[str] = []
    details: Dict[str, Any] = {}
    if ext.youtube:
        video_ids = ext._search_videos(
            query,
            order="relevance",
            max_results=max_v,
            language="pt",
            market="BR",
        )
        if video_ids:
            details = ext._get_videos_details(video_ids)

    # Se a YouTube Search API bateu 429 ou está sem chave, descobre vídeos via Serper (sem gastar cota YT Search!)
    if not video_ids:
        serper_fn = serper_video_fn or _discover_videos_via_serper
        serper_vids = list(serper_fn(query, max_v) or [])
        for sv in serper_vids:
            vid = str(sv.get("video_id") or "").strip()
            if vid:
                video_ids.append(vid)
                details[vid] = sv

    if not video_ids:
        return []

    signals: List[RawSignal] = []
    dl_fn = downloader_fn or _download_comments_via_downloader

    for vid in video_ids:
        info = details.get(vid) or {}
        vtitle = str(info.get("title") or f"Vídeo sobre {query}").strip()
        vdesc = str(info.get("description") or "")[:240]
        from_serper = info.get("discovery_source") == "serper_br"
        # Barreira na origem: pula vídeo em espanhol; vídeos via Serper podem vir com título auto-traduzido para EN
        # pelo Google US, então nesses casos validamos o idioma comentário a comentário abaixo.
        detected_vid_lang = detect_language_fast(f"{vtitle} {vdesc}", context_title=vtitle)
        if detected_vid_lang == "es" or (not from_serper and detected_vid_lang != "pt"):
            logger.info("[youtube_deep] Vídeo %s ignorado (idioma=%s): %s", vid, detected_vid_lang, vtitle[:70])
            continue

        video_url = f"https://www.youtube.com/watch?v={vid}"
        comments: List[Dict[str, Any]] = []
        try:
            comments = list(dl_fn(video_url, max_comments_per_video) or [])
        except Exception as exc:
            logger.debug("[youtube_deep] Downloader falhou em %s (%s); usando API commentThreads.", vid, exc)

        if not comments:
            comments = ext._get_comments(vid, min(100, max_comments_per_video))

        for c in comments[:max_comments_per_video]:
            txt = str(c.get("text") or "").strip()
            if len(txt) < 18:
                continue
            if detect_language_fast(txt) != "pt":
                continue
            signals.append(
                RawSignal(
                    platform="youtube",
                    territory="voz_consumidor",
                    source_url=video_url,
                    source_title=vtitle[:180],
                    query=query,
                    text=txt[:480],
                    author_hash=hash_author(c.get("author")),
                    published_at=str(c.get("published_at") or "")[:10] or None,
                    engagement=int(c.get("like_count") or 0),
                    evidence_type=infer_evidence_type(txt, default="linguagem"),
                    context=f"Comentário de espectador em '{vtitle[:70]}'",
                    signal_class="spontaneous_voice",
                    evidence_class="D_digital",
                    epistemic_level="E1_observed",
                )
            )
    return signals
