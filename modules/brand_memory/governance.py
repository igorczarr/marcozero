"""Governança da Brand Memory (origem epistemológica, revisão e histórico imutável)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandMemoryEntry, BrandMemoryRevision
from database.models import Tenant, User
from modules.brand_memory.serialization import (
    CANONICAL_BLOCKS,
    VALID_CONFIDENCE,
    VALID_ORIGINS,
    VALID_STATUSES,
    actor_payload,
    assert_workspace_permission,
    iso_dt,
    serialize_entry,
    sync_legacy_briefing,
    validate_block,
    validate_confidence,
)

__all__ = [
    "CANONICAL_BLOCKS",
    "VALID_CONFIDENCE",
    "VALID_ORIGINS",
    "VALID_STATUSES",
    "assert_workspace_permission",
    "get_entry_revisions",
    "list_entries",
    "propose_inferred_entry",
    "review_entry",
    "serialize_entry",
    "upsert_declared_entry",
]


def _append_revision(
    db: Session,
    entry: BrandMemoryEntry,
    actor_id: Optional[int],
    prev_val: Any,
    prev_status: Optional[str],
    reason: Optional[str],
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


def _supersede_active_approved(
    db: Session,
    tenant_id: int,
    block: str,
    field_key: str,
    actor_id: Optional[int],
    reason: str,
    exclude_id: Optional[int] = None,
) -> int:
    q = db.query(BrandMemoryEntry).filter(
        BrandMemoryEntry.tenant_id == tenant_id,
        BrandMemoryEntry.block == block,
        BrandMemoryEntry.field_key == field_key,
        BrandMemoryEntry.validation_status == "approved",
    )
    if exclude_id is not None:
        q = q.filter(BrandMemoryEntry.id != exclude_id)
    max_version = 0
    for old in q.all():
        old_status = old.validation_status
        max_version = max(max_version, old.version or 1)
        old.validation_status = "superseded"
        old.version = (old.version or 1) + 1
        _append_revision(db, old, actor_id, old.value_json, old_status, reason)
    return max_version


def list_entries(
    db: Session,
    tenant_id: int,
    block: Optional[str] = None,
    validation_status: Optional[str] = None,
    origin: Optional[str] = None,
) -> List[BrandMemoryEntry]:
    q = db.query(BrandMemoryEntry).filter(BrandMemoryEntry.tenant_id == tenant_id)
    if block:
        q = q.filter(BrandMemoryEntry.block == validate_block(block))
    if validation_status:
        q = q.filter(BrandMemoryEntry.validation_status == validation_status.strip().lower())
    if origin:
        q = q.filter(BrandMemoryEntry.origin == origin.strip().lower())
    return q.order_by(BrandMemoryEntry.block.asc(), BrandMemoryEntry.updated_at.desc(), BrandMemoryEntry.id.desc()).all()


def upsert_declared_entry(
    db: Session,
    tenant: Tenant,
    actor: User,
    block: str,
    field_key: str,
    value_json: Dict[str, Any],
    confidence_level: str = "high",
    confidence_reason: Optional[str] = None,
    evidence_ids: Optional[List[str]] = None,
    change_reason: Optional[str] = None,
) -> BrandMemoryEntry:
    clean_block = validate_block(block)
    clean_key = (field_key or "").strip()
    if not clean_key:
        raise ValueError("field_key é obrigatório.")
    conf = validate_confidence(confidence_level)

    prev_ver = _supersede_active_approved(
        db, tenant.id, clean_block, clean_key, actor.id, change_reason or "Substituído por edição declarada."
    )
    entry = BrandMemoryEntry(
        tenant_id=tenant.id,
        block=clean_block,
        field_key=clean_key,
        value_json=value_json,
        origin="declared",
        validation_status="approved",
        confidence_level=conf,
        confidence_reason=confidence_reason or "Informação declarada pelo responsável do workspace.",
        evidence_ids_json=list(evidence_ids or []),
        owner_user_id=actor.id,
        version=prev_ver + 1,
    )
    db.add(entry)
    db.flush()
    _append_revision(db, entry, actor.id, None, None, change_reason or "Registro declarado aprovado.")
    sync_legacy_briefing(db, tenant, clean_block, clean_key, value_json)
    db.commit()
    db.refresh(entry)
    return entry


def propose_inferred_entry(
    db: Session,
    tenant_id: int,
    block: str,
    field_key: str,
    value_json: Dict[str, Any],
    confidence_level: str = "preliminary",
    confidence_reason: Optional[str] = None,
    evidence_ids: Optional[List[str]] = None,
) -> BrandMemoryEntry:
    """Invariante CA-03: descobertas inferidas entram sempre como pending e nunca sobrescrevem declared/approved."""
    clean_block = validate_block(block)
    clean_key = (field_key or "").strip()
    if not clean_key:
        raise ValueError("field_key é obrigatório.")
    entry = BrandMemoryEntry(
        tenant_id=tenant_id,
        block=clean_block,
        field_key=clean_key,
        value_json=value_json,
        origin="inferred",
        validation_status="pending",
        confidence_level=validate_confidence(confidence_level),
        confidence_reason=confidence_reason or "Descoberta inferida aguardando revisão humana.",
        evidence_ids_json=list(evidence_ids or []),
        owner_user_id=None,
        version=1,
    )
    db.add(entry)
    db.flush()
    _append_revision(db, entry, None, None, None, "Sugestão inferida criada para revisão.")
    db.commit()
    db.refresh(entry)
    return entry


def review_entry(
    db: Session,
    tenant: Tenant,
    actor: User,
    entry_id: int,
    action: str,
    edited_value: Optional[Dict[str, Any]] = None,
    reason: Optional[str] = None,
) -> BrandMemoryEntry:
    entry = (
        db.query(BrandMemoryEntry)
        .filter(BrandMemoryEntry.id == entry_id, BrandMemoryEntry.tenant_id == tenant.id)
        .first()
    )
    if not entry:
        raise LookupError("Registro de Brand Memory não encontrado neste workspace.")
    clean_action = (action or "").strip().lower()
    if clean_action not in ("approve", "reject", "edit_and_approve"):
        raise ValueError("Ação inválida. Use approve, reject ou edit_and_approve.")

    prev_val, prev_status = entry.value_json, entry.validation_status
    if clean_action == "reject":
        entry.validation_status = "rejected"
        entry.version = (entry.version or 1) + 1
        entry.owner_user_id = actor.id
        _append_revision(db, entry, actor.id, prev_val, prev_status, reason or "Descoberta rejeitada na revisão.")
    else:
        if clean_action == "edit_and_approve":
            if edited_value is None:
                raise ValueError("edited_value é obrigatório para edit_and_approve.")
            entry.value_json = edited_value
            entry.origin = "declared"
        _supersede_active_approved(
            db,
            tenant.id,
            entry.block,
            entry.field_key,
            actor.id,
            reason or "Substituído após aprovação na fila de revisão.",
            exclude_id=entry.id,
        )
        entry.validation_status = "approved"
        entry.version = (entry.version or 1) + 1
        entry.owner_user_id = actor.id
        _append_revision(db, entry, actor.id, prev_val, prev_status, reason or f"Revisão: {clean_action}.")
        sync_legacy_briefing(db, tenant, entry.block, entry.field_key, entry.value_json)

    db.commit()
    db.refresh(entry)
    return entry


def get_entry_revisions(db: Session, tenant_id: int, entry_id: int) -> List[Dict[str, Any]]:
    entry = (
        db.query(BrandMemoryEntry)
        .filter(BrandMemoryEntry.id == entry_id, BrandMemoryEntry.tenant_id == tenant_id)
        .first()
    )
    if not entry:
        raise LookupError("Registro de Brand Memory não encontrado.")
    revs = (
        db.query(BrandMemoryRevision)
        .filter(BrandMemoryRevision.entry_id == entry.id, BrandMemoryRevision.tenant_id == tenant_id)
        .order_by(BrandMemoryRevision.version.asc(), BrandMemoryRevision.id.asc())
        .all()
    )
    return [
        {
            "id": r.id,
            "entry_id": r.entry_id,
            "version": r.version,
            "previous_value_json": r.previous_value_json,
            "new_value_json": r.new_value_json,
            "previous_status": r.previous_status,
            "new_status": r.new_status,
            "actor": actor_payload(db, r.actor_user_id, tenant_id),
            "change_reason": r.change_reason,
            "created_at": iso_dt(r.created_at),
        }
        for r in revs
    ]
