"""Rotas FastAPI do PRISMA Research Core (Etapa 3: Ingestao Primaria, Consentimento LGPD & Cofre)."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.models import PersonaStudy, User
from database.research_core_models import RcProject
from modules.prisma_engine.rc_ingestion import (
    IdempotencyConflictError,
    LgpdValidationError,
    create_consent_record,
    ingest_primary_source,
    revoke_consent_and_erase,
    update_source_permission,
)
from modules.studio.agency import accessible_tenants

router = APIRouter(prefix="/api/prisma", tags=["PRISMA Research Core"])


class ConsentCreateBody(BaseModel):
    consent_code: str = Field(..., min_length=2, max_length=64)
    consent_version: str = Field(default="v1.0", min_length=1, max_length=32)
    controller_name: str = Field(..., min_length=2, max_length=180)
    processor_name: str = Field(default="VRTICE Tecnologia", min_length=2, max_length=180)
    purpose_scope: str = Field(..., min_length=5)
    expires_at: Optional[datetime] = None


class PrimaryIngestionBody(BaseModel):
    origin_class: str = Field(default="primary_research")
    medium: str = Field(default="interview_transcript")
    platform: str = Field(default="interview", max_length=40)
    source_title: Optional[str] = Field(default=None, max_length=300)
    source_url: Optional[str] = None
    legal_basis: str = Field(default="consent")
    consent_record_id: Optional[int] = None
    license_terms: str = Field(default="lgpd_primary_research", max_length=120)
    retention_days: int = Field(default=365, gt=0)
    participant_pseudonym: Optional[str] = Field(default=None, max_length=80)
    segment_tag: Optional[str] = Field(default=None, max_length=60)
    independence_group_key: Optional[str] = Field(default=None, max_length=160)
    entity_label: Optional[str] = Field(default=None, max_length=220)
    raw_text: Optional[str] = None
    raw_records: Optional[List[Dict[str, Any]]] = None
    extractor_engine: Optional[str] = None
    extra_pii_identifiers: Optional[List[str]] = None


class PermissionUpdateBody(BaseModel):
    permission_status: str


class ConsentRevokeBody(BaseModel):
    reason: str = Field(default="lgpd_revocation", min_length=3, max_length=120)


def _owned_study(db: Session, user: User, study_id: int) -> PersonaStudy:
    allowed = {t.id for t in accessible_tenants(db, user)}
    study = db.query(PersonaStudy).filter(PersonaStudy.id == int(study_id)).first()
    if study is None:
        raise HTTPException(status_code=404, detail="Estudo PRISMA nao encontrado.")
    if study.tenant_id not in allowed:
        raise HTTPException(status_code=403, detail="Sem permissao para acessar este estudo.")
    if study.project_id is None:
        raise HTTPException(status_code=422, detail="Estudo sem project_id associado para Research Core.")
    return study


def _owned_project(db: Session, user: User, project_id: int) -> RcProject:
    allowed = {t.id for t in accessible_tenants(db, user)}
    proj = db.query(RcProject).filter(RcProject.id == int(project_id)).first()
    if proj is None:
        raise HTTPException(status_code=404, detail="Projeto Research Core nao encontrado.")
    if proj.tenant_id not in allowed:
        raise HTTPException(status_code=403, detail="Sem permissao para acessar este projeto.")
    return proj


@router.post("/projects/{project_id}/consents", status_code=201)
def create_project_consent(
    project_id: int,
    body: ConsentCreateBody,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = _owned_project(db, current_user, project_id)
    rec = create_consent_record(
        db,
        tenant_id=proj.tenant_id,
        project_id=proj.id,
        consent_code=body.consent_code,
        consent_version=body.consent_version,
        controller_name=body.controller_name,
        processor_name=body.processor_name,
        purpose_scope=body.purpose_scope,
        expires_at=body.expires_at,
    )
    db.commit()
    return {"consent_record_id": rec.id, "consent_code": rec.consent_code, "status": rec.status}


@router.post("/studies/{study_id}/primary-ingestion", status_code=201)
def ingest_primary_study_source(
    study_id: int,
    body: PrimaryIngestionBody,
    response: Response,
    idempotency_key: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    study = _owned_study(db, current_user, study_id)
    try:
        out = ingest_primary_source(
            db,
            tenant_id=study.tenant_id,
            project_id=int(study.project_id),
            study_id=study.id,
            payload=body.model_dump(),
            idempotency_key=idempotency_key,
            actor_id=f"user:{current_user.id}",
        )
        db.commit()
    except IdempotencyConflictError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(exc))
    except (LgpdValidationError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(exc))
    if out.get("idempotent_replay"):
        response.status_code = 200
    return out


@router.post("/projects/{project_id}/sources/{source_id}/permission")
def update_project_source_permission(
    project_id: int,
    source_id: int,
    body: PermissionUpdateBody,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = _owned_project(db, current_user, project_id)
    try:
        res = update_source_permission(
            db,
            tenant_id=proj.tenant_id,
            project_id=proj.id,
            source_id=source_id,
            new_status=body.permission_status,
            actor_id=f"user:{current_user.id}",
        )
        db.commit()
        return res
    except LookupError as exc:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(exc))
    except (LgpdValidationError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc))


@router.post("/projects/{project_id}/consents/{consent_id}/revoke")
def revoke_project_consent(
    project_id: int,
    consent_id: int,
    body: ConsentRevokeBody = ConsentRevokeBody(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = _owned_project(db, current_user, project_id)
    try:
        res = revoke_consent_and_erase(
            db,
            tenant_id=proj.tenant_id,
            project_id=proj.id,
            consent_record_id=consent_id,
            actor_id=f"user:{current_user.id}",
            reason=body.reason,
        )
        db.commit()
        return res
    except LookupError as exc:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(exc))
