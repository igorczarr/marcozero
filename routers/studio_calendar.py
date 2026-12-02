"""
MARCO ZERO — Rotas REST do Motor de Calendário Comercial e Ciclos de Venda (Fase 1).

Endpoints:
- GET    /api/studio/calendar/window               -> Janela de 1 a 24 meses filtrada por nicho + datas móveis + alertas de preparação.
- POST   /api/studio/calendar/custom-events        -> Cliente/Agência adiciona data própria (`tenant_custom`).
- DELETE /api/studio/calendar/custom-events/{id}   -> Remove data própria do workspace.
- POST   /api/studio/calendar/admin/events         -> Governança Admin da base oficial Marco Zero (ADR-004).
- PATCH  /api/studio/calendar/admin/events/{id}    -> Edição Admin de evento oficial Marco Zero.
- GET    /api/studio/calendar/sales-cycles         -> Biblioteca dos 6 ciclos de venda + simulação de cronograma.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.connection import engine
from database.models import Tenant, User
from database.studio_v3_models import StudioCalendarEvent, WorkspaceMember, ensure_studio_v3_schema
from modules.billing.access import STAFF_ROLES, require_active_access
from modules.studio.calendar_engine import (
    build_commercial_calendar_window,
    resolve_event_date_for_year,
    seed_official_calendar_events,
)
from modules.studio.domain_vocabulary import CalendarLayer, CampaignType
from modules.studio.sales_cycles import (
    instantiate_sales_cycle_schedule,
    list_sales_cycles,
)

router = APIRouter(
    prefix="/api/studio/calendar",
    tags=["Estúdio v3 · Calendário & Ciclos"],
    dependencies=[Depends(require_active_access)],
)


def _slugify(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    ascii_str = nfkd.encode("ASCII", "ignore").decode("utf-8").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_str).strip("-")
    return slug[:96] or "evento-personalizado"


def resolve_authorized_tenant(
    db: Session,
    current_user: User,
    tenant_id: Optional[int] = None,
) -> Tenant:
    """
    Resolve o workspace ativo com suporte nativo tanto ao usuário autônomo (dono)
    quanto ao Modo Agência (múltiplos workspaces do Partner ou membro em `workspace_members`).
    """
    ensure_studio_v3_schema(engine)
    is_staff = (current_user.role or "").lower() in STAFF_ROLES

    if not isinstance(tenant_id, int):
        tenant_id = None

    if tenant_id is not None:
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            raise HTTPException(status_code=404, detail="Workspace/cliente não encontrado.")
        if is_staff or tenant.owner_id == current_user.id:
            return tenant
        membership = (
            db.query(WorkspaceMember)
            .filter(
                WorkspaceMember.tenant_id == tenant.id,
                WorkspaceMember.user_id == current_user.id,
                WorkspaceMember.is_active.is_(True),
            )
            .first()
        )
        if membership:
            return tenant
        raise HTTPException(status_code=403, detail="Sem permissão para acessar este workspace.")

    owned = db.query(Tenant).filter(Tenant.owner_id == current_user.id).order_by(Tenant.id.asc()).first()
    if owned:
        return owned

    member_row = (
        db.query(WorkspaceMember)
        .filter(WorkspaceMember.user_id == current_user.id, WorkspaceMember.is_active.is_(True))
        .order_by(WorkspaceMember.id.asc())
        .first()
    )
    if member_row:
        tenant = db.query(Tenant).filter(Tenant.id == member_row.tenant_id).first()
        if tenant:
            return tenant

    raise HTTPException(status_code=404, detail="Nenhum negócio/workspace configurado para este usuário.")


# =====================================================================
# SCHEMAS PYDANTIC
# =====================================================================

class CustomCalendarEventCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    event_date: date
    recurring_annually: bool = False
    duration_days: int = Field(default=1, ge=1, le=60)
    prep_days_before: int = Field(default=21, ge=0, le=120)
    commercial_weight: int = Field(default=5, ge=1, le=5)
    recommended_campaign_type: str = CampaignType.LAUNCH_CLASSIC.value
    recommended_sales_cycle: str = "lancamento_classico"
    editorial_angle_hint: Optional[str] = None
    tenant_id: Optional[int] = None


class AdminCalendarEventPayload(BaseModel):
    slug: Optional[str] = None
    title: str = Field(..., min_length=2, max_length=255)
    layer: str = CalendarLayer.SECTOR_NICHE.value
    is_movable: bool = False
    movable_rule: Optional[str] = None
    fixed_month: Optional[int] = Field(default=None, ge=1, le=12)
    fixed_day: Optional[int] = Field(default=None, ge=1, le=31)
    duration_days: int = Field(default=1, ge=1, le=60)
    prep_days_before: int = Field(default=14, ge=0, le=120)
    target_niches: List[str] = Field(default_factory=lambda: ["all"])
    commercial_weight: int = Field(default=3, ge=1, le=5)
    recommended_campaign_type: str = CampaignType.SEASONAL.value
    recommended_sales_cycle: str = "sazonal"
    editorial_angle_hint: Optional[str] = None
    is_active: bool = True


class AdminCalendarEventPatch(BaseModel):
    title: Optional[str] = None
    prep_days_before: Optional[int] = Field(default=None, ge=0, le=120)
    duration_days: Optional[int] = Field(default=None, ge=1, le=60)
    target_niches: Optional[List[str]] = None
    commercial_weight: Optional[int] = Field(default=None, ge=1, le=5)
    recommended_campaign_type: Optional[str] = None
    recommended_sales_cycle: Optional[str] = None
    editorial_angle_hint: Optional[str] = None
    is_active: Optional[bool] = None


# =====================================================================
# ENDPOINTS
# =====================================================================

@router.get("/window")
def get_commercial_calendar_window(
    start_date: Optional[date] = Query(None, description="Data inicial ISO YYYY-MM-DD (padrão: hoje)"),
    months: int = Query(12, ge=1, le=24, description="Duração da janela em meses (1 a 24)"),
    niche: Optional[str] = Query(None, description="Nicho opcional (padrão: nicho do workspace ativo)"),
    tenant_id: Optional[int] = Query(None, description="ID do workspace (opcional para Partner/Agência)"),
    muted_slugs: Optional[str] = Query(None, description="Slugs separados por vírgula para silenciar"),
    include_all_niches: bool = Query(False, description="Se True, exibe todas as camadas setoriais sem filtrar"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Devolve o calendário comercial resolvido para o nicho e horizonte solicitados."""
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    effective_start = start_date or date.today()
    effective_niche = niche if niche is not None else (tenant.niche or "")
    muted_list = [s.strip() for s in (muted_slugs or "").split(",") if s.strip()]

    return build_commercial_calendar_window(
        db,
        niche=effective_niche,
        start_date=effective_start,
        months=months,
        tenant_id=tenant.id,
        muted_slugs=muted_list,
        include_all_niches=include_all_niches,
    )


@router.post("/custom-events", status_code=status.HTTP_201_CREATED)
def create_tenant_custom_event(
    payload: CustomCalendarEventCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Permite ao cliente ou agência cadastrar datas próprias (lançamento, aniversário, evento)."""
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=payload.tenant_id)

    base_slug = _slugify(f"{payload.title}-{payload.event_date.strftime('%m%d')}")
    slug = base_slug
    suffix = 2
    while (
        db.query(StudioCalendarEvent)
        .filter(StudioCalendarEvent.tenant_id == tenant.id, StudioCalendarEvent.slug == slug)
        .first()
        is not None
    ):
        slug = f"{base_slug}-{suffix}"
        suffix += 1

    ev = StudioCalendarEvent(
        tenant_id=tenant.id,
        slug=slug,
        title=payload.title.strip(),
        description=payload.editorial_angle_hint,
        layer=CalendarLayer.TENANT_CUSTOM.value,
        is_movable=False,
        fixed_month=payload.event_date.month,
        fixed_day=payload.event_date.day,
        specific_year=None if payload.recurring_annually else payload.event_date.year,
        duration_days=payload.duration_days,
        prep_days_before=payload.prep_days_before,
        target_niches=["all"],
        commercial_weight=payload.commercial_weight,
        recommended_campaign_type=payload.recommended_campaign_type,
        recommended_sales_cycle=payload.recommended_sales_cycle,
        editorial_angle_hint=payload.editorial_angle_hint,
        is_active=True,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)

    return {
        "success": True,
        "event": {
            "id": ev.id,
            "tenant_id": ev.tenant_id,
            "slug": ev.slug,
            "title": ev.title,
            "layer": ev.layer,
            "event_date": payload.event_date.isoformat(),
            "recurring_annually": payload.recurring_annually,
            "prep_days_before": ev.prep_days_before,
            "recommended_campaign_type": ev.recommended_campaign_type,
            "recommended_sales_cycle": ev.recommended_sales_cycle,
        },
    }


@router.delete("/custom-events/{event_id}")
def delete_tenant_custom_event(
    event_id: int,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Remove uma data personalizada criada pelo cliente/agência."""
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    ev = (
        db.query(StudioCalendarEvent)
        .filter(StudioCalendarEvent.id == event_id, StudioCalendarEvent.tenant_id == tenant.id)
        .first()
    )
    if not ev:
        raise HTTPException(status_code=404, detail="Data personalizada não encontrada neste workspace.")

    db.delete(ev)
    db.commit()
    return {"success": True, "deleted_id": event_id}


@router.post("/admin/events", status_code=status.HTTP_201_CREATED)
def admin_create_official_event(
    payload: AdminCalendarEventPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Governança Admin Marco Zero (ADR-004): adiciona evento oficial à base global."""
    if (current_user.role or "").lower() not in STAFF_ROLES:
        raise HTTPException(status_code=403, detail="Apenas administradores Marco Zero podem editar a base oficial.")

    ensure_studio_v3_schema(engine)
    seed_official_calendar_events(db)

    # Valida se a regra móvel ou data fixa produz uma data válida
    test_date = resolve_event_date_for_year(
        is_movable=payload.is_movable,
        movable_rule=payload.movable_rule,
        fixed_month=payload.fixed_month,
        fixed_day=payload.fixed_day,
        specific_year=None,
        year=2026,
    )
    if test_date is None:
        raise HTTPException(
            status_code=422,
            detail="Informe `fixed_month` + `fixed_day` válidos ou `is_movable=True` com `movable_rule` válida.",
        )

    slug = _slugify(payload.slug or payload.title)
    exists = (
        db.query(StudioCalendarEvent)
        .filter(StudioCalendarEvent.tenant_id.is_(None), StudioCalendarEvent.slug == slug)
        .first()
    )
    if exists:
        raise HTTPException(status_code=409, detail=f"Já existe um evento oficial com o slug '{slug}'.")

    ev = StudioCalendarEvent(
        tenant_id=None,
        slug=slug,
        title=payload.title.strip(),
        description=payload.editorial_angle_hint,
        layer=payload.layer,
        is_movable=payload.is_movable,
        movable_rule=payload.movable_rule,
        fixed_month=payload.fixed_month,
        fixed_day=payload.fixed_day,
        duration_days=payload.duration_days,
        prep_days_before=payload.prep_days_before,
        target_niches=payload.target_niches or ["all"],
        commercial_weight=payload.commercial_weight,
        recommended_campaign_type=payload.recommended_campaign_type,
        recommended_sales_cycle=payload.recommended_sales_cycle,
        editorial_angle_hint=payload.editorial_angle_hint,
        is_active=payload.is_active,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return {"success": True, "id": ev.id, "slug": ev.slug, "sample_date_2026": test_date.isoformat()}


@router.patch("/admin/events/{event_id}")
def admin_update_official_event(
    event_id: int,
    payload: AdminCalendarEventPatch,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Governança Admin Marco Zero (ADR-004): atualiza pesos, nichos ou janelas da base oficial."""
    if (current_user.role or "").lower() not in STAFF_ROLES:
        raise HTTPException(status_code=403, detail="Apenas administradores Marco Zero podem editar a base oficial.")

    ev = (
        db.query(StudioCalendarEvent)
        .filter(StudioCalendarEvent.id == event_id, StudioCalendarEvent.tenant_id.is_(None))
        .first()
    )
    if not ev:
        raise HTTPException(status_code=404, detail="Evento oficial não encontrado.")

    for field, val in payload.model_dump(exclude_unset=True).items():
        if val is not None:
            setattr(ev, field, val)

    db.commit()
    db.refresh(ev)
    return {"success": True, "id": ev.id, "slug": ev.slug, "is_active": ev.is_active}


@router.get("/sales-cycles")
def get_sales_cycles_catalog(
    cycle_code: Optional[str] = Query(None, description="Se informado junto de anchor_date, simula o cronograma"),
    anchor_date: Optional[date] = Query(None, description="Data-âncora ISO YYYY-MM-DD para simular o ciclo"),
    anchor_mode: str = Query("start", description="start | open_cart | event_end"),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Lista os 6 modelos de ciclos de venda e opcionalmente calcula o cronograma de fases."""
    cycles = list_sales_cycles()
    simulated = None
    if cycle_code:
        try:
            simulated = instantiate_sales_cycle_schedule(
                cycle_code=cycle_code,
                anchor_date=anchor_date or date.today(),
                anchor_mode=anchor_mode,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

    return {
        "total": len(cycles),
        "cycles": cycles,
        "simulated_schedule": simulated,
    }
