"""
MARCO ZERO - Rotas do Motor PRISMA (Pesquisa, Rastreamento, Interpretacao, Sintese, Mensagem e Acao).

- GET  /api/prisma/schema                 esquema do briefing modular (frontend renderiza a partir dele)
- GET  /api/prisma/briefing/integrity     avisos de integridade + campos obrigatorios pendentes
- POST /api/prisma/studies                dispara o estudo (em background) a partir do briefing salvo
- GET  /api/prisma/studies/latest         ultimo estudo PRISMA com progresso e resultado
- GET  /api/prisma/studies/{id}           estudo completo
- GET  /api/prisma/studies/{id}/evidence  base de evidencias rastreavel
- GET  /api/prisma/studies/{id}/markdown  dossie em Markdown
"""
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.connection import engine
from database.marco_zero_models import PrismaEvidence
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from modules.billing.access import require_active_access, require_feature
from modules.prisma_engine import briefing as prisma_briefing
from modules.prisma_engine.dossier_store import get_latest_study_attempt
from modules.prisma_engine.fields import FIELDS, build_schema, is_authorized
from modules.prisma_engine.queue_manager import (
    STALE_HEARTBEAT_AFTER,
    get_collector_health_panel,
    get_queue_metrics,
    is_study_stale,
    is_worker_running,
    reap_stale_prisma_studies,
    trigger_queue_worker,
)
from modules.studio.agency import accessible_tenants
from modules.studio.instagram_analytics import resolve_authorized_tenant

logger = logging.getLogger("prisma.router")

router = APIRouter(prefix="/api/prisma", tags=["Motor PRISMA - Inteligencia de Mercado"])

RUNNING_STATUSES = {"queued", "pending", "extracting", "cleaning", "analyzing", "synthesizing"}
STALE_AFTER = STALE_HEARTBEAT_AFTER

_TABLES_READY = False


def _ensure_tables() -> None:
    global _TABLES_READY
    if _TABLES_READY:
        return
    try:
        from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
        ensure_prisma_v3_s1_schema(engine)
        _TABLES_READY = True
    except Exception as exc:  # pragma: no cover - depende do banco
        logger.warning("Nao foi possivel garantir as tabelas do PRISMA: %s", exc)


class LaunchPayload(BaseModel):
    depth: Optional[str] = None  # essencial | avancado | profundo (padrao: valor do briefing)
    tenant_id: Optional[int] = None
    data_authorization: Optional[bool] = None


def _tenant_for(db: Session, user: User, tenant_id: Optional[int] = None) -> Tenant:
    try:
        return resolve_authorized_tenant(db, user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError:
        raise HTTPException(status_code=404, detail="Tenant não configurado.")


def _briefing_values(db: Session, tenant: Tenant) -> Dict[str, str]:
    from routers.business_memory import _merge_study_values

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = (briefing.raw_data or {}) if briefing else {}
    return _merge_study_values(tenant, raw)


def _is_prisma(study: PersonaStudy) -> bool:
    cfg = study.platforms_config or {}
    return isinstance(cfg, dict) and cfg.get("method") == "PRISMA"


def _as_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _study_view(study: PersonaStudy, include_result: bool, db: Optional[Session] = None) -> Dict[str, Any]:
    result = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    if is_study_stale(study, stale_after=STALE_AFTER):
        if db is not None:
            reap_stale_prisma_studies(db, tenant_id=study.tenant_id, stale_after=STALE_AFTER)
            db.refresh(study)
            status = study.status
            phase = study.phase
        else:
            status, phase = "error", "Execução interrompida (tempo excedido ou servidor reiniciado). Inicie novamente."
    else:
        status = study.status
        phase = study.phase

    queue_metrics: Dict[str, Any] = {}
    active_contract = "v3"
    if db:
        queue_metrics = get_queue_metrics(study.id, db)
        try:
            from modules.prisma_engine.flags import V1_COMPAT_RETENTION_RELEASES, is_prisma_flag_enabled
            brief = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == study.tenant_id).first()
            raw_b = (brief.raw_data or {}) if brief and isinstance(brief.raw_data, dict) else {}
            active_contract = "v3" if is_prisma_flag_enabled("PRISMA_V3_DEFAULT", raw_data=raw_b) else "v1"
        except Exception:
            active_contract = "v3"
    else:
        from modules.prisma_engine.flags import V1_COMPAT_RETENTION_RELEASES

    view: Dict[str, Any] = {
        "id": study.id,
        "status": status,
        "phase": phase,
        "depth": (study.platforms_config or {}).get("depth"),
        "schema_version": 1 if active_contract == "v1" else (study.schema_version or result.get("schema_version") or 2),
        "active_contract": active_contract,
        "v1_compat_retained_releases": V1_COMPAT_RETENTION_RELEASES,
        "lake_path": getattr(study, "lake_path", None) or ((result.get("stats") or {}).get("lake_summary") or {}).get("silver_parquet"),
        "confidence_report": None if active_contract == "v1" else (study.confidence_report or result.get("confidence_report")),
        "progress": result.get("progress") or {},
        "stats": result.get("stats") or {},
        "quality_gate": (result.get("audit") or {}).get("quality_gate"),
        "created_at": study.created_at.isoformat() if study.created_at else None,
        "completed_at": study.completed_at.isoformat() if study.completed_at else None,
        "error": study.error_log,
        "queue_position": queue_metrics.get("queue_position", 0),
        "people_ahead": queue_metrics.get("people_ahead", 0),
        "estimated_minutes": queue_metrics.get("estimated_minutes", 0),
        "queue_total": queue_metrics.get("queue_total", 0),
        "is_processing_now": queue_metrics.get("is_processing_now", False),
        "queue_message": queue_metrics.get("queue_message", ""),
    }
    if include_result:
        from modules.prisma_engine.dossier_store import get_dossier_view
        projected_res = get_dossier_view(study, version="v1_strict" if active_contract == "v1" else "v3")
        view["result"] = {k: v for k, v in projected_res.items() if k != "progress"}
    return view


@router.get("/schema")
def get_schema():
    """Esquema do briefing modular PRISMA (passos, campos, tipos de negocio e profundidades)."""
    return build_schema()


@router.get("/taxonomy")
def get_prisma_taxonomy(
    db: Session = Depends(get_db),
):
    """
    Árvore completa de Taxonomia Canônica Marco Zero (16 Macro-Nichos × 148+ Subnichos + opção 'Outro').
    Inclui automaticamente subnichos vindos de 'Outro' promovidos a `canonical` (>= 2 clientes validados).
    """
    _ensure_tables()
    from modules.prisma_engine.taxonomy import get_public_taxonomy_tree
    return get_public_taxonomy_tree(db)


@router.get("/taxonomy/pre-study", dependencies=[Depends(require_active_access)])
def get_prisma_subniche_pre_study(
    macro_slug: Optional[str] = Query(None),
    subniche_slug: Optional[str] = Query(None),
    custom_label: Optional[str] = Query(None),
    fallback_niche: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retorna o Pré-Estudo Macro + Micro (`PrismaSubnicheDossier`) do subnicho selecionado
    (ou resolve/cria o nó se o cliente escolheu 'Outro').
    """
    _ensure_tables()
    from modules.prisma_engine.subniche_memory import load_subniche_pre_study
    return load_subniche_pre_study(
        db,
        macro_slug=macro_slug,
        subniche_slug=subniche_slug,
        custom_label=custom_label,
        fallback_niche_text=fallback_niche,
    )


@router.get("/briefing/integrity", dependencies=[Depends(require_active_access)])
def briefing_integrity(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for(db, current_user, tenant_id=tenant_id)
    values = _briefing_values(db, tenant)
    missing_req = prisma_briefing.missing_required(values)
    label_map = {f.key: f.label for f in FIELDS}
    return {
        "warnings": prisma_briefing.check_integrity(values),
        "missing_required": missing_req,
        "missing_labels": [label_map.get(k, k) for k in missing_req],
    }


@router.post("/studies", status_code=202)
def launch_study(
    payload: LaunchPayload,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_feature("persona_study")),
    db: Session = Depends(get_db),
):
    """Cria o estudo a partir do briefing salvo e executa o pipeline PRISMA em background."""
    _ensure_tables()
    tenant = _tenant_for(db, current_user, tenant_id=payload.tenant_id)
    values = prisma_briefing.normalize(_briefing_values(db, tenant))

    if payload.data_authorization is True and not is_authorized(values.get("data_authorization")):
        briefing_row = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        if not briefing_row:
            briefing_row = ClientBriefing(tenant_id=tenant.id, raw_data={}, answers={})
            db.add(briefing_row)
            db.flush()
        raw = dict(briefing_row.raw_data or {})
        draft = dict(raw.get("study_draft") or {})
        fields = dict(draft.get("fields") or {})
        fields["data_authorization"] = "sim"
        draft["fields"] = fields
        draft["saved_at"] = datetime.now(timezone.utc).isoformat()
        raw["study_draft"] = draft
        raw["data_authorization"] = "sim"
        briefing_row.raw_data = raw
        db.flush()
        values["data_authorization"] = "sim"

    label_map = {f.key: f.label for f in FIELDS}
    missing = prisma_briefing.missing_required(values)
    if missing:
        raise HTTPException(status_code=422, detail={
            "message": "Preencha os campos obrigatórios do briefing antes de iniciar o estudo.",
            "missing_required": missing,
            "missing_labels": [label_map.get(k, k) for k in missing],
        })
    if not is_authorized(values.get("data_authorization")):
        raise HTTPException(status_code=422, detail={
            "message": "É necessário autorizar a coleta pública e agregada de dados.",
            "missing_required": ["data_authorization"],
            "missing_labels": [label_map.get("data_authorization", "Autorização para Mineração Pública Agregada")],
        })

    # Persiste erro em estudos PRISMA órfãos/expirados antes da trava de duplicidade
    reap_stale_prisma_studies(db, tenant_id=tenant.id, stale_after=STALE_AFTER)

    # Evita disparos duplicados enquanto outro estudo PRISMA do tenant ainda esta rodando
    recent = (
        db.query(PersonaStudy)
        .filter(PersonaStudy.tenant_id == tenant.id)
        .order_by(PersonaStudy.id.desc())
        .limit(10)
        .all()
    )
    for study in recent:
        if _is_prisma(study) and _study_view(study, False, db=db)["status"] in RUNNING_STATUSES:
            if study.status in ("queued", "pending") and not is_worker_running():
                trigger_queue_worker()
            raise HTTPException(status_code=409, detail={
                "message": "Já existe um estudo em andamento.",
                "study_id": study.id,
                "status": study.status,
                "phase": study.phase,
            })

    depth = (payload.depth or values.get("research_depth") or "essencial").lower()
    if depth not in ("essencial", "avancado", "profundo"):
        depth = "essencial"

    # Sprint S7: Tier 'Dossiê Profundo' exige entitlement `consultoria_dossiers` e respeita cota mensal
    if depth == "profundo":
        from modules.prisma_engine.deep_dossier import (
            DeepDossierEntitlementError,
            DeepDossierQuotaExceededError,
            enforce_deep_dossier_access_and_quota,
        )
        try:
            enforce_deep_dossier_access_and_quota(db, user=current_user, tenant=tenant, requested_depth=depth)
        except DeepDossierEntitlementError as ent_exc:
            raise HTTPException(status_code=403, detail=str(ent_exc))
        except DeepDossierQuotaExceededError as q_exc:
            raise HTTPException(status_code=429, detail=str(q_exc))

    kwargs = prisma_briefing.to_persona_study_kwargs(values, tenant.id)
    kwargs["platforms_config"] = {**kwargs["platforms_config"], "depth": depth}
    study = PersonaStudy(
        **kwargs,
        depth_tier=depth,
        target_volume=0,
        status="queued",
        phase="PRISMA · Na fila de processamento",
        started_at=None,
    )
    db.add(study)
    db.commit()
    db.refresh(study)

    # Aciona o worker sequencial (respeita 1 por vez para não estourar quotas de APIs)
    trigger_queue_worker()

    metrics = get_queue_metrics(study.id, db)

    return {
        "study_id": study.id,
        "status": study.status,
        "phase": study.phase,
        "depth": depth,
        "integrity_warnings": prisma_briefing.check_integrity(values),
        "queue_position": metrics["queue_position"],
        "people_ahead": metrics["people_ahead"],
        "estimated_minutes": metrics["estimated_minutes"],
        "queue_message": metrics["queue_message"],
        "queue_total": metrics["queue_total"],
    }


@router.get("/studies/latest", dependencies=[Depends(require_active_access)])
def latest_study(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant = _tenant_for(db, current_user, tenant_id=tenant_id)
    study = get_latest_study_attempt(db, tenant.id, prisma_only=True)
    if study:
        return _study_view(study, include_result=study.status in ("complete", "completed"), db=db)
    return None


# =====================================================================
# P1.4: MEMÓRIA ESTRATÉGICA CONTÍNUA ("O QUE MUDOU NO SEU MERCADO")
# =====================================================================
@router.get("/studies/diff", dependencies=[Depends(require_active_access)])
def get_prisma_study_temporal_diff(
    tenant_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Compara os dois diagnósticos concluídos mais recentes para evidenciar mudanças de mercado."""
    from modules.prisma_engine.study_diff import compute_study_temporal_diff

    if tenant_id is not None:
        try:
            tenant = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))
        except LookupError:
            tenant = None
    else:
        tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()

    if not tenant:
        return {
            "has_comparison": False,
            "status": "no_studies",
            "summary": "Conclua seu primeiro diagnóstico de mercado para iniciar a memória estratégica contínua.",
            "changes": {},
        }
    return compute_study_temporal_diff(db, tenant.id)


@router.get("/collectors/health", dependencies=[Depends(require_active_access)])
def collectors_health(
    study_id: Optional[int] = Query(None),
    tenant_id: Optional[int] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Painel de saúde por fonte (`prisma_collector_runs`) do tenant atual."""
    _ensure_tables()
    tenant = _tenant_for(db, current_user, tenant_id=tenant_id)
    if study_id is not None:
        _owned_study(db, current_user, study_id)
    return get_collector_health_panel(db, tenant_id=tenant.id, study_id=study_id, limit=limit)


def _owned_study(db: Session, user: User, study_id: int) -> PersonaStudy:
    allowed_ids = {t.id for t in accessible_tenants(db, user)}
    study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
    if not study or not _is_prisma(study):
        raise HTTPException(status_code=404, detail="Estudo PRISMA não encontrado.")
    if study.tenant_id not in allowed_ids:
        raise HTTPException(status_code=403, detail="Sem permissão para acessar este estudo PRISMA.")
    return study


@router.get("/studies/{study_id}")
def get_study(
    study_id: int,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    return _study_view(_owned_study(db, current_user, study_id), include_result=True, db=db)


@router.get("/studies/{study_id}/evidence")
@router.get("/studies/{study_id}/evidences", include_in_schema=False)
def get_evidence(
    study_id: int,
    territory: Optional[str] = Query(None),
    confidence: Optional[str] = Query(None),
    evidence_type: Optional[str] = Query(None),
    code: Optional[str] = Query(None, description="Lista de codigos separados por virgula (ex.: E001,E014)"),
    limit: int = Query(50, ge=1, le=300),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Base de evidencias de um estudo: permite abrir 'Por que isso foi recomendado?'."""
    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    query = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id)
    if territory:
        query = query.filter(PrismaEvidence.territory == territory)
    if confidence:
        query = query.filter(PrismaEvidence.confidence == confidence)
    if evidence_type:
        query = query.filter(PrismaEvidence.evidence_type == evidence_type)
    if code:
        codes: List[str] = [c.strip().upper() for c in code.split(",") if c.strip()]
        query = query.filter(PrismaEvidence.code.in_(codes))
    total = query.count()
    rows = query.order_by(PrismaEvidence.code.asc()).offset(offset).limit(limit).all()
    return {
        "total": total,
        "items": [
            {
                "code": r.code,
                "territory": r.territory,
                "platform": r.platform,
                "source_url": r.source_url,
                "source_title": r.source_title,
                "query": r.query,
                "published_at": r.published_at,
                "evidence_type": r.evidence_type,
                "context": r.context,
                "excerpt": r.excerpt,
                "classification": r.classification,
                "interpretation": r.interpretation,
                "contradiction": r.contradiction,
                "confidence": r.confidence,
                "strategic_use": r.strategic_use,
                "weight": r.weight,
                "lang": getattr(r, "lang", None) or "pt",
                "licence_basis": getattr(r, "licence_basis", None) or "public_osint_lgpd_anonymized",
                "lake_ref": getattr(r, "lake_ref", None),
                "emotion": getattr(r, "emotion_json", None) or {},
                "claim_ids": getattr(r, "claim_ids", None) or [],
            }
            for r in rows
        ],
    }


@router.get("/studies/{study_id}/lake")
def get_study_lake_analytics(
    study_id: int,
    q: Optional[str] = Query(None, description="Consulta semântica opcional no índice vetorial do estudo"),
    limit: int = Query(8, ge=1, le=30),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """
    Consulta analítica do Data Lake Silver (DuckDB + Parquet) e busca semântica vetorial (ChromaDB) do estudo (S2).
    """
    from modules.prisma_engine.collectors.apify_budget import ApifyQuotaController
    from modules.prisma_engine.lake import PrismaDataLake
    from modules.prisma_engine.vector_store import PrismaVectorStore

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    lake = PrismaDataLake()
    summary = lake.query_study_silver_summary(tenant_id=study.tenant_id, study_id=study.id)
    result_dict = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    lake_meta = (result_dict.get("stats") or {}).get("lake_summary") or {}
    apify_budget = ApifyQuotaController().status_summary(study.id)

    semantic_matches: List[Dict[str, Any]] = []
    if q and q.strip():
        vs = PrismaVectorStore()
        semantic_matches = vs.semantic_search_study(study.id, q.strip(), n_results=limit)

    return {
        "study_id": study.id,
        "lake_path": getattr(study, "lake_path", None) or lake_meta.get("silver_parquet"),
        "medallion": summary,
        "lake_summary": lake_meta,
        "apify_budget": apify_budget,
        "semantic_matches": semantic_matches,
    }


@router.get("/studies/{study_id}/claims")
def get_study_claims(
    study_id: int,
    status_filter: Optional[str] = Query(None, alias="status"),
    pillar: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Retorna o Claim Ledger (`prisma_claims`) e o relatório de confiança do estudo."""
    from modules.prisma_engine.claims import (
        generate_claims_for_study,
        serialize_claims_for_study,
    )

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    items = serialize_claims_for_study(db, study.id)

    # Backfill sob demanda para estudos v1 antigos já concluídos que ainda não tinham claims materializados
    if not items and study.status in ("complete", "completed") and isinstance(study.synthesis_result, dict):
        _claims_objs, conf_rep = generate_claims_for_study(db, study, study.synthesis_result)
        study.confidence_report = conf_rep
        db.commit()
        items = serialize_claims_for_study(db, study.id)

    if status_filter:
        items = [c for c in items if c.get("status") == status_filter]
    if pillar:
        items = [c for c in items if c.get("pillar") == pillar]

    return {
        "study_id": study.id,
        "total": len(items),
        "confidence_report": study.confidence_report or (study.synthesis_result or {}).get("confidence_report"),
        "items": items,
    }


@router.get("/studies/{study_id}/markdown")
def get_markdown(
    study_id: int,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    from modules.prisma_engine.render import render_markdown

    study = _owned_study(db, current_user, study_id)
    if study.status != "complete" or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    return {"markdown": render_markdown(study.synthesis_result)}


@router.get("/studies/{study_id}/complete-modules", dependencies=[Depends(require_active_access)])
def get_complete_modules(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna o Estudo PRISMA Completo estruturado em 6 Módulos Estratégicos + Evidências [E0xx]."""
    from modules.prisma_engine.complete_study_adapter import build_prisma_complete_modules

    study = _owned_study(db, current_user, study_id)
    if study.status not in ("complete", "completed") or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    return build_prisma_complete_modules(study, tenant, evidences)


@router.get("/studies/{study_id}/editorial-html", response_class=HTMLResponse, dependencies=[Depends(require_active_access)])
def get_editorial_html(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Renderiza a versão HTML editorial oficial VRTICE dos 6 Módulos do Estudo PRISMA Completo."""
    from modules.exports.prisma_complete_pdf import build_prisma_complete_html
    from modules.prisma_engine.complete_study_adapter import build_prisma_complete_modules

    study = _owned_study(db, current_user, study_id)
    if study.status not in ("complete", "completed") or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    payload = build_prisma_complete_modules(study, tenant, evidences)
    return HTMLResponse(content=build_prisma_complete_html(payload))


@router.get("/studies/{study_id}/editorial-pdf", dependencies=[Depends(require_active_access)])
def get_editorial_pdf(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Compila e baixa o PDF editorial oficial VRTICE do Estudo PRISMA Completo."""
    from modules.exports.prisma_complete_pdf import render_prisma_complete_pdf_bytes
    from modules.prisma_engine.complete_study_adapter import build_prisma_complete_modules

    study = _owned_study(db, current_user, study_id)
    if study.status not in ("complete", "completed") or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    payload = build_prisma_complete_modules(study, tenant, evidences)
    pdf_bytes, filename = render_prisma_complete_pdf_bytes(payload)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# =====================================================================
# SPRINT S3: MINI-FERRAMENTA DE ANOTAÇÃO HUMANA & SWIPE PROFILES
# =====================================================================

class AnnotationReviewPayload(BaseModel):
    decision: str  # approve | correct | reject
    human_labels: Optional[Dict[str, Any]] = None
    review_notes: Optional[str] = None


@router.post("/studies/{study_id}/annotations/seed")
def seed_study_annotations(
    study_id: int,
    max_items: int = Query(20, ge=1, le=60),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Enfileira sinais do estudo em `prisma_annotations` para revisão humana supervisionada (S3)."""
    from modules.prisma_ml.annotation_tool import seed_annotations_for_study

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    items = seed_annotations_for_study(db, study_id=study.id, tenant_id=study.tenant_id, max_items=max_items)
    return {"study_id": study.id, "total": len(items), "items": items}


@router.get("/studies/{study_id}/annotations")
def list_study_annotations(
    study_id: int,
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Lista anotações (pendentes e revisadas) de um estudo PRISMA."""
    from database.marco_zero_models import PrismaAnnotation
    from modules.prisma_ml.annotation_tool import seed_annotations_for_study, serialize_annotation

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    q = db.query(PrismaAnnotation).filter(PrismaAnnotation.study_id == study.id)
    rows = q.order_by(PrismaAnnotation.id.asc()).all()
    if not rows:
        items = seed_annotations_for_study(db, study_id=study.id, tenant_id=study.tenant_id, max_items=15)
    else:
        items = [serialize_annotation(r) for r in rows]
    if status_filter:
        items = [it for it in items if it.get("status") == status_filter]
    return {"study_id": study.id, "total": len(items), "items": items}


@router.post("/annotations/{annotation_id}/review")
def submit_annotation_review(
    annotation_id: int,
    payload: AnnotationReviewPayload,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Aprova, corrige ou rejeita os rótulos de um sinal para compor o dataset do classificador."""
    from modules.prisma_ml.annotation_tool import review_annotation

    _ensure_tables()
    is_staff = (current_user.role or "").lower() in {"admin", "analyst", "manager", "gestor"}
    tenant_scope = None if is_staff else _tenant_for(db, current_user).id
    try:
        updated = review_annotation(
            db,
            annotation_id=annotation_id,
            reviewer_id=current_user.id,
            decision=payload.decision,
            human_labels=payload.human_labels,
            review_notes=payload.review_notes,
            tenant_id_scope=tenant_scope,
        )
        return {"success": True, "annotation": updated}
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except LookupError as le:
        raise HTTPException(status_code=404, detail=str(le))


@router.get("/annotations/dataset")
def get_verified_annotation_dataset(
    study_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Exporta o dataset supervisionado (`approved` + `corrected`) revisado por humanos (S3)."""
    from modules.prisma_ml.annotation_tool import export_classifier_dataset

    _ensure_tables()
    is_staff = (current_user.role or "").lower() in {"admin", "analyst", "manager", "gestor"}
    tenant_scope = None if is_staff else _tenant_for(db, current_user).id
    return export_classifier_dataset(db, tenant_id=tenant_scope, study_id=study_id)


# =====================================================================
# SPRINT S5: RADAR INTERNACIONAL, DIFUSÃO & PAUTA IMPORTADA NO ESTÚDIO
# =====================================================================

@router.get("/studies/{study_id}/international")
def get_study_international_radar(
    study_id: int,
    sync_radar: bool = Query(False),
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Retorna os Opportunity Briefs internacionais, defasagem de difusão e sazonalidade 12m do estudo (S5)."""
    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    syn = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    intl = syn.get("international") if isinstance(syn.get("international"), dict) else {}
    synced_count = 0
    if sync_radar and intl.get("briefs"):
        from modules.radar.engine import sync_international_briefs_to_opportunities
        synced_count = len(sync_international_briefs_to_opportunities(db, study.tenant_id, max_briefs=3))
    return {
        "study_id": study.id,
        "synced_opportunities_count": synced_count,
        **intl,
    }


@router.post("/studies/{study_id}/international/{brief_code}/import-to-studio")
def import_study_intl_brief_to_studio(
    study_id: int,
    brief_code: str,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Transforma um Opportunity Brief internacional em `Opportunity(origin='intl')` + `ContentAsset` Pauta Importada."""
    from modules.studio.editorial_blueprint import import_international_brief_to_studio

    _ensure_tables()
    tenant = _tenant_for(db, current_user)
    study = _owned_study(db, current_user, study_id)
    try:
        res = import_international_brief_to_studio(
            db,
            tenant=tenant,
            study=study,
            brief_code=brief_code,
        )
        return {"success": True, **res}
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


# =====================================================================
# SPRINT S6: BRAND GUARD VERIFICÁVEL & PAINEL DE PERSONA SINTÉTICA (RAG)
# =====================================================================

class BrandGuardCheckPayload(BaseModel):
    text: Optional[str] = None
    piece: Optional[Dict[str, Any]] = None
    threshold: float = 75.0


class SyntheticPersonaEvalPayload(BaseModel):
    candidates: List[Any]


@router.post("/studies/{study_id}/brand-guard")
def evaluate_study_brand_guard(
    study_id: int,
    payload: BrandGuardCheckPayload,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Audita um microtexto ou rascunho de peça contra o `brand_system` verificável do estudo (S6)."""
    from modules.prisma_ml.brand_guard import build_verifiable_brand_system, evaluate_brand_guard

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    syn = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    brand_sys = syn.get("brand_system") if isinstance(syn.get("brand_system"), dict) else {}
    if not brand_sys:
        brand_sys = build_verifiable_brand_system(
            {
                "study_name": study.study_name or "Estudo",
                "owner_name": study.owner_name or "Especialista",
                "unique_mechanism": study.unique_mechanism or "",
                "main_objection_from_clients": study.main_objection_from_clients or "",
            },
            persona_v2=syn.get("persona") or {},
            market_v2=syn.get("market") or {},
            phase_m=syn.get("fase_m") or {},
        )
    target = payload.piece if payload.piece is not None else (payload.text or "")
    report = evaluate_brand_guard(target, brand_sys, threshold=payload.threshold)
    return {
        "study_id": study.id,
        "brand_archetype": brand_sys.get("primary_archetype"),
        "regulatory_body": brand_sys.get("regulatory_body"),
        **report,
    }


@router.post("/studies/{study_id}/synthetic-panel")
def evaluate_study_synthetic_persona_panel(
    study_id: int,
    payload: SyntheticPersonaEvalPayload,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """
    Executa o Painel de Persona Sintética ancorado nas evidências reais (`PrismaEvidence`) do estudo (S6).
    Sempre retorna `is_hypothesis = True` e `historical_correlation_r` visível.
    """
    from database.models import PrismaEvidence
    from modules.prisma_ml.synthetic_persona import SyntheticPersonaPanel

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    if not payload.candidates:
        raise HTTPException(status_code=422, detail="Informe ao menos 1 gancho ou variação em 'candidates'.")

    syn = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    evidences = (
        db.query(PrismaEvidence)
        .filter(PrismaEvidence.study_id == study.id)
        .order_by(PrismaEvidence.weight.desc(), PrismaEvidence.id.asc())
        .limit(40)
        .all()
    )
    panel = SyntheticPersonaPanel()
    evaluation = panel.evaluate_candidates(
        payload.candidates[:12],
        persona_v2=syn.get("persona") or {},
        market_v2=syn.get("market") or {},
        brand_system=syn.get("brand_system") or {},
        phase_i=syn.get("fase_i") or {},
        evidences=evidences,
        db=db,
        tenant_id=study.tenant_id,
    )
    return {"study_id": study.id, **evaluation}


# =====================================================================
# SPRINT S7: DOSSIÊ PROFUNDO, CURADORIA HUMANA, RED TEAM, ANEXO H & ESTUDO DELTA
# =====================================================================

class ClaimCuratePayload(BaseModel):
    action: str  # approve | edit | downgrade_hypothesis | reject
    edited_text: Optional[str] = None
    notes: Optional[str] = None


class StudyCurationSignoffPayload(BaseModel):
    curator_notes: Optional[str] = None


class DeltaStudyPayload(BaseModel):
    run_inline: bool = False
    enqueue_worker: bool = True


@router.get("/deep-dossier/quota")
def get_deep_dossier_quota_endpoint(
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Retorna elegibilidade (`consultoria_dossiers`) e saldo mensal de Dossiês Profundos do workspace (S7)."""
    from modules.prisma_engine.deep_dossier import get_deep_dossier_quota_status

    _ensure_tables()
    tenant = _tenant_for(db, current_user)
    return get_deep_dossier_quota_status(db, user=current_user, tenant=tenant)


@router.post("/studies/delta", status_code=202)
def launch_delta_study_endpoint(
    payload: Optional[DeltaStudyPayload] = None,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_feature("persona_study")),
    db: Session = Depends(get_db),
):
    """
    Dispara um **Estudo Delta** rápido a partir do último estudo PRISMA concluído quando o cliente
    atualiza campos estratégicos em `Meu Negócio` (`stale == True`), reaproveitando a base Silver anterior.
    """
    from modules.prisma_engine.dossier_store import get_latest_dossier

    _ensure_tables()
    tenant = _tenant_for(db, current_user)
    prev_study = get_latest_dossier(db, tenant.id, only_completed=True)
    if not prev_study:
        raise HTTPException(
            status_code=409,
            detail="Nenhum estudo PRISMA anterior concluído para servir de base ao Estudo Delta.",
        )

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = (briefing.raw_data or {}) if briefing else {}
    changed_fields = list(raw.get("prisma_stale_changed_fields") or [])

    values = prisma_briefing.normalize(_briefing_values(db, tenant))
    kwargs = prisma_briefing.to_persona_study_kwargs(values, tenant.id)
    prev_depth = (prev_study.depth_tier or (prev_study.platforms_config or {}).get("depth") or "essencial").lower()
    delta_depth = "avancado" if prev_depth == "profundo" else prev_depth
    kwargs["platforms_config"] = {
        **kwargs.get("platforms_config", {}),
        "method": "PRISMA",
        "depth": delta_depth,
        "is_delta_study": True,
        "parent_study_id": prev_study.id,
        "delta_changed_fields": changed_fields,
    }
    if not kwargs.get("study_name"):
        kwargs["study_name"] = prev_study.study_name or f"Estudo Delta · {tenant.name}"
    if not kwargs.get("owner_name"):
        kwargs["owner_name"] = prev_study.owner_name or current_user.name or "Especialista"

    kwargs["parent_study_id"] = prev_study.id
    kwargs["depth_tier"] = delta_depth
    kwargs["macro_niche_slug"] = kwargs.get("macro_niche_slug") or tenant.macro_niche_slug or prev_study.macro_niche_slug
    kwargs["subniche_slug"] = kwargs.get("subniche_slug") or tenant.subniche_slug or prev_study.subniche_slug
    kwargs["custom_niche_label"] = kwargs.get("custom_niche_label") or tenant.custom_niche_label or prev_study.custom_niche_label

    delta_study = PersonaStudy(
        **kwargs,
        target_volume=0,
        status="queued",
        phase="PRISMA Delta · Reconciliando alterações do Meu Negócio",
        started_at=None,
    )
    db.add(delta_study)
    db.commit()
    db.refresh(delta_study)

    if payload and payload.run_inline:
        from modules.prisma_engine.pipeline import PrismaPipeline
        pipe = PrismaPipeline(db)
        pipe.run(delta_study.id)
        db.refresh(delta_study)
    elif payload is None or payload.enqueue_worker:
        trigger_queue_worker()

    return {
        "study_id": delta_study.id,
        "parent_study_id": prev_study.id,
        "is_delta_study": True,
        "delta_changed_fields": changed_fields,
        "status": delta_study.status,
        "phase": delta_study.phase,
    }


@router.get("/studies/{study_id}/annex-h")
def get_study_annex_h_endpoint(
    study_id: int,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Retorna o Anexo H completo (Krippendorff α, Saturação, Auditoria de Claims, Red Team e Limitações)."""
    from database.marco_zero_models import PrismaClaim
    from modules.prisma_ml.validation_annex import build_annex_h_report

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    syn = dict(study.synthesis_result or {})
    if isinstance(syn.get("annex_h"), dict) and syn["annex_h"].get("gates_table"):
        return {"study_id": study.id, **syn["annex_h"]}

    claims = db.query(PrismaClaim).filter(PrismaClaim.study_id == study.id).all()
    evs = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    annex_h = build_annex_h_report(db, study=study, synthesis_result=syn, claims=claims, evidences=evs)
    syn["annex_h"] = annex_h
    study.synthesis_result = syn
    db.commit()
    return {"study_id": study.id, **annex_h}


@router.post("/studies/{study_id}/red-team")
def run_study_red_team_endpoint(
    study_id: int,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Executa ou reexecuta o Agente Red Team e a auditoria de suporte sobre os claims do estudo (S7)."""
    from modules.prisma_engine.deep_dossier import _refresh_study_validation_snapshots
    from modules.prisma_engine.red_team import audit_claims_support, run_red_team_on_study_claims

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    rt_summary = run_red_team_on_study_claims(db, study_id=study.id)
    _refresh_study_validation_snapshots(db, study)
    audit = audit_claims_support(db, study_ids=[study.id], sample_limit=50)
    db.commit()
    return {
        "study_id": study.id,
        "red_team": rt_summary,
        "claims_audit": audit,
    }


@router.post("/studies/{study_id}/claims/{claim_code}/curate")
def curate_study_claim_endpoint(
    study_id: int,
    claim_code: str,
    payload: ClaimCuratePayload,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Curadoria humana especialista sobre um Claim individual do Dossiê PRISMA (S7)."""
    from modules.prisma_engine.deep_dossier import curate_study_claim

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    try:
        return curate_study_claim(
            db,
            study=study,
            claim_code=claim_code,
            curator_user=current_user,
            action=payload.action,
            edited_text=payload.edited_text,
            notes=payload.notes,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.post("/studies/{study_id}/curate-signoff")
def signoff_study_curation_endpoint(
    study_id: int,
    payload: StudyCurationSignoffPayload,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Chancela final da Curadoria Humana Especialista no Dossiê Profundo (S7)."""
    from modules.prisma_engine.deep_dossier import signoff_study_human_curation

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    return signoff_study_human_curation(
        db,
        study=study,
        curator_user=current_user,
        curator_notes=payload.curator_notes,
    )


class IngestEvidenceItemPayload(BaseModel):
    excerpt: str
    platform: Optional[str] = None
    territory: Optional[str] = "voz_consumidor"
    evidence_type: Optional[str] = None
    source_title: Optional[str] = None
    source_url: Optional[str] = None
    query: Optional[str] = None
    published_at: Optional[str] = None
    context: Optional[str] = None
    weight: Optional[int] = None
    lang: Optional[str] = "pt"
    participant_id: Optional[str] = None


class IngestStructuredEvidencePayload(BaseModel):
    source_class: str = "A_primary"  # A_primary | B_internal
    has_quant_experiment: bool = False
    items: List[IngestEvidenceItemPayload]


@router.post("/studies/{study_id}/ingest-evidence")
def ingest_primary_or_internal_evidence_endpoint(
    study_id: int,
    payload: IngestStructuredEvidencePayload,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Ingere relatos primários (Classe A) ou dados internos (Classe B) e recalcula Charter/Graph/Gate."""
    from modules.prisma_engine.primary_ingestion import ingest_structured_evidence

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    if payload.source_class not in ("A_primary", "B_internal"):
        raise HTTPException(status_code=422, detail="source_class deve ser 'A_primary' ou 'B_internal'.")
    return ingest_structured_evidence(
        db,
        study=study,
        items=[it.model_dump() for it in payload.items],
        source_class=payload.source_class,
        has_quant_experiment=payload.has_quant_experiment,
    )


@router.get("/studies/{study_id}/field-instruments")
def get_study_field_instruments_endpoint(
    study_id: int,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Gera roteiro JTBD Switch Interview e desenho MaxDiff para coleta primária Classe A."""
    from modules.prisma_engine.primary_ingestion import generate_field_instruments

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    syn = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    briefing = syn.get("briefing_summary") or {
        "study_name": study.study_name,
        "desired_audience_profile": study.desired_audience_profile,
    }
    return generate_field_instruments(
        briefing,
        harvest_plan=(syn.get("enrichment_v2") or {}).get("harvest_plan"),
        claims=syn.get("claims") or [],
    )


# =====================================================================
# SPRINT S8: FLYWHEEL CONTÍNUO, FLAGS POR TENANT (`PRISMA_V3_DEFAULT`) & ROLLBACK
# =====================================================================

class PrismaFlagsUpdatePayload(BaseModel):
    flags: Dict[str, bool]


class FlywheelRetrainPayload(BaseModel):
    min_auc_gate: float = 0.70


@router.get("/flags")
def get_prisma_flags_endpoint(
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Retorna o estado ativo das feature flags PRISMA v3 do workspace (`PRISMA_V3_DEFAULT` e retenção v1)."""
    from modules.prisma_engine.flags import get_tenant_prisma_flags

    _ensure_tables()
    tenant = _tenant_for(db, current_user)
    return get_tenant_prisma_flags(db, tenant.id)


@router.put("/flags")
def update_prisma_flags_endpoint(
    payload: PrismaFlagsUpdatePayload,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Atualiza flags PRISMA v3 por tenant (ex.: desligar `PRISMA_V3_DEFAULT=False` faz rollback imediato ao v1)."""
    from modules.prisma_engine.flags import set_tenant_prisma_flags

    _ensure_tables()
    tenant = _tenant_for(db, current_user)
    return set_tenant_prisma_flags(db, tenant.id, payload.flags)


@router.get("/flywheel/status")
def get_flywheel_status_endpoint(
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Retorna o status vivo do Flywheel PRISMA v3, modelos campeões ativos e KPIs de integração (§8)."""
    from modules.prisma_ml.flywheel import get_flywheel_status_summary

    _ensure_tables()
    tenant = _tenant_for(db, current_user)
    return get_flywheel_status_summary(db, tenant_id=tenant.id)


@router.post("/flywheel/retrain")
def trigger_flywheel_retrain_endpoint(
    payload: Optional[FlywheelRetrainPayload] = None,
    current_user: User = Depends(get_current_user),
    _access=Depends(require_active_access),
    db: Session = Depends(get_db),
):
    """Dispara sob demanda um ciclo idempotente do Flywheel PRISMA v3 para o workspace autenticado."""
    from modules.prisma_ml.flywheel import run_flywheel_retraining_cycle

    _ensure_tables()
    tenant = _tenant_for(db, current_user)
    min_gate = float(payload.min_auc_gate) if payload else 0.70
    return run_flywheel_retraining_cycle(db, tenant_id=tenant.id, min_auc_gate=min_gate)


# =====================================================================
# FASE 4 PRISMA 2.0: DECISION LEARNING LOOP CAUSAL
# =====================================================================

class DecisionOutcomePayload(BaseModel):
    experiment_code: str
    outcome: str  # validated | refuted | inconclusive
    metric_observed: str
    baseline_value: Optional[float] = None
    sample_size: int = 0
    target_decision_code: Optional[str] = None
    notes: str = ""


@router.post("/studies/{study_id}/decision-loop/outcomes", dependencies=[Depends(require_active_access)])
def post_decision_loop_outcome(
    study_id: int,
    payload: DecisionOutcomePayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Registra resultado empírico de experimento e atualiza o Evidence Graph (Fase 4 PRISMA 2.0)."""
    from modules.prisma_engine.decision_loop import record_experiment_outcome

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    try:
        return record_experiment_outcome(
            db,
            study_id=study.id,
            experiment_code=payload.experiment_code,
            outcome=payload.outcome,
            metric_observed=payload.metric_observed,
            baseline_value=payload.baseline_value,
            sample_size=payload.sample_size,
            target_decision_code=payload.target_decision_code,
            notes=payload.notes,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/studies/{study_id}/decision-loop/summary", dependencies=[Depends(require_active_access)])
def get_decision_loop_summary_endpoint(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna o resumo causal de decisões ativas, em revisão e taxa de validação empírica."""
    from modules.prisma_engine.decision_loop import get_decision_learning_summary

    _ensure_tables()
    study = _owned_study(db, current_user, study_id)
    return get_decision_learning_summary(db, study_id=study.id)


# =====================================================================
# FASE 5 PRISMA 2.0: STRATEGIC INTELLIGENCE BOOK (4 PEÇAS · 11 PARTES)
# =====================================================================

@router.get("/studies/{study_id}/strategic-book", dependencies=[Depends(require_active_access)])
def get_strategic_intelligence_book(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna o Strategic Intelligence Book completo (4 Peças · 11 Partes Editoriais)."""
    from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
    from modules.prisma_engine.decision_loop import get_decision_learning_summary

    study = _owned_study(db, current_user, study_id)
    if study.status not in ("complete", "completed") or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    dec_summary = get_decision_learning_summary(db, study_id=study.id)
    return build_strategic_intelligence_book(study, tenant, evidences, decision_summary=dec_summary)


@router.get("/studies/{study_id}/strategic-book/markdown", dependencies=[Depends(require_active_access)])
def get_strategic_intelligence_book_markdown(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Renderiza o Strategic Intelligence Book em Markdown auditável."""
    from modules.exports.prisma_book_pdf import build_strategic_book_markdown
    from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
    from modules.prisma_engine.decision_loop import get_decision_learning_summary

    study = _owned_study(db, current_user, study_id)
    if study.status not in ("complete", "completed") or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    book = build_strategic_intelligence_book(
        study, tenant, evidences, decision_summary=get_decision_learning_summary(db, study_id=study.id)
    )
    return {"markdown": build_strategic_book_markdown(book)}


@router.get("/studies/{study_id}/strategic-book/html", response_class=HTMLResponse, dependencies=[Depends(require_active_access)])
def get_strategic_intelligence_book_html(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Renderiza o Strategic Intelligence Book em HTML editorial oficial VRTICE."""
    from modules.exports.prisma_book_pdf import build_strategic_book_html
    from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
    from modules.prisma_engine.decision_loop import get_decision_learning_summary

    study = _owned_study(db, current_user, study_id)
    if study.status not in ("complete", "completed") or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    book = build_strategic_intelligence_book(
        study, tenant, evidences, decision_summary=get_decision_learning_summary(db, study_id=study.id)
    )
    return HTMLResponse(content=build_strategic_book_html(book))


@router.get("/studies/{study_id}/strategic-book/pdf", dependencies=[Depends(require_active_access)])
def get_strategic_intelligence_book_pdf(
    study_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Compila e baixa o PDF editorial oficial VRTICE do Strategic Intelligence Book."""
    from modules.exports.prisma_book_pdf import render_strategic_book_pdf_bytes
    from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
    from modules.prisma_engine.decision_loop import get_decision_learning_summary

    study = _owned_study(db, current_user, study_id)
    if study.status not in ("complete", "completed") or not isinstance(study.synthesis_result, dict):
        raise HTTPException(status_code=409, detail="O estudo ainda não foi concluído.")
    tenant = db.query(Tenant).filter(Tenant.id == study.tenant_id).first()
    evidences = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    book = build_strategic_intelligence_book(
        study, tenant, evidences, decision_summary=get_decision_learning_summary(db, study_id=study.id)
    )
    pdf_bytes, filename = render_strategic_book_pdf_bytes(book)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

