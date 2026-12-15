"""Roteador de Decisões Estratégicas (`BrandDecision`) — Sprint T3 Marco Zero 2.0."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import User
from modules.billing.access import require_active_access
from modules.strategy_v2 import (
    create_decision,
    list_decisions,
    resolve_scoped_tenant_http,
    serialize_decision,
    update_decision,
)

router = APIRouter(
    prefix="/api/decisions",
    tags=["Decisões Estratégicas v2"],
    dependencies=[Depends(require_active_access)],
)


class DecisionCreatePayload(BaseModel):
    title: str
    objective: str
    rationale: str
    success_criteria: str
    evidence_ids: List[str] = Field(default_factory=list)
    horizon_mix: Optional[Dict[str, Any]] = None
    review_date: Optional[str] = None
    opportunity_id: Optional[int] = None


class DecisionUpdatePayload(BaseModel):
    title: Optional[str] = None
    objective: Optional[str] = None
    rationale: Optional[str] = None
    success_criteria: Optional[str] = None
    evidence_ids: Optional[List[str]] = None
    horizon_mix: Optional[Dict[str, Any]] = None
    review_date: Optional[str] = None
    status: Optional[str] = None


@router.get("")
def get_decisions_endpoint(
    tenant_id: Optional[int] = Query(None),
    decision_status: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    try:
        rows = list_decisions(db, tenant.id, status_filter=decision_status)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {
        "tenant_id": tenant.id,
        "decisions": [serialize_decision(db, d) for d in rows],
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def post_decision_endpoint(
    payload: DecisionCreatePayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "edit")
    try:
        decision = create_decision(
            db,
            tenant=tenant,
            actor=current_user,
            title=payload.title,
            objective=payload.objective,
            rationale=payload.rationale,
            success_criteria=payload.success_criteria,
            evidence_ids=payload.evidence_ids,
            horizon_mix=payload.horizon_mix,
            review_date=payload.review_date,
            opportunity_id=payload.opportunity_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {"decision": serialize_decision(db, decision)}


@router.patch("/{decision_id}")
def patch_decision_endpoint(
    decision_id: int,
    payload: DecisionUpdatePayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "edit")
    try:
        decision = update_decision(
            db,
            tenant_id=tenant.id,
            decision_id=decision_id,
            patch_data=payload.model_dump(exclude_unset=True),
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {"decision": serialize_decision(db, decision)}
