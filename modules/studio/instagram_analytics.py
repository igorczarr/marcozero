"""
MARCO ZERO — Analytics Profundo de Perfis Instagram & Metas Dual-Horizon.
Consolida métricas reais por cliente (sem dados inventados) + Metas Sharp & Romaniuk / Resposta Direta.
"""
from __future__ import annotations

import hashlib
import os
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from api.utils import clean_db_username
from database.models import (
    LinkpageEvent,
    Post,
    PostSnapshot,
    ProfileHistory,
    Tenant,
    User,
)
from database.studio_v3_models import StudioPlan, StudioPlanGoal
from modules.studio.agency import accessible_tenants
from modules.studio.domain_vocabulary import evaluate_goal_pace


def build_tenant_avatar_url(tenant: Tenant, *, has_real_sync: bool = False) -> str:
    """Gera a URL do avatar do tenant com assinatura determinística (cache-busting de navegador)."""
    lp = tenant.linkpage_data if isinstance(tenant.linkpage_data, dict) else {}
    ig_real = lp.get("instagram_real") if isinstance(lp.get("instagram_real"), dict) else {}
    b64_raw = ig_real.get("profile_pic_b64")
    sig = ""
    if isinstance(b64_raw, str) and b64_raw.strip():
        sig = hashlib.sha1(b64_raw.strip()[:256].encode("ascii", "ignore")).hexdigest()[:8]
    else:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        disk_path = os.path.join(base_dir, "storage", "avatars", f"{tenant.id}.jpg")
        if os.path.exists(disk_path):
            try:
                st = os.stat(disk_path)
                if st.st_size > 512:
                    sig = hashlib.sha1(f"{st.st_size}:{int(st.st_mtime)}".encode()).hexdigest()[:8]
            except OSError:
                pass
    if not sig:
        if has_real_sync:
            sig = "ig3"
        else:
            return ""
    return f"/api/instagram/avatar/{tenant.id}?v={sig}"


def resolve_authorized_tenant(db: Session, user: User, tenant_id: Optional[int] = None) -> Tenant:
    """Resolve um tenant autorizado via `accessible_tenants` (bloqueia IDOR)."""
    tenants = accessible_tenants(db, user)
    if not tenants:
        raise LookupError("Nenhum workspace configurado para este usuário.")
    if tenant_id is not None:
        for t in tenants:
            if t.id == tenant_id:
                return t
        raise PermissionError("Cliente não encontrado ou sem permissão de acesso.")
    for t in tenants:
        if t.owner_id == user.id:
            return t
    return tenants[0]


def _normalize_format_label(raw_type: Optional[str]) -> str:
    low = (raw_type or "").strip().lower()
    if "reel" in low or "video" in low:
        return "Reels"
    if "carrossel" in low or "carousel" in low or "sidecar" in low:
        return "Carrossel"
    return "Foto"


def _parse_iso_dt(val: Any) -> Optional[datetime]:
    if isinstance(val, datetime):
        return val if val.tzinfo else val.replace(tzinfo=timezone.utc)
    if not val or not isinstance(val, str):
        return None
    try:
        dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def build_portfolio_instagram_profiles(db: Session, user: User) -> Dict[str, Any]:
    """Lista todos os perfis de Instagram reais da carteira em lote (sem N+1)."""
    tenants = accessible_tenants(db, user)
    if not tenants:
        return {"total": 0, "profiles": []}

    handles = [
        clean_db_username(t.social_handle or "")
        for t in tenants
        if clean_db_username(t.social_handle or "")
    ]
    latest_ph: Dict[str, ProfileHistory] = {}
    if handles:
        for ph in (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username.in_(handles))
            .order_by(desc(ProfileHistory.date))
            .all()
        ):
            if ph.username not in latest_ph:
                latest_ph[ph.username] = ph

    profiles: List[Dict[str, Any]] = []
    for t in tenants:
        lp = t.linkpage_data if isinstance(t.linkpage_data, dict) else {}
        ig_real = lp.get("instagram_real") if isinstance(lp.get("instagram_real"), dict) else {}
        clean = clean_db_username(t.social_handle or ig_real.get("clean_handle") or "")
        ph = latest_ph.get(clean)
        followers = ig_real.get("followers") if ig_real.get("followers") is not None else (ph.followers if ph else None)
        posts_count = ig_real.get("posts_count") if ig_real.get("posts_count") is not None else (ph.posts_count if ph else None)
        eng_rate = ig_real.get("engagement_rate")
        last_synced = ig_real.get("last_synced_at") or (ph.date.isoformat() if ph and ph.date else None)
        has_real_sync = bool(clean and (ig_real.get("last_synced_at") or (ph and (ph.followers or 0) > 0) or (followers or 0) > 0))
        sync_status = "missing_handle" if not clean else ("synced" if has_real_sync else "pending_sync")

        profiles.append({
            "tenant_id": t.id,
            "name": t.name,
            "niche": t.niche or "Posicionamento Estratégico",
            "social_handle": f"@{clean}" if clean else "",
            "clean_handle": clean,
            "avatar_url": build_tenant_avatar_url(t, has_real_sync=has_real_sync),
            "followers": int(followers) if isinstance(followers, (int, float)) else None,
            "posts_count": int(posts_count) if isinstance(posts_count, (int, float)) else None,
            "engagement_rate": round(float(eng_rate), 2) if isinstance(eng_rate, (int, float)) else None,
            "sync_status": sync_status,
            "last_synced_at": last_synced,
        })
    return {"total": len(profiles), "profiles": profiles}


def _collect_posts_for_tenant(db: Session, tenant: Tenant, clean_handle: str, limit: int = 30) -> List[Dict[str, Any]]:
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    posts_dir = os.path.join(base_dir, "storage", "posts")

    lp = tenant.linkpage_data if isinstance(tenant.linkpage_data, dict) else {}
    ig_real = lp.get("instagram_real") if isinstance(lp.get("instagram_real"), dict) else {}
    recent = ig_real.get("recent_posts") if isinstance(ig_real.get("recent_posts"), list) else []
    if recent:
        out: List[Dict[str, Any]] = []
        for p in recent[:limit]:
            sc = str(p.get("shortcode") or p.get("id") or "")
            disp = p.get("display_url") or ""
            if sc and os.path.exists(os.path.join(posts_dir, f"{sc}.jpg")):
                disp = f"/api/instagram/post-cover/{sc}"
            out.append({
                "shortcode": sc,
                "url": p.get("url") or (f"https://www.instagram.com/p/{sc}/" if sc else ""),
                "display_url": disp,
                "published_at": p.get("published_at") or None,
                "media_type": _normalize_format_label(p.get("media_type")),
                "caption": (p.get("caption") or "").strip(),
                "likes": int(p.get("likes") or 0),
                "comments": int(p.get("comments") or 0),
                "views": int(p.get("views") or 0),
            })
        return out

    if not clean_handle:
        return []

    rows = (
        db.query(Post)
        .filter(Post.username.in_([clean_handle, f"@{clean_handle}"]))
        .order_by(desc(Post.published_at))
        .limit(limit)
        .all()
    )
    items: List[Dict[str, Any]] = []
    for p in rows:
        snap = (
            db.query(PostSnapshot)
            .filter(PostSnapshot.post_shortcode == p.shortcode)
            .order_by(desc(PostSnapshot.date))
            .first()
        )
        disp = ""
        if p.shortcode and os.path.exists(os.path.join(posts_dir, f"{p.shortcode}.jpg")):
            disp = f"/api/instagram/post-cover/{p.shortcode}"
        items.append({
            "shortcode": p.shortcode,
            "url": p.url or f"https://www.instagram.com/p/{p.shortcode}/",
            "display_url": disp,
            "published_at": p.published_at.isoformat() if p.published_at else None,
            "media_type": _normalize_format_label(p.media_type),
            "caption": (p.caption or "").strip(),
            "likes": int((snap.likes or 0) if snap else 0),
            "comments": int((snap.comments or 0) if snap else 0),
            "views": int((snap.views or 0) if snap else 0),
        })
    return items


def _build_goals_dual_horizon(db: Session, tenant: Tenant) -> Dict[str, Any]:
    plan = (
        db.query(StudioPlan)
        .filter(StudioPlan.tenant_id == tenant.id, StudioPlan.parent_plan_id.is_(None))
        .order_by(StudioPlan.id.desc())
        .first()
    ) or (
        db.query(StudioPlan)
        .filter(StudioPlan.tenant_id == tenant.id)
        .order_by(StudioPlan.id.desc())
        .first()
    )
    if not plan:
        return {
            "has_active_plan": False,
            "plan_id": None,
            "plan_name": None,
            "period_label": None,
            "long_term_brand": [],
            "short_term_activation": [],
        }

    today = date.today()
    total_days = max(1, (plan.end_date - plan.start_date).days + 1)
    elapsed_ratio = round(max(0.0, min(1.0, (today - plan.start_date).days / total_days)), 3)

    goals = (
        db.query(StudioPlanGoal)
        .filter(StudioPlanGoal.plan_id == plan.id)
        .order_by(StudioPlanGoal.id.asc())
        .all()
    )
    long_term: List[Dict[str, Any]] = []
    short_term: List[Dict[str, Any]] = []
    for g in goals:
        pace = evaluate_goal_pace(
            g.metric_code,
            max(0.01, float(g.target_value)),
            float(g.current_value or 0.0),
            elapsed_ratio,
        )
        item = {
            "id": g.id,
            "metric_code": g.metric_code,
            "family": g.family,
            "label": g.label,
            "actual": round(float(g.current_value or 0.0), 2),
            "target": round(float(g.target_value), 2),
            "unit": g.unit,
            "pct": pace.achievement_pct,
            "pace_status": pace.pace_status.value,
            "primary_source": g.primary_source,
        }
        if g.family == "brand":
            long_term.append(item)
        else:
            short_term.append(item)

    return {
        "has_active_plan": True,
        "plan_id": plan.id,
        "plan_name": plan.primary_objective,
        "period_label": f"{plan.start_date.strftime('%d/%m/%Y')} - {plan.end_date.strftime('%d/%m/%Y')}",
        "long_term_brand": long_term,
        "short_term_activation": short_term,
    }


def build_deep_instagram_profile(db: Session, user: User, tenant_id: Optional[int] = None) -> Dict[str, Any]:
    """Raio-X profundo do perfil do Instagram + breakdown por formato + metas Sharp & Romaniuk / Resposta Direta."""
    tenant = resolve_authorized_tenant(db, user, tenant_id=tenant_id)
    lp = tenant.linkpage_data if isinstance(tenant.linkpage_data, dict) else {}
    ig_real = lp.get("instagram_real") if isinstance(lp.get("instagram_real"), dict) else {}
    clean_handle = clean_db_username(tenant.social_handle or ig_real.get("clean_handle") or "")

    history_rows: List[ProfileHistory] = []
    if clean_handle:
        history_rows = (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username == clean_handle)
            .order_by(ProfileHistory.date.asc())
            .all()
        )
    latest_ph = history_rows[-1] if history_rows else None

    followers = ig_real.get("followers") if ig_real.get("followers") is not None else (latest_ph.followers if latest_ph else None)
    following = ig_real.get("following") if ig_real.get("following") is not None else (latest_ph.following if latest_ph else None)
    posts_count = ig_real.get("posts_count") if ig_real.get("posts_count") is not None else (latest_ph.posts_count if latest_ph else None)
    last_synced = ig_real.get("last_synced_at") or (latest_ph.date.isoformat() if latest_ph and latest_ph.date else None)
    has_real_sync = bool(clean_handle and (ig_real.get("last_synced_at") or (followers or 0) > 0))
    sync_status = "missing_handle" if not clean_handle else ("synced" if has_real_sync else "pending_sync")

    # Crescimento real via ProfileHistory
    now_utc = datetime.now(timezone.utc)
    delta_7d: Optional[int] = None
    delta_30d: Optional[int] = None
    growth_pct_30d: Optional[float] = None
    if len(history_rows) >= 2 and isinstance(followers, (int, float)):
        curr = int(followers)
        ref_7d = next((h for h in reversed(history_rows[:-1]) if h.date and (_parse_iso_dt(h.date) or now_utc) <= now_utc - timedelta(days=6)), history_rows[0])
        ref_30d = next((h for h in history_rows if h.date and (_parse_iso_dt(h.date) or now_utc) >= now_utc - timedelta(days=35)), history_rows[0])
        delta_7d = curr - int(ref_7d.followers or 0)
        delta_30d = curr - int(ref_30d.followers or 0)
        if (ref_30d.followers or 0) > 0:
            growth_pct_30d = round((delta_30d / float(ref_30d.followers)) * 100.0, 2)

    posts = _collect_posts_for_tenant(db, tenant, clean_handle, limit=30)
    total_posts = len(posts)
    avg_likes = round(sum(p["likes"] for p in posts) / total_posts, 1) if total_posts else None
    avg_comments = round(sum(p["comments"] for p in posts) / total_posts, 1) if total_posts else None
    total_likes = sum(p["likes"] for p in posts)
    total_comments = sum(p["comments"] for p in posts)
    comment_ratio = round((total_comments / total_likes) * 100.0, 2) if total_likes > 0 else None

    if total_posts and isinstance(followers, (int, float)) and followers > 0:
        eng_pct: Optional[float] = round(((avg_likes or 0) + (avg_comments or 0)) / float(followers) * 100.0, 2)
    elif isinstance(ig_real.get("engagement_rate"), (int, float)) and has_real_sync:
        eng_pct = round(float(ig_real["engagement_rate"]), 2)
    else:
        eng_pct = None

    parsed_dates = [d for d in (_parse_iso_dt(p.get("published_at")) for p in posts) if d is not None]
    recent_30d_posts = [d for d in parsed_dates if d >= now_utc - timedelta(days=30)]
    posts_per_week_30d = round(len(recent_30d_posts) / 4.28, 1) if parsed_dates else None
    days_since_last = max(0, (now_utc - max(parsed_dates)).days) if parsed_dates else None

    # Breakdown por formato
    fmt_buckets: Dict[str, List[Dict[str, Any]]] = {"Reels": [], "Carrossel": [], "Foto": []}
    for p in posts:
        fmt_buckets.setdefault(_normalize_format_label(p.get("media_type")), []).append(p)
    breakdown: List[Dict[str, Any]] = []
    best_fmt = None
    best_score = -1.0
    for fmt_name, group in fmt_buckets.items():
        cnt = len(group)
        if cnt == 0:
            continue
        f_likes = round(sum(x["likes"] for x in group) / cnt, 1)
        f_comm = round(sum(x["comments"] for x in group) / cnt, 1)
        f_eng = round(((f_likes + f_comm) / float(followers)) * 100.0, 2) if followers and followers > 0 else None
        score = f_likes + (f_comm * 2.0)
        if score > best_score:
            best_score = score
            best_fmt = fmt_name
        breakdown.append({
            "format": fmt_name,
            "count": cnt,
            "share_pct": round((cnt / total_posts) * 100.0, 1) if total_posts else 0.0,
            "avg_likes": f_likes,
            "avg_comments": f_comm,
            "avg_engagement_rate_pct": f_eng,
            "is_top_format": False,
        })
    for row in breakdown:
        row["is_top_format"] = row["format"] == best_fmt

    top_posts = sorted(posts, key=lambda p: p["likes"] + p["comments"] * 2, reverse=True)[:3]

    cutoff_30d = now_utc - timedelta(days=30)
    linkpage_clicks_30d = (
        db.query(func.count(LinkpageEvent.id))
        .filter(
            LinkpageEvent.tenant_id == tenant.id,
            LinkpageEvent.is_bot.is_(False),
            LinkpageEvent.is_test.is_(False),
            LinkpageEvent.event_type.in_(["cta_click", "whatsapp_click", "external_destination_click"]),
            LinkpageEvent.created_at >= cutoff_30d,
        )
        .scalar()
        or 0
    )

    return {
        "tenant_id": tenant.id,
        "client_name": tenant.name,
        "niche": tenant.niche or "Posicionamento Estratégico",
        "handle": f"@{clean_handle}" if clean_handle else "",
        "clean_handle": clean_handle,
        "full_name": ig_real.get("full_name") or tenant.name,
        "biography": ig_real.get("biography") or "",
        "avatar_url": build_tenant_avatar_url(tenant, has_real_sync=has_real_sync),
        "followers": int(followers) if isinstance(followers, (int, float)) else None,
        "following": int(following) if isinstance(following, (int, float)) else None,
        "posts_count": int(posts_count) if isinstance(posts_count, (int, float)) else None,
        "last_synced_at": last_synced,
        "sync_status": sync_status,
        "apify_configured": bool(os.getenv("APIFY_TOKEN")),
        "growth": {
            "followers_delta_7d": delta_7d,
            "followers_delta_30d": delta_30d,
            "followers_growth_pct_30d": growth_pct_30d,
            "history_points_count": len(history_rows),
        },
        "engagement": {
            "audited_posts_count": total_posts,
            "avg_likes": avg_likes,
            "avg_comments": avg_comments,
            "engagement_rate_pct": eng_pct,
            "comment_to_like_ratio_pct": comment_ratio,
            "posts_per_week_30d": posts_per_week_30d,
            "days_since_last_post": days_since_last,
            "linkpage_clicks_30d": int(linkpage_clicks_30d),
        },
        "format_breakdown": breakdown,
        "recent_posts": posts[:6],
        "top_posts": top_posts,
        "goals": _build_goals_dual_horizon(db, tenant),
    }
