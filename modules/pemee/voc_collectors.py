"""PEMEE — Coletores eticos de Netnografia / VoC (YouTube API v3, Reviews, X e Instagram via Apify)."""
from __future__ import annotations

import hashlib
import logging
import os
import re
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Sequence

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from modules.pemee.public_fetcher import PublicFetchResult, extract_funnel_signals, fetch_public_url, segment_raw_text
from modules.pemee.study_coder import is_voc_spam_or_noise

_YT_BASE = "https://www.googleapis.com/youtube/v3"
_logger = logging.getLogger(__name__)
_EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
_CPF_RE = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
_PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,3}\)?[\s.-]?\d{4,5}[\s.-]\d{4}\b")
_MENTION_RE = re.compile(r"(?<!\w)@[A-Za-z0-9_.]{2,}")
_PLATFORM_PREFIX = {"youtube": "yt", "x": "x", "instagram": "ig", "reviews": "rev"}


class VocSignal(BaseModel):
    platform: str
    catalog_source_id: str
    source_url: str
    source_title: str = ""
    text: str
    pseudonymized_author: str
    surface: str = "comentarios"
    published_at: Optional[datetime] = None
    engagement: int = 0
    metadata: Dict[str, Any] = Field(default_factory=dict)


def pseudonymize_author(platform: str, raw_author: str) -> str:
    """Gera pseudonimo deterministico SHA-256 curto sem preservar nome ou @handle real (LGPD)."""
    plat = (platform or "voc").strip().lower()
    prefix = _PLATFORM_PREFIX.get(plat, re.sub(r"[^a-z0-9]", "", plat)[:4] or "voc")
    seed = f"{plat}:{(raw_author or 'anonymous').strip().lower()}"
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}_{digest}"


def scrub_voc_pii(text: str) -> str:
    """Remove/mascara e-mails, CPFs, telefones e @mentions de textos publicos (LGPD)."""
    cleaned = _EMAIL_RE.sub("[redacted]", text or "")
    cleaned = _CPF_RE.sub("[redacted]", cleaned)
    cleaned = _PHONE_RE.sub("[redacted]", cleaned)
    cleaned = _MENTION_RE.sub("[redacted]", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _parse_dt(raw: Any) -> Optional[datetime]:
    if not raw:
        return None
    s = str(raw).strip()
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        try:
            return datetime.strptime(s, "%a %b %d %H:%M:%S %z %Y")
        except ValueError:
            return None


def _get_apify_client(apify_token: Optional[str], apify_client: Optional[Any]) -> Any:
    if apify_client is not None:
        return apify_client
    token = (apify_token or os.getenv("APIFY_TOKEN") or "").strip()
    if not token and apify_token is None:
        load_dotenv()
        token = (os.getenv("APIFY_TOKEN") or "").strip()
    if not token:
        raise PermissionError("APIFY_TOKEN obrigatorio para coleta licenciada em redes sociais.")
    from apify_client import ApifyClient

    return ApifyClient(token)


def collect_youtube_voc(
    queries: Sequence[str],
    *,
    max_videos_per_query: int = 4,
    max_comments_per_video: int = 15,
    include_transcripts: bool = False,
    relevance_language: str = "pt",
    api_key: Optional[str] = None,
    client: Optional[httpx.Client] = None,
) -> List[VocSignal]:
    """Coleta comentarios e (opcionalmente) transcricoes via YouTube Data API v3 oficial."""
    key = (api_key or os.getenv("YOUTUBE_API_KEY") or "").strip()
    if not key and api_key is None:
        load_dotenv()
        key = (os.getenv("YOUTUBE_API_KEY") or "").strip()
    if not key:
        raise PermissionError("YOUTUBE_API_KEY obrigatoria para coleta oficial do YouTube.")

    owns_client = client is None
    http = client or httpx.Client(timeout=15.0)
    signals: List[VocSignal] = []
    seen_videos: set[str] = set()
    try:
        for query in (q.strip() for q in queries if q and q.strip()):
            sr = http.get(
                f"{_YT_BASE}/search",
                params={
                    "part": "snippet", "q": query, "type": "video",
                    "relevanceLanguage": relevance_language,
                    "maxResults": min(max(1, max_videos_per_query), 10), "key": key,
                },
                timeout=15.0,
            )
            if sr.status_code in {401, 403}:
                raise RuntimeError(f"YouTube API recusou busca (HTTP {sr.status_code}): verifique chave/quota.")
            sr.raise_for_status()
            for item in (sr.json().get("items") or []):
                vid = str((item.get("id") or {}).get("videoId") or "").strip()
                if not vid or vid in seen_videos:
                    continue
                seen_videos.add(vid)
                title = str((item.get("snippet") or {}).get("title") or "").strip()
                v_url = f"https://www.youtube.com/watch?v={vid}"
                cr = http.get(
                    f"{_YT_BASE}/commentThreads",
                    params={
                        "part": "snippet", "videoId": vid, "order": "relevance",
                        "textFormat": "plainText",
                        "maxResults": min(max(1, max_comments_per_video), 50), "key": key,
                    },
                    timeout=15.0,
                )
                if cr.status_code == 403 and "commentsDisabled" in (cr.text or ""):
                    continue
                if cr.status_code in {401, 403}:
                    raise RuntimeError(f"YouTube API recusou comentarios (HTTP {cr.status_code}): verifique chave/quota.")
                if cr.status_code == 200:
                    for thread in (cr.json().get("items") or []):
                        snip = ((thread.get("snippet") or {}).get("topLevelComment") or {}).get("snippet") or {}
                        clean_text = scrub_voc_pii(str(snip.get("textDisplay") or snip.get("textOriginal") or ""))
                        if len(clean_text) < 35 or is_voc_spam_or_noise(clean_text):
                            continue
                        raw_auth = str(snip.get("authorDisplayName") or thread.get("id") or "anon")
                        signals.append(VocSignal(
                            platform="youtube", catalog_source_id="youtube_public_voc",
                            source_url=v_url, source_title=title, text=clean_text,
                            pseudonymized_author=pseudonymize_author("youtube", raw_auth),
                            surface="comentarios", published_at=_parse_dt(snip.get("publishedAt")),
                            engagement=int(snip.get("likeCount") or 0), metadata={"query": query, "video_id": vid},
                        ))
                if include_transcripts:
                    try:
                        from youtube_transcript_api import YouTubeTranscriptApi

                        fetched = YouTubeTranscriptApi().fetch(vid, languages=["pt", "pt-BR", "en"])
                        full_txt = " ".join(getattr(seg, "text", "") for seg in fetched).strip()
                        for block in segment_raw_text(scrub_voc_pii(full_txt), max_chars=700, max_blocks=2):
                            if len(block) >= 60:
                                signals.append(VocSignal(
                                    platform="youtube", catalog_source_id="youtube_public_voc",
                                    source_url=v_url, source_title=title, text=block,
                                    pseudonymized_author=pseudonymize_author("youtube", f"transcript_{vid}"),
                                    surface="transcricoes", metadata={"query": query, "video_id": vid, "kind": "transcript"},
                                ))
                    except Exception as exc:  # noqa: BLE001 — transcricao opcional pode nao existir
                        _logger.debug("Transcricao YouTube indisponivel para %s: %s", vid, exc)
    finally:
        if owns_client:
            http.close()
    return signals


def collect_x_voc_apify(
    queries: Sequence[str], *, max_items: int = 25, lang: str = "pt",
    actor_id: Optional[str] = None, apify_token: Optional[str] = None, apify_client: Optional[Any] = None,
) -> List[VocSignal]:
    """Coleta discussoes publicas no X via provedor licenciado Apify (sem login burner)."""
    clean_queries = [q.strip() for q in queries if q and q.strip()]
    if not clean_queries:
        return []
    client = _get_apify_client(apify_token, apify_client)
    cap = min(max(1, max_items), 100)
    actor = (actor_id or os.getenv("PEMEE_APIFY_X_ACTOR") or "apidojo/tweet-scraper").strip()
    run = client.actor(actor).call(
        run_input={"searchTerms": clean_queries, "maxItems": cap, "tweetLanguage": lang, "sort": "Top"},
        timeout_secs=60,
    )
    dataset_id = (run or {}).get("defaultDatasetId")
    if not dataset_id:
        return []
    signals: List[VocSignal] = []
    for item in client.dataset(dataset_id).iterate_items():
        if not isinstance(item, dict):
            continue
        clean_text = scrub_voc_pii(str(item.get("full_text") or item.get("text") or ""))
        if len(clean_text) < 35:
            continue
        author_obj = item.get("author") if isinstance(item.get("author"), dict) else {}
        user_obj = item.get("user") if isinstance(item.get("user"), dict) else {}
        raw_author = str(author_obj.get("userName") or user_obj.get("screen_name") or item.get("id") or "anon")
        tweet_url = str(item.get("url") or item.get("twitterUrl") or "https://x.com/search").strip()
        signals.append(VocSignal(
            platform="x", catalog_source_id="x_social_licensed", source_url=tweet_url,
            source_title="Discussao publica X", text=clean_text,
            pseudonymized_author=pseudonymize_author("x", raw_author), surface="comentarios",
            published_at=_parse_dt(item.get("createdAt") or item.get("created_at")),
            engagement=int(item.get("likeCount") or item.get("favorite_count") or 0),
            metadata={"actor": actor, "lang": lang},
        ))
    return signals


def collect_instagram_voc_apify(
    targets: Sequence[str], *, max_items: int = 15, actor_id: Optional[str] = None,
    apify_token: Optional[str] = None, apify_client: Optional[Any] = None,
) -> List[VocSignal]:
    """Coleta legendas e comentarios publicos do Instagram via Apify licenciado."""
    urls = [
        t.strip() if t.strip().startswith("http") else f"https://www.instagram.com/{t.strip().lstrip('@').strip('/')}/"
        for t in targets if t and t.strip()
    ]
    if not urls:
        return []
    client = _get_apify_client(apify_token, apify_client)
    cap = min(max(1, max_items), 50)
    actor = (actor_id or os.getenv("PEMEE_APIFY_IG_ACTOR") or "apify/instagram-scraper").strip()
    run = client.actor(actor).call(
        run_input={"directUrls": urls, "resultsType": "posts", "resultsLimit": cap},
        timeout_secs=60,
    )
    dataset_id = (run or {}).get("defaultDatasetId")
    if not dataset_id:
        return []
    signals: List[VocSignal] = []
    for item in client.dataset(dataset_id).iterate_items():
        if not isinstance(item, dict):
            continue
        post_url = str(item.get("url") or urls[0]).strip()
        owner = str(item.get("ownerUsername") or post_url)
        caption = scrub_voc_pii(str(item.get("caption") or ""))
        if len(caption) >= 35:
            signals.append(VocSignal(
                platform="instagram", catalog_source_id="instagram_social_licensed",
                source_url=post_url, source_title="Post publico Instagram", text=caption[:800],
                pseudonymized_author=pseudonymize_author("instagram", owner), surface="redes_sociais",
                published_at=_parse_dt(item.get("timestamp")), engagement=int(item.get("likesCount") or 0),
                metadata={"actor": actor, "kind": "post_caption"},
            ))
        for c in (item.get("latestComments") or [])[:5]:
            if not isinstance(c, dict):
                continue
            ctext = scrub_voc_pii(str(c.get("text") or ""))
            if len(ctext) < 35:
                continue
            signals.append(VocSignal(
                platform="instagram", catalog_source_id="instagram_social_licensed",
                source_url=post_url, source_title="Comentario publico Instagram", text=ctext[:600],
                pseudonymized_author=pseudonymize_author("instagram", str(c.get("ownerUsername") or c.get("id") or "anon")),
                surface="comentarios", published_at=_parse_dt(c.get("timestamp")),
                engagement=int(c.get("likesCount") or 0), metadata={"actor": actor, "kind": "comment"},
            ))
    return signals


def collect_public_reviews_url(
    url: str, *, catalog_source_id: str = "public_reviews_voc",
    fetcher: Optional[Callable[[str], PublicFetchResult]] = None,
) -> List[VocSignal]:
    """Coleta avaliacoes/reclamacoes publicas respeitando anti-SSRF, robots.txt e anti-bot sem bypass."""
    res = (fetcher or fetch_public_url)(url)
    sigs = extract_funnel_signals(res.raw_html, res.final_url)
    blocks = sigs.excerpt_candidates or segment_raw_text(res.plain_text, max_chars=700, max_blocks=15)
    out: List[VocSignal] = []
    for idx, raw_block in enumerate(blocks[:15]):
        clean = scrub_voc_pii(raw_block)
        if len(clean) < 35:
            continue
        out.append(VocSignal(
            platform="reviews", catalog_source_id=catalog_source_id,
            source_url=res.final_url, source_title=sigs.title or "Avaliacoes publicas",
            text=clean, pseudonymized_author=pseudonymize_author("reviews", f"{res.final_url}#{idx}"),
            surface="reviews", published_at=res.fetched_at,
            metadata={"robots_allowed": res.robots_allowed, "http_status": res.status_code},
        ))
    return out
