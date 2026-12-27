"""Servico de ingestao primaria, snapshots criptografados e ciclo LGPD (Research Core Etapa 3)."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

import database.models  # noqa: F401
from database.research_core_decision_models import RcProjectionOutbox
from database.research_core_models import (
    RcConsentRecord,
    RcIndependenceGroup,
    RcSource,
    RcSourceSnapshot,
)
from modules.prisma_engine.rc_consent import (  # noqa: F401
    LgpdValidationError,
    create_consent_record,
    revoke_consent_and_erase,
    update_source_permission,
)
from modules.prisma_engine.rc_lgpd import extract_and_validate_medium, redact_pii
from modules.prisma_engine.rc_vault import write_snapshot_artifact
from modules.prisma_engine.rls_context import bootstrap_study_rls_context


class IdempotencyConflictError(Exception):
    """Levantado quando Idempotency-Key e reutilizada com payload diferente (HTTP 409)."""


def _as_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _find_idempotency_record(
    db: Session, *, tenant_id: int, project_id: int, study_id: int, key: str
) -> Optional[RcProjectionOutbox]:
    rows = (
        db.query(RcProjectionOutbox)
        .filter(
            RcProjectionOutbox.tenant_id == int(tenant_id),
            RcProjectionOutbox.project_id == int(project_id),
            RcProjectionOutbox.study_id == int(study_id),
            RcProjectionOutbox.aggregate_type == "idempotency_primary_ingestion",
        )
        .order_by(RcProjectionOutbox.id.desc())
        .all()
    )
    for row in rows:
        if isinstance(row.payload_json, dict) and row.payload_json.get("idempotency_key") == key:
            return row
    return None


def ingest_primary_source(
    db: Session,
    *,
    tenant_id: int,
    project_id: int,
    study_id: int,
    payload: Dict[str, Any],
    idempotency_key: Optional[str] = None,
    actor_id: str = "system",
    vault_root: Optional[Path] = None,
    vault_key: Optional[str] = None,
    switch_role: bool = False,
) -> Dict[str, Any]:
    """Ingere fonte primaria/interna com validacao de medium, cofre AES-256-GCM, PII redaction e RLS."""
    resolved_pid = bootstrap_study_rls_context(db, tenant_id=tenant_id, study_id=study_id, switch_role=switch_role)
    if int(resolved_pid) != int(project_id):
        raise PermissionError(f"Estudo {study_id} nao pertence ao projeto {project_id}.")

    medium = str(payload.get("medium") or "interview_transcript").strip().lower()
    extracted = extract_and_validate_medium(
        medium=medium,
        raw_text=payload.get("raw_text"),
        raw_records=payload.get("raw_records"),
        pdf_bytes=payload.get("pdf_bytes"),
        extractor_hint=payload.get("extractor_engine"),
    )
    content_sha256 = hashlib.sha256(extracted["raw_bytes"]).hexdigest()
    origin_class = str(payload.get("origin_class") or "primary_research").strip()
    platform = str(payload.get("platform") or "interview").strip()[:40]
    source_title = str(payload.get("source_title") or f"{platform} · Estudo #{study_id}").strip()[:300]
    legal_basis = str(payload.get("legal_basis") or "consent").strip()
    consent_record_id = payload.get("consent_record_id")
    license_terms = str(payload.get("license_terms") or "lgpd_primary_research").strip()[:120]
    participant_pseudonym = str(payload.get("participant_pseudonym") or "").strip()[:80] or None
    segment_tag = str(payload.get("segment_tag") or "").strip()[:60] or None

    canonical_req = {
        "origin_class": origin_class,
        "medium": medium,
        "platform": platform,
        "source_title": source_title,
        "legal_basis": legal_basis,
        "consent_record_id": consent_record_id,
        "license_terms": license_terms,
        "content_sha256": content_sha256,
        "participant_pseudonym": participant_pseudonym,
        "segment_tag": segment_tag,
    }
    payload_sha256 = hashlib.sha256(json.dumps(canonical_req, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()

    idem_key = str(idempotency_key or "").strip()
    if idem_key:
        existing_idem = _find_idempotency_record(db, tenant_id=tenant_id, project_id=project_id, study_id=study_id, key=idem_key)
        if existing_idem is not None:
            meta = existing_idem.payload_json or {}
            if meta.get("payload_sha256") != payload_sha256:
                raise IdempotencyConflictError("Idempotency-Key reutilizada com payload divergente.")
            cached = dict(meta.get("result") or {})
            cached["idempotent_replay"] = True
            return cached

    if legal_basis == "consent":
        if consent_record_id is None:
            raise LgpdValidationError("consent_record_id obrigatorio quando legal_basis = 'consent'.")
        consent = (
            db.query(RcConsentRecord)
            .filter(
                RcConsentRecord.id == int(consent_record_id),
                RcConsentRecord.tenant_id == int(tenant_id),
                RcConsentRecord.project_id == int(project_id),
            )
            .first()
        )
        if consent is None or consent.status != "active":
            raise LgpdValidationError("Registro de consentimento LGPD inexistente ou inativo.")
        exp = _as_utc(consent.expires_at)
        if exp is not None and exp <= datetime.now(timezone.utc):
            raise LgpdValidationError("Registro de consentimento LGPD expirado.")

    anonymized_text, redaction_report = redact_pii(
        extracted["raw_text"], extra_identifiers=payload.get("extra_pii_identifiers")
    )
    if not redaction_report.get("pii_leak_check_passed"):
        raise LgpdValidationError("Falha na verificacao pos-redacao: PII residual detectada.")

    group_key = str(payload.get("independence_group_key") or f"{platform}:{participant_pseudonym or content_sha256[:12]}")[:160]
    ig = (
        db.query(RcIndependenceGroup)
        .filter(RcIndependenceGroup.project_id == int(project_id), RcIndependenceGroup.group_key == group_key)
        .first()
    )
    if ig is None:
        ig = RcIndependenceGroup(
            tenant_id=int(tenant_id),
            project_id=int(project_id),
            group_key=group_key,
            entity_label=str(payload.get("entity_label") or participant_pseudonym or source_title)[:220],
            platform=platform,
        )
        db.add(ig)
        db.flush()

    now = datetime.now(timezone.utc)
    src = RcSource(
        tenant_id=int(tenant_id),
        project_id=int(project_id),
        study_id=int(study_id),
        independence_group_id=ig.id,
        origin_class=origin_class,
        medium=medium,
        platform=platform,
        source_url=payload.get("source_url"),
        source_title=source_title,
        legal_basis=legal_basis,
        consent_record_id=int(consent_record_id) if consent_record_id is not None else None,
        permission_status="pending_review",
        license_terms=license_terms,
        retention_days=int(payload.get("retention_days") or 365),
        privacy_tier="pseudonymized" if participant_pseudonym else "anonymized",
        participant_pseudonym=participant_pseudonym,
        segment_tag=segment_tag,
        pii_redacted_at=now,
    )
    db.add(src)
    db.flush()

    artifact_uri = write_snapshot_artifact(
        extracted["raw_bytes"],
        tenant_id=tenant_id,
        project_id=project_id,
        content_sha256=content_sha256,
        actor_id=actor_id,
        vault_root=vault_root,
        vault_key=vault_key,
    )
    snap = RcSourceSnapshot(
        tenant_id=int(tenant_id),
        project_id=int(project_id),
        source_id=src.id,
        content_sha256=content_sha256,
        artifact_uri=artifact_uri,
        mime_type=extracted["mime_type"],
        extractor_engine=extracted["extractor_engine"],
        extractor_version=str(payload.get("extractor_version") or "stage3-v1")[:40],
        raw_char_count=len(extracted["raw_text"]),
        erasure_status="active",
        captured_at=now,
    )
    db.add(snap)
    db.flush()

    result = {
        "source_id": src.id,
        "snapshot_id": snap.id,
        "independence_group_id": ig.id,
        "permission_status": src.permission_status,
        "privacy_tier": src.privacy_tier,
        "content_sha256": content_sha256,
        "artifact_uri": artifact_uri,
        "extractor_engine": extracted["extractor_engine"],
        "language": extracted["language"],
        "anonymized_text": anonymized_text,
        "redaction_report": redaction_report,
        "idempotent_replay": False,
    }
    if idem_key:
        db.add(
            RcProjectionOutbox(
                tenant_id=int(tenant_id),
                project_id=int(project_id),
                study_id=int(study_id),
                aggregate_type="idempotency_primary_ingestion",
                aggregate_id=src.id,
                target_table="rc_sources",
                payload_json={"idempotency_key": idem_key, "payload_sha256": payload_sha256, "result": result},
                status="synced",
                synced_at=now,
            )
        )
        db.flush()
    return result
