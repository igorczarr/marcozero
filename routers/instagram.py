"""
MARCO ZERO - Rotas de Integração Direta com Instagram & Apify em Tempo Real.
Fornece métricas auditadas, histórico de posts e sincronização ao vivo via Apify.
"""
import base64
import logging
import os
import re
import ssl
import time
from typing import Optional, Tuple
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc
import urllib.request

from api.dependencies import get_current_user, get_db
from api.utils import clean_db_username
from database.models import (
    Tenant, User, TrackedProfile, ProfileHistory, Post, PostSnapshot
)
from modules.studio.instagram_analytics import (
    build_deep_instagram_profile,
    build_portfolio_instagram_profiles,
    resolve_authorized_tenant,
)

router = APIRouter(prefix="/api/instagram", tags=["Instagram Direct"])
logger = logging.getLogger("marco_zero.instagram")

_APIFY_AVATAR_COOLDOWN: dict[str, float] = {}
_APIFY_AVATAR_COOLDOWN_SECS = 1800.0
_MAX_B64_AVATAR_BYTES = 200_000


def _is_valid_raster_image(data: Optional[bytes]) -> bool:
    """Confirma magic bytes de JPEG, PNG ou WebP (rejeita HTML/SVG/erros de CDN)."""
    if not data or len(data) <= 512:
        return False
    if data[:3] == b"\xff\xd8\xff":
        return True
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return True
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return True
    return False


def _media_type_for_bytes(data: bytes) -> str:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return "image/jpeg"


def _persist_avatar_to_disk_and_db(
    db: Session,
    tenant: Tenant,
    avatar_dir: str,
    content: bytes,
    raw_hd_url: Optional[str] = None,
) -> None:
    """Grava avatar em disco local e espelha cópia durável (base64) no PostgreSQL."""
    try:
        os.makedirs(avatar_dir, exist_ok=True)
        avatar_path = os.path.join(avatar_dir, f"{tenant.id}.jpg")
        with open(avatar_path, "wb") as f:
            f.write(content)
    except Exception as exc:
        logger.warning("Falha ao gravar avatar em disco do tenant %s: %s", tenant.id, exc)

    try:
        current_lp = dict(tenant.linkpage_data or {}) if isinstance(tenant.linkpage_data, dict) else {}
        ig_real = dict(current_lp.get("instagram_real") or {}) if isinstance(current_lp.get("instagram_real"), dict) else {}
        ig_real["profile_pic_url"] = f"/api/instagram/avatar/{tenant.id}"
        if raw_hd_url and str(raw_hd_url).startswith("http"):
            ig_real["profile_pic_raw_hd"] = str(raw_hd_url)
        if len(content) <= _MAX_B64_AVATAR_BYTES:
            ig_real["profile_pic_b64"] = base64.b64encode(content).decode("ascii")
        current_lp["instagram_real"] = ig_real
        tenant.linkpage_data = current_lp
        db.commit()
    except Exception as exc:
        db.rollback()
        logger.warning("Falha ao persistir profile_pic_b64 do tenant %s: %s", tenant.id, exc)


def _download_raster_url(url: str, timeout: int = 8) -> Optional[bytes]:
    if not url or not str(url).startswith("http"):
        return None
    try:
        ssl_ctx = ssl._create_unverified_context()
        req = urllib.request.Request(
            str(url),
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout, context=ssl_ctx) as response:
            content = response.read()
        return content if _is_valid_raster_image(content) else None
    except Exception:
        return None


def _fetch_avatar_bytes_via_apify(clean_handle: str) -> Tuple[Optional[bytes], Optional[str]]:
    """Busca a foto real do perfil no Instagram via Apify quando CDN expirou."""
    if not clean_handle or os.getenv("PYTEST_CURRENT_TEST"):
        return None, None
    apify_token = os.getenv("APIFY_TOKEN")
    if not apify_token:
        return None, None
    now = time.monotonic()
    last_try = _APIFY_AVATAR_COOLDOWN.get(clean_handle, 0.0)
    if now - last_try < _APIFY_AVATAR_COOLDOWN_SECS:
        return None, None
    _APIFY_AVATAR_COOLDOWN[clean_handle] = now

    try:
        from apify_client import ApifyClient

        client = ApifyClient(apify_token)
        run = client.actor("apify/instagram-profile-scraper").call(
            run_input={
                "usernames": [clean_handle],
                "resultsType": "details",
                "resultsLimit": 1,
            },
            timeout_secs=35,
        )
        items = client.dataset(run["defaultDatasetId"]).list_items().items
        if not items:
            return None, None
        pic_url = items[0].get("profilePicUrlHD") or items[0].get("profilePicUrl") or ""
        if not pic_url:
            return None, None
        content = _download_raster_url(pic_url, timeout=12)
        return (content, pic_url) if content else (None, pic_url)
    except Exception as exc:
        logger.warning("Apify avatar refresh falhou para @%s: %s", clean_handle, exc)
        return None, None


def _resolve_tenant_or_http(db: Session, current_user: User, tenant_id: Optional[int]) -> Tenant:
    try:
        return resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


class InstagramSyncPayload(BaseModel):
    handle: str
    run_apify_live: bool = True
    tenant_id: Optional[int] = None


@router.get("/portfolio-profiles")
def get_portfolio_instagram_profiles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna todos os perfis de Instagram reais da carteira do usuário/agência."""
    return build_portfolio_instagram_profiles(db, current_user)


@router.get("/deep-profile")
def get_instagram_deep_profile(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Raio-X profundo do Instagram + breakdown por formato + metas Sharp & Romaniuk e Resposta Direta."""
    try:
        return build_deep_instagram_profile(db, current_user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/metrics")
def get_instagram_metrics(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna métricas em tempo real do perfil do Instagram auditado."""
    tenant = _resolve_tenant_or_http(db, current_user, tenant_id)

    clean_handle = clean_db_username(tenant.social_handle or "")
    lp = tenant.linkpage_data or {}
    ig_real = (lp.get("instagram_real") or {}) if isinstance(lp, dict) else {}

    ph = None
    if clean_handle:
        ph = (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username == clean_handle)
            .order_by(desc(ProfileHistory.date))
            .first()
        )

    followers = ig_real.get("followers", ph.followers if ph else 0)
    following = ig_real.get("following", ph.following if ph else 0)
    posts_count = ig_real.get("posts_count", ph.posts_count if ph else 0)
    engagement_rate = ig_real.get("engagement_rate", 0.0)
    profile_pic = ig_real.get("profile_pic_url") or current_user.avatar_url or ""
    if (
        profile_pic.startswith("/api/instagram/avatar/")
        or ig_real.get("profile_pic_b64")
        or clean_handle
    ):
        profile_pic = f"/api/instagram/avatar/{tenant.id}"

    return {
        "handle": ig_real.get("handle") or (f"@{clean_handle}" if clean_handle else ""),
        "clean_handle": clean_handle,
        "full_name": ig_real.get("full_name") or "",
        "biography": ig_real.get("biography") or "",
        "profile_pic_url": profile_pic,
        "followers": followers,
        "following": following,
        "posts_count": posts_count,
        "engagement_rate": engagement_rate,
        "last_synced_at": ig_real.get("last_synced_at") or (ph.date.isoformat() if ph and ph.date else None),
        "apify_configured": bool(os.getenv("APIFY_TOKEN")),
        "is_active": bool(clean_handle and followers > 0),
    }


@router.get("/avatar/{tenant_id}")
def get_cached_avatar(tenant_id: int, db: Session = Depends(get_db)):
    """Serve a foto de perfil real do Instagram do cliente com re-hidratação durável e sem cachear fallback SVG."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    avatar_dir = os.path.join(base_dir, "storage", "avatars")
    avatar_path = os.path.join(avatar_dir, f"{tenant_id}.jpg")

    image_headers = {
        "Cross-Origin-Resource-Policy": "cross-origin",
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "public, max-age=86400",
    }
    fallback_headers = {
        "Cross-Origin-Resource-Policy": "cross-origin",
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "no-store, max-age=0",
    }

    if os.path.exists(avatar_path):
        try:
            with open(avatar_path, "rb") as fh:
                disk_bytes = fh.read()
            if _is_valid_raster_image(disk_bytes):
                return FileResponse(
                    avatar_path,
                    media_type=_media_type_for_bytes(disk_bytes),
                    headers=image_headers,
                )
        except OSError:
            pass

    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Avatar não encontrado no cache local.")

    ig_real = (tenant.linkpage_data or {}).get("instagram_real", {})
    if not isinstance(ig_real, dict):
        ig_real = {}
    clean_handle = clean_db_username(tenant.social_handle or "")

    # 1) Cópia durável em base64 no PostgreSQL (sobrevive ao disco efêmero do Render)
    b64_raw = ig_real.get("profile_pic_b64")
    if isinstance(b64_raw, str) and b64_raw.strip():
        try:
            decoded = base64.b64decode(b64_raw.strip(), validate=True)
            if _is_valid_raster_image(decoded):
                os.makedirs(avatar_dir, exist_ok=True)
                with open(avatar_path, "wb") as fh:
                    fh.write(decoded)
                return Response(
                    content=decoded,
                    media_type=_media_type_for_bytes(decoded),
                    headers=image_headers,
                )
        except Exception:
            pass

    # 2) Alias local legado (ex.: tenant duplicado salvo antes como /api/instagram/avatar/49)
    stored_pic_url = str(ig_real.get("profile_pic_url") or "").strip()
    alias_match = re.search(r"/api/instagram/avatar/(\d+)", stored_pic_url)
    if alias_match:
        legacy_id = alias_match.group(1)
        legacy_path = os.path.join(avatar_dir, f"{legacy_id}.jpg")
        if legacy_id != str(tenant_id) and os.path.exists(legacy_path):
            try:
                with open(legacy_path, "rb") as fh:
                    legacy_bytes = fh.read()
                if _is_valid_raster_image(legacy_bytes):
                    _persist_avatar_to_disk_and_db(db, tenant, avatar_dir, legacy_bytes)
                    return Response(
                        content=legacy_bytes,
                        media_type=_media_type_for_bytes(legacy_bytes),
                        headers=image_headers,
                    )
            except OSError:
                pass

    # 3) URLs HTTP armazenadas no tenant
    for target_url in (ig_real.get("profile_pic_raw_hd"), stored_pic_url):
        content = _download_raster_url(str(target_url or ""), timeout=8)
        if content:
            _persist_avatar_to_disk_and_db(db, tenant, avatar_dir, content, raw_hd_url=str(target_url))
            return Response(
                content=content,
                media_type=_media_type_for_bytes(content),
                headers=image_headers,
            )

    # 4) Refresh ao vivo via Apify quando CDN da Meta expirou
    if clean_handle:
        apify_bytes, fresh_url = _fetch_avatar_bytes_via_apify(clean_handle)
        if apify_bytes:
            _persist_avatar_to_disk_and_db(db, tenant, avatar_dir, apify_bytes, raw_hd_url=fresh_url)
            return Response(
                content=apify_bytes,
                media_type=_media_type_for_bytes(apify_bytes),
                headers=image_headers,
            )

    # 5) Último recurso: monograma SVG SEM cache permanente (no-store)
    initials = "".join(w[0].upper() for w in (tenant.name or "MZ").split()[:2]) or "MZ"
    svg_fallback = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">'
        '<rect width="200" height="200" fill="#131E34"/>'
        '<circle cx="100" cy="100" r="92" fill="#131E34" stroke="#C7A86F" stroke-width="4"/>'
        f'<text x="100" y="116" font-family="sans-serif" font-size="48" font-weight="bold" fill="#C7A86F" text-anchor="middle">{initials}</text>'
        "</svg>"
    )
    return Response(content=svg_fallback, media_type="image/svg+xml", headers=fallback_headers)


@router.get("/avatar-proxy")
def proxy_avatar(
    url: Optional[str] = Query(None),
    handle: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Proxy seguro para fotos de perfil do Instagram.
    Remove restrições de CORS e Cross-Origin-Resource-Policy da Meta (ERR_BLOCKED_BY_RESPONSE.NotSameOrigin).
    """
    target_url = url
    if not target_url and handle:
        clean = clean_db_username(handle)
        tp = db.query(TrackedProfile).filter(TrackedProfile.username == clean).first()
        if tp:
            tenant = db.query(Tenant).filter(Tenant.id == tp.tenant_id).first()
            if tenant and tenant.linkpage_data:
                target_url = (
                    tenant.linkpage_data.get("instagram_real", {}).get("profile_pic_raw_hd") or
                    tenant.linkpage_data.get("instagram_real", {}).get("profile_pic_url")
                )

    if not target_url:
        raise HTTPException(status_code=400, detail="URL ou handle da imagem necessária.")

    headers = {
        "Cross-Origin-Resource-Policy": "cross-origin",
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "public, max-age=604800, immutable",
    }

    try:
        import ssl
        ssl_ctx = ssl._create_unverified_context()
        req = urllib.request.Request(
            target_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
                "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            }
        )
        with urllib.request.urlopen(req, timeout=15, context=ssl_ctx) as response:
            content = response.read()
            content_type = response.headers.get("Content-Type") or "image/jpeg"
            return Response(content=content, media_type=content_type, headers=headers)
    except Exception:
        # Se falhar o download direto, tenta checar se há avatar no diretório storage/avatars
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        avatar_dir = os.path.join(base_dir, "storage", "avatars")
        if os.path.exists(avatar_dir):
            for file in os.listdir(avatar_dir):
                if file.endswith((".jpg", ".png", ".jpeg")):
                    return FileResponse(os.path.join(avatar_dir, file), media_type="image/jpeg", headers=headers)
        
        # Fallback elegante em SVG soberano caso o CDN do Instagram bloqueie ou expire
        svg_content = """<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
            <defs>
                <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#8C6E38"/>
                    <stop offset="50%" stop-color="#DFBE8C"/>
                    <stop offset="100%" stop-color="#C7A96F"/>
                </linearGradient>
            </defs>
            <rect width="200" height="200" fill="#18110B"/>
            <circle cx="100" cy="100" r="92" fill="#241B14" stroke="url(#g)" stroke-width="4"/>
            <text x="100" y="118" font-family="sans-serif" font-size="44" font-weight="bold" fill="#DFBE8C" text-anchor="middle">MZ</text>
        </svg>"""
        return Response(content=svg_content, media_type="image/svg+xml", headers=headers)


@router.get("/post-cover/{shortcode}")
def get_cached_post_cover(shortcode: str):
    """
    Serve a capa/miniatura do post em cache local seguro com cabeçalhos anti-bloqueio CORS/CORP.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    posts_dir = os.path.join(base_dir, "storage", "posts")
    cover_path = os.path.join(posts_dir, f"{shortcode}.jpg")

    headers = {
        "Cross-Origin-Resource-Policy": "cross-origin",
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "public, max-age=2592000, immutable",
    }

    if os.path.exists(cover_path):
        return FileResponse(cover_path, media_type="image/jpeg", headers=headers)

    raise HTTPException(status_code=404, detail="Capa do post não encontrada em cache local.")


@router.get("/posts")
def get_instagram_posts(
    limit: int = Query(12, ge=1, le=50),
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna os posts auditados e enriquecidos com snapshots de engajamento e miniaturas reais."""
    tenant = _resolve_tenant_or_http(db, current_user, tenant_id)

    clean_handle = clean_db_username(tenant.social_handle or "")
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    posts_dir = os.path.join(base_dir, "storage", "posts")

    # 1. Verifica se há posts reais auditados e salvos via Apify no linkpage_data (com display_url das miniaturas)
    if tenant.linkpage_data:
        ig_real = tenant.linkpage_data.get("instagram_real", {})
        recent = ig_real.get("recent_posts", [])
        if recent:
            # Enriquece cada post garantindo que aponte para o cover local se disponível
            enriched = []
            for p in recent[:limit]:
                sc = p.get("shortcode") or p.get("id") or ""
                p_copy = dict(p)
                if sc and os.path.exists(os.path.join(posts_dir, f"{sc}.jpg")):
                    p_copy["display_url"] = f"/api/instagram/post-cover/{sc}"
                enriched.append(p_copy)
            return {"items": enriched, "posts": enriched, "total": len(recent)}

    # Se não há posts em linkpage_data mas temos social_handle configurado, sincroniza via Apify
    if clean_handle and os.getenv("APIFY_TOKEN"):
        try:
            from routers.business_memory import run_live_apify_sync
            run_live_apify_sync(clean_handle, current_user, db, True, target_tenant=tenant)
            db.refresh(tenant)
            recent = (tenant.linkpage_data or {}).get("instagram_real", {}).get("recent_posts", [])
            if recent:
                enriched = []
                for p in recent[:limit]:
                    sc = p.get("shortcode") or p.get("id") or ""
                    p_copy = dict(p)
                    if sc and os.path.exists(os.path.join(posts_dir, f"{sc}.jpg")):
                        p_copy["display_url"] = f"/api/instagram/post-cover/{sc}"
                    enriched.append(p_copy)
                return {"items": enriched, "posts": enriched, "total": len(recent)}
        except Exception as e:
            print(f"[AUTO SYNC POSTS WARNING] {e}")

    if not clean_handle:
        return {"items": [], "posts": [], "total": 0}

    candidates = [clean_handle, f"@{clean_handle}"]
    posts_rows = (
        db.query(Post)
        .filter(Post.username.in_(candidates))
        .order_by(desc(Post.published_at))
        .limit(limit)
        .all()
    )

    items = []
    for p in posts_rows:
        snap = (
            db.query(PostSnapshot)
            .filter(PostSnapshot.post_shortcode == p.shortcode)
            .order_by(desc(PostSnapshot.date))
            .first()
        )
        likes = int((snap.likes or 0) if snap else 0)
        comments = int((snap.comments or 0) if snap else 0)
        views = int((snap.views or 0) if snap else 0)

        # Checa se há cover local disponível
        disp_url = ""
        if p.shortcode and os.path.exists(os.path.join(posts_dir, f"{p.shortcode}.jpg")):
            disp_url = f"/api/instagram/post-cover/{p.shortcode}"

        items.append({
            "shortcode": p.shortcode,
            "url": p.url or f"https://www.instagram.com/p/{p.shortcode}/",
            "display_url": disp_url,
            "published_at": p.published_at.isoformat() if p.published_at else None,
            "media_type": p.media_type or "Post",
            "caption": (p.caption or "").strip(),
            "likes": likes,
            "comments": comments,
            "views": views,
        })

    return {"items": items, "posts": items, "total": len(items)}


@router.post("/sync")
def sync_instagram_direct(
    payload: InstagramSyncPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Executa a sincronização em tempo real via Apify e persiste no banco."""
    from routers.business_memory import run_live_apify_sync
    target_tenant = _resolve_tenant_or_http(db, current_user, payload.tenant_id)
    return run_live_apify_sync(
        payload.handle,
        current_user,
        db,
        payload.run_apify_live,
        target_tenant=target_tenant,
    )
