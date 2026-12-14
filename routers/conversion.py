"""
MARCO ZERO - Rotas de Conversão Pragmática, Cofre de Provas & Loop de Aprendizado (Fase 3).
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import Tenant, User
from modules.billing.access import require_active_access
from modules.studio.instagram_analytics import resolve_authorized_tenant
from modules.conversion import (
    ProofVaultStore,
    build_conversion_kit,
    build_weekly_signature_report,
    compute_swipe_leaderboard,
    compute_true_fans_plan,
    record_piece_outcome,
)
from modules.conversion.proof_vault import OBJECTION_CATALOG

router = APIRouter(
    prefix="/api/conversion",
    tags=["Conversão, Provas & Loop de Aprendizado"],
    dependencies=[Depends(require_active_access)],
)


class ProofCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    quote: str = Field(..., min_length=8, max_length=1500)
    objection_tag: str = "confianca"
    client_context: str = ""
    result_metric: str = ""
    proof_format: str = "depoimento"
    lgpd_consent: str = "anonimizado"
    source_url: str = ""


class ProofUpdateRequest(BaseModel):
    title: Optional[str] = None
    quote: Optional[str] = None
    objection_tag: Optional[str] = None
    client_context: Optional[str] = None
    result_metric: Optional[str] = None
    proof_format: Optional[str] = None
    lgpd_consent: Optional[str] = None
    source_url: Optional[str] = None


class TrueFansRequest(BaseModel):
    monthly_revenue_goal: float = Field(30000.0, gt=0)
    average_ticket: float = Field(2500.0, gt=0)
    purchases_per_year: float = Field(2.0, ge=1.0)
    current_active_fans: int = Field(0, ge=0)
    dm_to_client_rate: float = Field(0.15, gt=0.01, le=0.8)


class DmKitRequest(BaseModel):
    offer_name: str = "Diagnóstico Estratégico"
    keyword: str = "METODO"
    whatsapp_number: str = ""
    destination_url: str = ""
    objection_hint: str = ""


class OutcomeRecordRequest(BaseModel):
    piece_id: Optional[int] = None
    dm_conversations: int = Field(0, ge=0)
    leads: int = Field(0, ge=0)
    sales: int = Field(0, ge=0)
    revenue_brl: float = Field(0.0, ge=0.0)
    saves: int = Field(0, ge=0)
    shares: int = Field(0, ge=0)
    notes: str = ""


def _tenant_for_user(db: Session, user: User, tenant_id: Optional[int] = None) -> Tenant:
    try:
        return resolve_authorized_tenant(db, user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError:
        raise HTTPException(status_code=404, detail="Tenant não configurado para o usuário.")


# ---------------------------------------------------------------------------
# 1. COFRE DE PROVA SOCIAL POR OBJEÇÃO (LGPD)
# ---------------------------------------------------------------------------
@router.get("/proofs")
def list_social_proofs(
    objection_tag: Optional[str] = Query(None),
    only_publishable: bool = Query(False),
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    store = ProofVaultStore()
    proofs = store.list_proofs(
        tenant.id,
        objection_tag=objection_tag,
        only_publishable=only_publishable,
    )
    return {
        "tenant_id": tenant.id,
        "objection_catalog": OBJECTION_CATALOG,
        "coverage": store.coverage_summary(tenant.id),
        "proofs": proofs,
    }


@router.post("/proofs")
def create_social_proof(
    payload: ProofCreateRequest,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    store = ProofVaultStore()
    entry = store.add_proof(
        tenant_id=tenant.id,
        title=payload.title,
        quote=payload.quote,
        objection_tag=payload.objection_tag,
        client_context=payload.client_context,
        result_metric=payload.result_metric,
        proof_format=payload.proof_format,
        lgpd_consent=payload.lgpd_consent,
        source_url=payload.source_url,
    )
    return {"success": True, "proof": entry, "coverage": store.coverage_summary(tenant.id)}


@router.patch("/proofs/{proof_id}")
def patch_social_proof(
    proof_id: str,
    payload: ProofUpdateRequest,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    store = ProofVaultStore()
    updated = store.update_proof(tenant.id, proof_id, payload.model_dump(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Prova social não encontrada.")
    return {"success": True, "proof": updated, "coverage": store.coverage_summary(tenant.id)}


@router.delete("/proofs/{proof_id}")
def remove_social_proof(
    proof_id: str,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    store = ProofVaultStore()
    if not store.delete_proof(tenant.id, proof_id):
        raise HTTPException(status_code=404, detail="Prova social não encontrada.")
    return {"success": True, "deleted_id": proof_id, "coverage": store.coverage_summary(tenant.id)}


# ---------------------------------------------------------------------------
# 2. CALCULADORA DE FÃS VERDADEIROS (KEVIN KELLY / LI JIN)
# ---------------------------------------------------------------------------
@router.post("/true-fans")
def calculate_true_fans(
    payload: TrueFansRequest,
    current_user: User = Depends(get_current_user),
):
    return compute_true_fans_plan(
        monthly_revenue_goal=payload.monthly_revenue_goal,
        average_ticket=payload.average_ticket,
        purchases_per_year=payload.purchases_per_year,
        current_active_fans=payload.current_active_fans,
        dm_to_client_rate=payload.dm_to_client_rate,
    )


# ---------------------------------------------------------------------------
# 3. KIT DE CONVERSÃO PALAVRA-MÁGICA (DM -> WHATSAPP)
# ---------------------------------------------------------------------------
@router.post("/dm-kit")
def generate_dm_conversion_kit(
    payload: DmKitRequest,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    return build_conversion_kit(
        brand_name=tenant.name or "Sua Marca",
        offer_name=payload.offer_name,
        keyword=payload.keyword,
        whatsapp_number=payload.whatsapp_number,
        destination_url=payload.destination_url,
        objection_hint=payload.objection_hint or (tenant.maior_medo or ""),
    )


# ---------------------------------------------------------------------------
# 4. REGISTRO DE RETORNO & RANKING DE ESTRUTURAS VENCEDORAS DO SWIPE FILE
# ---------------------------------------------------------------------------
@router.post("/outcomes")
def log_piece_outcome(
    payload: OutcomeRecordRequest,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    rec = record_piece_outcome(
        db=db,
        tenant_id=tenant.id,
        piece_id=payload.piece_id,
        dm_conversations=payload.dm_conversations,
        leads=payload.leads,
        sales=payload.sales,
        revenue_brl=payload.revenue_brl,
        saves=payload.saves,
        shares=payload.shares,
        notes=payload.notes,
    )
    leaderboard = compute_swipe_leaderboard(db, tenant.id)
    return {"success": True, "outcome": rec, **leaderboard}


@router.get("/leaderboard")
def get_swipe_leaderboard(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    return compute_swipe_leaderboard(db, tenant.id)


# ---------------------------------------------------------------------------
# 5. RELATÓRIO SEMANAL ASSINATURA (COMPARTILHÁVEL NO WHATSAPP)
# ---------------------------------------------------------------------------
@router.get("/weekly-report")
def get_weekly_signature_report(
    days: int = Query(7, ge=1, le=90),
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for_user(db, current_user, tenant_id=tenant_id)
    return build_weekly_signature_report(db=db, tenant=tenant, days=days)
