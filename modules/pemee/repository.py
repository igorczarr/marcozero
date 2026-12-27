"""PEMEE — Repositorio SQLAlchemy estritamente escopado por tenant_id e project_id."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import text
from sqlalchemy.orm import Session

from database.pemee_models import (
    PemeeCompetitor,
    PemeeCreativeAsset,
    PemeeGateEvaluation,
    PemeeObservation,
    PemeeOffer,
    PemeeProject,
    PemeeQuestion,
    PemeeSource,
    PemeeSourceSnapshot,
)
from modules.pemee.constitution import GateEvaluation
from modules.pemee.schemas import (
    Competitor,
    CreativeAsset,
    Observation,
    OfferRecord,
    ResearchProject,
    ResearchQuestion,
    SourceRecord,
    SourceSnapshot,
)
from modules.pemee.source_catalog import assert_source_allowed


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def _merge_unique(existing: List[str], incoming: List[str]) -> List[str]:
    seen = {x.strip().lower() for x in existing if isinstance(x, str) and x.strip()}
    merged = list(existing)
    for item in incoming:
        clean = item.strip()
        if clean and clean.lower() not in seen:
            seen.add(clean.lower())
            merged.append(clean)
    return merged


def set_pemee_rls_scope(db: Session, tenant_id: int, project_id: str) -> None:
    """Aplica variaveis de sessao GUC para RLS estrito no PostgreSQL (no-op em SQLite)."""
    bind = db.get_bind()
    if bind is not None and bind.dialect.name == "postgresql":
        db.execute(text("SELECT set_config('app.tenant_id', :tid, true)"), {"tid": str(int(tenant_id))})
        db.execute(text("SELECT set_config('app.project_id', :pid, true)"), {"pid": str(project_id)})


def upsert_project(db: Session, project: ResearchProject) -> PemeeProject:
    set_pemee_rls_scope(db, project.tenant_id, project.id)
    row = db.query(PemeeProject).filter_by(tenant_id=project.tenant_id, id=project.id).first()
    charter_data = project.charter.model_dump(mode="json") if project.charter else None
    if row is None:
        row = PemeeProject(
            id=project.id, tenant_id=project.tenant_id, slug=project.slug, name=project.name,
            category=project.category, is_pilot=project.is_pilot,
            current_step=project.current_step.value, charter_json=charter_data,
        )
        db.add(row)
    else:
        row.name, row.category, row.is_pilot = project.name, project.category, project.is_pilot
        row.current_step, row.charter_json, row.updated_at = project.current_step.value, charter_data, _utcnow()
    db.flush()
    return row


def get_project(db: Session, tenant_id: int, project_id: str) -> Optional[PemeeProject]:
    set_pemee_rls_scope(db, tenant_id, project_id)
    return db.query(PemeeProject).filter_by(tenant_id=tenant_id, id=project_id).first()


def save_question(db: Session, question: ResearchQuestion) -> PemeeQuestion:
    set_pemee_rls_scope(db, question.tenant_id, question.project_id)
    row = PemeeQuestion(
        id=question.id, tenant_id=question.tenant_id, project_id=question.project_id,
        question_text=question.question_text, dimension=question.dimension,
        priority=question.priority, selected_method_ids=list(question.selected_method_ids),
    )
    db.add(row)
    db.flush()
    return row


def find_source_by_ref(
    db: Session, tenant_id: int, project_id: str, catalog_source_id: str, url_or_ref: str
) -> Optional[PemeeSource]:
    set_pemee_rls_scope(db, tenant_id, project_id)
    return db.query(PemeeSource).filter_by(
        tenant_id=tenant_id, project_id=project_id,
        catalog_source_id=catalog_source_id, url_or_ref=url_or_ref,
    ).first()


def save_source(
    db: Session,
    source: SourceRecord,
    *,
    commercial_use: bool = True,
    metadata_json: Optional[Dict[str, Any]] = None,
) -> PemeeSource:
    entry = assert_source_allowed(
        source.catalog_source_id, commercial_use=commercial_use,
        has_explicit_permission=source.permissions_verified,
    )
    set_pemee_rls_scope(db, source.tenant_id, source.project_id)
    limitations = (source.limitations or "").strip() or entry.methodological_limits
    row = PemeeSource(
        id=source.id, tenant_id=source.tenant_id, project_id=source.project_id,
        catalog_source_id=source.catalog_source_id, url_or_ref=source.url_or_ref,
        access_policy=entry.access_policy.value, permissions_verified=source.permissions_verified,
        limitations=limitations, metadata_json=dict(metadata_json or {}),
    )
    db.add(row)
    db.flush()
    return row


def save_snapshot_idempotent(
    db: Session,
    snapshot: SourceSnapshot,
    *,
    capture_mode: str,
    raw_text: str,
    http_status: Optional[int] = None,
    content_type: str = "text/plain",
    extracted_meta_json: Optional[Dict[str, Any]] = None,
) -> Tuple[PemeeSourceSnapshot, bool]:
    set_pemee_rls_scope(db, snapshot.tenant_id, snapshot.project_id)
    existing = db.query(PemeeSourceSnapshot).filter_by(
        tenant_id=snapshot.tenant_id, project_id=snapshot.project_id,
        source_id=snapshot.source_id, content_hash=snapshot.content_hash,
    ).first()
    if existing is not None:
        return existing, False
    row = PemeeSourceSnapshot(
        id=snapshot.id, tenant_id=snapshot.tenant_id, project_id=snapshot.project_id,
        source_id=snapshot.source_id, content_hash=snapshot.content_hash,
        captured_at=snapshot.captured_at, surface=snapshot.surface, capture_mode=capture_mode,
        http_status=http_status, content_type=content_type, raw_ref=snapshot.raw_ref,
        raw_text=raw_text, extracted_meta_json=dict(extracted_meta_json or {}),
    )
    db.add(row)
    db.flush()
    return row, True


def save_observation(db: Session, obs: Observation) -> PemeeObservation:
    set_pemee_rls_scope(db, obs.tenant_id, obs.project_id)
    row = PemeeObservation(
        id=obs.id, tenant_id=obs.tenant_id, project_id=obs.project_id,
        source_id=obs.source_id, snapshot_id=obs.snapshot_id, excerpt=obs.excerpt,
        context_summary=obs.context_summary, entity_label=obs.entity_label,
        observed_at=obs.observed_at, pseudonymized_author=obs.pseudonymized_author,
        knowledge_state=obs.knowledge_state.value,
    )
    db.add(row)
    db.flush()
    return row


def upsert_competitor(db: Session, competitor: Competitor) -> PemeeCompetitor:
    set_pemee_rls_scope(db, competitor.tenant_id, competitor.project_id)
    existing = db.query(PemeeCompetitor).filter_by(
        tenant_id=competitor.tenant_id, project_id=competitor.project_id, name=competitor.name
    ).first()
    if existing is None:
        row = PemeeCompetitor(
            id=competitor.id, tenant_id=competitor.tenant_id, project_id=competitor.project_id,
            name=competitor.name, category=competitor.category, website_url=competitor.website_url,
            positioning_summary=competitor.positioning_summary, pricing_summary=competitor.pricing_summary,
            funnel_surfaces_audited=_merge_unique([], competitor.funnel_surfaces_audited),
            strengths_observed=_merge_unique([], competitor.strengths_observed),
            complaints_observed=_merge_unique([], competitor.complaints_observed),
        )
        db.add(row)
        db.flush()
        return row
    existing.website_url = existing.website_url or competitor.website_url
    existing.positioning_summary = existing.positioning_summary or competitor.positioning_summary
    existing.pricing_summary = existing.pricing_summary or competitor.pricing_summary
    existing.funnel_surfaces_audited = _merge_unique(list(existing.funnel_surfaces_audited or []), competitor.funnel_surfaces_audited)
    existing.strengths_observed = _merge_unique(list(existing.strengths_observed or []), competitor.strengths_observed)
    existing.complaints_observed = _merge_unique(list(existing.complaints_observed or []), competitor.complaints_observed)
    existing.updated_at = _utcnow()
    db.flush()
    return existing


def save_offer(
    db: Session, offer: OfferRecord, *, source_snapshot_id: Optional[str] = None
) -> PemeeOffer:
    set_pemee_rls_scope(db, offer.tenant_id, offer.project_id)
    row = PemeeOffer(
        id=offer.id, tenant_id=offer.tenant_id, project_id=offer.project_id,
        competitor_id=offer.competitor_id, source_snapshot_id=source_snapshot_id,
        offer_name=offer.offer_name, target_audience=offer.target_audience,
        promise=offer.promise, mechanism_description=offer.mechanism_description,
        deliverables=list(offer.deliverables), price_structure=offer.price_structure,
        guarantee_type=offer.guarantee_type, bonuses=list(offer.bonuses),
        performance_class=offer.performance_class.value,
        verified_evidence_ref=offer.verified_evidence_ref, limitations=offer.limitations,
    )
    db.add(row)
    db.flush()
    return row


def save_creative_asset(db: Session, asset: CreativeAsset) -> PemeeCreativeAsset:
    set_pemee_rls_scope(db, asset.tenant_id, asset.project_id)
    row = PemeeCreativeAsset(
        id=asset.id, tenant_id=asset.tenant_id, project_id=asset.project_id,
        competitor_id=asset.competitor_id, offer_id=asset.offer_id,
        source_snapshot_id=asset.source_snapshot_id, surface=asset.surface,
        format_type=asset.format_type, hook=asset.hook, lead=asset.lead,
        cta=asset.cta, awareness_stage=asset.awareness_stage, pattern_status=asset.pattern_status,
    )
    db.add(row)
    db.flush()
    return row


def save_gate_evaluation(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    evaluation: GateEvaluation,
    checklist: Dict[str, Any],
    inventory_summary: Dict[str, Any],
) -> PemeeGateEvaluation:
    set_pemee_rls_scope(db, tenant_id, project_id)
    row = PemeeGateEvaluation(
        id=_new_id("gate"), tenant_id=tenant_id, project_id=project_id,
        gate_name=evaluation.gate_name, passed=evaluation.passed,
        blocking_failures=list(evaluation.blocking_failures), warnings=list(evaluation.warnings),
        checklist_json=dict(checklist), inventory_summary_json=dict(inventory_summary),
    )
    db.add(row)
    db.flush()
    return row


def load_project_bundle(db: Session, tenant_id: int, project_id: str) -> Dict[str, Any]:
    set_pemee_rls_scope(db, tenant_id, project_id)
    project = get_project(db, tenant_id, project_id)
    if project is None:
        raise LookupError(f"Projeto PEMEE nao encontrado: tenant={tenant_id}, project='{project_id}'.")
    return {
        "project": project,
        "questions": db.query(PemeeQuestion).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeQuestion.priority, PemeeQuestion.created_at).all(),
        "sources": db.query(PemeeSource).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeSource.created_at).all(),
        "snapshots": db.query(PemeeSourceSnapshot).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeSourceSnapshot.captured_at).all(),
        "observations": db.query(PemeeObservation).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeObservation.created_at).all(),
        "competitors": db.query(PemeeCompetitor).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeCompetitor.name).all(),
        "offers": db.query(PemeeOffer).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeOffer.created_at).all(),
        "creative_assets": db.query(PemeeCreativeAsset).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeCreativeAsset.created_at).all(),
        "latest_gate": db.query(PemeeGateEvaluation).filter_by(tenant_id=tenant_id, project_id=project_id).order_by(PemeeGateEvaluation.evaluated_at.desc()).first(),
    }
