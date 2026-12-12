"""Rotas REST: Métricas vivas e Plano Vivo (Fase 5), Aprovação + PDFs (Fase 6), Modo Agência (Fase 7)."""
from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import Tenant, User
from database.studio_v3_models import StudioPlan
from modules.billing.access import require_active_access, resolve_access
from modules.studio import agency as ag
from modules.studio import approvals as appr
from modules.studio import exports as exp
from modules.studio.batch_production import get_plan_production_queue
from modules.studio.domain_vocabulary import resolve_studio_capabilities
from modules.studio.live_metrics import (
    _collect_items_in_plan_scope,
    apply_confirmed_recalibration,
    record_assisted_manual_metric,
    sync_live_plan_metrics_dashboard,
)
from modules.studio.planning_engine import PrismaPrerequisiteError, generate_plan_suite
from routers.studio_calendar import resolve_authorized_tenant

_auth = [Depends(require_active_access)]
metrics_router = APIRouter(prefix="/api/studio/metrics", tags=["Estúdio v3 · Métricas Vivas"], dependencies=_auth)
approvals_router = APIRouter(prefix="/api/studio/approvals", tags=["Estúdio v3 · Aprovação"], dependencies=_auth)
public_router = APIRouter(prefix="/api/public/studio/approval", tags=["Aprovação Pública (sem login)"])
exports_router = APIRouter(prefix="/api/studio/exports", tags=["Estúdio v3 · Exportação"], dependencies=_auth)
agency_router = APIRouter(prefix="/api/studio/agency", tags=["Estúdio v3 · Modo Agência"], dependencies=_auth)


def _plan_or_404(db: Session, plan_id: int) -> StudioPlan:
    p = db.query(StudioPlan).filter(StudioPlan.id == plan_id).first()
    if not p:
        raise HTTPException(404, "Plano não encontrado.")
    return p


def _agency_guard(db: Session, user: User) -> None:
    try:
        ag.require_agency_mode(db, user)
    except ag.AgencyAccessError as exc:
        raise HTTPException(403, str(exc))


# ------------------------------- FASE 5 -------------------------------
class ManualMetricIn(BaseModel):
    metric_type: str
    quantity: int = Field(default=1, ge=0, le=100000)
    revenue_brl: float = Field(default=0.0, ge=0)
    channel: str = "instagram"
    notes: Optional[str] = None
    reported_date: Optional[date] = None
    tenant_id: Optional[int] = None


class RecalibrateIn(BaseModel):
    suggestion_id: str
    action_type: str
    new_brand_pct: Optional[int] = Field(default=None, ge=20, le=85)
    target_format: Optional[str] = None
    ceps: Optional[List[str]] = None
    target_claim_id: Optional[str] = None
    replace_claim_id: Optional[str] = None
    target_swipe_label: Optional[str] = None
    target_swipe_library_item_id: Optional[int] = None
    recommended_hook: Optional[str] = None
    max_slots: int = Field(default=2, ge=1, le=6)
    confirmed: bool = False


@metrics_router.get("/plans/{plan_id}/dashboard")
def metrics_dashboard(plan_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plan = _plan_or_404(db, plan_id)
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    return sync_live_plan_metrics_dashboard(db, tenant=tenant, current_user=current_user, plan=plan)


@metrics_router.post("/manual", status_code=201)
def metrics_manual(payload: ManualMetricIn, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=payload.tenant_id)
    try:
        e = record_assisted_manual_metric(db, tenant=tenant, metric_type=payload.metric_type, quantity=payload.quantity,
                                          revenue_brl=payload.revenue_brl, channel=payload.channel,
                                          notes=payload.notes, reported_date=payload.reported_date)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return {"success": True, "id": e.id, "metric_type": e.metric_type}


@metrics_router.post("/plans/{plan_id}/recalibrate")
def metrics_recalibrate(plan_id: int, payload: RecalibrateIn, current_user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)):
    plan = _plan_or_404(db, plan_id)
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    if not ag.can(db, current_user, tenant, "plan"):
        raise HTTPException(403, "Seu papel não permite recalibrar planos estratégicos.")
    if not payload.confirmed:
        raise HTTPException(422, "A recalibração só é aplicada com confirmação explícita (confirmed=true).")
    try:
        return apply_confirmed_recalibration(
            db,
            plan=plan,
            user=current_user,
            suggestion_id=payload.suggestion_id,
            action_type=payload.action_type,
            new_brand_pct=payload.new_brand_pct,
            target_format=payload.target_format,
            ceps=payload.ceps,
            target_claim_id=payload.target_claim_id,
            replace_claim_id=payload.replace_claim_id,
            target_swipe_label=payload.target_swipe_label,
            target_swipe_library_item_id=payload.target_swipe_library_item_id,
            recommended_hook=payload.recommended_hook,
            max_slots=payload.max_slots,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc))


# ------------------------------- FASE 6 -------------------------------
class SendApprovalIn(BaseModel):
    item_ids: List[int] = Field(..., min_length=1)
    reviewer_name: Optional[str] = None
    reviewer_email: Optional[str] = None
    ttl_days: int = Field(default=7, ge=1, le=60)


class PublicDecisionIn(BaseModel):
    decision: str
    comment: Optional[str] = None
    reviewer_name: Optional[str] = None


def _billing_subject(db: Session, current_user: User, tenant: Optional[Tenant] = None) -> User:
    if tenant and tenant.owner_id and tenant.owner_id != current_user.id:
        owner = db.query(User).filter(User.id == tenant.owner_id).first()
        if owner:
            return owner
    return current_user


@approvals_router.post("/plans/{plan_id}/send", status_code=201)
def send_for_approval(plan_id: int, payload: SendApprovalIn, current_user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    plan = _plan_or_404(db, plan_id)
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    if not ag.can(db, current_user, tenant, "approve_internal"):
        raise HTTPException(403, "Seu papel não permite disparar links externos de aprovação.")
    subj = _billing_subject(db, current_user, tenant)
    ctx = resolve_access(db, subj)
    caps = resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff)
    if not caps.external_approval_link_enabled:
        raise HTTPException(403, "O link externo de aprovação está disponível no plano Partner.")
    res = appr.create_batch_approval(db, tenant=tenant, plan=plan, item_ids=payload.item_ids,
                                     reviewer_name=payload.reviewer_name, reviewer_email=payload.reviewer_email,
                                     ttl_days=payload.ttl_days, created_by_id=subj.id)
    if not res["included_item_ids"]:
        raise HTTPException(422, {"message": "Nenhuma peça elegível para aprovação.", "skipped": res["skipped"]})
    return res


@approvals_router.get("/plans/{plan_id}")
def approvals_status(plan_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plan = _plan_or_404(db, plan_id)
    resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    return {"requests": appr.list_pending_for_plan(db, plan_id)}


@public_router.get("/{token}")
def public_view(token: str, db: Session = Depends(get_db)):
    data = appr.load_public_batch(db, token)
    if not data:
        raise HTTPException(404, "Link inválido.")
    return data


@public_router.post("/{token}/items/{item_id}")
def public_decide(token: str, item_id: int, payload: PublicDecisionIn, db: Session = Depends(get_db)):
    try:
        return appr.record_public_decision(db, raw_token=token, item_id=item_id, decision=payload.decision,
                                           comment=payload.comment, reviewer_name=payload.reviewer_name)
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except TimeoutError as exc:
        raise HTTPException(410, str(exc))
    except ValueError as exc:
        raise HTTPException(422, str(exc))


def _white_label(db: Session, user: User, custom_name: Optional[str] = None, tenant: Optional[Tenant] = None) -> Optional[str]:
    subj = _billing_subject(db, user, tenant)
    ctx = resolve_access(db, subj)
    caps = resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff)
    if caps.white_label_pdf_enabled:
        clean_custom = (custom_name or "").strip()
        return clean_custom or (subj.name or "Sua Agência").strip()
    return None


def _resolve_plan_with_items(db: Session, plan: StudioPlan) -> StudioPlan:
    if plan.items:
        return plan
    child = (
        db.query(StudioPlan)
        .filter(StudioPlan.tenant_id == plan.tenant_id, StudioPlan.horizon == "1m")
        .order_by(StudioPlan.id.desc())
        .first()
    )
    return child or plan


def _load_horizons_chain(db: Session, tenant_id: int) -> List[StudioPlan]:
    order_map = {"12m": 0, "6m": 1, "3m": 2, "1m": 3}
    seen: Dict[str, StudioPlan] = {}
    rows = (
        db.query(StudioPlan)
        .filter(StudioPlan.tenant_id == tenant_id, StudioPlan.status == "active")
        .order_by(StudioPlan.id.desc())
        .all()
    )
    for r in rows:
        if r.horizon not in seen:
            seen[r.horizon] = r
    return sorted(seen.values(), key=lambda p: order_map.get(p.horizon, 99))


@exports_router.get("/capabilities")
def export_and_approval_capabilities(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ctx = resolve_access(db, current_user)
    caps = resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff)
    return {
        "tier": caps.tier,
        "operating_mode": caps.operating_mode.value,
        "plan_pdf_enabled": caps.plan_pdf_enabled,
        "evaluation_pdf_enabled": caps.evaluation_pdf_enabled,
        "white_label_pdf_enabled": caps.white_label_pdf_enabled,
        "external_approval_link_enabled": caps.external_approval_link_enabled,
        "default_white_label_name": (current_user.name or "Sua Agência").strip() if caps.white_label_pdf_enabled else None,
    }


@exports_router.get("/plans/{plan_id}/plan.html")
def export_plan(
    plan_id: int,
    white_label_name: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = _plan_or_404(db, plan_id)
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    if not ag.can(db, current_user, tenant, "export"):
        raise HTTPException(403, "Seu papel não permite exportar relatórios deste cliente.")
    subj = _billing_subject(db, current_user, tenant)
    ctx = resolve_access(db, subj)
    if not resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff).plan_pdf_enabled:
        raise HTTPException(403, "A exportação do plano não está disponível no seu plano atual.")
    live = sync_live_plan_metrics_dashboard(db, tenant=tenant, current_user=current_user, plan=plan)
    items = _collect_items_in_plan_scope(db, plan)
    horizons_chain = _load_horizons_chain(db, tenant.id)

    from modules.prisma_engine.dossier_store import get_latest_dossier
    latest_st = get_latest_dossier(db, tenant.id, only_completed=True)
    st_syn = (latest_st.synthesis_result or {}) if (latest_st and isinstance(latest_st.synthesis_result, dict)) else {}

    html = exp.build_plan_report_html(
        plan=plan,
        client_name=tenant.name,
        items=items,
        white_label_name=_white_label(db, current_user, white_label_name, tenant),
        horizons_chain=horizons_chain,
        recommendations=live.get("recalibration_suggestions") or [],
        annex_h=st_syn.get("annex_h"),
        confidence_report=(latest_st.confidence_report if latest_st else None) or st_syn.get("confidence_report"),
        claims=st_syn.get("claims"),
    )
    return Response(content=html, media_type="text/html; charset=utf-8")


@exports_router.get("/studies/{study_id}/dossier.html")
def export_prisma_dossier_html_endpoint(
    study_id: int,
    white_label_name: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Exporta o Dossiê Estratégico PRISMA v3 em HTML A4 imprimível com Anexo H."""
    from database.models import PersonaStudy

    study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
    if not study or not isinstance(study.synthesis_result, dict):
        raise HTTPException(404, "Dossiê PRISMA não encontrado ou ainda em processamento.")
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=study.tenant_id)
    if not ag.can(db, current_user, tenant, "export"):
        raise HTTPException(403, "Seu papel não permite exportar dossiês deste cliente.")
    html = exp.build_prisma_dossier_html(
        study_result=study.synthesis_result,
        client_name=tenant.name,
        study_id=study.id,
        white_label_name=_white_label(db, current_user, white_label_name, tenant),
    )
    return Response(content=html, media_type="text/html; charset=utf-8")


@exports_router.get("/studies/{study_id}/dossier.pdf")
def export_prisma_dossier_pdf_endpoint(
    study_id: int,
    white_label_name: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Exporta o PDF binário final do Dossiê PRISMA v3 com o Anexo H incluso."""
    from database.models import PersonaStudy
    from modules.content_forge.pdf_exporter import export_prisma_dossier_pdf

    study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
    if not study or not isinstance(study.synthesis_result, dict):
        raise HTTPException(404, "Dossiê PRISMA não encontrado ou ainda em processamento.")
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=study.tenant_id)
    if not ag.can(db, current_user, tenant, "export"):
        raise HTTPException(403, "Seu papel não permite exportar dossiês deste cliente.")

    wl = _white_label(db, current_user, white_label_name, tenant)
    pdf_path = export_prisma_dossier_pdf(study.id, db=db, white_label_name=wl)
    with open(pdf_path, "rb") as fh:
        pdf_bytes = fh.read()
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="dossie_prisma_{study.id}.pdf"'},
    )


@exports_router.get("/plans/{plan_id}/evaluation.html")
def export_evaluation(
    plan_id: int,
    week_monday: Optional[date] = Query(None),
    only_produced: bool = Query(False),
    item_ids: Optional[str] = Query(None),
    white_label_name: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = _plan_or_404(db, plan_id)
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    if not ag.can(db, current_user, tenant, "export"):
        raise HTTPException(403, "Seu papel não permite exportar cadernos de avaliação deste cliente.")
    subj = _billing_subject(db, current_user, tenant)
    ctx = resolve_access(db, subj)
    if not resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff).evaluation_pdf_enabled:
        raise HTTPException(403, "A exportação para avaliação não está disponível no seu plano atual.")
    target_plan = _resolve_plan_with_items(db, plan)
    q = get_plan_production_queue(db, plan=target_plan, week_monday=week_monday)["queue"]
    if item_ids:
        wanted = {int(x.strip()) for x in item_ids.split(",") if x.strip().isdigit()}
        if wanted:
            q = [p for p in q if p.get("item_id") in wanted]
    if only_produced:
        q = [p for p in q if p.get("asset_id") or (p.get("stage_progress") or {}).get("script_ready")]
    html = exp.build_evaluation_html(
        client_name=tenant.name,
        pieces=q,
        white_label_name=_white_label(db, current_user, white_label_name, tenant),
    )
    return Response(content=html, media_type="text/html; charset=utf-8")


@exports_router.get("/plans/{plan_id}/monthly-report")
def export_monthly_report_json(
    plan_id: int,
    reference_month: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = _plan_or_404(db, plan_id)
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    if not ag.can(db, current_user, tenant, "export"):
        raise HTTPException(403, "Seu papel não permite exportar relatórios deste cliente.")
    subj = _billing_subject(db, current_user, tenant)
    ctx = resolve_access(db, subj)
    if not resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff).plan_pdf_enabled:
        raise HTTPException(403, "O relatório mensal executivo não está disponível no seu plano atual.")
    live = sync_live_plan_metrics_dashboard(db, tenant=tenant, current_user=current_user, plan=plan)
    items = _collect_items_in_plan_scope(db, plan)
    reqs = appr.list_pending_for_plan(db, plan.id)
    return exp.build_monthly_executive_report(
        plan=plan,
        client_name=tenant.name,
        items=items,
        approval_requests=reqs,
        live_dashboard=live,
        reference_month=reference_month,
    )


@exports_router.get("/plans/{plan_id}/monthly-report.html")
def export_monthly_report_html(
    plan_id: int,
    reference_month: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}$"),
    white_label_name: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = _plan_or_404(db, plan_id)
    tenant = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    if not ag.can(db, current_user, tenant, "export"):
        raise HTTPException(403, "Seu papel não permite exportar relatórios deste cliente.")
    subj = _billing_subject(db, current_user, tenant)
    ctx = resolve_access(db, subj)
    if not resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff).plan_pdf_enabled:
        raise HTTPException(403, "O relatório mensal executivo não está disponível no seu plano atual.")
    live = sync_live_plan_metrics_dashboard(db, tenant=tenant, current_user=current_user, plan=plan)
    items = _collect_items_in_plan_scope(db, plan)
    reqs = appr.list_pending_for_plan(db, plan.id)
    report = exp.build_monthly_executive_report(
        plan=plan,
        client_name=tenant.name,
        items=items,
        approval_requests=reqs,
        live_dashboard=live,
        reference_month=reference_month,
    )
    html = exp.build_monthly_report_html(
        report=report,
        white_label_name=_white_label(db, current_user, white_label_name, tenant),
    )
    return Response(content=html, media_type="text/html; charset=utf-8")


# ------------------------------- FASE 7 -------------------------------
class WorkspaceCreateIn(BaseModel):
    name: str = Field(..., min_length=2, max_length=180)
    niche: str = Field(default="Consultoria & Serviços", min_length=2, max_length=160)
    social_handle: str = Field(..., min_length=2, max_length=120)


class WorkspaceInstagramUpdateIn(BaseModel):
    social_handle: str = Field(..., min_length=2, max_length=120)


class InviteIn(BaseModel):
    email: str
    role: str


class InternalDecisionIn(BaseModel):
    decision: str
    notes: Optional[str] = None


class TemplateSaveIn(BaseModel):
    plan_id: int
    name: str = Field(..., min_length=2, max_length=200)


class TemplateApplyIn(BaseModel):
    tenant_id: int
    start_date: Optional[date] = None


@agency_router.get("/workspaces")
def agency_accessible_workspaces(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Lista todos os workspaces acessíveis ao usuário (próprios + convidados) e permissões do papel."""
    return ag.accessible_workspaces_summary(db, current_user)


@agency_router.post("/workspaces", status_code=201)
def agency_create_workspace(payload: WorkspaceCreateIn, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        t = ag.create_client_workspace(
            db,
            owner=current_user,
            name=payload.name,
            niche=payload.niche,
            social_handle=payload.social_handle,
        )
        return {
            "tenant_id": t.id,
            "name": t.name,
            "niche": t.niche,
            "social_handle": t.social_handle,
            "my_role": "owner",
        }
    except ag.AgencyAccessError as exc:
        raise HTTPException(403, str(exc))
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@agency_router.patch("/workspaces/{tenant_id}/instagram")
def agency_update_workspace_instagram(
    tenant_id: int,
    payload: WorkspaceInstagramUpdateIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Vincula ou atualiza o @instagram obrigatório de um cliente da carteira."""
    try:
        t = ag.update_client_instagram_handle(
            db,
            user=current_user,
            tenant_id=tenant_id,
            social_handle=payload.social_handle,
        )
        return {
            "tenant_id": t.id,
            "name": t.name,
            "social_handle": t.social_handle,
        }
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except ag.AgencyAccessError as exc:
        raise HTTPException(403, str(exc))
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@agency_router.get("/portfolio")
def agency_portfolio(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    return ag.portfolio_overview(db, current_user)


@agency_router.get("/approval-queue")
def agency_queue(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    q = ag.internal_approval_queue(db, current_user)
    return {"total": len(q), "queue": q}


@agency_router.post("/approval-queue/{item_id}/decide")
def agency_queue_decide(
    item_id: int,
    payload: InternalDecisionIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _agency_guard(db, current_user)
    try:
        return ag.decide_internal_approval(
            db,
            user=current_user,
            item_id=item_id,
            decision=payload.decision,
            notes=payload.notes,
        )
    except ag.AgencyAccessError as exc:
        raise HTTPException(403, str(exc))
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@agency_router.get("/clients/{tenant_id}/team")
def agency_team(tenant_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    t = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    return {
        "tenant_id": t.id,
        "client_name": t.name,
        "my_role": ag.role_for(db, current_user, t),
        "permissions": ag.permissions_for(db, current_user, t),
        "team": ag.list_team(db, t),
    }


@agency_router.post("/clients/{tenant_id}/team", status_code=201)
def agency_invite(tenant_id: int, payload: InviteIn, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    t = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    try:
        return ag.invite_member(db, tenant=t, inviter=current_user, email=payload.email, role=payload.role)
    except ag.AgencyAccessError as exc:
        raise HTTPException(403, str(exc))
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@agency_router.delete("/clients/{tenant_id}/team/{member_user_id}")
def agency_remove_member(
    tenant_id: int,
    member_user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _agency_guard(db, current_user)
    t = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    try:
        return ag.remove_member(db, tenant=t, actor=current_user, member_user_id=member_user_id)
    except ag.AgencyAccessError as exc:
        raise HTTPException(403, str(exc))
    except LookupError as exc:
        raise HTTPException(404, str(exc))
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@agency_router.get("/templates")
def agency_templates(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    return {"templates": ag.list_templates(db, current_user)}


@agency_router.post("/templates", status_code=201)
def agency_template_save(payload: TemplateSaveIn, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    plan = _plan_or_404(db, payload.plan_id)
    t = resolve_authorized_tenant(db, current_user, tenant_id=plan.tenant_id)
    if not ag.can(db, current_user, t, "plan"):
        raise HTTPException(403, "Seu papel não permite criar modelos de plano.")
    tpl = ag.save_plan_as_template(db, user=current_user, plan=plan, name=payload.name)
    return {"id": tpl.id, "name": tpl.name, "config": tpl.config}


@agency_router.delete("/templates/{template_id}")
def agency_template_delete(template_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    try:
        return ag.delete_template(db, user=current_user, template_id=template_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc))


@agency_router.post("/templates/{template_id}/apply", status_code=201)
def agency_template_apply(template_id: int, payload: TemplateApplyIn, current_user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    _agency_guard(db, current_user)
    from database.studio_v3_models import StudioPlanTemplate
    tpl = db.query(StudioPlanTemplate).filter(StudioPlanTemplate.id == template_id, StudioPlanTemplate.owner_user_id == current_user.id).first()
    if not tpl:
        raise HTTPException(404, "Modelo não encontrado.")
    t = resolve_authorized_tenant(db, current_user, tenant_id=payload.tenant_id)
    if not ag.can(db, current_user, t, "plan"):
        raise HTTPException(403, "Seu papel não permite criar planos neste cliente.")
    try:
        return generate_plan_suite(db, tenant=t, current_user=current_user, **ag.template_generate_kwargs(tpl, payload.start_date))
    except PrismaPrerequisiteError as exc:
        raise HTTPException(403, str(exc))
