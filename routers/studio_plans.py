"""
MARCO ZERO — Rotas REST do Motor de Planejamento em 4 Horizontes (Fase 2).

Endpoints:
- GET   /api/studio/plans/context              -> Pré-voo do Assistente de Plano (Gate PRISMA, CEPs, DBAs, mix recomendado e capacidades do plano).
- POST  /api/studio/plans/generate             -> Gera a cadeia coerente 12m -> 6m -> 3m -> 1m (ou horizonte escolhido).
- GET   /api/studio/plans                      -> Lista planos do workspace filtráveis por horizonte e status.
- GET   /api/studio/plans/{plan_id}            -> Detalhe completo do plano (metas + semáforo, campanhas, itens e auditoria de qualidade).
- POST  /api/studio/plans/{plan_id}/derive     -> Deriva o próximo semestre, trimestre ou mês a partir de um plano pai.
- PATCH /api/studio/plans/items/{item_id}      -> Reagenda ou atualiza item validando capacidade semanal e transições de estado.
"""
from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import User
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.billing.access import require_active_access, resolve_access
from modules.studio import agency as ag
from modules.studio.domain_vocabulary import (
    BusinessModelArchetype,
    PlanHorizon,
    PlanItemStatus,
    can_transition_item_status,
    resolve_brand_activation_mix,
    resolve_studio_capabilities,
)
from modules.studio.editorial_blueprint import extract_study_dna_and_gate
from modules.studio.planning_engine import (
    PrismaPrerequisiteError,
    audit_plan_quality,
    derive_next_horizon_slice,
    extract_prisma_planning_inputs,
    generate_plan_suite,
    infer_business_model_from_context,
    serialize_plan_detail,
)
from routers.studio_calendar import resolve_authorized_tenant

router = APIRouter(
    prefix="/api/studio/plans",
    tags=["Estúdio v3 · Motor de Planejamento"],
    dependencies=[Depends(require_active_access)],
)


# =====================================================================
# SCHEMAS PYDANTIC
# =====================================================================

class GeneratePlanRequest(BaseModel):
    primary_objective: str = Field(
        default="Expandir alcance qualificado, construir autoridade e gerar vendas previsíveis",
        min_length=4,
        max_length=255,
    )
    start_date: Optional[date] = None
    root_horizon: PlanHorizon = PlanHorizon.HORIZON_12M
    business_model: Optional[BusinessModelArchetype] = None
    operation_mode: str = Field(default="hybrid", description="perpetual | launch | hybrid")
    cadence_per_week: int = Field(default=5, ge=1, le=7)
    custom_brand_pct: Optional[int] = Field(default=None, ge=10, le=90)
    product_name: Optional[str] = None
    offer_promise: Optional[str] = None
    offer_price_brl: Optional[float] = Field(default=None, ge=0)
    target_followers_12m: int = Field(default=6000, ge=50)
    target_leads_12m: int = Field(default=360, ge=5)
    target_revenue_brl_12m: float = Field(default=240000.0, ge=500.0)
    muted_calendar_slugs: List[str] = Field(default_factory=list)
    populate_items_for_3m_too: bool = False
    tenant_id: Optional[int] = None


class DeriveHorizonRequest(BaseModel):
    target_horizon: PlanHorizon
    slice_start_date: date


class PlanItemPatchRequest(BaseModel):
    scheduled_date: Optional[date] = None
    title: Optional[str] = Field(default=None, min_length=3, max_length=300)
    format: Optional[str] = None
    status: Optional[PlanItemStatus] = None
    assigned_to_user_id: Optional[int] = None


# =====================================================================
# ENDPOINTS
# =====================================================================

@router.get("/context")
def get_planning_wizard_context(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Retorna o diagnóstico de pré-requisitos PRISMA, CEPs extraídos, mix sugerido e limites do plano."""
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    gate_and_dna = extract_study_dna_and_gate(db, tenant, current_user)
    access_ctx = resolve_access(db, current_user)
    caps = resolve_studio_capabilities(access_ctx.tier, is_staff=access_ctx.is_staff)

    dna = gate_and_dna["dna"]
    inferred_model = infer_business_model_from_context(
        niche=dna["niche"],
        offer=dna["offer"],
    )
    recommended_mix = resolve_brand_activation_mix(inferred_model)

    if not gate_and_dna["prisma_ready"]:
        return {
            "prisma_ready": False,
            "prerequisites": gate_and_dna["prerequisites"],
            "tier_capabilities": caps.model_dump(),
            "inferred_business_model": inferred_model.value,
            "recommended_mix": recommended_mix.model_dump(),
            "ceps": [],
            "distinctive_assets": {},
        }

    prisma_ctx = extract_prisma_planning_inputs(db, tenant, current_user)
    return {
        "prisma_ready": True,
        "prerequisites": gate_and_dna["prerequisites"],
        "tier_capabilities": caps.model_dump(),
        "inferred_business_model": inferred_model.value,
        "recommended_mix": recommended_mix.model_dump(),
        "study_dna": dna,
        "ceps": prisma_ctx["ceps"],
        "distinctive_assets": prisma_ctx["distinctive_assets"],
    }


@router.post("/generate", status_code=status.HTTP_201_CREATED)
def create_strategic_plan_suite(
    payload: GeneratePlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Gera o plano estratégico encadeado (12m -> 6m -> 3m -> 1m) a partir do Estudo PRISMA."""
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=payload.tenant_id)
    try:
        ag.ensure_permission(db, current_user, tenant, "plan", "criar ou regenerar o plano estratégico")
        return generate_plan_suite(
            db,
            tenant=tenant,
            current_user=current_user,
            primary_objective=payload.primary_objective,
            start_date=payload.start_date,
            root_horizon=payload.root_horizon,
            business_model=payload.business_model,
            operation_mode=payload.operation_mode,
            cadence_per_week=payload.cadence_per_week,
            custom_brand_pct=payload.custom_brand_pct,
            product_name=payload.product_name,
            offer_promise=payload.offer_promise,
            offer_price_brl=payload.offer_price_brl,
            target_followers_12m=payload.target_followers_12m,
            target_leads_12m=payload.target_leads_12m,
            target_revenue_brl_12m=payload.target_revenue_brl_12m,
            muted_calendar_slugs=payload.muted_calendar_slugs,
            populate_items_for_3m_too=payload.populate_items_for_3m_too,
        )
    except PrismaPrerequisiteError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.get("")
def list_workspace_plans(
    horizon: Optional[str] = Query(None, description="12m | 6m | 3m | 1m"),
    status_filter: Optional[str] = Query(None, alias="status"),
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Lista os planos estratégicos existentes no workspace."""
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    q = db.query(StudioPlan).filter(StudioPlan.tenant_id == tenant.id)
    if horizon:
        q = q.filter(StudioPlan.horizon == horizon)
    if status_filter:
        q = q.filter(StudioPlan.status == status_filter)

    rows = q.order_by(desc(StudioPlan.created_at), desc(StudioPlan.id)).all()
    return {
        "total": len(rows),
        "plans": [serialize_plan_detail(p, include_items=False) for p in rows],
    }


@router.get("/{plan_id}")
def get_plan_detail_by_id(
    plan_id: int,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Devolve o plano completo com metas, semáforo, campanhas, itens do calendário e auditoria."""
    plan = db.query(StudioPlan).filter(StudioPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plano não encontrado.")
    resolve_authorized_tenant(db, current_user, tenant_id=tenant_id or plan.tenant_id)
    return serialize_plan_detail(plan, include_items=True)


@router.post("/{plan_id}/derive", status_code=status.HTTP_201_CREATED)
def derive_child_plan_endpoint(
    plan_id: int,
    payload: DeriveHorizonRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Deriva sob demanda um novo semestre (`6m`), trimestre (`3m`) ou mês (`1m`) a partir do plano pai."""
    parent = db.query(StudioPlan).filter(StudioPlan.id == plan_id).first()
    if not parent:
        raise HTTPException(status_code=404, detail="Plano pai não encontrado.")
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=parent.tenant_id)

    try:
        ag.ensure_permission(db, current_user, tenant, "plan", "derivar próximo horizonte do plano")
        child = derive_next_horizon_slice(
            db,
            parent_plan=parent,
            current_user=current_user,
            slice_start_date=payload.slice_start_date,
            target_horizon=payload.target_horizon,
        )
        return serialize_plan_detail(child, include_items=True)
    except (PrismaPrerequisiteError, PermissionError) as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.patch("/items/{item_id}")
def update_plan_item_endpoint(
    item_id: int,
    payload: PlanItemPatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Atualiza/reagenda um item do plano validando máquina de estados e alertando sobre capacidade semanal."""
    item = db.query(StudioPlanItem).filter(StudioPlanItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item do plano não encontrado.")
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=item.tenant_id)
    try:
        ag.ensure_permission(db, current_user, tenant, "plan", "reagendar ou editar pautas do calendário")
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    if payload.status is not None:
        curr_status = PlanItemStatus(item.status)
        if not can_transition_item_status(curr_status, payload.status):
            raise HTTPException(
                status_code=422,
                detail=f"Transição inválida de status: '{curr_status.value}' -> '{payload.status.value}'.",
            )
        item.status = payload.status.value

    if payload.scheduled_date is not None:
        item.scheduled_date = payload.scheduled_date
    if payload.title is not None:
        item.title = payload.title.strip()
    if payload.format is not None:
        item.format = payload.format.strip().lower()
    if payload.assigned_to_user_id is not None:
        item.assigned_to_user_id = payload.assigned_to_user_id

    db.commit()
    db.refresh(item)
    plan = db.query(StudioPlan).filter(StudioPlan.id == item.plan_id).first()
    qa = audit_plan_quality(plan, plan.items) if plan else {}
    warnings: List[str] = []
    if qa:
        if not qa.get("respects_capacity", True):
            warnings.append(
                f"Capacidade excedida: uma semana ficou com {qa['max_items_in_any_week']} peças, acima da capacidade configurada ({qa['cadence_limit_per_week']}/sem)."
            )
        if qa.get("max_consecutive_same_format", 0) > 2:
            warnings.append(
                f"Fadiga de formato: há {qa['max_consecutive_same_format']} peças seguidas com o mesmo formato no calendário (recomendado até 2)."
            )
        if abs(float(qa.get("realized_brand_pct", 60)) - float(qa.get("target_brand_pct", 60))) > 15:
            warnings.append(
                f"Alerta de Mix Binet & Field: proporção de Marca atual ({qa['realized_brand_pct']}%) distanciou-se da meta do plano ({qa['target_brand_pct']}%)."
            )

    return {
        "success": True,
        "item_id": item.id,
        "scheduled_date": item.scheduled_date.isoformat(),
        "status": item.status,
        "warnings": warnings,
        "quality_audit": qa,
    }
