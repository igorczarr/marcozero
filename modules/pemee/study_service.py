"""PEMEE — Servico deterministico do Passo 02 (Estudo, entrevistas LGPD, claims e revisao humana)."""
from __future__ import annotations

import re
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from modules.pemee.constitution import DeliverableId, KnowledgeState
from modules.pemee.public_fetcher import compute_content_sha256, segment_raw_text
from modules.pemee.repository import (
    find_source_by_ref, get_project, save_observation, save_snapshot_idempotent, save_source,
)
from modules.pemee.schemas import (
    Claim, CodedObservation, Counterclaim, JobToBeDone, Observation,
    Participant, Segment, SourceRecord, SourceSnapshot,
)
from modules.pemee.source_catalog import assert_source_allowed
from modules.pemee.study_coder import (
    CODEBOOK_VERSION, RULE_CODER_ID, analyze_claim_origin_independence, auto_code_observation,
)
from modules.pemee.study_repository import (
    get_claim, load_study_bundle, mark_claim_human_reviewed, save_coded_observation_idempotent,
    save_counterclaim, save_jtbd, upsert_claim, upsert_participant, upsert_segment,
)

_FIRST_PARTY_NOTE = "Origem restrita a autodeclaracao 1P (client_first_party_crm); nao corroborada por compradores independentes."
_FORBIDDEN_REVIEWER_TOKENS = frozenset({"ai", "ia", "llm", "bot", "agent", "agente", "gpt", "claude", "gemini", "antigravity"})
_CPF_RE = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
_PHONE_RE = re.compile(r"\+?\d[\d\s().-]{8,}\d")


def _uid(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def _ensure_project(db: Session, tenant_id: int, project_id: str) -> None:
    if get_project(db, tenant_id, project_id) is None:
        raise LookupError(f"Projeto PEMEE nao encontrado: tenant={tenant_id}, project='{project_id}'.")


def _validate_pseudonym(pseudonym: str) -> str:
    clean = (pseudonym or "").strip()
    if not clean:
        raise ValueError("Pseudonimo do participante e obrigatorio.")
    if "@" in clean or _CPF_RE.search(clean) or _PHONE_RE.search(clean):
        raise ValueError("Pseudonimo contem indicio de PII (e-mail, CPF ou telefone); use codigo como 'P01'.")
    return clean


def register_participant(
    db: Session, *, tenant_id: int, project_id: str, pseudonym: str,
    lgpd_consent_ref: str, segment_hint: str = "", recruitment_channel: str = "",
) -> Dict[str, Any]:
    _ensure_project(db, tenant_id, project_id)
    clean_pseudo = _validate_pseudonym(pseudonym)
    consent = (lgpd_consent_ref or "").strip()
    if not consent:
        raise ValueError("lgpd_consent_ref e obrigatorio para cadastrar participante de pesquisa primaria.")
    row = upsert_participant(db, Participant(
        id=_uid("prt"), tenant_id=tenant_id, project_id=project_id, pseudonym=clean_pseudo,
        segment_hint=segment_hint.strip(), recruitment_channel=recruitment_channel.strip(), lgpd_consent_ref=consent,
    ))
    payload = {"participant_id": row.id, "pseudonym": row.pseudonym, "segment_hint": row.segment_hint, "recruitment_channel": row.recruitment_channel, "lgpd_consent_ref": row.lgpd_consent_ref}
    db.commit()
    return payload


def ingest_interview_transcript(
    db: Session, *, tenant_id: int, project_id: str, pseudonym: str, lgpd_consent_ref: str,
    transcript_text: str, surface: str = "entrevistas", segment_hint: str = "",
    recruitment_channel: str = "", excerpts: Optional[List[str]] = None, limitations: str = "",
) -> Dict[str, Any]:
    _ensure_project(db, tenant_id, project_id)
    clean_pseudo = _validate_pseudonym(pseudonym)
    consent = (lgpd_consent_ref or "").strip()
    if not consent:
        raise ValueError("lgpd_consent_ref e obrigatorio para ingerir entrevista primaria (LGPD).")
    if not (transcript_text or "").strip():
        raise ValueError("transcript_text nao pode ser vazio.")
    part_row = upsert_participant(db, Participant(
        id=_uid("prt"), tenant_id=tenant_id, project_id=project_id, pseudonym=clean_pseudo,
        segment_hint=segment_hint.strip(), recruitment_channel=recruitment_channel.strip(), lgpd_consent_ref=consent,
    ))
    url_ref = f"interview://{clean_pseudo}"
    entry = assert_source_allowed("primary_human_research", commercial_use=True, has_explicit_permission=True)
    src_row = find_source_by_ref(db, tenant_id, project_id, "primary_human_research", url_ref)
    if src_row is None:
        src_row = save_source(db, SourceRecord(
            id=_uid("src"), tenant_id=tenant_id, project_id=project_id, catalog_source_id="primary_human_research",
            url_or_ref=url_ref, access_policy=entry.access_policy, permissions_verified=True,
            limitations=(limitations or "").strip() or entry.methodological_limits,
        ), commercial_use=True, metadata_json={"participant_pseudonym": clean_pseudo, "lgpd_consent_ref": consent})
    snap_row, created = save_snapshot_idempotent(
        db, SourceSnapshot(id=_uid("snp"), tenant_id=tenant_id, project_id=project_id, source_id=src_row.id,
                           content_hash=compute_content_sha256(transcript_text), surface=surface, raw_ref=url_ref),
        capture_mode="interview_ingest", raw_text=transcript_text, content_type="text/plain",
    )
    obs_created = 0
    if created:
        for block in (excerpts if excerpts is not None else segment_raw_text(transcript_text)):
            clean_block = block.strip()
            if not clean_block:
                continue
            save_observation(db, Observation(
                id=_uid("obs"), tenant_id=tenant_id, project_id=project_id, source_id=src_row.id,
                snapshot_id=snap_row.id, excerpt=clean_block,
                context_summary=f"Entrevista primaria '{surface}' ({clean_pseudo})",
                entity_label=segment_hint.strip() or clean_pseudo,
                pseudonymized_author=clean_pseudo, knowledge_state=KnowledgeState.OBSERVED,
            ))
            obs_created += 1
    payload = {"participant_id": part_row.id, "pseudonym": clean_pseudo, "source_id": src_row.id,
               "snapshot_id": snap_row.id, "deduplicated": not created, "observations_created": obs_created}
    db.commit()
    return payload


def auto_code_project_observations(db: Session, *, tenant_id: int, project_id: str) -> Dict[str, Any]:
    bundle = load_study_bundle(db, tenant_id, project_id)
    sources_by_id = {s.id: s for s in bundle["sources"]}
    obs_count = created_count = skipped_count = 0
    for obs in bundle["observations"]:
        src = sources_by_id.get(obs.source_id)
        if src is None:
            continue
        obs_count += 1
        for dim, code, notes in auto_code_observation(obs, src):
            _, created = save_coded_observation_idempotent(db, CodedObservation(
                id=_uid("cod"), tenant_id=tenant_id, project_id=project_id, observation_id=obs.id,
                dimension=dim, code_label=code, coder_id=RULE_CODER_ID, codebook_version=CODEBOOK_VERSION, notes=notes,
            ))
            created_count += int(created)
            skipped_count += int(not created)
    db.commit()
    return {"coder_id": RULE_CODER_ID, "codebook_version": CODEBOOK_VERSION, "observations_processed": obs_count, "codes_created": created_count, "codes_skipped": skipped_count}


def _resolve_claim_support(bundle: Dict[str, Any], obs_ids: List[str]) -> Dict[str, Any]:
    obs_by_id = {o.id: o for o in bundle["observations"]}
    missing = [oid for oid in obs_ids if oid not in obs_by_id]
    if missing:
        raise LookupError(f"Observacao(oes) inexistente(s) no projeto: {missing}")
    return analyze_claim_origin_independence([obs_by_id[oid] for oid in obs_ids], {s.id: s for s in bundle["sources"]})


def _persist_claim_in_tx(
    db: Session, bundle: Dict[str, Any], *, tenant_id: int, project_id: str, statement: str,
    knowledge_state: KnowledgeState | str, supporting_observation_ids: List[str],
    deliverable_id: DeliverableId | str = DeliverableId.CONSUMER_INTELLIGENCE,
    limitations: str = "", is_critical: bool = False, claim_id: Optional[str] = None,
) -> Dict[str, Any]:
    state = knowledge_state if isinstance(knowledge_state, KnowledgeState) else KnowledgeState(knowledge_state)
    deliv = deliverable_id if isinstance(deliverable_id, DeliverableId) else DeliverableId(deliverable_id)
    unique_obs = list(dict.fromkeys(o.strip() for o in supporting_observation_ids if o.strip()))
    indep = _resolve_claim_support(bundle, unique_obs)
    if state == KnowledgeState.CORROBORATED and not indep["can_corroborate"]:
        raise ValueError(
            f"Claim 'corroborated' rejeitada: encontradas apenas {indep['independent_external_count']} "
            f"origens externas independentes reais ({indep['external_origin_keys']}). "
            "Autodeclaracao 1P e multiplas URLs da mesma instituicao nao corroboram sozinhas."
        )
    lim = (limitations or "").strip()
    if indep["is_only_first_party"] and "autodeclar" not in lim.lower():
        lim = f"{lim} {_FIRST_PARTY_NOTE}".strip() if lim else _FIRST_PARTY_NOTE
    indep_keys = indep["external_origin_keys"] if state == KnowledgeState.CORROBORATED else indep["all_origin_keys"]
    row = upsert_claim(db, Claim(
        id=claim_id or _uid("clm"), tenant_id=tenant_id, project_id=project_id, deliverable_id=deliv,
        statement=statement.strip(), knowledge_state=state, supporting_observation_ids=unique_obs,
        independent_source_ids=indep_keys, limitations=lim, is_critical=bool(is_critical), human_reviewed=False,
    ))
    return {"claim_id": row.id, "deliverable_id": row.deliverable_id, "knowledge_state": row.knowledge_state,
            "independent_source_ids": list(row.independent_source_ids or []), "is_critical": row.is_critical,
            "human_reviewed": row.human_reviewed, "limitations": row.limitations}


def register_claim(
    db: Session, *, tenant_id: int, project_id: str, statement: str, knowledge_state: KnowledgeState | str,
    supporting_observation_ids: List[str], deliverable_id: DeliverableId | str = DeliverableId.CONSUMER_INTELLIGENCE,
    limitations: str = "", is_critical: bool = False, claim_id: Optional[str] = None,
) -> Dict[str, Any]:
    bundle = load_study_bundle(db, tenant_id, project_id)
    out = _persist_claim_in_tx(
        db, bundle, tenant_id=tenant_id, project_id=project_id, statement=statement,
        knowledge_state=knowledge_state, supporting_observation_ids=supporting_observation_ids,
        deliverable_id=deliverable_id, limitations=limitations, is_critical=is_critical, claim_id=claim_id,
    )
    db.commit()
    return out


def review_claim_human(
    db: Session, *, tenant_id: int, project_id: str, claim_id: str, reviewer_name: str,
    review_notes: str = "", approved_state: Optional[KnowledgeState | str] = None,
) -> Dict[str, Any]:
    clean_reviewer = (reviewer_name or "").strip()
    if len(clean_reviewer) < 2:
        raise ValueError("reviewer_name humano valido e obrigatorio para revisar claim.")
    if {t for t in re.split(r"[^a-z0-9]+", clean_reviewer.lower()) if t} & _FORBIDDEN_REVIEWER_TOKENS:
        raise ValueError(f"Revisao humana nao pode ser assinada por agente/IA ('{clean_reviewer}').")
    claim_row = get_claim(db, tenant_id, project_id, claim_id)
    if claim_row is None:
        raise LookupError(f"Claim nao encontrada: '{claim_id}'.")
    state = None
    if approved_state is not None:
        state = approved_state if isinstance(approved_state, KnowledgeState) else KnowledgeState(approved_state)
        if state == KnowledgeState.CORROBORATED:
            indep = _resolve_claim_support(load_study_bundle(db, tenant_id, project_id), list(claim_row.supporting_observation_ids or []))
            if not indep["can_corroborate"]:
                raise ValueError(f"Nao e possivel aprovar como 'corroborated': apenas {indep['independent_external_count']} origens externas reais.")
    row = mark_claim_human_reviewed(
        db, tenant_id=tenant_id, project_id=project_id, claim_id=claim_id,
        reviewer_name=clean_reviewer, review_notes=review_notes, approved_state=state,
    )
    payload = {"claim_id": row.id, "knowledge_state": row.knowledge_state, "human_reviewed": row.human_reviewed,
               "reviewed_by": row.reviewed_by, "reviewed_at": row.reviewed_at.isoformat() if row.reviewed_at else None, "review_notes": row.review_notes}
    db.commit()
    return payload


def register_counterclaim(db: Session, *, tenant_id: int, project_id: str, claim_id: str, observation_id: str, contradiction_type: str, severity: str = "medium", resolution_notes: str = "", counterclaim_id: Optional[str] = None) -> Dict[str, Any]:
    bundle = load_study_bundle(db, tenant_id, project_id)
    if claim_id not in {c.id for c in bundle["claims"]} or observation_id not in {o.id for o in bundle["observations"]}:
        raise LookupError(f"Claim ('{claim_id}') ou observacao ('{observation_id}') inexistente no projeto.")
    row = save_counterclaim(db, Counterclaim(id=counterclaim_id or _uid("ccl"), tenant_id=tenant_id, project_id=project_id, claim_id=claim_id, observation_id=observation_id, contradiction_type=contradiction_type.strip(), severity=severity, resolution_notes=resolution_notes.strip()))
    out = {"counterclaim_id": row.id, "claim_id": row.claim_id, "observation_id": row.observation_id, "severity": row.severity}
    db.commit()
    return out


def register_segment(db: Session, *, tenant_id: int, project_id: str, name: str, **kwargs: Any) -> Dict[str, Any]:
    _ensure_project(db, tenant_id, project_id)
    row = upsert_segment(db, Segment(id=kwargs.pop("segment_id", None) or _uid("seg"), tenant_id=tenant_id, project_id=project_id, name=name.strip(), **kwargs))
    out = {"segment_id": row.id, "name": row.name, "evidence_basis": row.evidence_basis}
    db.commit()
    return out


def register_jtbd(db: Session, *, tenant_id: int, project_id: str, segment_id: str, trigger_circumstance: str, desired_progress: str, **kwargs: Any) -> Dict[str, Any]:
    bundle = load_study_bundle(db, tenant_id, project_id)
    if segment_id not in {s.id for s in bundle["segments"]}:
        raise LookupError(f"Segmento inexistente no projeto: '{segment_id}'.")
    missing = [oid for oid in (kwargs.get("supporting_observation_ids") or []) if oid not in {o.id for o in bundle["observations"]}]
    if missing:
        raise LookupError(f"Observacao(oes) inexistente(s) no projeto para JTBD: {missing}")
    row = save_jtbd(db, JobToBeDone(id=kwargs.pop("jtbd_id", None) or _uid("jtb"), tenant_id=tenant_id, project_id=project_id, segment_id=segment_id, trigger_circumstance=trigger_circumstance.strip(), desired_progress=desired_progress.strip(), **kwargs))
    out = {"jtbd_id": row.id, "segment_id": row.segment_id}
    db.commit()
    return out


def import_study_payload(db: Session, *, tenant_id: int, project_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Importa JSON estruturado (segments, jtbds, claims, counterclaims) sem nunca auto-aprovar revisao humana."""
    bundle = load_study_bundle(db, tenant_id, project_id)
    seg_by_name = {s.name.lower(): s.id for s in bundle["segments"]}
    claim_refs: Dict[str, str] = {c.id: c.id for c in bundle["claims"]}
    obs_ids_valid = {o.id for o in bundle["observations"]}
    counts = {"segments": 0, "jtbds": 0, "claims": 0, "counterclaims": 0}
    for s in payload.get("segments") or []:
        row = upsert_segment(db, Segment(id=s.get("id") or _uid("seg"), tenant_id=tenant_id, project_id=project_id, **{k: v for k, v in s.items() if k not in {"id", "segment_id"}}))
        seg_by_name[row.name.lower()] = row.id
        counts["segments"] += 1
    for j in payload.get("jtbds") or []:
        sid = j.get("segment_id") or seg_by_name.get(str(j.get("segment_name") or "").strip().lower())
        if not sid or any(oid not in obs_ids_valid for oid in (j.get("supporting_observation_ids") or [])):
            raise LookupError(f"Segmento ou observacao invalida em JTBD: {j.get('segment_name') or j.get('segment_id')}")
        save_jtbd(db, JobToBeDone(id=j.get("id") or _uid("jtb"), tenant_id=tenant_id, project_id=project_id, segment_id=sid, **{k: v for k, v in j.items() if k not in {"id", "jtbd_id", "segment_id", "segment_name"}}))
        counts["jtbds"] += 1
    for c in payload.get("claims") or []:
        if c.get("human_reviewed"):
            raise ValueError("Importacao em lote nao permite 'human_reviewed=true'; use 'review-claim'.")
        out = _persist_claim_in_tx(
            db, bundle, tenant_id=tenant_id, project_id=project_id, statement=str(c["statement"]),
            knowledge_state=c["knowledge_state"], supporting_observation_ids=list(c.get("supporting_observation_ids") or []),
            deliverable_id=c.get("deliverable_id") or DeliverableId.CONSUMER_INTELLIGENCE,
            limitations=str(c.get("limitations") or ""), is_critical=bool(c.get("is_critical")), claim_id=c.get("id"),
        )
        if c.get("ref"):
            claim_refs[str(c["ref"])] = out["claim_id"]
        claim_refs[out["claim_id"]] = out["claim_id"]
        counts["claims"] += 1
    for cc in payload.get("counterclaims") or []:
        cid, oid = claim_refs.get(str(cc.get("claim_ref") or cc.get("claim_id") or "")), str(cc["observation_id"])
        if not cid or oid not in obs_ids_valid:
            raise LookupError(f"Claim ou observacao inexistente para counterclaim: {cid} / {oid}")
        save_counterclaim(db, Counterclaim(id=cc.get("id") or _uid("ccl"), tenant_id=tenant_id, project_id=project_id, claim_id=cid, observation_id=oid, contradiction_type=str(cc["contradiction_type"]), severity=str(cc.get("severity") or "medium"), resolution_notes=str(cc.get("resolution_notes") or "")))
        counts["counterclaims"] += 1
    db.commit()
    return counts
