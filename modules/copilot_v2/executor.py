"""Orquestrador de execução idempotente e reconciliação pós-timeout do Copilot v2."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.marco_zero_2_models import CopilotActionLog
from database.models import Tenant, User
from modules.billing.access import AccessContext
from modules.copilot_v2.handlers import exec_l1, exec_l2, exec_l3, exec_l4, serialize_action_log
from modules.copilot_v2.policy import (
    STRONG_CONFIRMATION_PHRASE,
    CopilotConflictError,
    assert_operation_allowed,
    verify_preview_token,
)
from modules.copilot_v2.preview import build_preview


def execute_operation(
    db: Session,
    *,
    tenant: Tenant,
    actor: User,
    access: AccessContext,
    idempotency_key: Optional[str],
    preview_token: str,
    operation_type: str,
    payload: Dict[str, Any],
    strong_confirmation: bool = False,
    confirmation_phrase: Optional[str] = None,
) -> Dict[str, Any]:
    clean_key = (idempotency_key or "").strip()
    if not clean_key or len(clean_key) > 64:
        raise ValueError("Header Idempotency-Key obrigatório (1 a 64 caracteres).")

    existing = db.query(CopilotActionLog).filter(CopilotActionLog.idempotency_key == clean_key).first()
    if existing:
        if existing.tenant_id != tenant.id or existing.actor_user_id != actor.id:
            raise PermissionError("Idempotency-Key já pertence a outro escopo.")
        if existing.status == "pending":
            raise CopilotConflictError("Operação com esta Idempotency-Key já está em andamento.")
        if existing.status in ("completed", "reverted"):
            return serialize_action_log(existing, replayed=True)
        raise CopilotConflictError("Execução anterior com esta Idempotency-Key falhou; gere nova chave.")

    clean_payload = dict(payload or {})
    verify_preview_token(
        preview_token,
        tenant_id=tenant.id,
        actor_user_id=actor.id,
        operation_type=operation_type,
        payload=clean_payload,
    )
    risk_level, _, _ = assert_operation_allowed(db, actor, tenant, access, operation_type)
    if risk_level == 4:
        if not strong_confirmation or (confirmation_phrase or "").strip().upper() != STRONG_CONFIRMATION_PHRASE:
            raise ValueError(
                f"Operação Nível 4 exige confirmação reforçada e frase '{STRONG_CONFIRMATION_PHRASE}'."
            )

    preview = build_preview(
        db,
        tenant=tenant,
        actor=actor,
        access=access,
        operation_type=operation_type,
        payload=clean_payload,
    )
    log = CopilotActionLog(
        idempotency_key=clean_key,
        tenant_id=tenant.id,
        actor_user_id=actor.id,
        risk_level=risk_level,
        operation_type=operation_type,
        preview_payload_json=clean_payload,
        diff_before_after_json=preview["diff_before_after"],
        result_payload_json={},
        status="pending",
        revert_reference_json={},
    )
    db.add(log)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise CopilotConflictError("Concorrência detectada na Idempotency-Key informada.") from exc
    db.refresh(log)

    try:
        if risk_level == 1:
            res_payload, revert_ref = exec_l1(db, tenant, operation_type, clean_payload)
        elif risk_level == 2:
            res_payload, revert_ref = exec_l2(db, tenant, operation_type, clean_payload)
        elif risk_level == 3:
            res_payload, revert_ref = exec_l3(db, tenant, actor, operation_type, clean_payload)
        else:
            res_payload, revert_ref = exec_l4(db, tenant, actor, operation_type, clean_payload)

        log.status = "completed"
        log.result_payload_json = res_payload
        log.revert_reference_json = revert_ref
        log.completed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(log)
        return serialize_action_log(log, replayed=False)
    except Exception as exc:
        db.rollback()
        failed = db.query(CopilotActionLog).filter(CopilotActionLog.id == log.id).first()
        if failed:
            failed.status = "failed"
            failed.result_payload_json = {"error": str(exc)[:300]}
            failed.completed_at = datetime.now(timezone.utc)
            db.commit()
        raise


def get_operation_by_key(db: Session, *, tenant_id: int, idempotency_key: str) -> Dict[str, Any]:
    clean_key = (idempotency_key or "").strip()
    log = (
        db.query(CopilotActionLog)
        .filter(CopilotActionLog.tenant_id == tenant_id, CopilotActionLog.idempotency_key == clean_key)
        .first()
    )
    if not log:
        return {"found": False, "idempotency_key": clean_key, "status": None, "result_payload": None, "revert_available": False}
    return serialize_action_log(log, replayed=False)


def list_operations(
    db: Session, *, tenant_id: int, status_filter: Optional[str] = None, limit: int = 30
) -> List[Dict[str, Any]]:
    q = db.query(CopilotActionLog).filter(CopilotActionLog.tenant_id == tenant_id)
    if status_filter:
        q = q.filter(CopilotActionLog.status == status_filter.strip().lower())
    rows = q.order_by(CopilotActionLog.authorized_at.desc(), CopilotActionLog.id.desc()).limit(max(1, min(100, limit))).all()
    return [serialize_action_log(r, replayed=False) for r in rows]
