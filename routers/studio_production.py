"""
MARCO ZERO — Rotas REST da Esteira de Produção em Lote Semanal (Fase 4).

Endpoints:
- GET   /api/studio/production/plans/{plan_id}/queue           -> Fila semanal estruturada (Roteiro, Legenda, Arte, Revisão).
- POST  /api/studio/production/plans/{plan_id}/batch-generate  -> Produz em lote todas as peças da semana selecionada.
- PATCH /api/studio/production/items/{item_id}/draft           -> Salva edições e transiciona estado do item sem sair da fila.
- POST  /api/studio/production/plans/{plan_id}/batch-status    -> Avança o estado de uma semana inteira em lote.
"""
from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import User
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.billing.access import require_active_access
from modules.studio import agency as ag
from modules.studio.batch_production import (
    batch_transition_week_items,
    generate_weekly_batch_drafts,
    get_plan_production_queue,
    save_and_transition_queue_item,
)
from modules.studio.domain_vocabulary import PlanItemStatus
from modules.studio.planning_engine import PrismaPrerequisiteError
from routers.studio_calendar import resolve_authorized_tenant

router = APIRouter(
    prefix="/api/studio/production",
    tags=["Estúdio v3 · Produção em Lote"],
    dependencies=[Depends(require_active_access)],
)


class BatchGenerateRequest(BaseModel):
    week_monday: Optional[date] = None
    item_ids: Optional[List[int]] = None
    regenerate: bool = False


class QueueItemDraftUpdate(BaseModel):
    title: Optional[str] = None
    format_slug: Optional[str] = None
    blocks: Optional[List[Dict[str, Any]]] = None
    caption_hook: Optional[str] = None
    caption_body: Optional[str] = None
    caption_cta: Optional[str] = None
    visual_direction: Optional[str] = None
    review_notes: Optional[str] = None
    target_status: Optional[PlanItemStatus] = None
    acknowledge_formula_override: bool = False


class BatchStatusTransitionRequest(BaseModel):
    item_ids: List[int] = Field(..., min_length=1)
    target_status: PlanItemStatus


@router.get("/plans/{plan_id}/queue")
def get_production_queue_endpoint(
    plan_id: int,
    week_monday: Optional[date] = Query(None, description="Segunda-feira ISO YYYY-MM-DD da semana desejada"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Retorna a fila de produção semanal com status das 4 frentes (roteiro, legenda, arte, revisão)."""
    plan = db.query(StudioPlan).filter(StudioPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plano não encontrado.")
    resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    return get_plan_production_queue(db, plan=plan, week_monday=week_monday)


@router.post("/plans/{plan_id}/batch-generate")
def batch_generate_week_endpoint(
    plan_id: int,
    payload: BatchGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Confecciona em lote todas as peças da semana selecionada a partir do Swipe File + PRISMA."""
    plan = db.query(StudioPlan).filter(StudioPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plano não encontrado.")
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)

    try:
        ag.ensure_permission(db, current_user, tenant, "produce", "gerar roteiros em lote")
        return generate_weekly_batch_drafts(
            db,
            plan=plan,
            tenant=tenant,
            current_user=current_user,
            week_monday=payload.week_monday,
            item_ids=payload.item_ids,
            regenerate=payload.regenerate,
        )
    except (PrismaPrerequisiteError, PermissionError) as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))


@router.patch("/items/{item_id}/draft")
def update_queue_item_draft_endpoint(
    item_id: int,
    payload: QueueItemDraftUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Salva alterações da peça na esteira e opcionalmente avança o status do item respeitando RBAC."""
    item = db.query(StudioPlanItem).filter(StudioPlanItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item de produção não encontrado.")
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=item.tenant_id)

    edits_copy = any(
        val is not None
        for val in (
            payload.title,
            payload.format_slug,
            payload.blocks,
            payload.caption_hook,
            payload.caption_body,
            payload.caption_cta,
        )
    )
    edits_art = payload.visual_direction is not None
    approving = payload.target_status in {
        PlanItemStatus.APPROVED,
        PlanItemStatus.SCHEDULED,
        PlanItemStatus.READY_MONITORING,
        PlanItemStatus.PUBLISHED,
    }

    if approving and not (
        ag.can(db, current_user, tenant, "approve_internal")
        or ag.can(db, current_user, tenant, "client_decision")
    ):
        raise HTTPException(status_code=403, detail="Seu papel não permite aprovar ou publicar peças neste cliente.")
    if edits_copy and not ag.can(db, current_user, tenant, "produce"):
        raise HTTPException(status_code=403, detail="Seu papel não permite editar roteiros ou legendas.")
    if edits_art and not (
        ag.can(db, current_user, tenant, "design") or ag.can(db, current_user, tenant, "produce")
    ):
        raise HTTPException(status_code=403, detail="Seu papel não permite editar a direção de arte.")
    if not (edits_copy or edits_art or approving):
        if not (
            ag.can(db, current_user, tenant, "produce")
            or ag.can(db, current_user, tenant, "design")
            or ag.can(db, current_user, tenant, "approve_internal")
            or ag.can(db, current_user, tenant, "client_decision")
        ):
            raise HTTPException(status_code=403, detail="Sem permissão de escrita na produção deste cliente.")

    try:
        updated = save_and_transition_queue_item(
            db,
            item=item,
            tenant=tenant,
            title=payload.title,
            format_slug=payload.format_slug,
            blocks=payload.blocks,
            caption_hook=payload.caption_hook,
            caption_body=payload.caption_body,
            caption_cta=payload.caption_cta,
            visual_direction=payload.visual_direction,
            review_notes=payload.review_notes,
            target_status=payload.target_status,
            acknowledge_formula_override=payload.acknowledge_formula_override,
        )
        return {"success": True, "item": updated}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.post("/plans/{plan_id}/batch-status")
def batch_transition_status_endpoint(
    plan_id: int,
    payload: BatchStatusTransitionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Aprova, agenda ou envia para monitoramento uma semana inteira de peças de uma só vez."""
    plan = db.query(StudioPlan).filter(StudioPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plano não encontrado.")
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)

    approving_batch = payload.target_status in {
        PlanItemStatus.APPROVED,
        PlanItemStatus.SCHEDULED,
        PlanItemStatus.READY_MONITORING,
        PlanItemStatus.PUBLISHED,
    }
    if approving_batch and not (
        ag.can(db, current_user, tenant, "approve_internal")
        or ag.can(db, current_user, tenant, "client_decision")
    ):
        raise HTTPException(status_code=403, detail="Seu papel não permite aprovar lotes neste cliente.")
    if not approving_batch and not ag.can(db, current_user, tenant, "produce"):
        raise HTTPException(status_code=403, detail="Seu papel não permite transicionar peças de produção.")

    try:
        return batch_transition_week_items(
            db,
            plan=plan,
            tenant=tenant,
            item_ids=payload.item_ids,
            target_status=payload.target_status,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
