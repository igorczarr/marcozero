"""Serviços canônicos de Estratégia, Brand Health e Overview v2 (Sprint T3 — Marco Zero 2.0)."""
from __future__ import annotations

from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from database.models import Tenant, User
from modules.brand_memory.serialization import assert_workspace_permission
from modules.strategy_v2.brand_health_service import compute_brand_health
from modules.strategy_v2.decisions_service import (
    DEFAULT_HORIZON_MIX,
    VALID_DECISION_STATUSES,
    create_decision,
    list_decisions,
    serialize_decision,
    update_decision,
)
from modules.strategy_v2.overview_service import build_overview_cockpit
from modules.studio.instagram_analytics import resolve_authorized_tenant


def resolve_scoped_tenant_http(
    db: Session,
    current_user: User,
    tenant_id: Optional[int],
    scope: str = "read",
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


__all__ = [
    "DEFAULT_HORIZON_MIX",
    "VALID_DECISION_STATUSES",
    "build_overview_cockpit",
    "compute_brand_health",
    "create_decision",
    "list_decisions",
    "resolve_scoped_tenant_http",
    "serialize_decision",
    "update_decision",
]
