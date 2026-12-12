"""MARCO ZERO — API REST do Agente Copywriter Dedicado por Cliente (Fase 3)."""
from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.connection import engine, get_db
from database.copywriter_models import (
    CopywriterFeedback,
    CopywriterMessage,
    CopywriterThread,
    ensure_copywriter_schema,
)
from database.models import Tenant, User
from database.marco_zero_models import ContentAsset
from database.studio_v3_models import StudioPlanItem
from modules.billing.access import require_active_access
from modules.copywriter_agent.agent_service import CopywriterAgentService
from modules.copywriter_agent.context_assembler import assemble_client_context
from modules.copywriter_agent.olavo_studio_service import (
    detect_formula_divergence,
    refine_piece_with_olavo,
)
from modules.prisma_engine.xray_validators import is_regulated_niche
from modules.studio.instagram_analytics import resolve_authorized_tenant
from routers.auth import get_current_user

router = APIRouter(
    prefix="/api/copywriter",
    tags=["Copywriter Agent"],
    dependencies=[Depends(require_active_access)],
)


def _authorize(db: Session, current_user: User, tenant_id: int) -> Tenant:
    ensure_copywriter_schema(engine)
    try:
        return resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def _get_thread_for_tenant(db: Session, tenant_id: int, thread_id: int) -> CopywriterThread:
    thread = (
        db.query(CopywriterThread)
        .filter(CopywriterThread.id == thread_id, CopywriterThread.tenant_id == tenant_id)
        .first()
    )
    if not thread:
        raise HTTPException(status_code=404, detail="Conversa não encontrada para este cliente.")
    return thread


def _get_message_for_tenant(db: Session, tenant_id: int, message_id: int) -> CopywriterMessage:
    msg = (
        db.query(CopywriterMessage)
        .join(CopywriterThread, CopywriterThread.id == CopywriterMessage.thread_id)
        .filter(CopywriterMessage.id == message_id, CopywriterThread.tenant_id == tenant_id)
        .first()
    )
    if not msg:
        raise HTTPException(status_code=404, detail="Mensagem não encontrada para este cliente.")
    return msg


def _serialize_thread(thread: CopywriterThread, message_count: int = 0, preview: str = "") -> Dict[str, Any]:
    return {
        "id": thread.id,
        "tenant_id": thread.tenant_id,
        "title": thread.title,
        "format_focus": thread.format_focus,
        "campaign_goal": thread.campaign_goal or "",
        "context_snapshot_hash": thread.context_snapshot_hash or "",
        "message_count": message_count,
        "preview": preview,
        "created_at": thread.created_at.isoformat() if thread.created_at else None,
        "updated_at": thread.updated_at.isoformat() if thread.updated_at else None,
    }


def _serialize_message(msg: CopywriterMessage, latest_verdict: Optional[str] = None) -> Dict[str, Any]:
    return {
        "id": msg.id,
        "thread_id": msg.thread_id,
        "role": msg.role,
        "content": msg.content,
        "format_requested": msg.format_requested or "reels",
        "structured_piece": msg.structured_piece_json or {},
        "cited_evidence_ids": msg.cited_evidence_ids or [],
        "swipe_refs": msg.swipe_refs_json or [],
        "guardrail_report": msg.guardrail_report_json or {},
        "saved_content_asset_id": msg.saved_content_asset_id,
        "saved_plan_item_id": msg.saved_plan_item_id,
        "feedback_verdict": latest_verdict,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
    }


class ThreadCreateIn(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    format_focus: str = Field(default="reels", max_length=40)
    campaign_goal: Optional[str] = Field(default=None, max_length=255)


class MessageSendIn(BaseModel):
    content: str = Field(..., min_length=2, max_length=6000)
    format_override: Optional[str] = Field(default=None, max_length=40)


class FeedbackIn(BaseModel):
    verdict: str = Field(..., pattern="^(approved|edited|rejected)$")
    user_diff_notes: str = Field(default="", max_length=3000)
    edited_copy: str = Field(default="", max_length=12000)


class SaveCalendarIn(BaseModel):
    scheduled_date: Optional[date] = None
    channel: Optional[str] = Field(default=None, max_length=40)
    title: Optional[str] = Field(default=None, max_length=250)


class StudioRefineIn(BaseModel):
    instruction: str = Field(..., min_length=2, max_length=2000)
    current_blocks: List[Dict[str, Any]] = Field(default_factory=list)
    current_hook: str = Field(default="", max_length=600)
    current_caption_body: str = Field(default="", max_length=6000)
    current_cta: str = Field(default="", max_length=500)


class StudioDivergenceIn(BaseModel):
    edited_blocks: List[Dict[str, Any]] = Field(default_factory=list)
    edited_hook: str = Field(default="", max_length=600)
    edited_caption_body: str = Field(default="", max_length=6000)
    edited_cta: str = Field(default="", max_length=500)


@router.get("/{tenant_id}/context-summary")
def get_copywriter_context_summary(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    return assemble_client_context(db, tenant, user=current_user)["context_summary"]


@router.get("/{tenant_id}/threads")
def list_copywriter_threads(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    threads = (
        db.query(CopywriterThread)
        .filter(CopywriterThread.tenant_id == tenant.id)
        .order_by(CopywriterThread.updated_at.desc(), CopywriterThread.id.desc())
        .all()
    )
    if not threads:
        return {"tenant_id": tenant.id, "threads": []}

    t_ids = [t.id for t in threads]
    counts = dict(
        db.query(CopywriterMessage.thread_id, func.count(CopywriterMessage.id))
        .filter(CopywriterMessage.thread_id.in_(t_ids))
        .group_by(CopywriterMessage.thread_id)
        .all()
    )
    last_msgs: Dict[int, str] = {}
    for m in (
        db.query(CopywriterMessage)
        .filter(CopywriterMessage.thread_id.in_(t_ids))
        .order_by(CopywriterMessage.id.desc())
        .all()
    ):
        if m.thread_id not in last_msgs:
            last_msgs[m.thread_id] = (m.content or "").replace("\n", " ")[:110]

    return {
        "tenant_id": tenant.id,
        "threads": [_serialize_thread(t, int(counts.get(t.id, 0)), last_msgs.get(t.id, "")) for t in threads],
    }


@router.post("/{tenant_id}/threads")
def create_copywriter_thread(
    tenant_id: int,
    body: ThreadCreateIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    thread = CopywriterThread(
        tenant_id=tenant.id,
        user_id=current_user.id,
        title=body.title.strip(),
        format_focus=(body.format_focus or "reels").strip().lower(),
        campaign_goal=(body.campaign_goal or "").strip() or None,
    )
    db.add(thread)
    db.commit()
    db.refresh(thread)
    return _serialize_thread(thread, 0, "")


@router.delete("/{tenant_id}/threads/{thread_id}")
def delete_copywriter_thread(
    tenant_id: int,
    thread_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    thread = _get_thread_for_tenant(db, tenant.id, thread_id)
    db.delete(thread)
    db.commit()
    return {"deleted": True, "thread_id": thread_id}


@router.get("/{tenant_id}/threads/{thread_id}/messages")
def get_copywriter_messages(
    tenant_id: int,
    thread_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    thread = _get_thread_for_tenant(db, tenant.id, thread_id)
    msgs = (
        db.query(CopywriterMessage)
        .filter(CopywriterMessage.thread_id == thread.id)
        .order_by(CopywriterMessage.id.asc())
        .all()
    )
    msg_ids = [m.id for m in msgs]
    verdicts: Dict[int, str] = {}
    if msg_ids:
        for fb in (
            db.query(CopywriterFeedback)
            .filter(CopywriterFeedback.message_id.in_(msg_ids))
            .order_by(CopywriterFeedback.id.asc())
            .all()
        ):
            verdicts[fb.message_id] = fb.verdict

    return {
        "thread": _serialize_thread(thread, len(msgs), ""),
        "messages": [_serialize_message(m, verdicts.get(m.id)) for m in msgs],
    }


@router.post("/{tenant_id}/threads/{thread_id}/messages")
def send_copywriter_message(
    tenant_id: int,
    thread_id: int,
    body: MessageSendIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    thread = _get_thread_for_tenant(db, tenant.id, thread_id)
    res = CopywriterAgentService().send_message(
        db=db,
        tenant=tenant,
        thread=thread,
        user=current_user,
        content=body.content,
        format_override=body.format_override,
    )
    return {
        "user_message": _serialize_message(res["user_message"]),
        "assistant_message": _serialize_message(res["assistant_message"]),
        "context_hash": res["context_hash"],
    }


@router.post("/{tenant_id}/messages/{message_id}/feedback")
def submit_copywriter_feedback(
    tenant_id: int,
    message_id: int,
    body: FeedbackIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    msg = _get_message_for_tenant(db, tenant.id, message_id)
    res = CopywriterAgentService().record_feedback(
        db=db,
        tenant=tenant,
        message=msg,
        user=current_user,
        verdict=body.verdict,
        user_diff_notes=body.user_diff_notes,
        edited_copy=body.edited_copy,
    )
    fb = res["feedback"]
    return {
        "feedback": {
            "id": fb.id,
            "message_id": fb.message_id,
            "verdict": fb.verdict,
            "user_diff_notes": fb.user_diff_notes or "",
            "created_at": fb.created_at.isoformat() if fb.created_at else None,
        },
        "style_memory": res["style_memory"],
    }


@router.post("/{tenant_id}/messages/{message_id}/save-to-calendar")
def save_copywriter_piece_to_calendar(
    tenant_id: int,
    message_id: int,
    body: SaveCalendarIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    msg = _get_message_for_tenant(db, tenant.id, message_id)
    return CopywriterAgentService().save_message_to_calendar(
        db=db,
        tenant=tenant,
        message=msg,
        scheduled_date=body.scheduled_date,
        channel=body.channel,
        title_override=body.title,
    )


@router.post("/{tenant_id}/studio-items/{item_id}/refine")
def refine_studio_piece_with_olavo(
    tenant_id: int,
    item_id: int,
    body: StudioRefineIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    item = (
        db.query(StudioPlanItem)
        .filter(StudioPlanItem.id == item_id, StudioPlanItem.tenant_id == tenant.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Peça não encontrada no plano deste cliente.")
    asset = (
        db.query(ContentAsset)
        .filter(ContentAsset.plan_item_id == item.id, ContentAsset.tenant_id == tenant.id)
        .order_by(ContentAsset.id.desc())
        .first()
    )
    return refine_piece_with_olavo(
        db,
        tenant=tenant,
        item=item,
        asset=asset,
        instruction=body.instruction,
        current_blocks=body.current_blocks,
        current_hook=body.current_hook,
        current_caption_body=body.current_caption_body,
        current_cta=body.current_cta,
        user=current_user,
    )


@router.post("/{tenant_id}/studio-items/{item_id}/check-divergence")
def check_studio_formula_divergence(
    tenant_id: int,
    item_id: int,
    body: StudioDivergenceIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    tenant = _authorize(db, current_user, tenant_id)
    asset = (
        db.query(ContentAsset)
        .filter(ContentAsset.plan_item_id == item_id, ContentAsset.tenant_id == tenant.id)
        .order_by(ContentAsset.id.desc())
        .first()
    )
    meta = (
        asset.sources_cited[0]
        if (asset and isinstance(asset.sources_cited, list) and asset.sources_cited and isinstance(asset.sources_cited[0], dict))
        else {}
    )
    formula_snap = meta.get("olavo_formula_snapshot")
    if not isinstance(formula_snap, dict):
        return {"diverged": False, "severity": "none", "warnings": [], "details": {}}
    return detect_formula_divergence(
        formula_snapshot=formula_snap,
        edited_blocks=body.edited_blocks,
        edited_hook=body.edited_hook,
        edited_caption_body=body.edited_caption_body,
        edited_cta=body.edited_cta,
        is_regulated=is_regulated_niche(tenant.niche or "", ""),
    )
