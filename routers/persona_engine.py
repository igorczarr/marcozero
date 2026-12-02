"""
MARCO ZERO — Fachada Legada Depreciada `/api/persona-engine` (Sprint S8).

Todas as rotas deste prefixo foram unificadas no Motor PRISMA v3 (`/api/prisma/studies`).
Mantidas como fachada retrocompatível com cabeçalhos RFC 8594 (`Deprecation`, `Sunset`,
`X-Prisma-Replacement`) e projeção automática `PersonaArchetype` a partir do PRISMA v3.
"""
from __future__ import annotations

import logging
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from api.dependencies import get_current_user
from api.schemas import (
    PersonaArchetypeResponse,
    PersonaStudyCreate,
    PersonaStudyResponse,
    RawCommentResponse,
    StudyProgressResponse,
)
from database.connection import SessionLocal, get_db
from database.models import PersonaArchetype, PersonaStudy, RawComment, Tenant, User
from modules.billing.access import require_feature
from modules.persona_engine.niche_cache import NicheIntelligenceCache
from modules.persona_engine.orchestrator import (
    PersonaResearchOrchestrator,
    project_prisma_study_to_archetypes,
)
from modules.prisma_engine.dossier_store import get_latest_dossier

logger = logging.getLogger("persona_engine.router")

SUNSET_HTTP_DATE = "Thu, 01 Jul 2027 00:00:00 GMT"
PRISMA_REPLACEMENT_PATH = "/api/prisma/studies"


def _attach_sunset_headers(response: Response) -> None:
    response.headers["Deprecation"] = "true"
    response.headers["Sunset"] = SUNSET_HTTP_DATE
    response.headers["X-Prisma-Replacement"] = PRISMA_REPLACEMENT_PATH


router = APIRouter(
    prefix="/api/persona-engine",
    tags=["[Legado -> PRISMA v3] Persona Research Engine"],
    deprecated=True,
    dependencies=[Depends(_attach_sunset_headers)],
)


@router.get("/cache/stats", deprecated=True)
def get_persona_cache_stats(current_user: User = Depends(get_current_user)):
    """Retorna telemetria do Cache de Inteligência de Nicho (anonimizado LGPD)."""
    return {
        **NicheIntelligenceCache().stats(),
        "deprecated": True,
        "replacement": "/api/prisma/collectors/health",
    }


def _run_study_background(study_id: int, mode: str = "deep", use_cache: bool = True):
    db = SessionLocal()
    try:
        orchestrator = PersonaResearchOrchestrator(db=db)
        orchestrator.run_full_pipeline(study_id=study_id, mode=mode, use_cache=use_cache)
    except Exception as e:
        logger.error("[PersonaEngine Sunset Facade] Erro no estudo ID %s: %s", study_id, e)
    finally:
        db.close()


@router.post("/{tenant_id}/study", response_model=PersonaStudyResponse, status_code=status.HTTP_201_CREATED, deprecated=True)
def start_persona_study(
    tenant_id: int,
    payload: PersonaStudyCreate,
    background_tasks: BackgroundTasks,
    run_in_background: bool = Query(True, description="Se True, executa a extração em background"),
    mode: str = Query("deep", pattern="^(express|deep)$"),
    use_cache: bool = Query(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_feature("persona_study")),
):
    """[DEPRECIADO -> `/api/prisma/studies`] Redireciona internamente para o Motor PRISMA v3."""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    platforms_cfg = {
        "method": "PRISMA",
        "legacy_facade": "persona_engine_v3_bridge",
        "youtube": payload.youtube.model_dump(),
        "reddit": payload.reddit.model_dump(),
        "instagram": payload.instagram.model_dump(),
        "tiktok": payload.tiktok.model_dump(),
        "x": payload.x.model_dump(),
    }

    orchestrator = PersonaResearchOrchestrator(db=db)
    study = orchestrator.create_study(
        tenant_id=tenant_id,
        study_name=payload.study_name,
        owner_name=payload.owner_name,
        owner_instagram=payload.owner_instagram,
        business_type=payload.business_type,
        business_description=payload.business_description,
        price_range=payload.price_range,
        unique_mechanism=payload.unique_mechanism,
        goals_short_term=payload.goals_short_term,
        goals_mid_term=payload.goals_mid_term,
        goals_long_term=payload.goals_long_term,
        current_audience_size=payload.current_audience_size,
        desired_audience_profile=payload.desired_audience_profile,
        main_objection_from_clients=payload.main_objection_from_clients,
        google_business_name=payload.google_business_name,
        audience_description=payload.audience_description,
        audience_keywords=payload.audience_keywords,
        target_volume=payload.target_volume,
        platforms_config=platforms_cfg,
        audience_language=payload.audience_language,
        audience_geo=payload.audience_geo,
    )

    if run_in_background:
        background_tasks.add_task(_run_study_background, study.id, mode, use_cache)
    else:
        study = orchestrator.run_full_pipeline(study.id, mode=mode, use_cache=use_cache)

    return study


@router.get("/{tenant_id}/study/{study_id}/progress", response_model=StudyProgressResponse, deprecated=True)
def get_study_progress(
    tenant_id: int,
    study_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id, PersonaStudy.tenant_id == tenant_id).first()
    if not study:
        raise HTTPException(status_code=404, detail="Estudo de persona não encontrado.")
    return study


@router.get("/{tenant_id}/study/{study_id}", response_model=PersonaStudyResponse, deprecated=True)
def get_study_details(
    tenant_id: int,
    study_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id, PersonaStudy.tenant_id == tenant_id).first()
    if not study:
        raise HTTPException(status_code=404, detail="Estudo de persona não encontrado.")
    return study


@router.get("/{tenant_id}/study/{study_id}/archetypes", response_model=List[PersonaArchetypeResponse], deprecated=True)
def get_study_archetypes(
    tenant_id: int,
    study_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    archetypes = (
        db.query(PersonaArchetype)
        .filter(
            PersonaArchetype.study_id == study_id,
            PersonaArchetype.tenant_id == tenant_id,
        )
        .all()
    )
    if not archetypes:
        study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id, PersonaStudy.tenant_id == tenant_id).first()
        if study and study.status in ("complete", "completed"):
            archetypes = project_prisma_study_to_archetypes(db, study)
    return archetypes


@router.get("/{tenant_id}/study/{study_id}/comments", response_model=List[RawCommentResponse], deprecated=True)
def get_study_comments(
    tenant_id: int,
    study_id: int,
    platform: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    query = db.query(RawComment).filter(RawComment.study_id == study_id, RawComment.tenant_id == tenant_id)
    if platform:
        query = query.filter(RawComment.platform == platform.lower())
    return query.order_by(RawComment.likes.desc(), RawComment.id.desc()).offset(offset).limit(limit).all()


@router.get("/{tenant_id}/studies", response_model=List[PersonaStudyResponse], deprecated=True)
def list_tenant_studies(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    return db.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant_id).order_by(PersonaStudy.id.desc()).all()


@router.get("/{tenant_id}/latest", response_model=Optional[PersonaStudyResponse], deprecated=True)
def get_latest_completed_study(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado ou acesso negado.")

    return get_latest_dossier(db, tenant_id, only_completed=True)
