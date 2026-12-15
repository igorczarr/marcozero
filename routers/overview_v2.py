"""Roteador do Cockpit Overview 2.0 (`Next Best Action`) — Sprint T3 Marco Zero 2.0."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import User
from modules.billing.access import require_active_access
from modules.strategy_v2 import build_overview_cockpit, resolve_scoped_tenant_http

router = APIRouter(
    prefix="/api/overview",
    tags=["Overview v2"],
    dependencies=[Depends(require_active_access)],
)


@router.get("/cockpit")
def get_overview_cockpit(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    return build_overview_cockpit(db, tenant)
