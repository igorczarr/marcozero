"""Roteador v2 da Brand Memory Governada (Sprint T2 — Marco Zero 2.0)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import Tenant, User
from modules.billing.access import require_active_access
from modules.brand_memory import (
    CANONICAL_BLOCKS,
    assert_workspace_permission,
    compute_sufficiency,
    get_entry_revisions,
    list_entries,
    propose_inferred_entry,
    review_entry,
    serialize_entry,
    upsert_declared_entry,
)
from modules.studio.instagram_analytics import resolve_authorized_tenant

router = APIRouter(
    prefix="/api/brand-memory",
    tags=["Brand Memory v2"],
    dependencies=[Depends(require_active_access)],
)


class EntryUpsertPayload(BaseModel):
    value_json: Dict[str, Any]
    confidence_level: str = "high"
    confidence_reason: Optional[str] = None
    evidence_ids: List[str] = Field(default_factory=list)
    change_reason: Optional[str] = None


class InferredProposalPayload(BaseModel):
    block: str
    field_key: str
    value_json: Dict[str, Any]
    confidence_level: str = "preliminary"
    confidence_reason: Optional[str] = None
    evidence_ids: List[str] = Field(default_factory=list)


class EntryReviewPayload(BaseModel):
    action: str  # approve | reject | edit_and_approve
    edited_value: Optional[Dict[str, Any]] = None
    reason: Optional[str] = None


def _resolve_scoped_tenant(
    db: Session,
    current_user: User,
    tenant_id: Optional[int],
    scope: str,
) -> Tenant:
    try:
        tenant = resolve_authorized_tenant(db, current_user, tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    try:
        assert_workspace_permission(db, current_user, tenant, scope)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return tenant


@router.get("/entries")
def get_brand_memory_entries(
    tenant_id: Optional[int] = Query(None),
    block: Optional[str] = Query(None),
    validation_status: Optional[str] = Query(None, alias="status"),
    origin: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _resolve_scoped_tenant(db, current_user, tenant_id, "read")
    try:
        rows = list_entries(db, tenant.id, block=block, validation_status=validation_status, origin=origin)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    serialized = [serialize_entry(db, r) for r in rows]
    pending_count = sum(1 for item in serialized if item["validation_status"] == "pending")
    return {
        "tenant_id": tenant.id,
        "blocks": list(CANONICAL_BLOCKS),
        "entries": serialized,
        "pending_count": pending_count,
    }


@router.put("/entries/{block}/{field_key}")
def put_declared_brand_memory_entry(
    block: str,
    field_key: str,
    payload: EntryUpsertPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _resolve_scoped_tenant(db, current_user, tenant_id, "edit")
    try:
        entry = upsert_declared_entry(
            db,
            tenant=tenant,
            actor=current_user,
            block=block,
            field_key=field_key,
            value_json=payload.value_json,
            confidence_level=payload.confidence_level,
            confidence_reason=payload.confidence_reason,
            evidence_ids=payload.evidence_ids,
            change_reason=payload.change_reason,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {"entry": serialize_entry(db, entry)}


@router.post("/entries/propose", status_code=status.HTTP_201_CREATED)
def post_inferred_brand_memory_proposal(
    payload: InferredProposalPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _resolve_scoped_tenant(db, current_user, tenant_id, "edit")
    try:
        entry = propose_inferred_entry(
            db,
            tenant_id=tenant.id,
            block=payload.block,
            field_key=payload.field_key,
            value_json=payload.value_json,
            confidence_level=payload.confidence_level,
            confidence_reason=payload.confidence_reason,
            evidence_ids=payload.evidence_ids,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {"entry": serialize_entry(db, entry)}


@router.post("/entries/{entry_id}/review")
def post_review_brand_memory_entry(
    entry_id: int,
    payload: EntryReviewPayload,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _resolve_scoped_tenant(db, current_user, tenant_id, "approve")
    try:
        entry = review_entry(
            db,
            tenant=tenant,
            actor=current_user,
            entry_id=entry_id,
            action=payload.action,
            edited_value=payload.edited_value,
            reason=payload.reason,
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {"entry": serialize_entry(db, entry)}


@router.get("/entries/{entry_id}/revisions")
def get_brand_memory_entry_revisions(
    entry_id: int,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _resolve_scoped_tenant(db, current_user, tenant_id, "read")
    try:
        revisions = get_entry_revisions(db, tenant.id, entry_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return {"tenant_id": tenant.id, "entry_id": entry_id, "revisions": revisions}


@router.get("/sufficiency")
def get_brand_memory_sufficiency(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _resolve_scoped_tenant(db, current_user, tenant_id, "read")
    return compute_sufficiency(db, tenant)
