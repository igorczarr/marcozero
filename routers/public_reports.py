"""
MARCO ZERO — Relatórios Públicos Navegáveis e Compartilháveis (`/r/[token]` — P1.2).

Transforma descobertas do Radar, PRISMA e Raio-X em objetos compartilháveis
com fontes verificáveis e mecanismo de distribuição orgânica (PLG).
"""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.growth_models import PublicSharedReport
from database.marco_zero_models import Opportunity
from database.models import Tenant, User
from modules.billing.access import resolve_access
from modules.scale.partner_program import get_or_create_partner_referral

router = APIRouter(tags=["Relatórios Compartilháveis (PLG)"])


class CreateSharedReportRequest(BaseModel):
    report_type: str = Field("opportunity_map", description="opportunity_map | competitive_radar | weekly_trends")
    title: Optional[str] = Field(None, max_length=240)
    tenant_id: Optional[int] = None
    hide_platform_branding: bool = False
    agency_brand_name: Optional[str] = Field(None, max_length=150)
    expires_in_days: int = Field(30, ge=1, le=180)


@router.post("/api/reports/share")
def create_shared_report(
    req: CreateSharedReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Gera um link público navegável `/r/[token]` a partir das oportunidades reais do workspace."""
    query = db.query(Tenant).filter(Tenant.owner_id == current_user.id)
    if req.tenant_id:
        query = query.filter(Tenant.id == req.tenant_id)
    tenant = query.order_by(desc(Tenant.id)).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Workspace não encontrado.")

    access = resolve_access(db, current_user)
    allow_white_label = bool(req.hide_platform_branding and access.has("white_label_export"))

    opps: List[Opportunity] = (
        db.query(Opportunity)
        .filter(Opportunity.tenant_id == tenant.id)
        .order_by(desc(Opportunity.relevance_score), desc(Opportunity.id))
        .limit(5)
        .all()
    )

    ref = get_or_create_partner_referral(db, current_user)
    share_token = f"mz_{secrets.token_urlsafe(12)}"

    items_payload = [
        {
            "title": o.title,
            "summary": o.summary,
            "opportunity_type": o.opportunity_type,
            "confidence_level": o.confidence_level,
            "relevance_score": round(float(o.relevance_score or 0.0), 1),
            "sources": [
                {
                    "source": s.get("source") if isinstance(s, dict) else "fonte_publica",
                    "url": s.get("url") if isinstance(s, dict) else "",
                }
                for s in (o.evidence_sources or [])[:3]
            ],
        }
        for o in opps
    ]

    title = req.title or f"Mapa de Oportunidades · {tenant.name}"
    subtitle = f"Segmento: {tenant.niche or 'Serviços Especializados'} · Inteligência verificável"
    payload = {
        "business_name": tenant.name,
        "segment": tenant.niche or "Serviços Especializados",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "opportunities": items_payload,
        "sample_transparency": {
            "note": (
                "Sinais públicos consolidados para apoio à tomada de decisão estratégica. "
                "Cada oportunidade lista suas fontes consultáveis e grau de confiança."
            )
        },
    }

    report = PublicSharedReport(
        share_token=share_token,
        tenant_id=tenant.id,
        created_by_user_id=current_user.id,
        report_type=req.report_type,
        title=title,
        subtitle=subtitle,
        payload_json=payload,
        partner_ref_code=ref.referral_code,
        hide_platform_branding=allow_white_label,
        agency_brand_name=(req.agency_brand_name or "").strip() or None,
        expires_at=datetime.now(timezone.utc) + timedelta(days=req.expires_in_days),
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "share_token": report.share_token,
        "share_path": f"/r/{report.share_token}",
        "white_label": report.hide_platform_branding,
        "partner_ref_code": report.partner_ref_code,
        "expires_at": report.expires_at.isoformat() if report.expires_at else None,
    }


@router.get("/api/public/reports/{share_token}")
def get_public_shared_report(share_token: str, db: Session = Depends(get_db)):
    """Retorna o relatório público navegável e contabiliza visualizações."""
    report = (
        db.query(PublicSharedReport)
        .filter(
            PublicSharedReport.share_token == share_token.strip(),
            PublicSharedReport.is_active == True,
        )
        .first()
    )
    if not report:
        raise HTTPException(status_code=404, detail="Relatório não encontrado ou expirado.")

    if report.expires_at:
        exp = report.expires_at if report.expires_at.tzinfo else report.expires_at.replace(tzinfo=timezone.utc)
        if exp < datetime.now(timezone.utc):
            raise HTTPException(status_code=410, detail="Este link de relatório expirou.")

    report.view_count = int(report.view_count or 0) + 1
    db.commit()

    ref_q = f"?ref={report.partner_ref_code}" if report.partner_ref_code else ""
    return {
        "share_token": report.share_token,
        "report_type": report.report_type,
        "title": report.title,
        "subtitle": report.subtitle,
        "payload": report.payload_json or {},
        "view_count": report.view_count,
        "hide_platform_branding": report.hide_platform_branding,
        "agency_brand_name": report.agency_brand_name,
        "viral_cta": None
        if report.hide_platform_branding
        else {
            "label": "Gerar um Raio-X equivalente para o meu negócio",
            "href": f"/raio-x{ref_q}",
            "ref_code": report.partner_ref_code,
        },
        "created_at": report.created_at.isoformat() if report.created_at else None,
    }
