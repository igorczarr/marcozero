"""
MARCO ZERO - Rotas de Escala Comercial, Modo Partner White-Label, PMF Sean Ellis & Benchmarks (Fase 4).
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import Tenant, User
from modules.billing.access import require_active_access, require_feature, resolve_access
from modules.scale import (
    PMFSurveyStore,
    compute_niche_benchmarks,
    create_partner_client_workspace,
    export_white_label_dossier_markdown,
    list_partner_workspaces,
)

router = APIRouter(prefix="/api/scale", tags=["Modo Partner, PMF & Benchmarks"])


class CreateClientWorkspaceRequest(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=160)
    niche: str = Field(..., min_length=2, max_length=160)
    social_handle: str = ""
    main_pain: str = ""
    false_belief: str = ""
    desired_transformation: str = ""


class WhiteLabelExportRequest(BaseModel):
    agency_name: str = Field("Consultoria Estratégica", min_length=2, max_length=140)
    agency_tagline: str = "Arquitetura de Posicionamento e Conteúdo Autoral"
    hide_platform_branding: bool = True


class PMFResponseRequest(BaseModel):
    disappointment_level: str  # very_disappointed, somewhat_disappointed, not_disappointed
    main_benefit: str = ""
    ideal_user_description: str = ""
    improvement_suggestion: str = ""


# ---------------------------------------------------------------------------
# 1. MODO PARTNER — GESTÃO MULTI-CLIENTES & EXPORTAÇÃO WHITE-LABEL
# ---------------------------------------------------------------------------
@router.get("/partner/workspaces", dependencies=[Depends(require_active_access)])
def get_partner_workspaces(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = resolve_access(db, current_user)
    return list_partner_workspaces(db=db, user=current_user, tier=access.tier)


@router.post("/partner/workspaces", dependencies=[Depends(require_active_access)])
def create_client_workspace(
    payload: CreateClientWorkspaceRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    access = resolve_access(db, current_user)
    try:
        tenant = create_partner_client_workspace(
            db=db,
            user=current_user,
            tier=access.tier,
            client_name=payload.client_name,
            niche=payload.niche,
            social_handle=payload.social_handle,
            main_pain=payload.main_pain,
            false_belief=payload.false_belief,
            desired_transformation=payload.desired_transformation,
        )
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    return {
        "success": True,
        "workspace": {
            "tenant_id": tenant.id,
            "name": tenant.name,
            "niche": tenant.niche,
            "social_handle": tenant.social_handle,
        },
    }


@router.post(
    "/partner/workspaces/{tenant_id}/white-label-export",
    dependencies=[Depends(require_feature("white_label_export"))],
)
def white_label_export(
    tenant_id: int,
    payload: WhiteLabelExportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = (
        db.query(Tenant)
        .filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id)
        .first()
    )
    if not tenant:
        raise HTTPException(status_code=404, detail="Workspace de cliente não encontrado.")

    return export_white_label_dossier_markdown(
        db=db,
        tenant=tenant,
        agency_name=payload.agency_name,
        agency_tagline=payload.agency_tagline,
        hide_platform_branding=payload.hide_platform_branding,
    )


# ---------------------------------------------------------------------------
# 2. SURVEY PMF (SEAN ELLIS >= 40%)
# ---------------------------------------------------------------------------
@router.get("/pmf/summary", dependencies=[Depends(require_active_access)])
def get_pmf_summary(current_user: User = Depends(get_current_user)):
    return PMFSurveyStore().summary()


@router.post("/pmf/respond", dependencies=[Depends(require_active_access)])
def submit_pmf_response(
    payload: PMFResponseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    tenant_id = tenant.id if tenant else 0
    niche = (tenant.niche if tenant and tenant.niche else "Geral")

    store = PMFSurveyStore()
    try:
        entry = store.record_response(
            user_id=current_user.id,
            tenant_id=tenant_id,
            niche=niche,
            disappointment_level=payload.disappointment_level,
            main_benefit=payload.main_benefit,
            ideal_user_description=payload.ideal_user_description,
            improvement_suggestion=payload.improvement_suggestion,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {"success": True, "response": entry, "summary": store.summary()}


# ---------------------------------------------------------------------------
# 3. BENCHMARKS ANONIMIZADOS POR NICHO (DATA MOAT LGPD)
# ---------------------------------------------------------------------------
@router.get("/benchmarks", dependencies=[Depends(require_feature("niche_benchmarks"))])
def get_niche_benchmarks(
    niche: Optional[str] = Query(None, description="Nicho opcional (padrão: nicho do tenant atual)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    target = (niche or (tenant.niche if tenant else "") or "Marketing & Gestão").strip()
    return compute_niche_benchmarks(db=db, target_niche=target)


# =====================================================================
# P1.3: PROGRAMA DE PARCEIROS E INDICAÇÕES RASTREÁVEIS (INCLUSIVE WHITE-LABEL)
# =====================================================================
@router.get("/partner/referrals", dependencies=[Depends(require_active_access)])
def get_partner_referrals(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retorna código único de indicação, links PLG e comissões recorrentes do parceiro."""
    from modules.scale.partner_program import get_partner_program_summary

    return get_partner_program_summary(db, current_user)


@router.post("/partner/referrals/track")
def track_partner_referral_click(
    referral_code: str,
    event_type: str = "click",
    db: Session = Depends(get_db),
):
    """Registra clique ou cadastro atribuído ao código de um parceiro."""
    from modules.scale.partner_program import track_referral_event

    ref = track_referral_event(db, referral_code, event_type=event_type)
    return {"tracked": bool(ref), "referral_code": ref.referral_code if ref else None}

