"""
MARCO ZERO - Rotas da API de Memoria Estrategica, Estudo Interativo, Link Page Briefing e Resultados Integrados ("Meu Negocio").
"""
import os
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.params import Param
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from api.dependencies import get_current_user, get_db
from api.utils import clean_db_username
from database.models import (
    Tenant, User, ClientBriefing, StrategicMap, TrackedProfile,
    ProfileHistory, Post, PostSnapshot, LinkpageEvent, SelfReportedMetric,
    BrandAsset, Hypothesis
)
from database.checkup_models import CheckupSession, CheckupResult
from modules.central import map_engine, plan_engine
from modules.billing.access import require_feature, require_active_access
from modules.prisma_engine.flags import is_prisma_enabled
from modules.studio.instagram_analytics import resolve_authorized_tenant

router = APIRouter(prefix="/api/business-memory", tags=["Memória Estratégica & Meu Negócio"], dependencies=[Depends(require_active_access)])


class BusinessMemoryUpdate(BaseModel):
    name: Optional[str] = None
    niche: Optional[str] = None
    social_handle: Optional[str] = None
    promise: Optional[str] = None
    differentiation: Optional[str] = None
    ticket_price: Optional[str] = None
    delivery_format: Optional[str] = None
    target_persona: Optional[str] = None
    core_pains: Optional[str] = None
    false_beliefs: Optional[str] = None
    tone_of_voice: Optional[str] = None
    adjectives_want: Optional[str] = None
    adjectives_avoid: Optional[str] = None
    brand_rituals: Optional[List[str]] = None
    primary_goal_30d: Optional[str] = None
    competitor_1: Optional[str] = None
    attention_thief: Optional[str] = None
    voice_common_question: Optional[str] = None


class LinkPageBriefingPayload(BaseModel):
    typography: str
    colors: str
    whatsapp: str
    whatsapp_message: Optional[str] = ""
    headline: str
    bio: str
    links: List[str] = []
    logo_url: Optional[str] = ""
    photos_url: Optional[str] = ""
    notes: Optional[str] = ""


class SyncInstagramPayload(BaseModel):
    handle: str
    run_apify_live: bool = True


class ChoosePositioningPayload(BaseModel):
    positioning_name: str
    thesis: str
    unique_mechanism: Optional[str] = None


class BusinessProfileSchema(BaseModel):
    # 1. Identificação & Contato
    brand_name: Optional[str] = None
    legal_name: Optional[str] = None
    document_id: Optional[str] = None
    founder_name: Optional[str] = None
    founder_role: Optional[str] = None
    email: Optional[str] = None
    whatsapp: Optional[str] = None
    city_state: Optional[str] = None
    website_url: Optional[str] = None
    instagram_handle: Optional[str] = None

    # 2. Posicionamento & Mercado
    niche: Optional[str] = None
    subniche: Optional[str] = None
    macro_niche_slug: Optional[str] = None
    subniche_slug: Optional[str] = None
    custom_niche_label: Optional[str] = None
    market_segment: Optional[str] = None  # B2B, B2C, Híbrido, D2C
    business_model: Optional[str] = None  # Serviços/Consultoria, Infoproduto, SaaS, E-commerce, Físico
    years_in_market: Optional[str] = None
    monthly_revenue_tier: Optional[str] = None
    avg_ticket: Optional[str] = None

    # 3. Oferta Central & Mecanismo Único
    flagship_offer_name: Optional[str] = None
    flagship_price: Optional[str] = None
    core_promise: Optional[str] = None
    hidden_problem: Optional[str] = None
    unique_mechanism: Optional[str] = None
    delivery_format: Optional[str] = None
    guarantee_type: Optional[str] = None
    deliverables: Optional[str] = None

    # 4. Público-Alvo, ICP & Psicografia
    target_buyer_role: Optional[str] = None
    demographics: Optional[str] = None
    core_pain: Optional[str] = None
    core_desire: Optional[str] = None
    sales_objection: Optional[str] = None
    daily_symptoms: Optional[str] = None
    false_belief: Optional[str] = None

    # 5. Branding, Tom de Voz & Diretrizes
    brand_archetype: Optional[str] = None
    tone_of_voice: Optional[str] = None
    forbidden_terms: Optional[str] = None
    editorial_pillars: Optional[List[str]] = None
    common_enemy: Optional[str] = None

    # Metadados opcionais de proveniência explícita (declared | prisma_accepted | inferred | default)
    field_sources: Optional[Dict[str, str]] = None



def _add_business_days(start_dt: datetime, business_days: int = 5) -> datetime:
    current = start_dt
    added = 0
    while added < business_days:
        current += timedelta(days=1)
        if current.weekday() < 5:
            added += 1
    return current


@router.get("")
def get_business_memory(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna o estado consolidado da Memoria Estrategica do negocio."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    b_data = (briefing.raw_data or {}) if briefing else {}

    # Busca o ultimo diagnostico do check-up do proprio usuario se existir (isolado por e-mail/contato)
    diagnostic_summary = None
    try:
        from database.checkup_models import Contact
        if current_user.email:
            latest_result = (
                db.query(CheckupResult)
                .join(CheckupSession, CheckupResult.session_id == CheckupSession.id)
                .join(Contact, CheckupSession.contact_id == Contact.id)
                .filter(Contact.email == current_user.email)
                .order_by(CheckupResult.computed_at.desc())
                .first()
            )
            if latest_result:
                band_obj = getattr(latest_result, "band", None)
                diagnostic_summary = {
                    "score": float(latest_result.score_total or 0.0),
                    "band_code": getattr(band_obj, "code", None),
                    "band_title": getattr(band_obj, "title", None),
                    "strong_dimension": (latest_result.strengths[0] if isinstance(latest_result.strengths, list) and latest_result.strengths else None),
                    "weak_dimensions": latest_result.top_gaps if isinstance(latest_result.top_gaps, list) else [],
                }
    except Exception:
        diagnostic_summary = None

    # Busca mapa estrategico se disponivel
    strat_map = db.query(StrategicMap).filter(StrategicMap.tenant_id == tenant.id).first()
    map_summary = strat_map.summary if strat_map else None

    # Link Page Briefing e SLA de 5 dias úteis
    lp_raw = tenant.linkpage_data or {}
    lp_briefing = lp_raw.get("briefing") if isinstance(lp_raw, dict) else None
    submitted_at_str = (lp_briefing or {}).get("submitted_at")
    if submitted_at_str:
        try:
            sub_dt = datetime.fromisoformat(submitted_at_str)
        except Exception:
            sub_dt = tenant.created_at or datetime.now(timezone.utc)
    else:
        sub_dt = tenant.created_at or datetime.now(timezone.utc)
    if sub_dt.tzinfo is None:
        sub_dt = sub_dt.replace(tzinfo=timezone.utc)
    delivery_dt = _add_business_days(sub_dt, 5)

    assets = db.query(BrandAsset).filter(BrandAsset.tenant_id == tenant.id).order_by(BrandAsset.created_at.desc()).all()
    is_study_submitted = bool(b_data.get("study_form_submitted"))

    return {
        "tenant_id": tenant.id,
        "name": tenant.name,
        "niche": tenant.niche or b_data.get("niche", ""),
        "social_handle": tenant.social_handle or b_data.get("expert_instagram", ""),
        "created_at": tenant.created_at.isoformat() if tenant.created_at else None,

        # Status de Preenchimento do Formulário do Estudo
        "study": {
            "is_submitted": is_study_submitted,
            "submitted_at": b_data.get("study_form_submitted_at"),
            "status": "ready" if is_study_submitted else "awaiting_form",
        },

        # Oferta & Posicionamento
        "offer": {
            "promise": (tenant.transformacao_desejada or b_data.get("problem_solved", "")) if is_study_submitted else b_data.get("problem_solved", ""),
            "differentiation": b_data.get("differentiation", ""),
            "ticket_price": b_data.get("ticket_price", ""),
            "delivery_format": b_data.get("delivery_format", "Presencial e Online")
        },

        # Persona & Psicografia
        "persona": {
            "target_buyer": b_data.get("buyer_occupation", ""),
            "core_pains": (tenant.maior_medo or b_data.get("voice_objections", "")) if is_study_submitted else b_data.get("voice_objections", ""),
            "false_beliefs": (tenant.falsa_crenca or b_data.get("voice_common_complaint", "")) if is_study_submitted else b_data.get("voice_common_complaint", ""),
            "desired_transformation": tenant.transformacao_desejada or "",
            "common_question": b_data.get("voice_common_question", "")
        },

        # Inteligência Competitiva
        "market": {
            "competitor_1": b_data.get("competitor_1", ""),
            "attention_thief": b_data.get("attention_thief", "")
        },

        # Tom de Voz e Marca
        "brand_voice": {
            "tone": b_data.get("current_tone", ""),
            "adjectives_want": b_data.get("adjectives_want", ""),
            "adjectives_avoid": b_data.get("adjectives_avoid", "")
        },

        # Metas de Crescimento (Ciclo 30 dias)
        "goals": {
            "goal_short_30d": b_data.get("goal_short", ""),
            "primary_metric": "contact_initiated",
            "cycle_number": 1
        },

        # Link Page Manufaturada & Ativos
        "linkpage": {
            "is_briefing_submitted": bool(tenant.linkpage_completed or lp_briefing),
            "page_status": tenant.page_status or ("in_production" if tenant.linkpage_completed else "awaiting_briefing"),
            "published_slug": tenant.published_page_slug or (tenant.name or "meu-negocio").lower().replace(" ", "-"),
            "submitted_at": sub_dt.isoformat(),
            "estimated_delivery_at": delivery_dt.isoformat(),
            "sla_business_days": 5,
            "briefing": lp_briefing or {},
            "assets": [
                {
                    "id": a.id,
                    "asset_type": a.asset_type,
                    "filename": a.original_filename,
                    "size_bytes": a.file_size_bytes,
                    "mime_type": a.mime_type,
                    "url": f"/api/client-portal/assets/{a.id}",
                    "created_at": a.created_at.isoformat() if a.created_at else None,
                }
                for a in assets
            ]
        },

        # Diagnóstico e Auditoria
        "diagnostic": diagnostic_summary,
        "strategic_map_summary": map_summary,
        "prisma": (
            __import__("modules.prisma_engine.suggestions", fromlist=["get_tenant_prisma_memory_status"]).get_tenant_prisma_memory_status(db, tenant)
            if __import__("modules.prisma_engine.flags", fromlist=["is_prisma_enabled"]).is_prisma_enabled()
            else {"enabled": False, "status": "retired"}
        ),
    }


@router.put("")
def update_business_memory(
    payload: BusinessMemoryUpdate,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza a Memoria Estrategica e regenera automaticamente os 5 volumes do Estudo Estrategico."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    if payload.name is not None and payload.name.strip():
        tenant.name = payload.name.strip()
    if payload.niche is not None and payload.niche.strip():
        tenant.niche = payload.niche.strip()
    if payload.social_handle is not None and payload.social_handle.strip():
        tenant.social_handle = payload.social_handle.strip()
        clean_ig = clean_db_username(payload.social_handle)
        if clean_ig:
            tp = db.query(TrackedProfile).filter(
                TrackedProfile.tenant_id == tenant.id,
                TrackedProfile.is_client_account.is_(True)
            ).first()
            if tp:
                tp.username = clean_ig
            else:
                db.add(TrackedProfile(
                    tenant_id=tenant.id,
                    username=clean_ig,
                    niche=tenant.niche or "Geral",
                    is_client_account=True
                ))
    if payload.promise is not None:
        tenant.transformacao_desejada = payload.promise
    if payload.core_pains is not None:
        tenant.maior_medo = payload.core_pains
    if payload.false_beliefs is not None:
        tenant.falsa_crenca = payload.false_beliefs

    # Atualiza ou cria ClientBriefing com raw_data e answers sincronizados para o map_engine
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id, raw_data={}, answers={})
        db.add(briefing)
        db.flush()

    raw = dict(briefing.raw_data or {})
    ans = dict(briefing.answers or {})

    if payload.name:
        raw["project_name"] = payload.name
    if payload.niche:
        raw["niche"] = payload.niche
    if payload.social_handle:
        raw["expert_instagram"] = payload.social_handle
    if payload.promise:
        raw["problem_solved"] = payload.promise
    if payload.differentiation:
        raw["differentiation"] = payload.differentiation
    if payload.ticket_price:
        raw["ticket_price"] = payload.ticket_price
    if payload.delivery_format:
        raw["delivery_format"] = payload.delivery_format
    if payload.target_persona:
        raw["buyer_occupation"] = payload.target_persona
    if payload.core_pains:
        raw["voice_objections"] = payload.core_pains
    if payload.false_beliefs:
        raw["voice_common_complaint"] = payload.false_beliefs
    if payload.voice_common_question:
        raw["voice_common_question"] = payload.voice_common_question
    if payload.tone_of_voice:
        raw["current_tone"] = payload.tone_of_voice
    if payload.adjectives_want:
        raw["adjectives_want"] = payload.adjectives_want
    if payload.adjectives_avoid:
        raw["adjectives_avoid"] = payload.adjectives_avoid
    if payload.primary_goal_30d:
        raw["goal_short"] = payload.primary_goal_30d
    if payload.competitor_1:
        raw["competitor_1"] = payload.competitor_1
    if payload.attention_thief:
        raw["attention_thief"] = payload.attention_thief

    # Sincroniza tambem a estrutura aninhada de answers usada pelo map_engine
    ans["identificacao"] = {
        **(ans.get("identificacao") or {}),
        "project_name": tenant.name,
        "niche": tenant.niche or raw.get("niche", "Serviços Especializados"),
        "expert_name": tenant.name,
    }
    ans["modelo_negocio"] = {
        **(ans.get("modelo_negocio") or {}),
        "offer_description": raw.get("problem_solved", tenant.transformacao_desejada or ""),
        "ticket_price": raw.get("ticket_price", "Sob consulta"),
    }
    ans["comprador"] = {
        **(ans.get("comprador") or {}),
        "voice_objections": raw.get("voice_objections", tenant.maior_medo or ""),
        "voice_common_question": raw.get("voice_common_question", "Como funciona o atendimento e qual o prazo de entrega?"),
    }
    ans["mecanismo_unico"] = {
        **(ans.get("mecanismo_unico") or {}),
        "differentiation": raw.get("differentiation", "Atendimento autoral e processo estruturado"),
        "problem_solved": raw.get("problem_solved", tenant.transformacao_desejada or ""),
    }
    ans["inteligencia_competitiva"] = {
        **(ans.get("inteligencia_competitiva") or {}),
        "competitor_1": raw.get("competitor_1", "Profissionais tradicionais do nicho"),
        "attention_thief": raw.get("attention_thief", "Conteúdos soltos sem conexão comercial"),
    }

    raw["study_form_submitted"] = True
    raw["study_form_submitted_at"] = datetime.now(timezone.utc).isoformat()
    briefing.raw_data = raw
    briefing.answers = ans
    briefing.raw_form_data = None

    # Regenera o StrategicMap preservando os volumes já revisados pelo cliente
    existing_map = db.query(StrategicMap).filter(StrategicMap.tenant_id == tenant.id).first()
    preserved_reviews = list(existing_map.reviewed_pillars or []) if existing_map else []
    if existing_map:
        db.delete(existing_map)
        db.flush()

    db.commit()

    new_map = map_engine.get_or_create_strategic_map(db, tenant)
    if preserved_reviews:
        new_map.reviewed_pillars = preserved_reviews
        db.commit()

    plan_engine.sync_journey(db, tenant, current_user)

    return {
        "success": True,
        "message": "Memória Estratégica e Estudo de 5 Volumes atualizados com sucesso!"
    }


@router.post("/choose-positioning")
def choose_positioning(
    payload: ChoosePositioningPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Permite ao cliente escolher ativamente sua tese de posicionamento entre as opções do Dossiê."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id, raw_data={}, answers={})
        db.add(briefing)

    raw = dict(briefing.raw_data or {})
    raw["active_positioning"] = payload.positioning_name
    raw["active_thesis"] = payload.thesis
    if payload.unique_mechanism:
        raw["differentiation"] = payload.unique_mechanism
    briefing.raw_data = raw

    tenant.transformacao_desejada = payload.thesis
    db.commit()

    from modules.central.map_engine import get_or_create_strategic_map
    get_or_create_strategic_map(db, tenant, force_refresh=True)

    return {
        "status": "success",
        "message": f"Tese '{payload.positioning_name}' adotada com sucesso!",
        "active_positioning": payload.positioning_name,
        "thesis": payload.thesis,
    }


@router.post("/linkpage-briefing")
def save_linkpage_briefing(
    payload: LinkPageBriefingPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _access = Depends(require_feature("linkpage"))
):
    """Salva o briefing oficial da Link Page manufaturada pelo VRTICE e inicia a contagem de 5 dias úteis."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    now = datetime.now(timezone.utc)
    delivery = _add_business_days(now, 5)

    current_lp = dict(tenant.linkpage_data or {}) if isinstance(tenant.linkpage_data, dict) else {}
    current_lp["briefing"] = {
        "typography": payload.typography,
        "colors": payload.colors,
        "whatsapp": payload.whatsapp,
        "whatsapp_message": payload.whatsapp_message,
        "headline": payload.headline,
        "bio": payload.bio,
        "links": payload.links,
        "logo_url": payload.logo_url,
        "photos_url": payload.photos_url,
        "notes": payload.notes,
        "submitted_at": now.isoformat(),
        "estimated_delivery_at": delivery.isoformat(),
    }
    tenant.linkpage_data = current_lp
    tenant.linkpage_completed = True
    if not tenant.page_status or tenant.page_status == "draft":
        tenant.page_status = "in_production"

    db.commit()
    return {
        "success": True,
        "message": "Briefing e materiais registrados! Sua página entrou na esteira de manufatura VRTICE (prazo: 5 dias úteis).",
        "submitted_at": now.isoformat(),
        "estimated_delivery_at": delivery.isoformat(),
        "page_status": tenant.page_status
    }


@router.get("/analytics")
def get_unified_business_analytics(
    days: int = Query(30, ge=1, le=365),
    handle_override: Optional[str] = Query(None, description="Permite inspecionar um @handle específico auditado no banco"),
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna Resultados Integrados Reais para a aba 'Meu Negócio':
    - Filtro 1: Instagram do Cliente (dados reais de ProfileHistory, Post e PostSnapshot)
    - Filtro 2: Sua Página (dados reais de LinkpageEvent e BrandAsset)
    - Filtro 3: Funil Consolidado (combinando tráfego, cliques e vendas reais registradas)
    """
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    now = datetime.now(timezone.utc)
    start_date = now - timedelta(days=days)

    # 1. Determinar o @handle do Instagram do cliente
    tracked = db.query(TrackedProfile).filter(
        TrackedProfile.tenant_id == tenant.id,
        TrackedProfile.is_client_account.is_(True)
    ).first()

    raw_handle = handle_override or (tracked.username if tracked else None) or tenant.social_handle or ""
    clean_handle = clean_db_username(raw_handle)

    # Lista de todos os handles reais que possuem dados auditados no banco (para transparência e teste real)
    audited_handles_rows = (
        db.query(
            ProfileHistory.username,
            func.max(ProfileHistory.followers).label("followers"),
            func.max(ProfileHistory.posts_count).label("posts_count")
        )
        .filter(ProfileHistory.followers > 0)
        .group_by(ProfileHistory.username)
        .order_by(desc("followers"))
        .limit(20)
        .all()
    )
    audited_handles = [
        {
            "username": r.username.lstrip("@"),
            "followers": int(r.followers or 0),
            "posts_count": int(r.posts_count or 0)
        }
        for r in audited_handles_rows
    ]

    # Busca histórico real do perfil (com ou sem @ no banco)
    ph_candidates = [clean_handle, f"@{clean_handle}"] if clean_handle else []
    history_rows = []
    if ph_candidates:
        history_rows = (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username.in_(ph_candidates))
            .order_by(desc(ProfileHistory.followers), desc(ProfileHistory.date))
            .limit(5)
            .all()
        )

    latest_ph = history_rows[0] if history_rows else None
    prev_ph = history_rows[1] if len(history_rows) > 1 else None

    followers = int(latest_ph.followers or 0) if latest_ph else 0
    following = int(latest_ph.following or 0) if latest_ph else 0
    profile_posts_total = int(latest_ph.posts_count or 0) if latest_ph else 0
    delta_followers = (followers - int(prev_ph.followers or 0)) if (latest_ph and prev_ph and prev_ph.followers) else 0
    last_ig_sync = latest_ph.date.isoformat() if (latest_ph and latest_ph.date) else None

    # Busca posts reais no banco
    posts_rows = []
    if ph_candidates:
        posts_rows = (
            db.query(Post)
            .filter(Post.username.in_(ph_candidates))
            .order_by(desc(Post.published_at))
            .limit(24)
            .all()
        )

    posts_list = []
    total_likes = 0
    total_comments = 0
    total_views = 0
    eng_rates = []
    format_buckets: Dict[str, Dict[str, Any]] = {
        "Reels / Vídeo": {"count": 0, "likes": 0, "comments": 0, "views": 0},
        "Carrossel": {"count": 0, "likes": 0, "comments": 0, "views": 0},
        "Imagem / Post": {"count": 0, "likes": 0, "comments": 0, "views": 0},
    }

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

        mtype = p.media_type or ""
        if "Video" in mtype or "Reel" in mtype:
            fmt_label = "Reels / Vídeo"
        elif "Sidecar" in mtype:
            fmt_label = "Carrossel"
        else:
            fmt_label = "Imagem / Post"

        eng_rate = round(((likes + comments) / followers) * 100, 2) if followers > 0 else 0.0
        eng_rates.append(eng_rate)

        total_likes += likes
        total_comments += comments
        total_views += views

        format_buckets[fmt_label]["count"] += 1
        format_buckets[fmt_label]["likes"] += likes
        format_buckets[fmt_label]["comments"] += comments
        format_buckets[fmt_label]["views"] += views

        posts_list.append({
            "shortcode": p.shortcode,
            "url": p.url or f"https://www.instagram.com/p/{p.shortcode}/",
            "published_at": p.published_at.isoformat() if p.published_at else None,
            "format": fmt_label,
            "media_type": mtype,
            "caption": (p.caption or "").strip(),
            "likes": likes,
            "comments": comments,
            "views": views,
            "engagement_rate": eng_rate,
        })

    avg_eng_rate = round(sum(eng_rates) / len(eng_rates), 2) if eng_rates else 0.0

    formats_summary = []
    for fmt_name, b in format_buckets.items():
        if b["count"] > 0:
            avg_interactions = round((b["likes"] + b["comments"]) / b["count"], 1)
            formats_summary.append({
                "format": fmt_name,
                "count": b["count"],
                "share_percent": round((b["count"] / len(posts_list)) * 100, 1) if posts_list else 0,
                "avg_interactions": avg_interactions,
                "total_views": b["views"]
            })

    has_real_ig_data = bool(followers > 0 or len(posts_list) > 0)

    # 2. Métricas Reais da Sua Página (LinkpageEvent)
    base_events_q = db.query(LinkpageEvent).filter(
        LinkpageEvent.tenant_id == tenant.id,
        LinkpageEvent.is_bot.is_(False),
        LinkpageEvent.is_test.is_(False),
        LinkpageEvent.created_at >= start_date
    )

    page_views = base_events_q.filter(LinkpageEvent.event_type == "page_view").count()
    cta_clicks = base_events_q.filter(LinkpageEvent.event_type == "cta_click").count()
    whatsapp_clicks = base_events_q.filter(LinkpageEvent.event_type == "whatsapp_click").count()
    other_clicks = base_events_q.filter(
        LinkpageEvent.event_type.in_(["external_destination_click", "form_submit"])
    ).count()
    total_clicks = cta_clicks + whatsapp_clicks + other_clicks
    ctr_percent = round((total_clicks / page_views) * 100, 2) if page_views > 0 else 0.0

    # 3. Métricas Comerciais Reais Registradas pelo Cliente (SelfReportedMetric)
    sr_q = db.query(SelfReportedMetric).filter(
        SelfReportedMetric.tenant_id == tenant.id,
        SelfReportedMetric.reported_at >= start_date
    )
    sr_all = sr_q.order_by(desc(SelfReportedMetric.reported_at)).all()
    leads_count = sum(m.quantity for m in sr_all if m.metric_type == "lead")
    sales_count = sum(m.quantity for m in sr_all if m.metric_type == "sale")
    sales_revenue = sum(float(m.revenue or 0) for m in sr_all if m.metric_type == "sale")

    # Hipótese ativa
    active_hyp = db.query(Hypothesis).filter(
        Hypothesis.tenant_id == tenant.id,
        Hypothesis.status == "observing"
    ).order_by(Hypothesis.id.desc()).first()

    return {
        "period_days": days,
        "instagram": {
            "handle": f"@{clean_handle}" if clean_handle else "",
            "clean_handle": clean_handle,
            "has_real_data": has_real_ig_data,
            "followers": followers,
            "delta_followers": delta_followers,
            "following": following,
            "profile_posts_total": profile_posts_total or len(posts_list),
            "audited_posts_count": len(posts_list),
            "avg_engagement_rate": avg_eng_rate,
            "total_likes": total_likes,
            "total_comments": total_comments,
            "total_views": total_views,
            "last_synced_at": last_ig_sync,
            "formats": formats_summary,
            "posts": posts_list,
            "audited_handles_available": audited_handles,
            "apify_configured": bool(os.getenv("APIFY_TOKEN")),
        },
        "page": {
            "slug": tenant.published_page_slug or (tenant.name or "meu-negocio").lower().replace(" ", "-"),
            "status": tenant.page_status or ("in_production" if tenant.linkpage_completed else "awaiting_briefing"),
            "linkpage_completed": bool(tenant.linkpage_completed),
            "page_views": page_views,
            "cta_clicks": cta_clicks,
            "whatsapp_clicks": whatsapp_clicks,
            "other_clicks": other_clicks,
            "total_clicks": total_clicks,
            "ctr_percent": ctr_percent,
        },
        "commercial": {
            "leads_count": leads_count,
            "sales_count": sales_count,
            "sales_revenue": round(sales_revenue, 2),
            "recent_entries": [
                {
                    "id": m.id,
                    "metric_type": m.metric_type,
                    "quantity": m.quantity,
                    "revenue": float(m.revenue or 0),
                    "channel": m.channel,
                    "notes": m.notes,
                    "reported_at": m.reported_at.isoformat() if m.reported_at else None,
                }
                for m in sr_all[:10]
            ]
        },
        "active_hypothesis": {
            "id": active_hyp.id,
            "title": active_hyp.title,
            "applied_change": active_hyp.applied_change,
            "observation_window_days": active_hyp.observation_window_days,
            "started_at": active_hyp.started_at.isoformat() if active_hyp.started_at else None,
            "status": active_hyp.status,
        } if active_hyp else None
    }


def run_live_apify_sync(
    handle: str,
    current_user: User,
    db: Session,
    run_apify_live: bool = True,
    target_tenant: Optional[Tenant] = None,
) -> Dict[str, Any]:
    tenant = target_tenant or db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado.")

    clean_handle = clean_db_username(handle)
    if not clean_handle:
        raise HTTPException(status_code=400, detail="Informe um @usuário válido do Instagram.")

    tenant.social_handle = f"@{clean_handle}"

    tp = db.query(TrackedProfile).filter(
        TrackedProfile.tenant_id == tenant.id,
        TrackedProfile.is_client_account.is_(True)
    ).first()
    if tp:
        tp.username = clean_handle
        tp.is_active = True
    else:
        db.add(TrackedProfile(
            tenant_id=tenant.id,
            username=clean_handle,
            niche=tenant.niche or "Geral",
            is_client_account=True,
            is_active=True
        ))
    db.commit()

    followers = 0
    following = 0
    posts_count = 0
    full_name = tenant.name
    bio = ""
    profile_pic = ""
    eng_rate = 0.0
    audited_posts_count = 0

    apify_token = os.getenv("APIFY_TOKEN")
    if run_apify_live and apify_token:
        try:
            from modules.workers.apify_worker import OrionWorker

            worker = OrionWorker(apify_token)
            run_input = {
                "usernames": [clean_handle],
                "resultsType": "details",
                "resultsLimit": 12,
            }
            actor_run = worker.apify_client.actor("apify/instagram-profile-scraper").call(
                run_input=run_input,
                timeout_secs=90
            )
            dataset_items = worker.apify_client.dataset(actor_run["defaultDatasetId"]).list_items().items

            if dataset_items:
                p_item = dataset_items[0]
                followers = int(p_item.get("followersCount", 0) or 0)
                following = int(p_item.get("followsCount", 0) or 0)
                posts_count = int(p_item.get("postsCount", 0) or 0)
                full_name = p_item.get("fullName", "") or (tenant.linkpage_data or {}).get("instagram_real", {}).get("full_name", "")
                bio = p_item.get("biography", "") or ""
                profile_pic = p_item.get("profilePicUrlHD") or p_item.get("profilePicUrl") or ""

                # Cache local permanente da foto de perfil + cópia durável base64 no PostgreSQL
                local_avatar_url = ""
                profile_pic_b64 = ""
                if profile_pic:
                    try:
                        import base64
                        import urllib.request
                        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                        avatar_dir = os.path.join(base_dir, "storage", "avatars")
                        os.makedirs(avatar_dir, exist_ok=True)
                        avatar_path = os.path.join(avatar_dir, f"{tenant.id}.jpg")
                        req = urllib.request.Request(
                            profile_pic,
                            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                        )
                        with urllib.request.urlopen(req, timeout=12) as response:
                            avatar_bytes = response.read()
                        if avatar_bytes and len(avatar_bytes) > 512:
                            with open(avatar_path, "wb") as f:
                                f.write(avatar_bytes)
                            local_avatar_url = f"/api/instagram/avatar/{tenant.id}"
                            if len(avatar_bytes) <= 200_000:
                                profile_pic_b64 = base64.b64encode(avatar_bytes).decode("ascii")
                    except Exception as e:
                        print(f"[AVATAR CACHE WARNING] Falha ao salvar avatar do Instagram: {e}")

                final_avatar = local_avatar_url or profile_pic
                if final_avatar:
                    current_user.avatar_url = final_avatar

                posts = p_item.get("latestPosts", [])
                audited_posts_count = len(posts)
                if followers > 0 and posts:
                    total_interactions = sum(
                        (p.get("likesCount", 0) or 0) + (p.get("commentsCount", 0) or 0)
                        for p in posts
                    )
                    eng_rate = round((total_interactions / (audited_posts_count * followers)) * 100, 2)

                # Processa e persiste no banco relacional de forma segura
                try:
                    worker.process_and_save(dataset_items)
                except Exception as save_err:
                    print(f"[WORKER SAVE WARNING] {save_err}")

            worker.db.close()
        except Exception as e:
            print(f"[APIFY SYNC WARNING] Falha na coleta ao vivo: {e}")

    # Fallback para ProfileHistory caso followers seja 0
    if followers == 0:
        latest_ph = (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username == clean_handle)
            .order_by(desc(ProfileHistory.date))
            .first()
        )
        if latest_ph:
            followers = int(latest_ph.followers or 0)
            following = int(latest_ph.following or 0)
            posts_count = int(latest_ph.posts_count or 0)

    # Persiste na linkpage_data['instagram_real'] para leitura rápida em todo o sistema
    current_lp = dict(tenant.linkpage_data or {}) if isinstance(tenant.linkpage_data, dict) else {}
    cached_pic = (current_lp.get("instagram_real") or {}).get("profile_pic_url") or current_user.avatar_url or ""
    final_pic_to_save = final_avatar if 'final_avatar' in locals() and final_avatar else (profile_pic or cached_pic)

    recent_posts_list = []
    if 'posts' in locals() and posts:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        posts_dir = os.path.join(base_dir, "storage", "posts")
        os.makedirs(posts_dir, exist_ok=True)

        for i, p in enumerate(posts[:12]):
            shortcode = p.get("shortCode") or p.get("id") or f"post-{i}"
            disp_url = p.get("displayUrl") or p.get("thumbnailUrl") or ""

            # Cache local em disco da imagem do cover para carregamento instantâneo sem bloqueio CORS
            cover_url = disp_url
            if shortcode and disp_url:
                img_path = os.path.join(posts_dir, f"{shortcode}.jpg")
                if not os.path.exists(img_path):
                    try:
                        import urllib.request
                        import ssl
                        ssl_ctx = ssl._create_unverified_context()
                        req = urllib.request.Request(
                            disp_url,
                            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                        )
                        with urllib.request.urlopen(req, timeout=10, context=ssl_ctx) as img_resp:
                            with open(img_path, "wb") as f_img:
                                f_img.write(img_resp.read())
                    except Exception as img_err:
                        print(f"[COVER CACHE WARNING] Falha ao salvar cover {shortcode}: {img_err}")

                if os.path.exists(img_path):
                    cover_url = f"/api/instagram/post-cover/{shortcode}"

            recent_posts_list.append({
                "id": p.get("id") or shortcode,
                "shortcode": shortcode,
                "url": p.get("url") or (f"https://www.instagram.com/p/{shortcode}/" if shortcode else ""),
                "display_url": cover_url,
                "caption": (p.get("caption") or "")[:240],
                "likes": int(p.get("likesCount", 0) or 0),
                "comments": int(p.get("commentsCount", 0) or 0),
                "media_type": "Reels" if p.get("isVideo") else ("Carrossel" if p.get("type") == "Sidecar" else "Foto"),
                "published_at": p.get("timestamp") or "",
            })
    elif current_lp.get("instagram_real", {}).get("recent_posts"):
        recent_posts_list = current_lp.get("instagram_real", {}).get("recent_posts")

    current_lp["instagram_real"] = {
        "handle": f"@{clean_handle}",
        "clean_handle": clean_handle,
        "full_name": full_name,
        "biography": bio,
        "profile_pic_url": final_pic_to_save,
        "profile_pic_raw_hd": profile_pic or (current_lp.get("instagram_real") or {}).get("profile_pic_raw_hd", ""),
        "profile_pic_b64": (profile_pic_b64 if 'profile_pic_b64' in locals() and profile_pic_b64 else (current_lp.get("instagram_real") or {}).get("profile_pic_b64", "")),
        "followers": followers,
        "following": following,
        "posts_count": posts_count,
        "engagement_rate": eng_rate,
        "audited_posts_count": audited_posts_count,
        "recent_posts": recent_posts_list,
        "last_synced_at": datetime.now(timezone.utc).isoformat(),
        "source": "apify_live" if (run_apify_live and apify_token) else "database",
        "apify_configured": bool(apify_token)
    }
    tenant.linkpage_data = current_lp
    db.commit()

    return {
        "success": True,
        "handle": f"@{clean_handle}",
        "message": f"Perfil @{clean_handle} sincronizado com sucesso em tempo real via Apify.",
        "metrics": current_lp["instagram_real"]
    }


@router.post("/sync-instagram")
def sync_instagram_profile(
    payload: SyncInstagramPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Vincula o @handle do Instagram ao negócio do cliente e executa sincronização real via Apify.
    """
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)
    return run_live_apify_sync(payload.handle, current_user, db, payload.run_apify_live, target_tenant=tenant)


@router.get("/business-profile")
def get_business_profile(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna o cadastro empresarial e operacional completo do negócio."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = (briefing.raw_data or {}) if briefing else {}
    bp = raw.get("business_profile") or {}
    lp = tenant.linkpage_data or {}
    ig_real = (lp.get("instagram_real") or {}) if isinstance(lp, dict) else {}

    clean_ig = clean_db_username(tenant.social_handle or bp.get("instagram_handle") or "")

    ph = None
    if clean_ig:
        ph = (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username == clean_ig)
            .order_by(desc(ProfileHistory.date))
            .first()
        )

    from modules.studio.instagram_analytics import build_tenant_avatar_url

    ig_pic = build_tenant_avatar_url(
        tenant,
        has_real_sync=bool(clean_ig or ig_real.get("last_synced_at")),
    )
    if not ig_pic:
        ig_pic = ig_real.get("profile_pic_url") or current_user.avatar_url or ""
        if ig_pic and ("cdninstagram.com" in ig_pic or "fbcdn.net" in ig_pic):
            import urllib.parse
            ig_pic = f"/api/instagram/avatar-proxy?url={urllib.parse.quote(ig_pic, safe='')}"

    from modules.prisma_engine.flags import is_prisma_enabled
    from modules.prisma_engine.provenance import resolve_business_profile_with_provenance

    profile_values, profile_meta = resolve_business_profile_with_provenance(
        tenant=tenant,
        current_user=current_user,
        raw_data=raw,
        linkpage_data=lp if isinstance(lp, dict) else {},
    )

    if is_prisma_enabled():
        from modules.prisma_engine.suggestions import (
            get_tenant_prisma_memory_status,
            list_prisma_suggestions,
        )
        prisma_status = get_tenant_prisma_memory_status(db, tenant)
        prisma_sugs = list_prisma_suggestions(db, tenant.id, status_filter="pending")
    else:
        prisma_status = {"enabled": False, "status": "retired"}
        prisma_sugs = []

    return {
        **profile_values,
        "business_profile_meta": profile_meta,
        "prisma": prisma_status,
        "prisma_suggestions": prisma_sugs,
        # Telemetria Real do Instagram
        "instagram_real": {
            "handle": ig_real.get("handle") or (f"@{clean_ig}" if clean_ig else ""),
            "full_name": ig_real.get("full_name") or "",
            "biography": ig_real.get("biography") or "",
            "profile_pic_url": ig_pic,
            "followers": ig_real.get("followers", ph.followers if ph else 0),
            "following": ig_real.get("following", ph.following if ph else 0),
            "posts_count": ig_real.get("posts_count", ph.posts_count if ph else 0),
            "engagement_rate": ig_real.get("engagement_rate", 0.0),
            "last_synced_at": ig_real.get("last_synced_at"),
            "apify_configured": bool(os.getenv("APIFY_TOKEN")),
        },
    }


@router.put("/business-profile")
def update_business_profile(
    payload: BusinessProfileSchema,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Persiste o cadastro empresarial e operacional completo no banco relacional."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id, raw_data={}, answers={})
        db.add(briefing)
        db.flush()

    from modules.prisma_engine.provenance import build_business_profile_meta_on_save

    raw = dict(briefing.raw_data or {})
    ans = dict(briefing.answers or {})

    raw_incoming = payload.model_dump(exclude_unset=False, exclude={"field_sources"})
    prev_bp_snapshot = dict(raw.get("business_profile") or {}) if isinstance(raw.get("business_profile"), dict) else {}
    profile_dict, profile_meta = build_business_profile_meta_on_save(
        incoming_profile=raw_incoming,
        previous_profile=prev_bp_snapshot or None,
        previous_meta=raw.get("business_profile_meta") if isinstance(raw.get("business_profile_meta"), dict) else None,
        explicit_sources=payload.field_sources,
    )
    raw["business_profile"] = profile_dict
    raw["business_profile_meta"] = profile_meta

    # S7: Detecta campos estratégicos alterados para sinalizar `stale` + habilitar Estudo Delta focado
    strategic_watch_fields = (
        "niche", "subniche", "macro_niche_slug", "subniche_slug", "custom_niche_label",
        "core_promise", "unique_mechanism", "core_pain", "false_belief", "sales_objection",
        "common_enemy", "flagship_price", "brand_archetype",
    )
    changed_strategic = list(raw.get("prisma_stale_changed_fields") or [])
    for sf in strategic_watch_fields:
        if (profile_meta.get(sf) or {}).get("source") == "declared":
            old_v = str(prev_bp_snapshot.get(sf) or "").strip()
            new_v = str(profile_dict.get(sf) or "").strip()
            if new_v and new_v != old_v and sf not in changed_strategic:
                changed_strategic.append(sf)
    raw["prisma_stale_changed_fields"] = changed_strategic

    def _is_non_default(fname: str) -> bool:
        return (profile_meta.get(fname) or {}).get("source") != "default" and bool(profile_dict.get(fname))

    # Espelha campos canônicos no Tenant SOMENTE quando não forem `default`
    if _is_non_default("brand_name"):
        tenant.name = str(profile_dict["brand_name"]).strip()
        raw["project_name"] = tenant.name
    if _is_non_default("niche"):
        tenant.niche = str(profile_dict["niche"]).strip()
        raw["niche"] = tenant.niche
    if (
        is_prisma_enabled()
        and (
            _is_non_default("macro_niche_slug")
            or _is_non_default("subniche_slug")
            or _is_non_default("custom_niche_label")
        )
    ):
        try:
            from modules.prisma_engine.subniche_memory import load_subniche_pre_study
            resolved_bundle = load_subniche_pre_study(
                db,
                macro_slug=profile_dict.get("macro_niche_slug") or None,
                subniche_slug=profile_dict.get("subniche_slug") or None,
                custom_label=profile_dict.get("custom_niche_label") or profile_dict.get("subniche") or None,
                fallback_niche_text=tenant.niche or profile_dict.get("niche") or None,
            )
            res_tax = resolved_bundle.get("resolved") or {}
            if res_tax.get("macro_slug"):
                tenant.macro_niche_slug = res_tax["macro_slug"]
                tenant.subniche_slug = res_tax["subniche_slug"]
                raw["macro_niche_slug"] = res_tax["macro_slug"]
                raw["subniche_slug"] = res_tax["subniche_slug"]
            if profile_dict.get("custom_niche_label"):
                tenant.custom_niche_label = str(profile_dict["custom_niche_label"])[:220]
                raw["custom_niche_label"] = tenant.custom_niche_label
        except Exception:
            pass
    if _is_non_default("instagram_handle"):
        clean_ig = clean_db_username(str(profile_dict["instagram_handle"]))
        tenant.social_handle = f"@{clean_ig}" if clean_ig else str(profile_dict["instagram_handle"]).strip()
        raw["expert_instagram"] = tenant.social_handle
        if clean_ig:
            tp = db.query(TrackedProfile).filter(
                TrackedProfile.tenant_id == tenant.id,
                TrackedProfile.is_client_account.is_(True)
            ).first()
            if tp:
                tp.username = clean_ig
            else:
                db.add(TrackedProfile(
                    tenant_id=tenant.id,
                    username=clean_ig,
                    niche=tenant.niche or "Geral",
                    is_client_account=True
                ))
    if _is_non_default("founder_name"):
        current_user.name = str(profile_dict["founder_name"]).strip()
        raw["founder_name"] = current_user.name
    if _is_non_default("core_promise"):
        tenant.transformacao_desejada = profile_dict["core_promise"]
        raw["problem_solved"] = profile_dict["core_promise"]
    if _is_non_default("core_pain"):
        tenant.maior_medo = profile_dict["core_pain"]
        raw["voice_objections"] = profile_dict["core_pain"]
    if _is_non_default("false_belief"):
        tenant.falsa_crenca = profile_dict["false_belief"]
        raw["voice_common_complaint"] = profile_dict["false_belief"]
    if _is_non_default("unique_mechanism"):
        raw["differentiation"] = profile_dict["unique_mechanism"]
    if _is_non_default("flagship_price"):
        raw["ticket_price"] = profile_dict["flagship_price"]
    elif _is_non_default("avg_ticket"):
        raw["ticket_price"] = profile_dict["avg_ticket"]
    if _is_non_default("delivery_format"):
        raw["delivery_format"] = profile_dict["delivery_format"]
    if _is_non_default("target_buyer_role"):
        raw["buyer_occupation"] = profile_dict["target_buyer_role"]
    if _is_non_default("tone_of_voice"):
        raw["current_tone"] = profile_dict["tone_of_voice"]
    if _is_non_default("common_enemy"):
        raw["attention_thief"] = profile_dict["common_enemy"]

    # Sincroniza respostas estruturadas de answers apenas com dados reais
    ans["identificacao"] = {
        **(ans.get("identificacao") or {}),
        "project_name": tenant.name,
        "niche": tenant.niche,
        "expert_name": profile_dict.get("founder_name") or tenant.name,
    }
    if _is_non_default("core_promise") or _is_non_default("flagship_price"):
        ans["modelo_negocio"] = {
            **(ans.get("modelo_negocio") or {}),
            **({"offer_description": profile_dict["core_promise"]} if _is_non_default("core_promise") else {}),
            **({"ticket_price": profile_dict["flagship_price"]} if _is_non_default("flagship_price") else {}),
        }
    if _is_non_default("unique_mechanism") or _is_non_default("core_promise"):
        ans["mecanismo_unico"] = {
            **(ans.get("mecanismo_unico") or {}),
            **({"differentiation": profile_dict["unique_mechanism"]} if _is_non_default("unique_mechanism") else {}),
            **({"problem_solved": profile_dict["core_promise"]} if _is_non_default("core_promise") else {}),
        }

    raw["business_profile_updated_at"] = datetime.now(timezone.utc).isoformat()
    briefing.raw_data = raw
    briefing.answers = ans
    briefing.raw_form_data = None

    db.commit()

    plan_engine.sync_journey(db, tenant, current_user)

    return {
        "success": True,
        "message": "Cadastro completo do negócio salvo com sucesso.",
        "profile": profile_dict,
        "business_profile_meta": profile_meta,
    }


class PrismaSuggestionDecisionPayload(BaseModel):
    action: Optional[str] = None
    edited_value: Optional[str] = None


@router.get("/prisma-suggestions")
def get_prisma_suggestions_endpoint(
    status: Optional[str] = Query(None, description="pending | accepted | edited | rejected"),
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Lista propostas geradas pelo Estudo PRISMA para o Meu Negócio."""
    from modules.prisma_engine.claims import generate_claims_for_study
    from modules.prisma_engine.dossier_store import get_latest_dossier
    from modules.prisma_engine.suggestions import (
        apply_prisma_to_business_memory,
        get_tenant_prisma_memory_status,
        list_prisma_suggestions,
    )

    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)

    all_existing = list_prisma_suggestions(db, tenant.id)
    if not all_existing:
        latest_study = get_latest_dossier(db, tenant.id, only_completed=True)
        if latest_study and isinstance(latest_study.synthesis_result, dict):
            claims_objs, _rep = generate_claims_for_study(db, latest_study, latest_study.synthesis_result)
            apply_prisma_to_business_memory(
                db,
                study=latest_study,
                synthesis_result=latest_study.synthesis_result,
                claims=claims_objs,
            )

    items = list_prisma_suggestions(db, tenant.id, status_filter=status)
    return {
        "prisma": get_tenant_prisma_memory_status(db, tenant),
        "total": len(items),
        "items": items,
    }


def _handle_suggestion_decision(
    suggestion_id: int,
    action: str,
    edited_value: Optional[str],
    current_user: User,
    db: Session,
    tenant_id: Optional[int] = None,
) -> Dict[str, Any]:
    from modules.prisma_engine.suggestions import decide_prisma_suggestion

    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)
    try:
        return decide_prisma_suggestion(
            db,
            tenant=tenant,
            suggestion_id=suggestion_id,
            action=action,
            edited_value=edited_value,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.post("/prisma-suggestions/{suggestion_id}/accept")
def accept_prisma_suggestion_endpoint(
    suggestion_id: int,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _handle_suggestion_decision(suggestion_id, "accept", None, current_user, db, tenant_id=tenant_id)


@router.post("/prisma-suggestions/{suggestion_id}/edit")
def edit_prisma_suggestion_endpoint(
    suggestion_id: int,
    payload: PrismaSuggestionDecisionPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _handle_suggestion_decision(suggestion_id, "edit", payload.edited_value, current_user, db, tenant_id=tenant_id)


@router.post("/prisma-suggestions/{suggestion_id}/reject")
def reject_prisma_suggestion_endpoint(
    suggestion_id: int,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _handle_suggestion_decision(suggestion_id, "reject", None, current_user, db, tenant_id=tenant_id)


@router.post("/prisma-suggestions/{suggestion_id}/decide")
def decide_prisma_suggestion_endpoint(
    suggestion_id: int,
    payload: PrismaSuggestionDecisionPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _handle_suggestion_decision(
        suggestion_id,
        payload.action or "accept",
        payload.edited_value,
        current_user,
        db,
        tenant_id=tenant_id,
    )



# ---------------------------------------------------------------------------
# Rascunho unificado do Formulario do Estudo (retomada de onde parou)
# ---------------------------------------------------------------------------
# Contrato unico do briefing PRISMA (campos do form original Motor V3 + modulos do metodo).
from modules.prisma_engine.fields import STUDY_FIELDS, STEP_COUNT  # noqa: E402

STUDY_TOTAL_STEPS = STEP_COUNT


class StudyDraftPayload(BaseModel):
    fields: Dict[str, str] = {}
    step: Optional[int] = None
    tenant_id: Optional[int] = None


def _tenant_fallback(tenant: Tenant, field: str) -> str:
    return {
        "name": tenant.name,
        "niche": tenant.niche,
        "social_handle": tenant.social_handle,
        "promise": tenant.transformacao_desejada,
        "core_pains": tenant.maior_medo,
    }.get(field) or ""


def _first_filled(source: dict, keys: List[str]) -> str:
    for k in keys:
        v = source.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def _merge_study_values(tenant: Tenant, raw: dict) -> Dict[str, str]:
    """Prioridade: rascunho > estudo (raw) > cadastro das Configuracoes (ignorando `default`) > tenant."""
    from modules.prisma_engine.provenance import (
        extract_non_default_business_profile,
        is_stock_default_value,
    )

    draft = (raw.get("study_draft") or {}).get("fields") or {}
    bp = extract_non_default_business_profile(raw)
    values: Dict[str, str] = {}
    for field, _step, _req, raw_keys, bp_keys in STUDY_FIELDS:
        draft_v = (draft.get(field) or "").strip()
        raw_v = _first_filled(raw, raw_keys)
        if raw_v and bp_keys and any(is_stock_default_value(bpk, raw_v) for bpk in bp_keys):
            raw_v = ""
        bp_v = _first_filled(bp, bp_keys)
        ten_v = _tenant_fallback(tenant, field)
        if ten_v and bp_keys and any(is_stock_default_value(bpk, ten_v) for bpk in bp_keys):
            ten_v = ""
        values[field] = draft_v or raw_v or bp_v or ten_v
    return values


def _study_progress(values: Dict[str, str]) -> Dict[str, Any]:
    required = [(f, s) for f, s, req, _, _ in STUDY_FIELDS if req]
    missing = [f for f, _ in required if not values.get(f, "").strip()]
    first_incomplete = next(
        (s for f, s in required if not values.get(f, "").strip()), STUDY_TOTAL_STEPS
    )
    return {
        "required_total": len(required),
        "required_done": len(required) - len(missing),
        "percent": round((len(required) - len(missing)) * 100 / len(required)),
        "missing": missing,
        "first_incomplete_step": first_incomplete,
    }


def _resolve_draft_tenant(db: Session, current_user: User, tenant_id: Optional[int]) -> Tenant:
    resolved_tid = None if isinstance(tenant_id, Param) else tenant_id
    try:
        return resolve_authorized_tenant(db, current_user, tenant_id=resolved_tid)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError:
        raise HTTPException(status_code=404, detail="Tenant não configurado.")


@router.get("/study-draft")
def get_study_draft(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Estado unico do formulario: valores mesclados, progresso e etapa para retomar."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=tenant_id)
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = (briefing.raw_data or {}) if briefing else {}
    values = _merge_study_values(tenant, raw)
    progress = _study_progress(values)
    draft = raw.get("study_draft") or {}
    return {
        "values": values,
        "progress": progress,
        "resume_step": progress["first_incomplete_step"],
        "last_step": draft.get("step"),
        "saved_at": draft.get("saved_at"),
        "is_submitted": bool(raw.get("study_form_submitted")),
    }


@router.put("/study-draft")
def save_study_draft(
    payload: StudyDraftPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Autosave parcial: nao regenera o Mapa Estrategico nem marca o estudo como enviado."""
    tenant = _resolve_draft_tenant(db, current_user, tenant_id=payload.tenant_id)
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id, raw_data={}, answers={})
        db.add(briefing)
        db.flush()

    allowed = {f for f, *_ in STUDY_FIELDS}
    raw = dict(briefing.raw_data or {})
    draft = dict(raw.get("study_draft") or {})
    fields = dict(draft.get("fields") or {})
    for k, v in (payload.fields or {}).items():
        if k in allowed:
            fields[k] = (v or "")[:2000]
    saved_at = datetime.now(timezone.utc).isoformat()
    raw["study_draft"] = {
        "fields": fields,
        "step": payload.step if payload.step else draft.get("step"),
        "saved_at": saved_at,
    }
    briefing.raw_data = raw
    db.commit()
    return {"success": True, "saved_at": saved_at,
            "progress": _study_progress(_merge_study_values(tenant, raw))}

