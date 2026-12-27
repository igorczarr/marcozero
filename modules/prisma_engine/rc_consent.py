"""Ciclo de vida LGPD: termos de consentimento, permissao de fontes e revogacao/eliminacao (Etapa 3)."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

import database.models  # noqa: F401
from database.research_core_models import RcConsentRecord, RcSource, RcSourceSnapshot
from modules.prisma_engine.rc_vault import erase_snapshot_artifact
from modules.prisma_engine.rls_context import apply_rls_transaction_context

_ALLOWED_PERM_STATUSES = {
    "pending_review", "approved_internal", "approved_commercial",
    "restricted", "quarantined", "revoked",
}


class LgpdValidationError(ValueError):
    """Levantado quando base legal, consentimento ou redacao PII falha."""


def create_consent_record(
    db: Session,
    *,
    tenant_id: int,
    project_id: int,
    consent_code: str,
    consent_version: str,
    controller_name: str,
    processor_name: str,
    purpose_scope: str,
    expires_at: Optional[datetime] = None,
    switch_role: bool = False,
) -> RcConsentRecord:
    """Registra termo LGPD ativo sob RLS estrito para vincular fontes primarias."""
    apply_rls_transaction_context(db, tenant_id=tenant_id, project_id=project_id, switch_role=switch_role)
    rec = RcConsentRecord(
        tenant_id=int(tenant_id),
        project_id=int(project_id),
        consent_code=str(consent_code).strip()[:64],
        consent_version=str(consent_version).strip()[:32],
        controller_name=str(controller_name).strip()[:180],
        processor_name=str(processor_name).strip()[:180],
        purpose_scope=str(purpose_scope).strip(),
        expires_at=expires_at,
        status="active",
    )
    db.add(rec)
    db.flush()
    return rec


def update_source_permission(
    db: Session,
    *,
    tenant_id: int,
    project_id: int,
    source_id: int,
    new_status: str,
    actor_id: str,
    switch_role: bool = False,
) -> Dict[str, Any]:
    """Promove ou restringe permission_status de uma fonte apos revisao humana."""
    status_norm = str(new_status or "").strip()
    if status_norm not in _ALLOWED_PERM_STATUSES:
        raise ValueError(f"permission_status invalido: {status_norm}")
    apply_rls_transaction_context(db, tenant_id=tenant_id, project_id=project_id, switch_role=switch_role)
    src = (
        db.query(RcSource)
        .filter(RcSource.id == int(source_id), RcSource.tenant_id == int(tenant_id), RcSource.project_id == int(project_id))
        .first()
    )
    if src is None:
        raise LookupError(f"Fonte {source_id} nao encontrada.")
    if src.permission_status == "revoked":
        raise LgpdValidationError("Fonte revogada por LGPD nao pode ser reativada.")
    if status_norm in ("approved_internal", "approved_commercial"):
        if src.pii_redacted_at is None:
            raise LgpdValidationError("Aprovacao exige pii_redacted_at preenchido.")
        if src.consent_record_id is not None:
            c = db.query(RcConsentRecord).filter(RcConsentRecord.id == src.consent_record_id).first()
            if c is None or c.status != "active":
                raise LgpdValidationError("Aprovacao bloqueada: consentimento LGPD revogado/inativo.")
    src.permission_status = status_norm
    db.flush()
    return {"source_id": src.id, "permission_status": src.permission_status, "updated_by": actor_id}


def revoke_consent_and_erase(
    db: Session,
    *,
    tenant_id: int,
    project_id: int,
    consent_record_id: int,
    actor_id: str,
    reason: str = "lgpd_revocation",
    vault_root: Optional[Path] = None,
    switch_role: bool = False,
) -> Dict[str, Any]:
    """Revoga termo LGPD, bloqueia fontes associadas e apaga artefatos brutos (active->erased)."""
    apply_rls_transaction_context(db, tenant_id=tenant_id, project_id=project_id, switch_role=switch_role)
    consent = (
        db.query(RcConsentRecord)
        .filter(
            RcConsentRecord.id == int(consent_record_id),
            RcConsentRecord.tenant_id == int(tenant_id),
            RcConsentRecord.project_id == int(project_id),
        )
        .first()
    )
    if consent is None:
        raise LookupError(f"Consentimento {consent_record_id} nao encontrado.")
    now = datetime.now(timezone.utc)
    consent.status = "revoked"
    consent.revoked_at = now

    sources = (
        db.query(RcSource)
        .filter(
            RcSource.tenant_id == int(tenant_id),
            RcSource.project_id == int(project_id),
            RcSource.consent_record_id == consent.id,
        )
        .all()
    )
    snapshots_erased = 0
    for src in sources:
        src.permission_status = "revoked"
        snaps = (
            db.query(RcSourceSnapshot)
            .filter(
                RcSourceSnapshot.tenant_id == int(tenant_id),
                RcSourceSnapshot.project_id == int(project_id),
                RcSourceSnapshot.source_id == src.id,
                RcSourceSnapshot.erasure_status == "active",
            )
            .all()
        )
        for snap in snaps:
            erase_snapshot_artifact(snap.artifact_uri, actor_id=actor_id, reason=reason, vault_root=vault_root)
            snap.erasure_status = "erased"
            snap.erased_at = now
            snap.artifact_uri = None
            snapshots_erased += 1
    db.flush()
    return {
        "consent_record_id": consent.id,
        "status": consent.status,
        "sources_revoked": len(sources),
        "snapshots_erased": snapshots_erased,
    }
