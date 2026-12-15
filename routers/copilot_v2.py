"""Roteador v2 do Copilot Contextual (Preview -> Execute c/ Idempotency-Key -> Reconciliação -> Undo)."""
from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import User
from modules.billing.access import require_active_access, resolve_access
from modules.copilot_v2 import (
    CopilotConflictError,
    CopilotPolicyError,
    build_preview,
    execute_operation,
    get_operation_by_key,
    list_operations,
    undo_operation,
)
from modules.strategy_v2 import resolve_scoped_tenant_http

router = APIRouter(
    prefix="/api/copilot",
    tags=["Copilot Contextual v2"],
    dependencies=[Depends(require_active_access)],
)


class CopilotPreviewPayload(BaseModel):
    operation_type: str
    payload: Dict[str, Any] = Field(default_factory=dict)


class CopilotExecutePayload(BaseModel):
    preview_token: str
    operation_type: str
    payload: Dict[str, Any] = Field(default_factory=dict)
    strong_confirmation: bool = False
    confirmation_phrase: Optional[str] = None


def _raise_mapped_http(exc: Exception) -> None:
    if isinstance(exc, CopilotPolicyError):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=exc.detail) from exc
    if isinstance(exc, PermissionError):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    if isinstance(exc, LookupError):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    if isinstance(exc, CopilotConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    if isinstance(exc, ValueError):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    raise exc


@router.post("/preview")
def preview_copilot_operation(
    body: CopilotPreviewPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    access = resolve_access(db, current_user)
    try:
        return build_preview(
            db,
            tenant=tenant,
            actor=current_user,
            access=access,
            operation_type=body.operation_type,
            payload=body.payload,
        )
    except Exception as exc:
        _raise_mapped_http(exc)


@router.post("/execute")
def execute_copilot_operation(
    body: CopilotExecutePayload,
    tenant_id: Optional[int] = Query(None),
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    access = resolve_access(db, current_user)
    try:
        return execute_operation(
            db,
            tenant=tenant,
            actor=current_user,
            access=access,
            idempotency_key=idempotency_key,
            preview_token=body.preview_token,
            operation_type=body.operation_type,
            payload=body.payload,
            strong_confirmation=body.strong_confirmation,
            confirmation_phrase=body.confirmation_phrase,
        )
    except Exception as exc:
        _raise_mapped_http(exc)


@router.get("/operations/{idempotency_key}")
def get_copilot_operation_status(
    idempotency_key: str,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    return get_operation_by_key(db, tenant_id=tenant.id, idempotency_key=idempotency_key)


@router.post("/operations/{operation_id}/undo")
def undo_copilot_operation(
    operation_id: int,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    access = resolve_access(db, current_user)
    try:
        return undo_operation(
            db,
            tenant=tenant,
            actor=current_user,
            access=access,
            operation_id=operation_id,
        )
    except Exception as exc:
        _raise_mapped_http(exc)


@router.get("/operations")
def list_copilot_operations(
    tenant_id: Optional[int] = Query(None),
    operation_status: Optional[str] = Query(None, alias="status"),
    limit: int = Query(30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    return {
        "tenant_id": tenant.id,
        "operations": list_operations(
            db,
            tenant_id=tenant.id,
            status_filter=operation_status,
            limit=limit,
        ),
    }
