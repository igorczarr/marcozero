"""Roteador de Brand Health explicável em 2 camadas — Sprint T3 Marco Zero 2.0."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import User
from modules.billing.access import require_active_access
from modules.strategy_v2 import compute_brand_health, resolve_scoped_tenant_http

router = APIRouter(
    prefix="/api/brand-health",
    tags=["Brand Health v2"],
    dependencies=[Depends(require_active_access)],
)


@router.get("/summary")
def get_brand_health_summary(
    tenant_id: Optional[int] = Query(None),
    window_days: int = Query(30, ge=7, le=365),
    persist: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = resolve_scoped_tenant_http(db, current_user, tenant_id, "read")
    return compute_brand_health(db, tenant, window_days=window_days, persist=persist)
