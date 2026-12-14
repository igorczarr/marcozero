"""
CENTRAL ORION - Rotas do cliente (Fases 3, 5 e 6).

Tudo aqui opera sobre o tenant do usuario logado. Um cliente nunca acessa
missoes ou ativos de outro tenant.
"""
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func

from api.dependencies import get_current_user, get_db
from database.mission_models import Asset, ClientMission, SupportRequest
from database.models import (
    Tenant, User, LinkpageEvent, DirectMessage, Hypothesis,
    SelfReportedMetric, PracticalResource
)
from modules.central import plan_engine as engine
from modules.central import map_engine
from modules.central import practical_library
from modules.billing.access import require_active_access
from modules.studio.instagram_analytics import resolve_authorized_tenant

router = APIRouter(prefix="/api/central", tags=["Central Orion"], dependencies=[Depends(require_active_access)])


class CompleteBody(BaseModel):
    note: Optional[str] = ""
    evidence_url: Optional[str] = ""
    evidence_data: Optional[Dict[str, Any]] = None
    create_asset: bool = True
    asset_title: Optional[str] = None
    asset_content: Optional[str] = None


class BlockBody(BaseModel):
    code: str
    note: Optional[str] = ""


class DismissBody(BaseModel):
    reason: str


class SnoozeBody(BaseModel):
    days: int = 1


class HelpBody(BaseModel):
    message: Optional[str] = None


class ChecklistBody(BaseModel):
    checklist: List[Any]


class AssetUpdateBody(BaseModel):
    title: Optional[str] = None
    content: str


class SupportCreateBody(BaseModel):
    message: str
    category: Optional[str] = "general"
    mission_id: Optional[int] = None


class SelfReportedMetricCreate(BaseModel):
    metric_type: str = "lead"  # 'lead', 'sale', 'conversation'
    quantity: int = 1
    revenue: float = 0.0
    notes: Optional[str] = ""
    channel: str = "whatsapp"
    reported_at: Optional[str] = None


class HypothesisCreate(BaseModel):
    title: str
    applied_change: str
    observation_window_days: int = 7
    mission_id: Optional[int] = None


class HypothesisUpdate(BaseModel):
    status: Optional[str] = None  # observing, analyzed, archived
    client_reading: Optional[str] = None
    decision: Optional[str] = None  # keep, revert, iterate


class DirectMessageCreate(BaseModel):
    content: str
    context_meta: Optional[Dict[str, Any]] = None
    sender_type: Optional[str] = None


def _tenant(db: Session, user: User, tenant_id: Optional[int] = None) -> Tenant:
    try:
        return resolve_authorized_tenant(db, user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")


def _mission(db: Session, tenant: Tenant, mission_id: int) -> ClientMission:
    mission = db.query(ClientMission).filter(
        ClientMission.id == mission_id, ClientMission.tenant_id == tenant.id).first()
    if not mission:
        raise HTTPException(status_code=404, detail="Missão não encontrada.")
    return mission


def _guard(action):
    try:
        return action()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/today")
def today(
    tenant_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """A tela inicial Hoje v2: a prioridade atual, a semana, o progresso e o estado da interface."""
    return engine.today_view(db, _tenant(db, user, tenant_id=tenant_id), user)


@router.get("/journey")
def journey(
    tenant_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Trilha perene de 12 meses: fases, missoes de cada fase, progresso e proxima acao."""
    return engine.journey_view(db, _tenant(db, user, tenant_id=tenant_id), user)


@router.get("/plan")
def plan(
    tenant_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return engine.plan_view(db, _tenant(db, user, tenant_id=tenant_id), user)


@router.post("/plan/generate")
def generate(force: bool = False, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Gera o plano (idempotente). Refazer o plano exige perfil de administrador."""
    if force and user.role != "admin":
        raise HTTPException(status_code=403, detail="Apenas a equipe pode refazer o plano.")
    tenant = _tenant(db, user)
    engine.generate_plan(db, tenant, user, force=force)
    return engine.today_view(db, tenant, user)


@router.get("/missions/{mission_id}")
def mission_detail(mission_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return engine.mission_dict(_mission(db, _tenant(db, user), mission_id), full=True)


@router.post("/missions/{mission_id}/start")
def start(mission_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Acao 1: 'Entendi e vou executar' (Spec §6.2)."""
    mission = _mission(db, _tenant(db, user), mission_id)
    return engine.mission_dict(_guard(lambda: engine.start_mission(db, mission)), full=True)


@router.patch("/missions/{mission_id}/checklist")
def update_checklist(mission_id: int, body: ChecklistBody, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    """Salva o progresso dos passos interativos da missao."""
    mission = _mission(db, _tenant(db, user), mission_id)
    return engine.mission_dict(
        _guard(lambda: engine.update_checklist(db, mission, body.checklist)), full=True
    )


@router.post("/missions/{mission_id}/complete")
def complete(mission_id: int, body: CompleteBody, db: Session = Depends(get_db),
             user: User = Depends(get_current_user)):
    """Conclui a missao com evidencia, cria Asset duravel e avalia ativacao da conta."""
    tenant = _tenant(db, user)
    mission = _mission(db, tenant, mission_id)
    _guard(lambda: engine.complete_mission(
        db,
        mission,
        note=body.note or "",
        evidence_url=body.evidence_url or "",
        evidence_data=body.evidence_data,
        create_asset=body.create_asset,
        asset_title=body.asset_title,
        asset_content=body.asset_content,
    ))
    return engine.today_view(db, tenant, user)


@router.post("/missions/{mission_id}/help")
def help_(mission_id: int, body: Optional[HelpBody] = None, db: Session = Depends(get_db),
          user: User = Depends(get_current_user)):
    """Acao 2: 'Preciso de ajuda' (Spec §6.2). Abre ajuda contextual e cria SupportRequest se solicitado."""
    tenant = _tenant(db, user)
    mission = _mission(db, tenant, mission_id)
    msg = body.message if body else None
    return engine.request_help(db, mission, message=msg, user=user)


@router.post("/missions/{mission_id}/block")
def block(mission_id: int, body: BlockBody, db: Session = Depends(get_db),
          user: User = Depends(get_current_user)):
    tenant = _tenant(db, user)
    mission = _mission(db, tenant, mission_id)
    _guard(lambda: engine.block_mission(db, mission, body.code, body.note or ""))
    return engine.today_view(db, tenant, user)


@router.post("/missions/{mission_id}/not-applicable")
def not_applicable(mission_id: int, body: DismissBody, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    """Acao 3: 'Nao se aplica ao meu negocio' (Spec §6.2, AC-06). Pede motivo e recalcula o plano."""
    tenant = _tenant(db, user)
    mission = _mission(db, tenant, mission_id)
    _guard(lambda: engine.dismiss_mission(db, mission, body.reason))
    return engine.today_view(db, tenant, user)


@router.post("/missions/{mission_id}/snooze")
def snooze(mission_id: int, body: SnoozeBody, db: Session = Depends(get_db),
           user: User = Depends(get_current_user)):
    tenant = _tenant(db, user)
    mission = _mission(db, tenant, mission_id)
    _guard(lambda: engine.snooze_mission(db, mission, body.days))
    return engine.today_view(db, tenant, user)


@router.post("/missions/{mission_id}/reopen")
def reopen(mission_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    tenant = _tenant(db, user)
    mission = _mission(db, tenant, mission_id)
    _guard(lambda: engine.reopen_mission(db, mission))
    return engine.today_view(db, tenant, user)


@router.get("/blockers")
def blocker_options():
    """Opcoes exibidas quando o cliente diz que travou."""
    return [{"code": k, "label": v} for k, v in engine.BLOCKER_CODES.items()]


class IntensityBody(BaseModel):
    route: str  # "essencial" | "regular" | "intensiva"


@router.post("/journey/intensity")
def set_intensity_route(body: IntensityBody, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Define a rota de intensidade do cliente: essencial, regular ou intensiva."""
    valid = ("essencial", "regular", "intensiva")
    if body.route not in valid:
        raise HTTPException(status_code=400, detail=f"Rota deve ser: {', '.join(valid)}")
    tenant = _tenant(db, user)
    plan = db.query(engine.ClientPlan).filter(engine.ClientPlan.tenant_id == tenant.id).first()
    if not plan:
        plan = engine.generate_plan(db, tenant, user)
    signals = dict(plan.signals or {})
    signals["intensity_route"] = body.route
    plan.signals = signals
    db.commit()
    return {"intensity_route": body.route}


class WeeklyReviewBody(BaseModel):
    week: int
    what_worked: str = ""
    what_didnt: str = ""
    decision: str = ""
    next_intention: str = ""


@router.post("/journey/weekly-review")
def save_weekly_review(body: WeeklyReviewBody, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Salva a reflexão semanal do ciclo MARCO."""
    tenant = _tenant(db, user)
    plan = db.query(engine.ClientPlan).filter(engine.ClientPlan.tenant_id == tenant.id).first()
    if not plan:
        plan = engine.generate_plan(db, tenant, user)
    signals = dict(plan.signals or {})
    reviews = dict(signals.get("weekly_reviews") or {})
    reviews[str(body.week)] = {
        "what_worked": body.what_worked,
        "what_didnt": body.what_didnt,
        "decision": body.decision,
        "next_intention": body.next_intention,
        "saved_at": engine._now().isoformat(),
    }
    signals["weekly_reviews"] = reviews
    plan.signals = signals
    db.commit()
    return {"week": body.week, "saved": True, "review": reviews[str(body.week)]}


@router.get("/blocker-responses")
def blocker_response_options():
    """Retorna as respostas adaptativas COM-B para cada tipo de bloqueio."""
    return {
        "codes": [
            {
                "code": k,
                "label": v,
                "response": engine.BLOCKER_RESPONSES.get(k, {}).get("response"),
                "action": engine.BLOCKER_RESPONSES.get(k, {}).get("action"),
            }
            for k, v in engine.BLOCKER_CODES.items()
        ],
    }


# --------------------------------------------------------------------------- Ativos (Spec §7, §12.1)
@router.get("/assets")
def list_assets(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Lista todos os ativos duraveis gerados pelas missoes do tenant."""
    tenant = _tenant(db, user)
    assets = db.query(Asset).filter(
        Asset.tenant_id == tenant.id, Asset.is_active.is_(True)
    ).order_by(Asset.created_at.desc()).all()
    return [
        {
            "id": a.id,
            "mission_id": a.mission_id,
            "asset_type": a.asset_type,
            "title": a.title,
            "content": a.content,
            "version": a.version,
            "metadata_json": a.metadata_json,
            "created_at": a.created_at.isoformat(),
            "updated_at": a.updated_at.isoformat(),
        }
        for a in assets
    ]


@router.get("/assets/{asset_id}")
def get_asset(asset_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    tenant = _tenant(db, user)
    asset = db.query(Asset).filter(
        Asset.id == asset_id, Asset.tenant_id == tenant.id, Asset.is_active.is_(True)
    ).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Ativo não encontrado.")
    return {
        "id": asset.id,
        "mission_id": asset.mission_id,
        "asset_type": asset.asset_type,
        "title": asset.title,
        "content": asset.content,
        "version": asset.version,
        "metadata_json": asset.metadata_json,
        "created_at": asset.created_at.isoformat(),
        "updated_at": asset.updated_at.isoformat(),
    }


@router.put("/assets/{asset_id}")
def update_asset(asset_id: int, body: AssetUpdateBody, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    """Permite editar e aprimorar um ativo existente (Spec: reabrivel e editavel)."""
    tenant = _tenant(db, user)
    asset = db.query(Asset).filter(
        Asset.id == asset_id, Asset.tenant_id == tenant.id, Asset.is_active.is_(True)
    ).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Ativo não encontrado.")
    if body.title:
        asset.title = body.title.strip()
    asset.content = body.content.strip()
    asset.version = (asset.version or 1) + 1
    asset.updated_at = engine._now()
    db.commit()
    return {
        "id": asset.id,
        "title": asset.title,
        "content": asset.content,
        "version": asset.version,
        "updated_at": asset.updated_at.isoformat(),
    }


# --------------------------------------------------------------------------- Suporte Contextual (Spec §6.2)
@router.get("/support")
def list_support_requests(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Lista chamados de suporte e duvidas contextuais deste tenant."""
    tenant = _tenant(db, user)
    requests = db.query(SupportRequest).filter(
        SupportRequest.tenant_id == tenant.id
    ).order_by(SupportRequest.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "mission_id": r.mission_id,
            "category": r.category,
            "status": r.status,
            "message": r.message,
            "context_snapshot": r.context_snapshot,
            "resolution_note": r.resolution_note,
            "created_at": r.created_at.isoformat(),
            "resolved_at": r.resolved_at.isoformat() if r.resolved_at else None,
        }
        for r in requests
    ]


@router.post("/support")
def create_support_request(body: SupportCreateBody, db: Session = Depends(get_db),
                           user: User = Depends(get_current_user)):
    """Cria um chamado direto com a equipe."""
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Mensagem não pode ser vazia.")
    tenant = _tenant(db, user)
    snapshot = {
        "user_email": user.email,
        "project_name": tenant.name,
        "niche": tenant.niche,
    }
    if body.mission_id:
        mission = db.query(ClientMission).filter(
            ClientMission.id == body.mission_id, ClientMission.tenant_id == tenant.id
        ).first()
        if mission:
            snapshot["mission_code"] = mission.template_code
            snapshot["mission_title"] = (mission.content or {}).get("title")

    ticket = SupportRequest(
        tenant_id=tenant.id,
        user_id=user.id,
        mission_id=body.mission_id,
        category=body.category or "general",
        status="open",
        message=body.message.strip(),
        context_snapshot=snapshot,
    )
    db.add(ticket)
    db.commit()
    return {
        "id": ticket.id,
        "status": ticket.status,
        "message": ticket.message,
        "created_at": ticket.created_at.isoformat(),
    }


# --------------------------------------------------------------------------- Mapa Estratégico (Fase 5 - Spec §5.2, §8, AC-09, D4)
@router.get("/map")
def get_strategic_map(
    tenant_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Retorna a visão do Mapa Estratégico em 5 pilares com governança de Drip-Feed."""
    tenant = _tenant(db, user, tenant_id=tenant_id)
    return map_engine.build_map_view(db, tenant)


@router.post("/map/review/{pillar_slug}")
def review_map_pillar(
    pillar_slug: str,
    tenant_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Marca o pilar como revisado pelo cliente (Spec §8)."""
    tenant = _tenant(db, user, tenant_id=tenant_id)
    valid_slugs = ["persona", "branding", "mercado", "copywriting", "editorial"]
    if pillar_slug not in valid_slugs:
        raise HTTPException(status_code=400, detail="Pilar inválido.")
    return map_engine.mark_pillar_reviewed(db, tenant, pillar_slug)


@router.get("/map/export-pdf")
def export_map_pdf(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Retorna os dados formatados para exportação do Dossiê do Mapa Estratégico."""
    tenant = _tenant(db, user)
    map_view = map_engine.build_map_view(db, tenant)
    return {
        "status": "ready",
        "tenant_id": tenant.id,
        "project_name": tenant.name,
        "title": f"Dossiê Estratégico Orion - {tenant.name}",
        "summary": map_view["summary"],
        "pillars": map_view["pillars"]
    }


# --------------------------------------------------------------------------- Medição e Resultados (Fase 6 - Spec §11, AC-09, AC-10)
@router.get("/metrics")
def get_metrics_dashboard(
    days: int = 30,
    debug: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """
    Retorna medição honesta e auditável de acessos, cliques e contatos (Spec §11, AC-09, AC-10).
    Aplica janela temporal, separa eventos reais de bots/testes e nunca confunde clique com conversão.
    """
    tenant = _tenant(db, user)
    now = datetime.now(timezone.utc)
    start_date = now - timedelta(days=days) if days > 0 else datetime(2020, 1, 1, tzinfo=timezone.utc)

    # Consulta base para eventos reais
    base_events_q = db.query(LinkpageEvent).filter(
        LinkpageEvent.tenant_id == tenant.id,
        LinkpageEvent.is_bot == False,
        LinkpageEvent.is_test == False,
        LinkpageEvent.created_at >= start_date
    )

    visits = base_events_q.filter(LinkpageEvent.event_type == "page_view").count()
    cta_clicks = base_events_q.filter(LinkpageEvent.event_type == "cta_click").count()
    whatsapp_clicks = base_events_q.filter(LinkpageEvent.event_type == "whatsapp_click").count()
    other_clicks = base_events_q.filter(
        LinkpageEvent.event_type.in_(["external_destination_click", "form_submit"])
    ).count()
    total_clicks = cta_clicks + whatsapp_clicks + other_clicks

    ctr = round((total_clicks / visits) * 100, 2) if visits > 0 else 0.0

    # Métricas auto-reportadas pelo cliente
    self_reported_q = db.query(SelfReportedMetric).filter(
        SelfReportedMetric.tenant_id == tenant.id,
        SelfReportedMetric.reported_at >= start_date
    )
    leads_count = sum(m.quantity for m in self_reported_q.filter(SelfReportedMetric.metric_type == "lead").all())
    sales_count = sum(m.quantity for m in self_reported_q.filter(SelfReportedMetric.metric_type == "sale").all())
    sales_revenue = sum(m.revenue for m in self_reported_q.filter(SelfReportedMetric.metric_type == "sale").all())

    # Dados de QA / Debug (AC-09)
    test_events_count = 0
    recent_test_events = []
    if debug:
        test_q = db.query(LinkpageEvent).filter(
            LinkpageEvent.tenant_id == tenant.id,
            LinkpageEvent.is_test == True,
            LinkpageEvent.created_at >= start_date
        ).order_by(LinkpageEvent.id.desc())
        test_events_count = test_q.count()
        recent_test_events = [
            {
                "id": ev.id,
                "event_type": ev.event_type,
                "user_agent": ev.user_agent,
                "ip_hash": ev.ip_hash,
                "created_at": ev.created_at.isoformat() if ev.created_at else None
            }
            for ev in test_q.limit(10).all()
        ]

    # Hipótese ativa mais recente
    active_hyp = db.query(Hypothesis).filter(
        Hypothesis.tenant_id == tenant.id,
        Hypothesis.status == "observing"
    ).order_by(Hypothesis.id.desc()).first()

    return {
        "period_days": days,
        "date_range": {
            "start": start_date.isoformat(),
            "end": now.isoformat()
        },
        "page_slug": tenant.published_page_slug or "",
        "page_status": tenant.page_status or "draft",
        "has_sufficient_volume": visits >= 30,
        "summary": {
            "page_views": visits,
            "cta_clicks": cta_clicks,
            "whatsapp_clicks": whatsapp_clicks,
            "other_clicks": other_clicks,
            "total_clicks": total_clicks,
            "ctr_percent": ctr,
            "self_reported_leads": leads_count,
            "self_reported_sales": sales_count,
            "self_reported_revenue": round(sales_revenue, 2)
        },
        "active_hypothesis": {
            "id": active_hyp.id,
            "title": active_hyp.title,
            "applied_change": active_hyp.applied_change,
            "observation_window_days": active_hyp.observation_window_days,
            "started_at": active_hyp.started_at.isoformat() if active_hyp.started_at else None,
            "status": active_hyp.status
        } if active_hyp else None,
        "debug": {
            "enabled": debug,
            "test_events_count": test_events_count,
            "recent_test_events": recent_test_events
        } if debug else None,
        "honest_notice": "Medição baseada em sinais reais observados. Cliques representam intenção de contato, não faturamento garantido."
    }


@router.post("/metrics/record")
def record_metric(
    payload: SelfReportedMetricCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Registra manualmente e honestamente contatos ou vendas informados pelo cliente (Spec §11)."""
    tenant = _tenant(db, user)
    rep_at = datetime.fromisoformat(payload.reported_at) if payload.reported_at else datetime.now(timezone.utc)
    rec = SelfReportedMetric(
        tenant_id=tenant.id,
        metric_type=payload.metric_type,
        quantity=max(1, payload.quantity),
        revenue=payload.revenue,
        notes=payload.notes,
        channel=payload.channel,
        reported_at=rep_at
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {
        "id": rec.id,
        "metric_type": rec.metric_type,
        "quantity": rec.quantity,
        "revenue": rec.revenue,
        "channel": rec.channel,
        "reported_at": rec.reported_at.isoformat()
    }


@router.get("/metrics/self-reported")
def list_self_reported(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    tenant = _tenant(db, user)
    records = db.query(SelfReportedMetric).filter(
        SelfReportedMetric.tenant_id == tenant.id
    ).order_by(SelfReportedMetric.reported_at.desc()).all()
    return [
        {
            "id": r.id,
            "metric_type": r.metric_type,
            "quantity": r.quantity,
            "revenue": r.revenue,
            "channel": r.channel,
            "notes": r.notes,
            "reported_at": r.reported_at.isoformat() if r.reported_at else None
        }
        for r in records
    ]


@router.post("/metrics/hypothesis")
def create_hypothesis(
    payload: HypothesisCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Cria uma hipótese de melhoria com captura de baseline e janela de observação (Spec §11)."""
    tenant = _tenant(db, user)
    now = datetime.now(timezone.utc)
    start_7d = now - timedelta(days=7)
    base_q = db.query(LinkpageEvent).filter(
        LinkpageEvent.tenant_id == tenant.id,
        LinkpageEvent.is_bot == False,
        LinkpageEvent.is_test == False,
        LinkpageEvent.created_at >= start_7d
    )
    v7 = base_q.filter(LinkpageEvent.event_type == "page_view").count()
    w7 = base_q.filter(LinkpageEvent.event_type == "whatsapp_click").count()

    hyp = Hypothesis(
        tenant_id=tenant.id,
        mission_id=payload.mission_id,
        title=payload.title.strip(),
        applied_change=payload.applied_change.strip(),
        observation_window_days=payload.observation_window_days,
        baseline_metrics={
            "7d_visits": v7,
            "7d_whatsapp_clicks": w7,
            "captured_at": now.isoformat()
        },
        status="observing",
        started_at=now,
        ends_at=now + timedelta(days=payload.observation_window_days)
    )
    db.add(hyp)
    db.commit()
    db.refresh(hyp)
    return {
        "id": hyp.id,
        "title": hyp.title,
        "status": hyp.status,
        "observation_window_days": hyp.observation_window_days,
        "baseline_metrics": hyp.baseline_metrics,
        "ends_at": hyp.ends_at.isoformat() if hyp.ends_at else None
    }


@router.put("/metrics/hypothesis/{hypothesis_id}")
def update_hypothesis(
    hypothesis_id: int,
    payload: HypothesisUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Atualiza o status, leitura ou decisão de uma hipótese de melhoria."""
    tenant = _tenant(db, user)
    hyp = db.query(Hypothesis).filter(
        Hypothesis.id == hypothesis_id,
        Hypothesis.tenant_id == tenant.id
    ).first()
    if not hyp:
        raise HTTPException(status_code=404, detail="Hipótese não encontrada.")

    if payload.status:
        hyp.status = payload.status
    if payload.client_reading is not None:
        hyp.client_reading = payload.client_reading
    if payload.decision:
        hyp.decision = payload.decision
    hyp.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(hyp)
    return {
        "id": hyp.id,
        "title": hyp.title,
        "status": hyp.status,
        "client_reading": hyp.client_reading,
        "decision": hyp.decision
    }


@router.get("/metrics/hypotheses")
def list_hypotheses(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    tenant = _tenant(db, user)
    items = db.query(Hypothesis).filter(
        Hypothesis.tenant_id == tenant.id
    ).order_by(Hypothesis.id.desc()).all()
    return [
        {
            "id": h.id,
            "mission_id": h.mission_id,
            "title": h.title,
            "status": h.status,
            "baseline_metrics": h.baseline_metrics,
            "applied_change": h.applied_change,
            "observation_window_days": h.observation_window_days,
            "started_at": h.started_at.isoformat() if h.started_at else None,
            "ends_at": h.ends_at.isoformat() if h.ends_at else None,
            "client_reading": h.client_reading,
            "decision": h.decision
        }
        for h in items
    ]


# --------------------------------------------------------------------------- Biblioteca de Recursos Práticos (Fase 6 - Spec §5.5, §9)
@router.get("/resources")
def list_resources(
    pillar: Optional[str] = None,
    resource_type: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Lista modelos, swipe files, templates e scripts práticos para o negócio (Spec §5.5, §9)."""
    return practical_library.get_practical_resources(db, pillar, resource_type, search)


@router.get("/resources/{code_or_id}")
def get_resource(
    code_or_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Consulta um recurso prático específico por código ou ID."""
    if code_or_id.isdigit():
        res = db.query(PracticalResource).filter(PracticalResource.id == int(code_or_id)).first()
    else:
        res = db.query(PracticalResource).filter(PracticalResource.code == code_or_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Recurso prático não encontrado.")
    return {
        "id": res.id,
        "code": res.code,
        "title": res.title,
        "pillar": res.pillar,
        "resource_type": res.resource_type,
        "summary": res.summary,
        "content": res.content,
        "recommended_mission_code": res.recommended_mission_code
    }


# --------------------------------------------------------------------------- Comunicação Direta & Ajuda Contextual (Fase 6 - Spec §11, AC-11, D6)
@router.get("/messages")
def get_messages(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Retorna o histórico da thread de comunicação direta com a equipe Vrtice."""
    tenant = _tenant(db, user)
    msgs = db.query(DirectMessage).filter(
        DirectMessage.tenant_id == tenant.id
    ).order_by(DirectMessage.created_at.asc()).all()
    return [
        {
            "id": m.id,
            "sender_id": m.sender_id,
            "sender_name": "Você" if m.sender_type == "client" else "Equipe Vrtice",
            "sender_type": m.sender_type,
            "content": m.content,
            "context_meta": m.context_meta,
            "created_at": m.created_at.isoformat() if m.created_at else None,
            "is_read": m.is_read
        }
        for m in msgs
    ]


@router.post("/messages")
def send_message(
    payload: DirectMessageCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Envia mensagem direta entre o cliente e a equipe estratégica da Vrtice com contexto opcional."""
    tenant = _tenant(db, user)
    clean_text = payload.content.strip()
    if not clean_text:
        raise HTTPException(status_code=400, detail="A mensagem não pode ser vazia.")

    role = (getattr(user, "role", None) or "").lower()
    is_team = role in ("admin", "gestor", "colaborador", "superadmin")
    stype = "team" if (is_team and payload.sender_type == "team") else "client"

    msg = DirectMessage(
        tenant_id=tenant.id,
        sender_id=user.id,
        sender_type=stype,
        content=clean_text,
        context_meta=payload.context_meta or {},
        is_read=False
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {
        "id": msg.id,
        "sender_type": msg.sender_type,
        "sender_name": "Você" if msg.sender_type == "client" else "Equipe Vrtice",
        "content": msg.content,
        "context_meta": msg.context_meta,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
        "acknowledgement": "Mensagem recebida pela Equipe Vrtice."
    }


@router.get("/support-requests")
def list_support_requests(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Lista todos os tickets de suporte e ajuda contextual nascidos das missões ou revisões."""
    tenant = _tenant(db, user)
    tickets = db.query(SupportRequest).filter(
        SupportRequest.tenant_id == tenant.id
    ).order_by(SupportRequest.id.desc()).all()
    return [
        {
            "id": t.id,
            "category": t.category,
            "status": t.status,
            "message": t.message,
            "context_snapshot": t.context_snapshot,
            "resolution_note": t.resolution_note,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "resolved_at": t.resolved_at.isoformat() if t.resolved_at else None
        }
        for t in tickets
    ]


