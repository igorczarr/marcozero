"""MARCO ZERO — Captura real do perfil Instagram do cliente via Apify (`client_instagram_apify.py`).

Extrai bio, métricas reais (seguidores, posts, engajamento), últimos posts/legendas e faz
download local seguro da foto de perfil e thumbnails para embutir no Dossiê PDF personalizado.
"""
from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import requests

logger = logging.getLogger("prisma.collectors.client_instagram_apify")

APIFY_INSTAGRAM_ACTOR = "dSCLg0C3YEZ83HzYX"  # apify/instagram-profile-scraper
TIMEOUT_S = 15


def normalize_instagram_username(handle_or_url: str) -> str:
    raw = (handle_or_url or "").strip()
    if not raw:
        return ""
    if "instagram.com" in raw.lower():
        u = raw if "://" in raw else f"https://{raw}"
        path = (urlparse(u).path or "").strip("/")
        seg = path.split("/")[0] if path else ""
        raw = seg
    clean = raw.lstrip("@").split("?")[0].split("/")[0].strip()
    if not re.match(r"^[A-Za-z0-9._]{2,40}$", clean):
        return ""
    return clean


def _download_image(url: str, dest: Path) -> Optional[str]:
    if not url or not url.startswith("http"):
        return None
    try:
        resp = requests.get(url, timeout=TIMEOUT_S, headers={"User-Agent": "MarcoZeroAssetFetcher/1.0"})
        ctype = (resp.headers.get("Content-Type") or "").lower()
        if resp.status_code == 200 and ctype.startswith("image/") and len(resp.content) > 1000:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(resp.content)
            return str(dest)
    except Exception as exc:
        logger.debug("Falha ao baixar imagem %s: %s", url[:60], exc)
    return None


def capture_client_instagram(
    handle_or_url: str,
    *,
    assets_dir: Optional[Path] = None,
    max_posts: int = 8,
    apify_client_factory: Optional[Any] = None,
) -> Dict[str, Any]:
    """Captura perfil público e posts recentes do Instagram do cliente via Apify."""
    username = normalize_instagram_username(handle_or_url)
    if not username:
        return {"captured": False, "reason": "handle_nao_informado"}

    if "PYTEST_CURRENT_TEST" in os.environ and apify_client_factory is None:
        return {"captured": False, "username": username, "reason": "skipped_in_pytest"}

    token = (os.getenv("APIFY_TOKEN") or os.getenv("APIFY_API_TOKEN") or "").strip()
    if not token and apify_client_factory is None:
        return {"captured": False, "username": username, "reason": "apify_token_ausente"}

    try:
        if apify_client_factory is not None:
            client = apify_client_factory(token)
            run = client.actor(APIFY_INSTAGRAM_ACTOR).call(
                run_input={"usernames": [username]}, timeout_secs=45
            )
            if not run or not run.get("defaultDatasetId"):
                return {"captured": False, "username": username, "reason": "apify_run_sem_dataset"}
            items = list(client.dataset(run["defaultDatasetId"]).list_items().items or [])
        else:
            run_resp = requests.post(
                f"https://api.apify.com/v2/acts/{APIFY_INSTAGRAM_ACTOR}/runs",
                params={"token": token, "waitForFinish": 45},
                json={"usernames": [username]},
                timeout=55,
            )
            if run_resp.status_code not in (200, 201):
                return {"captured": False, "username": username, "reason": f"apify_http_{run_resp.status_code}"}
            run_data = (run_resp.json() or {}).get("data") or {}
            ds_id = run_data.get("defaultDatasetId")
            if run_data.get("status") != "SUCCEEDED" or not ds_id:
                return {"captured": False, "username": username, "reason": f"apify_status_{run_data.get('status')}"}
            ds_resp = requests.get(
                f"https://api.apify.com/v2/datasets/{ds_id}/items",
                params={"token": token, "limit": 1},
                timeout=TIMEOUT_S,
            )
            items = ds_resp.json() if ds_resp.ok else []
        if not items:
            return {"captured": False, "username": username, "reason": "perfil_nao_encontrado_ou_privado"}
        profile = items[0]
    except Exception as exc:
        logger.warning("Apify Instagram falhou para @%s: %s", username, exc)
        return {"captured": False, "username": username, "reason": f"apify_erro:{str(exc)[:140]}"}

    followers = int(profile.get("followersCount") or profile.get("followers") or 0)
    follows = int(profile.get("followsCount") or profile.get("following") or 0)
    posts_total = int(profile.get("postsCount") or profile.get("mediaCount") or 0)
    avatar_url = str(profile.get("profilePicUrlHD") or profile.get("profilePicUrl") or "")

    local_avatar = None
    if assets_dir is not None and avatar_url:
        local_avatar = _download_image(avatar_url, assets_dir / f"{username}_avatar.jpg")

    raw_posts = list(profile.get("latestPosts") or [])[:max_posts]
    recent_posts: List[Dict[str, Any]] = []
    types_count: Dict[str, int] = {}
    likes_sum = 0
    comments_sum = 0

    for idx, p in enumerate(raw_posts, start=1):
        likes = max(0, int(p.get("likesCount") or 0))
        comments = max(0, int(p.get("commentsCount") or 0))
        ptype = str(p.get("type") or "Post")
        types_count[ptype] = types_count.get(ptype, 0) + 1
        likes_sum += likes
        comments_sum += comments
        disp_url = str(p.get("displayUrl") or "")
        local_img = None
        if assets_dir is not None and idx <= 4 and disp_url:
            local_img = _download_image(disp_url, assets_dir / f"{username}_post_{idx}.jpg")
        recent_posts.append(
            {
                "short_code": str(p.get("shortCode") or ""),
                "type": ptype,
                "caption": str(p.get("caption") or "")[:500].strip(),
                "likes_count": likes,
                "comments_count": comments,
                "timestamp": str(p.get("timestamp") or ""),
                "url": str(p.get("url") or ""),
                "display_url": disp_url,
                "local_image_path": local_img,
            }
        )

    n_posts = max(1, len(recent_posts))
    avg_likes = round(likes_sum / n_posts, 1) if recent_posts else 0.0
    avg_comments = round(comments_sum / n_posts, 1) if recent_posts else 0.0
    eng_pct = round(((avg_likes + avg_comments) / max(1, followers)) * 100.0, 2) if followers > 0 and recent_posts else 0.0

    return {
        "captured": True,
        "username": str(profile.get("username") or username),
        "full_name": str(profile.get("fullName") or ""),
        "biography": str(profile.get("biography") or "").strip(),
        "followers_count": followers,
        "follows_count": follows,
        "posts_count": posts_total,
        "is_verified": bool(profile.get("verified") or profile.get("isVerified")),
        "business_category": str(profile.get("businessCategoryName") or ""),
        "external_url": str(profile.get("externalUrl") or ""),
        "profile_pic_url": avatar_url,
        "local_avatar_path": local_avatar,
        "avg_likes": avg_likes,
        "avg_comments": avg_comments,
        "engagement_rate_pct": eng_pct,
        "post_types_breakdown": types_count,
        "recent_posts": recent_posts,
    }
