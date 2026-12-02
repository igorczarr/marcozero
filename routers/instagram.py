"""
MARCO ZERO - Rotas de Integração Direta com Instagram & Apify em Tempo Real.
Fornece métricas auditadas, histórico de posts e sincronização ao vivo via Apify.
"""
import os
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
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

router = APIRouter(prefix="/api/instagram", tags=["Instagram Direct"])


class InstagramSyncPayload(BaseModel):
    handle: str
    run_apify_live: bool = True


@router.get("/metrics")
def get_instagram_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna métricas em tempo real do perfil do Instagram auditado."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado.")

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
    """Serve a foto de perfil do Instagram do cliente em cache local seguro com cabeçalhos anti-bloqueio."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    avatar_dir = os.path.join(base_dir, "storage", "avatars")
    avatar_path = os.path.join(avatar_dir, f"{tenant_id}.jpg")

    headers = {
        "Cross-Origin-Resource-Policy": "cross-origin",
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "public, max-age=604800, immutable",
    }

    if os.path.exists(avatar_path):
        return FileResponse(avatar_path, media_type="image/jpeg", headers=headers)

    # Se ainda não existe em disco, tenta baixar da URL salva no tenant
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if tenant and tenant.linkpage_data:
        ig_real = tenant.linkpage_data.get("instagram_real", {})
        target_url = ig_real.get("profile_pic_raw_hd") or ig_real.get("profile_pic_url")
        if target_url and target_url.startswith("http"):
            try:
                req = urllib.request.Request(
                    target_url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                    }
                )
                with urllib.request.urlopen(req, timeout=12) as response:
                    content = response.read()
                    os.makedirs(avatar_dir, exist_ok=True)
                    with open(avatar_path, "wb") as f:
                        f.write(content)
                    return Response(content=content, media_type="image/jpeg", headers=headers)
            except Exception:
                pass

    raise HTTPException(status_code=404, detail="Avatar não encontrado no cache local.")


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
    except Exception as e:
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
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna os posts auditados e enriquecidos com snapshots de engajamento e miniaturas reais."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado.")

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
            res = run_live_apify_sync(clean_handle, current_user, db, True)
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
    return run_live_apify_sync(payload.handle, current_user, db, payload.run_apify_live)
