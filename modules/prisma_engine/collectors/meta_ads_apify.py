"""MARCO ZERO — Coletor da Biblioteca de Anúncios da Meta via Apify (`meta_ads_apify.py`).

Captura anúncios ativos no Brasil (`country=BR`) usando o actor `apify/facebook-ads-scraper`
(`JJghSZmShuco4j9gJ`) via API REST com cache local de 24h para economia de créditos.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import quote_plus

import requests

from modules.prisma_engine.collectors.base import DEFAULT_COLLECTOR_CACHE_DIR, RawSignal

logger = logging.getLogger("prisma.collectors.meta_ads_apify")

META_ADS_ACTOR = "JJghSZmShuco4j9gJ"  # apify/facebook-ads-scraper


def _clean_ad_copy(text: str) -> str:
    txt = re.sub(r"https?://\S+", "", str(text or ""))
    return re.sub(r"\s+", " ", txt).strip()


def _extract_ad_media(snap: Dict[str, Any]) -> Dict[str, Any]:
    videos: List[str] = []
    images: List[str] = []
    previews: List[str] = []

    for v in list(snap.get("videos") or []) + list(snap.get("extraVideos") or []):
        if isinstance(v, dict):
            u = v.get("videoHdUrl") or v.get("videoSdUrl") or v.get("watermarkedVideoHdUrl") or v.get("watermarkedVideoSdUrl")
            if u and str(u) not in videos:
                videos.append(str(u))
            pv = v.get("videoPreviewImageUrl")
            if pv and str(pv) not in previews:
                previews.append(str(pv))

    for im in list(snap.get("images") or []) + list(snap.get("extraImages") or []):
        if isinstance(im, dict):
            u = im.get("originalImageUrl") or im.get("resizedImageUrl") or im.get("watermarkedResizedImageUrl")
            if u and str(u) not in images:
                images.append(str(u))

    cards = list(snap.get("cards") or [])
    for c in cards:
        if not isinstance(c, dict):
            continue
        vu = c.get("videoHdUrl") or c.get("videoSdUrl")
        if vu and str(vu) not in videos:
            videos.append(str(vu))
        iu = c.get("originalImageUrl") or c.get("resizedImageUrl")
        if iu and str(iu) not in images:
            images.append(str(iu))
        pv = c.get("videoPreviewImageUrl")
        if pv and str(pv) not in previews:
            previews.append(str(pv))

    if len(cards) > 1:
        mtype = "carousel"
    elif videos:
        mtype = "video"
    elif images:
        mtype = "image"
    else:
        mtype = "text"

    return {
        "media_type": mtype,
        "video_urls": videos[:6],
        "image_urls": images[:6],
        "preview_image_url": previews[0] if previews else (images[0] if images else ""),
        "page_profile_picture_url": str(snap.get("pageProfilePictureUrl") or ""),
    }


def _extract_ad_record(item: Dict[str, Any]) -> Dict[str, Any]:
    snap = item.get("snapshot") if isinstance(item.get("snapshot"), dict) else {}
    body_obj = snap.get("body") if isinstance(snap.get("body"), dict) else {}
    raw_copy = (
        body_obj.get("text")
        or snap.get("title")
        or item.get("adText")
        or item.get("body")
        or item.get("caption")
        or ""
    )
    copy = _clean_ad_copy(str(raw_copy))
    lines = [ln.strip() for ln in str(raw_copy or "").splitlines() if ln.strip()]
    hook = " ".join(lines[:2])[:200] if lines else copy[:160]
    page_name = str(item.get("pageName") or snap.get("pageName") or item.get("pageTitle") or "Anunciante").strip()
    cta = str(snap.get("ctaText") or item.get("ctaText") or "").strip()
    landing = str(snap.get("linkUrl") or item.get("linkUrl") or "").strip()
    plats = item.get("publisherPlatform") or item.get("platforms") or []
    start_ts = item.get("startDateFormatted") or item.get("startDate") or ""
    ad_url = str(item.get("adArchiveID") or item.get("adid") or "")
    lib_url = (
        f"https://www.facebook.com/ads/library/?id={ad_url}"
        if ad_url
        else "https://www.facebook.com/ads/library/?country=BR"
    )
    media = _extract_ad_media(snap)
    return {
        "page_name": page_name[:120],
        "hook": hook,
        "ad_copy": copy[:500],
        "cta_text": cta[:60],
        "landing_url": landing[:240],
        "platforms": [str(p) for p in plats] if isinstance(plats, list) else [],
        "start_date": str(start_ts)[:40],
        "library_url": lib_url,
        "is_active": bool(item.get("isActive", True)),
        **media,
    }


def capture_meta_ad_library(
    terms: List[str],
    *,
    count: int = 50,
    cache_dir: Optional[Path] = None,
    use_cache: bool = True,
    apify_post_fn: Optional[Callable[..., Any]] = None,
) -> Tuple[Dict[str, Any], List[RawSignal]]:
    """Captura anúncios ativos do Brasil na Meta Ad Library e converte em RawSignals."""
    clean_terms = [t.strip() for t in terms if t and t.strip()][:2]
    if not clean_terms:
        return {"captured": False, "reason": "sem_termos", "total_ads": 0, "ads": []}, []

    if "PYTEST_CURRENT_TEST" in os.environ and apify_post_fn is None:
        return {"captured": False, "reason": "skipped_in_pytest", "total_ads": 0, "ads": []}, []

    cdir = Path(cache_dir or DEFAULT_COLLECTOR_CACHE_DIR)
    cdir.mkdir(parents=True, exist_ok=True)
    key_sig = hashlib.sha256(f"meta_ads|{'|'.join(clean_terms)}|{count}".encode("utf-8")).hexdigest()[:16]
    cfile = cdir / f"meta_ads_{key_sig}.json"

    raw_items: Optional[List[Dict[str, Any]]] = None
    if use_cache and cfile.exists():
        try:
            env = json.loads(cfile.read_text(encoding="utf-8"))
            ts = datetime.fromisoformat(env["cached_at"])
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) - ts < timedelta(hours=24):
                raw_items = env.get("items") or []
        except Exception:
            raw_items = None

    if raw_items is None:
        token = (os.getenv("APIFY_TOKEN") or os.getenv("APIFY_API_TOKEN") or "").strip()
        if not token and apify_post_fn is None:
            return {"captured": False, "reason": "apify_token_ausente", "total_ads": 0, "ads": []}, []

        urls = [
            {
                "url": (
                    "https://www.facebook.com/ads/library/"
                    f"?active_status=active&ad_type=all&country=BR&q={quote_plus(t)}&search_type=keyword_unordered&media_type=all"
                )
            }
            for t in clean_terms
        ]
        try:
            if apify_post_fn is not None:
                raw_items = list(apify_post_fn(urls, count) or [])
            else:
                run_resp = requests.post(
                    f"https://api.apify.com/v2/acts/{META_ADS_ACTOR}/runs",
                    params={"token": token, "waitForFinish": 60},
                    json={"startUrls": urls, "resultsLimit": count},
                    timeout=70,
                )
                if run_resp.status_code not in (200, 201):
                    return {"captured": False, "reason": f"apify_http_{run_resp.status_code}", "total_ads": 0, "ads": []}, []
                run_data = (run_resp.json() or {}).get("data") or {}
                run_id = run_data.get("id")
                status_val = run_data.get("status")
                deadline = time.monotonic() + 75
                while status_val in ("READY", "RUNNING") and run_id and time.monotonic() < deadline:
                    time.sleep(5)
                    poll_resp = requests.get(
                        f"https://api.apify.com/v2/actor-runs/{run_id}",
                        params={"token": token},
                        timeout=12,
                    )
                    if poll_resp.ok:
                        run_data = (poll_resp.json() or {}).get("data") or run_data
                        status_val = run_data.get("status")
                ds_id = run_data.get("defaultDatasetId")
                if status_val != "SUCCEEDED" or not ds_id:
                    return {"captured": False, "reason": f"apify_status_{status_val}", "total_ads": 0, "ads": []}, []
                ds_resp = requests.get(
                    f"https://api.apify.com/v2/datasets/{ds_id}/items",
                    params={"token": token, "limit": count},
                    timeout=20,
                )
                raw_items = list(ds_resp.json() or []) if ds_resp.ok else []
            valid_raw = [it for it in (raw_items or []) if isinstance(it, dict) and not it.get("error")]
            if valid_raw:
                cfile.write_text(
                    json.dumps({"cached_at": datetime.now(timezone.utc).isoformat(), "items": valid_raw}, ensure_ascii=False),
                    encoding="utf-8",
                )
            raw_items = valid_raw
        except Exception as exc:
            logger.warning("Meta Ad Library falhou: %s", exc)
            return {"captured": False, "reason": f"apify_erro:{str(exc)[:120]}", "total_ads": 0, "ads": []}, []

    ads: List[Dict[str, Any]] = []
    signals: List[RawSignal] = []
    adv_counter: Counter[str] = Counter()
    seen_copy: set[str] = set()

    for it in raw_items or []:
        if not isinstance(it, dict):
            continue
        rec = _extract_ad_record(it)
        if not rec["ad_copy"] or len(rec["ad_copy"]) < 20:
            continue
        sig_key = f"{rec['page_name'].lower()}:{rec['ad_copy'][:80].lower()}"
        if sig_key in seen_copy:
            continue
        seen_copy.add(sig_key)
        ads.append(rec)
        adv_counter[rec["page_name"]] += 1
        signals.append(
            RawSignal(
                platform="meta_ads_library",
                territory="concorrencia",
                source_url=rec["library_url"],
                source_title=f"Meta Ads · {rec['page_name']}",
                query=clean_terms[0],
                text=f"Anúncio ativo ({rec['page_name']}): {rec['ad_copy']}"[:480],
                engagement=34,
                evidence_type="anuncio",
                context=f"Anúncio ativo capturado na Biblioteca de Anúncios da Meta (BR) · CTA: {rec['cta_text'] or 'N/A'}",
            )
        )

    meta_ads = {
        "captured": True,
        "terms": clean_terms,
        "total_ads": len(ads),
        "top_advertisers": [{"page_name": p, "ads_count": c} for p, c in adv_counter.most_common(10)],
        "ads": ads[:30],
    }
    return meta_ads, signals
