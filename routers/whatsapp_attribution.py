"""
MARCO ZERO — Atribuição Comercial Nativa no WhatsApp (`/w/[code]`) e Métrica Norteadora (P1.4).

Fecha o ciclo completo no PostgreSQL:
  Evidência -> Oportunidade -> Ação Executada -> Link WhatsApp (`/w/[code]`) -> Conversa -> Proposta -> Venda
"""
from __future__ import annotations

import re
import secrets
import urllib.parse
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc, distinct, func
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.growth_models import CommercialAttribution, TrackedWhatsAppLink
from database.marco_zero_models import ContentAsset, Opportunity
from database.models import Tenant, User
from modules.telemetry.tracker import hash_ip, is_bot_user_agent

router = APIRouter(tags=["Atribuição Comercial WhatsApp & Métrica Norteadora"])

VALID_STAGES = {"whatsapp_click", "conversation_started", "proposal_sent", "sale_closed"}


class CreateWhatsAppLinkRequest(BaseModel):
    tenant_id: Optional[int] = None
    opportunity_id: Optional[int] = None
    content_asset_id: Optional[int] = None
    claim_code: Optional[str] = Field(None, max_length=40)
    campaign_label: str = Field(..., min_length=2, max_length=160)
    whatsapp_phone: str = Field(..., min_length=8, max_length=30)
    prefilled_message: str = Field(..., min_length=5, max_length=600)


class RecordOutcomeRequest(BaseModel):
    tenant_id: Optional[int] = None
    whatsapp_link_id: Optional[int] = None
    opportunity_id: Optional[int] = None
    content_asset_id: Optional[int] = None
    stage: str = Field(..., description="conversation_started | proposal_sent | sale_closed")
    revenue_brl: float = Field(0.0, ge=0.0)
    notes: Optional[str] = Field(None, max_length=500)


def _normalize_br_phone(phone: str) -> str:
    digits = re.sub(r"\D+", "", phone or "")
    if len(digits) in (10, 11) and not digits.startswith("55"):
        digits = f"55{digits}"
    return digits


def _resolve_user_tenant(db: Session, user: User, tenant_id: Optional[int] = None) -> Tenant:
    q = db.query(Tenant).filter(Tenant.owner_id == user.id)
    if tenant_id:
        q = q.filter(Tenant.id == tenant_id)
    tenant = q.order_by(desc(Tenant.id)).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Workspace não encontrado.")
    return tenant


@router.post("/api/attribution/whatsapp-links")
def create_tracked_whatsapp_link(
    req: CreateWhatsAppLinkRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Cria um link curto `/w/{short_code}` rastreável conectado à oportunidade/conteúdo."""
    tenant = _resolve_user_tenant(db, current_user, req.tenant_id)
    clean_phone = _normalize_br_phone(req.whatsapp_phone)
    if len(clean_phone) < 10:
        raise HTTPException(status_code=400, detail="Número de WhatsApp inválido.")

    code = secrets.token_urlsafe(6).replace("-", "").replace("_", "")[:8]
    while db.query(TrackedWhatsAppLink).filter(TrackedWhatsAppLink.short_code == code).first():
        code = secrets.token_urlsafe(6).replace("-", "").replace("_", "")[:8]

    link = TrackedWhatsAppLink(
        short_code=code,
        tenant_id=tenant.id,
        opportunity_id=req.opportunity_id,
        content_asset_id=req.content_asset_id,
        claim_code=req.claim_code,
        campaign_label=req.campaign_label.strip(),
        whatsapp_phone=clean_phone,
        prefilled_message=req.prefilled_message.strip(),
    )
    db.add(link)
    db.commit()
    db.refresh(link)

    return {
        "id": link.id,
        "short_code": link.short_code,
        "tracked_path": f"/w/{link.short_code}",
        "destination_wa_url": f"https://wa.me/{link.whatsapp_phone}?text={urllib.parse.quote(link.prefilled_message)}",
        "campaign_label": link.campaign_label,
        "opportunity_id": link.opportunity_id,
        "content_asset_id": link.content_asset_id,
    }


@router.get("/api/attribution/whatsapp-links")
def list_tracked_whatsapp_links(
    tenant_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = _resolve_user_tenant(db, current_user, tenant_id)
    rows = (
        db.query(TrackedWhatsAppLink)
        .filter(TrackedWhatsAppLink.tenant_id == tenant.id)
        .order_by(desc(TrackedWhatsAppLink.id))
        .limit(50)
        .all()
    )
    return {
        "links": [
            {
                "id": r.id,
                "short_code": r.short_code,
                "tracked_path": f"/w/{r.short_code}",
                "campaign_label": r.campaign_label,
                "opportunity_id": r.opportunity_id,
                "content_asset_id": r.content_asset_id,
                "click_count": r.click_count,
                "unique_click_count": r.unique_click_count,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]
    }


@router.get("/w/{short_code}", include_in_schema=False)
def redirect_tracked_whatsapp(short_code: str, request: Request, db: Session = Depends(get_db)):
    """Redireciona o visitante para o WhatsApp contabilizando clique único anti-bot (LGPD)."""
    link = (
        db.query(TrackedWhatsAppLink)
        .filter(
            TrackedWhatsAppLink.short_code == short_code.strip(),
            TrackedWhatsAppLink.is_active == True,
        )
        .first()
    )
    if not link:
        raise HTTPException(status_code=404, detail="Link não encontrado.")

    ua = request.headers.get("user-agent", "")
    forwarded = request.headers.get("x-forwarded-for")
    raw_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else None)
    ip_h = hash_ip(raw_ip)

    if not is_bot_user_agent(ua):
        link.click_count = int(link.click_count or 0) + 1
        already_clicked = False
        if ip_h:
            already_clicked = (
                db.query(CommercialAttribution)
                .filter(
                    CommercialAttribution.whatsapp_link_id == link.id,
                    CommercialAttribution.stage == "whatsapp_click",
                    CommercialAttribution.visitor_ip_hash == ip_h,
                )
                .first()
                is not None
            )
        if not already_clicked:
            link.unique_click_count = int(link.unique_click_count or 0) + 1

        ev = CommercialAttribution(
            tenant_id=link.tenant_id,
            whatsapp_link_id=link.id,
            opportunity_id=link.opportunity_id,
            content_asset_id=link.content_asset_id,
            stage="whatsapp_click",
            channel="whatsapp",
            visitor_ip_hash=ip_h,
            metadata_json={"campaign_label": link.campaign_label},
        )
        db.add(ev)
        db.commit()

    wa_url = f"https://wa.me/{link.whatsapp_phone}?text={urllib.parse.quote(link.prefilled_message)}"
    return RedirectResponse(url=wa_url, status_code=302)


@router.post("/api/attribution/outcomes")
def record_commercial_outcome(
    req: RecordOutcomeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Registra avanço real do funil comercial (conversa, proposta ou venda fechada)."""
    if req.stage not in VALID_STAGES:
        raise HTTPException(status_code=400, detail=f"Estágio inválido. Use: {sorted(VALID_STAGES)}")
    tenant = _resolve_user_tenant(db, current_user, req.tenant_id)

    opp_id = req.opportunity_id
    asset_id = req.content_asset_id
    if req.whatsapp_link_id and (opp_id is None or asset_id is None):
        wl = (
            db.query(TrackedWhatsAppLink)
            .filter(TrackedWhatsAppLink.id == req.whatsapp_link_id, TrackedWhatsAppLink.tenant_id == tenant.id)
            .first()
        )
        if wl:
            opp_id = opp_id or wl.opportunity_id
            asset_id = asset_id or wl.content_asset_id

    ev = CommercialAttribution(
        tenant_id=tenant.id,
        whatsapp_link_id=req.whatsapp_link_id,
        opportunity_id=opp_id,
        content_asset_id=asset_id,
        stage=req.stage,
        channel="whatsapp",
        revenue_brl=round(float(req.revenue_brl or 0.0), 2),
        notes=req.notes,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)

    return {
        "id": ev.id,
        "stage": ev.stage,
        "revenue_brl": ev.revenue_brl,
        "opportunity_id": ev.opportunity_id,
        "created_at": ev.created_at.isoformat() if ev.created_at else None,
    }


@router.get("/api/attribution/north-star")
def get_workspace_north_star_metric(
    tenant_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Métrica Norteadora (NSM) do Marco Zero:
    Quantidade de oportunidades sustentadas por evidências que se transformaram em ações
    executadas e resultados comerciais acompanhados neste workspace.
    """
    tenant = _resolve_user_tenant(db, current_user, tenant_id)

    evidenced_opportunities = (
        db.query(Opportunity)
        .filter(Opportunity.tenant_id == tenant.id)
        .count()
    )
    actions_executed = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant.id)
        .count()
    ) + (
        db.query(TrackedWhatsAppLink)
        .filter(TrackedWhatsAppLink.tenant_id == tenant.id)
        .count()
    )

    attrs: List[CommercialAttribution] = (
        db.query(CommercialAttribution)
        .filter(CommercialAttribution.tenant_id == tenant.id)
        .all()
    )
    counts = {
        "whatsapp_click": 0,
        "conversation_started": 0,
        "proposal_sent": 0,
        "sale_closed": 0,
    }
    closed_loop_opp_ids = set()
    total_revenue = 0.0

    for a in attrs:
        if a.stage in counts:
            counts[a.stage] += 1
        total_revenue += float(a.revenue_brl or 0.0)
        if a.opportunity_id is not None:
            closed_loop_opp_ids.add(a.opportunity_id)

    return {
        "tenant_id": tenant.id,
        "workspace_name": tenant.name,
        "north_star_definition": (
            "Oportunidades sustentadas por evidências transformadas em ações executadas "
            "e resultados comerciais acompanhados."
        ),
        "funnel": {
            "evidenced_opportunities": evidenced_opportunities,
            "actions_executed": actions_executed,
            "whatsapp_clicks": counts["whatsapp_click"],
            "conversations_started": counts["conversation_started"],
            "proposals_sent": counts["proposal_sent"],
            "sales_closed": counts["sale_closed"],
        },
        "nsm_closed_loop_opportunities": len(closed_loop_opp_ids),
        "attributed_revenue_brl": round(total_revenue, 2),
    }
