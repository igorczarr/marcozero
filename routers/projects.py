"""
MARCO ZERO - Rotas da API de Projetos e Tarefas (Briefing §2, §5, §11.3, AC-03, AC-04, AC-05).
Sincronizado diretamente com a Central Orion, Trilha de 12 Meses e Linha do Tempo.
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.mission_models import ClientMission, ClientPlan, MissionEvent, Asset
from database.models import User, Tenant
from modules.billing.access import require_active_access
from modules.central import plan_engine as engine
from modules.studio.instagram_analytics import resolve_authorized_tenant

router = APIRouter(
    prefix="/api/projects",
    tags=["Projetos e Tarefas"],
    dependencies=[Depends(require_active_access)],
)


def _resolve_tenant(db: Session, current_user: User, tenant_id: Optional[int] = None) -> Tenant:
    try:
        return resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")


class TaskCreate(BaseModel):
    title: str
    why_it_matters: Optional[str] = None
    priority: str = "normal"  # low, normal, high, critical
    estimated_minutes: int = 20
    instructions: List[str] = []
    success_criteria: Optional[str] = None
    primary_metric: Optional[str] = None
    due_at: Optional[str] = None
    status: str = "ready"  # inbox, ready, in_progress, waiting, completed


class TaskUpdate(BaseModel):
    status: Optional[str] = None  # inbox, ready, in_progress, waiting, blocked, completed, skipped
    priority: Optional[str] = None
    checklist_state: Optional[List[Any]] = None
    completion_note: Optional[str] = None
    evidence_url: Optional[str] = None
    due_at: Optional[str] = None


@router.get("/tasks")
def list_tasks(
    view: str = Query("kanban", description="Visualização: kanban, list ou calendar"),
    status_filter: Optional[str] = Query(None),
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna as tarefas e missões sincronizadas do tenant no formato Kanban (5 colunas), Lista ou Calendário."""
    tenant = _resolve_tenant(db, current_user, tenant_id=tenant_id)

    # Garante que o plano inicial e a jornada estejam instanciados
    try:
        engine.generate_plan(db, tenant, current_user)
        engine.sync_journey(db, tenant, current_user)
    except Exception:
        pass

    query = db.query(ClientMission).filter(ClientMission.tenant_id == tenant.id)
    if status_filter:
        query = query.filter(ClientMission.status == status_filter)

    missions = query.order_by(ClientMission.sequence.asc(), ClientMission.id.asc()).all()

    formatted_tasks = []
    for m in missions:
        content = m.content or {}
        raw_status = (m.status or "READY").upper()

        # Mapeamento canônico das 5 colunas do Marco Zero (Briefing §2.1 & §5.3)
        if raw_status in ("DONE", "COMPLETED"):
            canonical_status = "completed"
        elif raw_status in ("CURRENT", "IN_PROGRESS"):
            canonical_status = "in_progress"
        elif raw_status in ("PLANNED", "READY"):
            canonical_status = "ready"
        elif raw_status in ("BLOCKED", "SNOOZED", "WAITING"):
            canonical_status = "waiting"
        elif raw_status in ("BACKLOG", "INBOX"):
            canonical_status = "inbox"
        else:
            canonical_status = "ready"

        week = m.week or 1
        month = (week - 1) // 4 + 1

        formatted_tasks.append({
            "id": m.id,
            "code": m.template_code,
            "area": m.area or "geral",
            "week": week,
            "month": month,
            "title": content.get("title") or f"Tarefa #{m.id}",
            "why_it_matters": m.why_it_matters or content.get("context_template") or content.get("context") or content.get("summary", ""),
            "summary": content.get("summary") or "",
            "status": canonical_status,
            "raw_status": m.status,
            "priority": m.priority or "normal",
            "estimated_minutes": content.get("estimated_minutes") or 20,
            "instructions": content.get("instructions") or [],
            "checklist_state": m.checklist_state or [],
            "resource": content.get("resource") or {},
            "success_criteria": content.get("completion_criteria") or content.get("completion") or "Critério de conclusão atendido.",
            "expected_result": content.get("expected_result") or "",
            "due_at": m.available_from.isoformat() if m.available_from else None,
            "completed_at": m.completed_at.isoformat() if m.completed_at else None,
            "evidence_url": m.evidence_url,
            "completion_note": m.completion_note,
            "opportunity_id": m.opportunity_id
        })

    if view == "kanban":
        columns = {
            "inbox": [t for t in formatted_tasks if t["status"] == "inbox"],
            "ready": [t for t in formatted_tasks if t["status"] == "ready"],
            "in_progress": [t for t in formatted_tasks if t["status"] == "in_progress"],
            "waiting": [t for t in formatted_tasks if t["status"] == "waiting"],
            "completed": [t for t in formatted_tasks if t["status"] == "completed"]
        }
        return {
            "view": "kanban",
            "total": len(formatted_tasks),
            "columns": columns
        }

    return {
        "view": view,
        "total": len(formatted_tasks),
        "tasks": formatted_tasks
    }


@router.post("/tasks")
def create_custom_task(
    payload: TaskCreate,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cria uma nova tarefa personalizada integrada ao plano do negócio."""
    tenant = _resolve_tenant(db, current_user, tenant_id=tenant_id)

    plan = db.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).first()
    if not plan:
        plan = ClientPlan(tenant_id=tenant.id, cycle=1)
        db.add(plan)
        db.flush()

    status_raw = payload.status.lower()
    if status_raw == "inbox":
        m_status = "BACKLOG"
    elif status_raw == "ready":
        m_status = "PLANNED"
    elif status_raw == "in_progress":
        m_status = "IN_PROGRESS"
    elif status_raw == "waiting":
        m_status = "BLOCKED"
    elif status_raw == "completed":
        m_status = "DONE"
    else:
        m_status = "PLANNED"

    mission = ClientMission(
        plan_id=plan.id,
        tenant_id=tenant.id,
        template_code="custom_user_task",
        area="geral",
        week=1,
        sequence=500,
        status=m_status,
        priority=payload.priority,
        why_it_matters=payload.why_it_matters or "Ação de avanço estratégico e operacional.",
        content={
            "title": payload.title,
            "summary": payload.why_it_matters or "",
            "context_template": payload.why_it_matters or "",
            "instructions": payload.instructions or ["Executar a ação planejada.", "Registrar o resultado."],
            "completion_criteria": payload.success_criteria or "Critério de conclusão atendido.",
            "estimated_minutes": payload.estimated_minutes
        }
    )
    db.add(mission)
    db.commit()
    db.refresh(mission)

    return {"success": True, "task_id": mission.id, "title": payload.title}


@router.patch("/tasks/{task_id}")
def update_task(
    task_id: int,
    payload: TaskUpdate,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza o estado, checklist ou propriedades da tarefa no Kanban."""
    tenant = _resolve_tenant(db, current_user, tenant_id=tenant_id)

    mission = db.query(ClientMission).filter(
        ClientMission.id == task_id,
        ClientMission.tenant_id == tenant.id
    ).first()

    if not mission:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")

    if payload.status:
        target_status = payload.status.lower()
        if target_status in ("completed", "done"):
            try:
                engine.complete_mission(
                    db,
                    mission,
                    note=payload.completion_note or "Concluído via Kanban.",
                    evidence_url=payload.evidence_url or "",
                    create_asset=True
                )
            except Exception:
                mission.status = "DONE"
                mission.completed_at = datetime.now(timezone.utc)
                if payload.completion_note:
                    mission.completion_note = payload.completion_note
                if payload.evidence_url:
                    mission.evidence_url = payload.evidence_url
        elif target_status in ("in_progress", "current"):
            mission.status = "IN_PROGRESS"
            if not mission.started_at:
                mission.started_at = datetime.now(timezone.utc)
        elif target_status in ("ready", "planned"):
            mission.status = "PLANNED"
        elif target_status in ("waiting", "blocked", "snoozed"):
            mission.status = "BLOCKED"
        elif target_status in ("inbox", "backlog"):
            mission.status = "BACKLOG"
        else:
            mission.status = target_status.upper()

        ev = MissionEvent(
            mission_id=mission.id,
            tenant_id=tenant.id,
            event_type=f"status_changed_to_{payload.status}",
            payload={"new_status": payload.status}
        )
        db.add(ev)

    if payload.priority:
        mission.priority = payload.priority

    if payload.checklist_state is not None:
        mission.checklist_state = payload.checklist_state

    db.commit()
    return {"success": True, "task_id": mission.id, "status": payload.status or mission.status}


@router.post("/tasks/{task_id}/complete")
def complete_task(
    task_id: int,
    completion_note: Optional[str] = None,
    evidence_url: Optional[str] = None,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Conclui a tarefa gerando o ativo perene correspondente e avançando o plano (Briefing §5.2, AC-03)."""
    tenant = _resolve_tenant(db, current_user, tenant_id=tenant_id)

    mission = db.query(ClientMission).filter(
        ClientMission.id == task_id,
        ClientMission.tenant_id == tenant.id
    ).first()

    if not mission:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")

    note_text = completion_note or "Concluído com verificação no Kanban."
    try:
        engine.complete_mission(
            db,
            mission,
            note=note_text,
            evidence_url=evidence_url or "",
            create_asset=True
        )
    except Exception:
        mission.status = "DONE"
        mission.completed_at = datetime.now(timezone.utc)
        mission.completion_note = note_text
        if evidence_url:
            mission.evidence_url = evidence_url
        db.commit()

    return {"success": True, "message": "Tarefa concluída com sucesso!", "task_id": mission.id}
