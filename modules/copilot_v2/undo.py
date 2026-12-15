"""Reversão (Undo) segura para operações L2 e L3 do Copilot Contextual v2."""
from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from database.marco_zero_2_models import (
    BrandDecision,
    BrandMemoryEntry,
    BrandMemoryRevision,
    CopilotActionLog,
)
from database.marco_zero_models import ContentAsset
from database.mission_models import ClientMission
from database.models import Tenant, User
from modules.billing.access import AccessContext
from modules.brand_memory.serialization import sync_legacy_briefing
from modules.copilot_v2.handlers import serialize_action_log
from modules.copilot_v2.policy import CopilotConflictError, assert_operation_allowed
from modules.strategy_v2.decisions_service import update_decision


def _append_bm_revision(
    db: Session,
    entry: BrandMemoryEntry,
    actor_id: int,
    prev_val: Any,
    prev_status: str,
    reason: str,
) -> None:
    db.add(
        BrandMemoryRevision(
            entry_id=entry.id,
            tenant_id=entry.tenant_id,
            version=entry.version,
            previous_value_json=prev_val,
            new_value_json=entry.value_json,
            previous_status=prev_status,
            new_status=entry.validation_status,
            actor_user_id=actor_id,
            change_reason=reason,
        )
    )


def _restore_approved_entry(db: Session, tenant: Tenant, entry: BrandMemoryEntry, actor_id: int, reason: str) -> None:
    prev_st = entry.validation_status
    entry.validation_status = "approved"
    entry.version = (entry.version or 1) + 1
    _append_bm_revision(db, entry, actor_id, entry.value_json, prev_st, reason)
    sync_legacy_briefing(db, tenant, entry.block, entry.field_key, entry.value_json)


def undo_operation(
    db: Session, *, tenant: Tenant, actor: User, access: AccessContext, operation_id: int
) -> Dict[str, Any]:
    log = (
        db.query(CopilotActionLog)
        .filter(CopilotActionLog.id == operation_id, CopilotActionLog.tenant_id == tenant.id)
        .first()
    )
    if not log:
        raise LookupError("Operação do Copilot não encontrada neste workspace.")
    assert_operation_allowed(db, actor, tenant, access, log.operation_type)
    if log.risk_level not in (2, 3):
        raise ValueError("Apenas operações de Nível 2 e 3 suportam Desfazer.")
    if log.status == "reverted":
        raise CopilotConflictError("Operação já foi revertida anteriormente.")
    if log.status != "completed":
        raise ValueError(f"Operação em status '{log.status}' não pode ser revertida.")

    ref = dict(log.revert_reference_json or {})
    kind = ref.get("kind")
    if kind == "delete_content_asset":
        asset = db.query(ContentAsset).filter(ContentAsset.id == ref["asset_id"], ContentAsset.tenant_id == tenant.id).first()
        if not asset or asset.status not in ("idea", "draft"):
            raise CopilotConflictError("Peça já avançou para revisão/aprovação e não pode ser removida (CA-04).")
        db.delete(asset)
    elif kind == "delete_client_mission":
        mission = db.query(ClientMission).filter(ClientMission.id == ref["mission_id"], ClientMission.tenant_id == tenant.id).first()
        if mission:
            if mission.status == "DONE":
                mission.status = "NOT_APPLICABLE"
            else:
                db.delete(mission)
    elif kind == "restore_brand_memory_upsert":
        created = db.query(BrandMemoryEntry).filter(BrandMemoryEntry.id == ref["created_entry_id"], BrandMemoryEntry.tenant_id == tenant.id).first()
        if created and created.validation_status != "superseded":
            prev_st = created.validation_status
            created.validation_status = "superseded"
            created.version = (created.version or 1) + 1
            _append_bm_revision(db, created, actor.id, created.value_json, prev_st, "Desfazer operação Copilot.")
        prev_id = ref.get("previous_entry_id")
        if prev_id:
            prev_entry = db.query(BrandMemoryEntry).filter(BrandMemoryEntry.id == prev_id, BrandMemoryEntry.tenant_id == tenant.id).first()
            if prev_entry:
                _restore_approved_entry(db, tenant, prev_entry, actor.id, "Restaurado por Desfazer Copilot.")
    elif kind == "restore_brand_memory_review":
        target = db.query(BrandMemoryEntry).filter(BrandMemoryEntry.id == ref["entry_id"], BrandMemoryEntry.tenant_id == tenant.id).first()
        if target:
            prev_st, prev_v = target.validation_status, target.value_json
            target.validation_status = ref["previous_status"]
            target.value_json = ref["previous_value_json"]
            target.origin = ref["previous_origin"]
            target.version = (target.version or 1) + 1
            _append_bm_revision(db, target, actor.id, prev_v, prev_st, "Desfazer revisão Copilot.")
        for sid in ref.get("superseded_entry_ids") or []:
            old = db.query(BrandMemoryEntry).filter(BrandMemoryEntry.id == sid, BrandMemoryEntry.tenant_id == tenant.id).first()
            if old:
                _restore_approved_entry(db, tenant, old, actor.id, "Restaurado por Desfazer Copilot.")
    elif kind == "archive_created_decision":
        dec = db.query(BrandDecision).filter(BrandDecision.id == ref["decision_id"], BrandDecision.tenant_id == tenant.id).first()
        if dec:
            dec.status = "archived"
    elif kind == "restore_decision_fields":
        update_decision(db, tenant_id=tenant.id, decision_id=ref["decision_id"], patch_data=dict(ref["previous_fields"]))
    else:
        raise ValueError("Operação não possui referência reversível válida.")

    log.status = "reverted"
    db.commit()
    db.refresh(log)
    return serialize_action_log(log, replayed=False)
