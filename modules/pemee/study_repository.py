"""PEMEE — Repositorio SQLAlchemy do Passo 02 (Estudo), estritamente escopado por tenant e projeto."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional, Tuple

from sqlalchemy.orm import Session

from database.pemee_models import PemeeGateEvaluation
from database.pemee_study_models import (
    PemeeClaim,
    PemeeCodedObservation,
    PemeeCounterclaim,
    PemeeJobToBeDone,
    PemeeParticipant,
    PemeeSegment,
)
from modules.pemee.constitution import KnowledgeState
from modules.pemee.repository import load_project_bundle, set_pemee_rls_scope
from modules.pemee.schemas import (
    Claim,
    CodedObservation,
    Counterclaim,
    JobToBeDone,
    Participant,
    Segment,
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def upsert_participant(db: Session, participant: Participant) -> PemeeParticipant:
    set_pemee_rls_scope(db, participant.tenant_id, participant.project_id)
    row = db.query(PemeeParticipant).filter_by(
        tenant_id=participant.tenant_id,
        project_id=participant.project_id,
        pseudonym=participant.pseudonym,
    ).first()
    if row is None:
        row = PemeeParticipant(
            id=participant.id,
            tenant_id=participant.tenant_id,
            project_id=participant.project_id,
            pseudonym=participant.pseudonym,
            segment_hint=participant.segment_hint,
            recruitment_channel=participant.recruitment_channel,
            lgpd_consent_ref=participant.lgpd_consent_ref,
        )
        db.add(row)
    else:
        row.segment_hint = participant.segment_hint or row.segment_hint
        row.recruitment_channel = participant.recruitment_channel or row.recruitment_channel
        row.lgpd_consent_ref = participant.lgpd_consent_ref or row.lgpd_consent_ref
    db.flush()
    return row


def save_coded_observation_idempotent(
    db: Session, coded: CodedObservation
) -> Tuple[PemeeCodedObservation, bool]:
    set_pemee_rls_scope(db, coded.tenant_id, coded.project_id)
    existing = db.query(PemeeCodedObservation).filter_by(
        tenant_id=coded.tenant_id,
        project_id=coded.project_id,
        observation_id=coded.observation_id,
        dimension=coded.dimension,
        code_label=coded.code_label,
        coder_id=coded.coder_id,
    ).first()
    if existing is not None:
        return existing, False
    row = PemeeCodedObservation(
        id=coded.id,
        tenant_id=coded.tenant_id,
        project_id=coded.project_id,
        observation_id=coded.observation_id,
        dimension=coded.dimension,
        code_label=coded.code_label,
        coder_id=coded.coder_id,
        codebook_version=coded.codebook_version,
        notes=coded.notes,
    )
    db.add(row)
    db.flush()
    return row, True


def upsert_claim(db: Session, claim: Claim) -> PemeeClaim:
    set_pemee_rls_scope(db, claim.tenant_id, claim.project_id)
    row = db.query(PemeeClaim).filter_by(
        tenant_id=claim.tenant_id, project_id=claim.project_id, id=claim.id
    ).first()
    if row is None:
        row = PemeeClaim(
            id=claim.id,
            tenant_id=claim.tenant_id,
            project_id=claim.project_id,
            deliverable_id=claim.deliverable_id.value,
            statement=claim.statement,
            knowledge_state=claim.knowledge_state.value,
            supporting_observation_ids=list(claim.supporting_observation_ids),
            independent_source_ids=list(claim.independent_source_ids),
            limitations=claim.limitations,
            is_critical=claim.is_critical,
            human_reviewed=claim.human_reviewed,
            reviewed_by=claim.reviewed_by,
            reviewed_at=claim.reviewed_at,
            review_notes=claim.review_notes,
        )
        db.add(row)
    else:
        row.deliverable_id = claim.deliverable_id.value
        row.statement = claim.statement
        row.knowledge_state = claim.knowledge_state.value
        row.supporting_observation_ids = list(claim.supporting_observation_ids)
        row.independent_source_ids = list(claim.independent_source_ids)
        row.limitations = claim.limitations
        row.is_critical = claim.is_critical
        row.updated_at = _utcnow()
    db.flush()
    return row


def get_claim(db: Session, tenant_id: int, project_id: str, claim_id: str) -> Optional[PemeeClaim]:
    set_pemee_rls_scope(db, tenant_id, project_id)
    return db.query(PemeeClaim).filter_by(
        tenant_id=tenant_id, project_id=project_id, id=claim_id
    ).first()


def mark_claim_human_reviewed(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    claim_id: str,
    reviewer_name: str,
    review_notes: str = "",
    approved_state: Optional[KnowledgeState] = None,
) -> PemeeClaim:
    row = get_claim(db, tenant_id, project_id, claim_id)
    if row is None:
        raise LookupError(f"Claim nao encontrada no escopo: tenant={tenant_id}, project='{project_id}', claim='{claim_id}'.")
    if approved_state is not None:
        row.knowledge_state = approved_state.value
    row.human_reviewed = True
    row.reviewed_by = reviewer_name.strip()
    row.reviewed_at = _utcnow()
    row.review_notes = review_notes.strip()
    row.updated_at = _utcnow()
    db.flush()
    return row


def save_counterclaim(db: Session, counterclaim: Counterclaim) -> PemeeCounterclaim:
    set_pemee_rls_scope(db, counterclaim.tenant_id, counterclaim.project_id)
    existing = db.query(PemeeCounterclaim).filter_by(
        tenant_id=counterclaim.tenant_id, project_id=counterclaim.project_id, id=counterclaim.id
    ).first()
    if existing is not None:
        existing.contradiction_type = counterclaim.contradiction_type
        existing.severity = counterclaim.severity
        existing.resolution_notes = counterclaim.resolution_notes
        db.flush()
        return existing
    row = PemeeCounterclaim(
        id=counterclaim.id,
        tenant_id=counterclaim.tenant_id,
        project_id=counterclaim.project_id,
        claim_id=counterclaim.claim_id,
        observation_id=counterclaim.observation_id,
        contradiction_type=counterclaim.contradiction_type,
        severity=counterclaim.severity,
        resolution_notes=counterclaim.resolution_notes,
    )
    db.add(row)
    db.flush()
    return row


def upsert_segment(db: Session, segment: Segment) -> PemeeSegment:
    set_pemee_rls_scope(db, segment.tenant_id, segment.project_id)
    row = db.query(PemeeSegment).filter_by(
        tenant_id=segment.tenant_id, project_id=segment.project_id, name=segment.name
    ).first()
    if row is None:
        row = PemeeSegment(
            id=segment.id,
            tenant_id=segment.tenant_id,
            project_id=segment.project_id,
            name=segment.name,
            defining_needs=list(segment.defining_needs),
            buying_circumstances=list(segment.buying_circumstances),
            alternatives_used=list(segment.alternatives_used),
            decision_unit_roles=list(segment.decision_unit_roles),
            willingness_to_pay_notes=segment.willingness_to_pay_notes,
            strategy_impact_note=segment.strategy_impact_note,
            evidence_basis=segment.evidence_basis,
            limitations=segment.limitations,
        )
        db.add(row)
    else:
        row.defining_needs = list(segment.defining_needs)
        row.buying_circumstances = list(segment.buying_circumstances)
        row.alternatives_used = list(segment.alternatives_used)
        row.decision_unit_roles = list(segment.decision_unit_roles)
        row.willingness_to_pay_notes = segment.willingness_to_pay_notes
        row.strategy_impact_note = segment.strategy_impact_note
        row.evidence_basis = segment.evidence_basis
        row.limitations = segment.limitations
    db.flush()
    return row


def save_jtbd(db: Session, jtbd: JobToBeDone) -> PemeeJobToBeDone:
    set_pemee_rls_scope(db, jtbd.tenant_id, jtbd.project_id)
    existing = db.query(PemeeJobToBeDone).filter_by(
        tenant_id=jtbd.tenant_id, project_id=jtbd.project_id, id=jtbd.id
    ).first()
    if existing is not None:
        existing.trigger_circumstance = jtbd.trigger_circumstance
        existing.desired_progress = jtbd.desired_progress
        existing.push_forces = list(jtbd.push_forces)
        existing.pull_forces = list(jtbd.pull_forces)
        existing.habit_forces = list(jtbd.habit_forces)
        existing.anxiety_forces = list(jtbd.anxiety_forces)
        existing.supporting_observation_ids = list(jtbd.supporting_observation_ids)
        db.flush()
        return existing
    row = PemeeJobToBeDone(
        id=jtbd.id,
        tenant_id=jtbd.tenant_id,
        project_id=jtbd.project_id,
        segment_id=jtbd.segment_id,
        trigger_circumstance=jtbd.trigger_circumstance,
        desired_progress=jtbd.desired_progress,
        push_forces=list(jtbd.push_forces),
        pull_forces=list(jtbd.pull_forces),
        habit_forces=list(jtbd.habit_forces),
        anxiety_forces=list(jtbd.anxiety_forces),
        supporting_observation_ids=list(jtbd.supporting_observation_ids),
    )
    db.add(row)
    db.flush()
    return row


def load_study_bundle(db: Session, tenant_id: int, project_id: str) -> Dict[str, Any]:
    bundle = load_project_bundle(db, tenant_id, project_id)
    bundle["participants"] = db.query(PemeeParticipant).filter_by(
        tenant_id=tenant_id, project_id=project_id
    ).order_by(PemeeParticipant.pseudonym).all()
    bundle["coded_observations"] = db.query(PemeeCodedObservation).filter_by(
        tenant_id=tenant_id, project_id=project_id
    ).order_by(PemeeCodedObservation.dimension, PemeeCodedObservation.code_label).all()
    bundle["claims"] = db.query(PemeeClaim).filter_by(
        tenant_id=tenant_id, project_id=project_id
    ).order_by(PemeeClaim.deliverable_id, PemeeClaim.created_at).all()
    bundle["counterclaims"] = db.query(PemeeCounterclaim).filter_by(
        tenant_id=tenant_id, project_id=project_id
    ).order_by(PemeeCounterclaim.created_at).all()
    bundle["segments"] = db.query(PemeeSegment).filter_by(
        tenant_id=tenant_id, project_id=project_id
    ).order_by(PemeeSegment.name).all()
    bundle["jtbds"] = db.query(PemeeJobToBeDone).filter_by(
        tenant_id=tenant_id, project_id=project_id
    ).order_by(PemeeJobToBeDone.created_at).all()
    bundle["latest_research_gate"] = db.query(PemeeGateEvaluation).filter_by(
        tenant_id=tenant_id, project_id=project_id, gate_name="Gate Pesquisa"
    ).order_by(PemeeGateEvaluation.evaluated_at.desc()).first()
    bundle["latest_study_gate"] = db.query(PemeeGateEvaluation).filter_by(
        tenant_id=tenant_id, project_id=project_id, gate_name="Gate Estudo"
    ).order_by(PemeeGateEvaluation.evaluated_at.desc()).first()
    return bundle
