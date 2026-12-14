"""
MARCO ZERO - Rotas da API de Radar de Mercado (Briefing §7, §11.3, AC-09, AC-10).
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.marco_zero_models import Opportunity
from database.models import User, Tenant
from modules.billing.access import require_active_access, require_feature, resolve_access
from modules.radar.engine import (
    SCORING_VERSION_VERIFIED,
    accept_opportunity_idempotent,
    calculate_relevance_score,
    purge_legacy_fake_opportunities,
    sync_real_opportunities_for_tenant,
)
from modules.radar.feeds import build_profile, collect as collect_feeds
from modules.radar.scout import collect_scout
from modules.radar.scout_service import get_active_scout_data, search_historical_scout
from modules.radar.studio import build_client_context, select_swipe_references, generate_script
from modules.radar.feeds import _cached

router = APIRouter(
    prefix="/api/radar",
    tags=["Radar de Mercado"],
    dependencies=[Depends(require_active_access)],
)


class ManualSourceCreate(BaseModel):
    title: str
    summary: str
    source_name: str
    source_url: Optional[str] = None
    opportunity_type: str = "trend" # trend, competitor_gap, customer_pain, seasonal_hook, offer_adjustment
    suggested_format: str = "carrossel"
    estimated_effort_minutes: int = 30
    hypothesis: Optional[str] = None
    primary_metric: str = "contact_initiated"
    audience_relevance: float = 80.0
    evidence_strength: float = 80.0
    offer_alignment: float = 80.0
    differentiation_potential: float = 75.0
    execution_feasibility: float = 85.0
    commercial_learning: float = 80.0


class UpdateStatusRequest(BaseModel):
    status: str # 'new', 'accepted', 'saved', 'dismissed'
    feedback_reason: Optional[str] = None


@router.get("/opportunities")
def list_opportunities(
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista as oportunidades do Radar de Mercado para o tenant do usuario logado."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado para o usuário.")

    # Tolerância zero a dados sintéticos: purga sementes hardcoded antigas
    purge_legacy_fake_opportunities(db, tenant.id)

    query = db.query(Opportunity).filter(Opportunity.tenant_id == tenant.id)
    if status_filter:
        query = query.filter(Opportunity.status == status_filter)

    opportunities = query.order_by(Opportunity.relevance_score.desc(), Opportunity.created_at.desc()).all()

    # Se não houver oportunidades verificadas ainda, promove sinais reais do Scout Vivo
    has_verified = any(
        o.scoring_version in (SCORING_VERSION_VERIFIED, "manual")
        for o in opportunities
    )
    if not has_verified and not status_filter:
        access = resolve_access(db, current_user)
        if access.has("radar_scout"):
            opportunities = sync_real_opportunities_for_tenant(db, tenant.id, allow_live_fetch=True)

    return {
        "tenant_id": tenant.id,
        "verified_only": True,
        "scoring_version": SCORING_VERSION_VERIFIED,
        "total": len(opportunities),
        "opportunities": [
            {
                "id": o.id,
                "title": o.title,
                "summary": o.summary,
                "opportunity_type": o.opportunity_type,
                "evidence_sources": o.evidence_sources,
                "confidence_level": o.confidence_level,
                "relevance_score": o.relevance_score,
                "scoring_version": o.scoring_version,
                "recommended_action": o.recommended_action,
                "suggested_formats": o.suggested_formats,
                "estimated_effort_minutes": o.estimated_effort_minutes,
                "hypothesis": o.hypothesis,
                "primary_metric": o.primary_metric,
                "status": o.status,
                "prisma_claim_id": getattr(o, "prisma_claim_id", None),
                "gap_score": getattr(o, "gap_score", 0.0),
                "origin_market": getattr(o, "origin_market", None),
                "diffusion_lag_months": getattr(o, "diffusion_lag_months", None),
                "feedback_reason": o.feedback_reason,
                "news_source": (o.recommended_action or {}).get("news_source") if isinstance(o.recommended_action, dict) else None,
                "news_type": (o.recommended_action or {}).get("news_type") if isinstance(o.recommended_action, dict) else None,
                "seo_data": (o.recommended_action or {}).get("seo_data") if isinstance(o.recommended_action, dict) else None,
                "audience_demand": (o.recommended_action or {}).get("audience_demand") if isinstance(o.recommended_action, dict) else None,
                "editorial_angle": (o.recommended_action or {}).get("editorial_angle") if isinstance(o.recommended_action, dict) else None,
                "content_hook": (o.recommended_action or {}).get("content_hook") if isinstance(o.recommended_action, dict) else None,
                "created_at": o.created_at.isoformat() if o.created_at else None,
                "updated_at": o.updated_at.isoformat() if o.updated_at else None
            }
            for o in opportunities
        ]
    }


@router.post("/opportunities/sync", dependencies=[Depends(require_feature("radar_scout"))])
def sync_verified_opportunities(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Sincroniza oportunidades verificadas a partir de sinais reais do Scout Vivo (zero dados fabricados)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado para o usuário.")

    opportunities = sync_real_opportunities_for_tenant(db, tenant.id, allow_live_fetch=True)
    return {
        "success": True,
        "tenant_id": tenant.id,
        "verified_only": True,
        "scoring_version": SCORING_VERSION_VERIFIED,
        "total": len(opportunities),
    }


@router.post("/opportunities/{opportunity_id}/accept")
def accept_opportunity(
    opportunity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Aceita uma oportunidade de forma idempotente, gerando ou referenciando a missao correspondente."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    try:
        result = accept_opportunity_idempotent(db, tenant.id, opportunity_id)
        return {
            "success": True,
            "message": "Oportunidade aceita com sucesso e adicionada à Central de Execução.",
            **result
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/opportunities/{opportunity_id}/status")
def update_opportunity_status(
    opportunity_id: int,
    payload: UpdateStatusRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza o status de uma oportunidade (saved, dismissed, new)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    opp = db.query(Opportunity).filter(
        Opportunity.id == opportunity_id,
        Opportunity.tenant_id == tenant.id
    ).first()

    if not opp:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")

    opp.status = payload.status
    if payload.feedback_reason:
        opp.feedback_reason = payload.feedback_reason
    opp.updated_at = datetime.now(timezone.utc)
    db.commit()

    return {"success": True, "id": opp.id, "status": opp.status}


@router.post("/sources/manual")
def add_manual_source(
    payload: ManualSourceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Permite curadoria manual pelo usuario para registrar uma fonte e criar uma oportunidade rastreavel."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    score = calculate_relevance_score(
        payload.audience_relevance,
        payload.evidence_strength,
        payload.offer_alignment,
        payload.differentiation_potential,
        payload.execution_feasibility,
        payload.commercial_learning
    )

    evidence_sources = [
        {
            "source": payload.source_name,
            "url": payload.source_url or "",
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "snippet": payload.summary[:200]
        }
    ]

    opp = Opportunity(
        tenant_id=tenant.id,
        title=payload.title,
        summary=payload.summary,
        opportunity_type=payload.opportunity_type,
        evidence_sources=evidence_sources,
        confidence_level="high",
        relevance_score=score,
        scoring_version="manual",
        recommended_action={
            "type": "create_content",
            "format": payload.suggested_format,
            "estimated_minutes": payload.estimated_effort_minutes,
            "success_criteria": f"Peça produzida e CTA validado com métrica {payload.primary_metric}"
        },
        suggested_formats=[payload.suggested_format],
        estimated_effort_minutes=payload.estimated_effort_minutes,
        hypothesis=payload.hypothesis or "Esta oportunidade aumentará o engajamento qualificado e as conversas no WhatsApp.",
        primary_metric=payload.primary_metric,
        status="new"
    )
    db.add(opp)
    db.commit()
    db.refresh(opp)

    return {"success": True, "opportunity": {"id": opp.id, "title": opp.title, "relevance_score": opp.relevance_score}}


@router.get("/feeds", dependencies=[Depends(require_feature("radar_scout"))])
def radar_feeds(
    refresh: bool = Query(False, description="Ignora o cache de 30 min e recoleta as fontes."),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Coleta sinais públicos rastreáveis (Tendências, SEO, Notícias) e deriva propostas do Creator Studio.
    Cada sinal traz fonte, data, link, grau de confiança e um cartão de 8 campos (Briefing §7.3).
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado para o usuário.")

    profile = build_profile(tenant.niche, getattr(tenant, "keywords", None), tenant.name)
    return collect_feeds(profile, force=refresh)


@router.get("/scout", dependencies=[Depends(require_feature("radar_scout"))])
def radar_scout(
    refresh: bool = Query(False, description="Força nova coleta externa hoje."),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Scout de conteúdo com cota de API protegida e ciclo de 3 dias cumulativo.
    Faz apenas 1 pesquisa diária e salva tudo no banco. Em recarregamentos no mesmo dia,
    utiliza o banco de dados sem gastar cotas.
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado para o usuário.")

    return get_active_scout_data(db, tenant, force_refresh=refresh)


@router.get("/scout/history")
def radar_scout_history(
    q: Optional[str] = Query(None, description="Termo de pesquisa"),
    pillar: Optional[str] = Query(None, description="Filtrar por pilar"),
    limit: int = Query(60, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Busca em todo o acervo histórico permanente do tenant (dados salvos para sempre).
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado para o usuário.")

    return search_historical_scout(db, tenant.id, query=q, pillar=pillar, limit=limit)



class ScriptRequest(BaseModel):
    item: Dict[str, Any]  # item do scout (título, objetivo, formato, analytics, fonte...)
    client_hint: Optional[Dict[str, Any]] = None  # briefing preenchido no front (opcional)
    regenerate: bool = False


@router.post("/scout/script", dependencies=[Depends(require_feature("radar_scout"))])
def radar_scout_script(
    payload: ScriptRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Gera com Gemini o roteiro de um item do scout, cruzando dados do cliente e Swipe File."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado para o usuário.")
    item = payload.item
    if not item.get("title"):
        raise HTTPException(status_code=422, detail="Item sem título.")

    client = build_client_context(db, tenant, payload.client_hint)
    swipe = select_swipe_references(item, tenant.niche or "")
    cache_key = f"script:{tenant.id}:{item.get('id')}"
    try:
        result, _ = _cached(cache_key, lambda: generate_script(item, client, swipe),
                            force=payload.regenerate, ttl=6 * 3600)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)[:200])
    return result


@router.get("/summary")
def radar_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Resumo estatistico do Radar de Mercado."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    total_opps = db.query(Opportunity).filter(Opportunity.tenant_id == tenant.id).count()
    new_opps = db.query(Opportunity).filter(Opportunity.tenant_id == tenant.id, Opportunity.status == "new").count()
    accepted_opps = db.query(Opportunity).filter(Opportunity.tenant_id == tenant.id, Opportunity.status == "accepted").count()

    return {
        "total_opportunities": total_opps,
        "new_count": new_opps,
        "accepted_count": accepted_opps,
        "scoring_version": "radar-v1",
        "last_scan_at": datetime.now(timezone.utc).isoformat()
    }
