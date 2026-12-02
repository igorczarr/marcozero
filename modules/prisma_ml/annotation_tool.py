"""
MARCO ZERO — Mini-Ferramenta de Anotação Supervisionada (`LLM/ML -> Revisão Humana -> Dataset do Classificador` — S3).

Fluxo completo:
1. `seed_annotations_for_study`: seleciona sinais diversos de `prisma_evidence`, gera rótulos iniciais
   (`emotion`, `intensity`, `evidence_type`, `awareness_stage`, `unspoken_flag`) e cria itens `pending`
   em `prisma_annotations`.
2. `review_annotation`: revisor humano (`approve` | `correct` | `reject`) valida ou corrige os rótulos.
3. `export_classifier_dataset`: consolida todas as anotações humanas aprovadas/corrigidas num dataset
   JSONL limpo em `storage/lake/gold/classifier_annotations.jsonl` e calcula concordância (`agreement_rate`).
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaAnnotation, PrismaEvidence
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema

from .clustering_odi import infer_signal_awareness_stage
from .emotions import score_signal_emotions

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_GOLD_DATASET_PATH = BASE_DIR / "storage" / "lake" / "gold" / "classifier_annotations.jsonl"

_UNSPOKEN_RE = re.compile(
    r"(vergonha|parece bobo|ningu[ée]m fala|medo de ficar artificial|n[ãa]o [ée] pelo pre[çc]o|j[áa] gastei)",
    re.IGNORECASE,
)


def seed_annotations_for_study(
    db: Session,
    *,
    study_id: int,
    tenant_id: int,
    max_items: int = 25,
) -> List[Dict[str, Any]]:
    """Cria fila de anotação em `prisma_annotations` para revisão humana sem duplicar evidências já enfileiradas."""
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    existing_ev_ids = {
        r.evidence_id
        for r in db.query(PrismaAnnotation).filter(PrismaAnnotation.study_id == study_id).all()
        if r.evidence_id is not None
    }

    evidences = (
        db.query(PrismaEvidence)
        .filter(PrismaEvidence.study_id == study_id)
        .order_by(PrismaEvidence.weight.desc(), PrismaEvidence.id.asc())
        .limit(max_items * 2)
        .all()
    )

    created: List[PrismaAnnotation] = []
    for ev in evidences:
        if ev.id in existing_ev_ids:
            continue
        emo = ev.emotion_json if isinstance(ev.emotion_json, dict) and ev.emotion_json.get("dominant_emotion") else score_signal_emotions(ev.excerpt, int(ev.weight or 0))
        aw_stage = infer_signal_awareness_stage(ev.excerpt, evidence_type=ev.evidence_type or "", platform=ev.platform or "")
        unspoken_flag = bool(_UNSPOKEN_RE.search(ev.excerpt or "")) or (ev.platform == "google_autocomplete")

        llm_labels = {
            "emotion": emo.get("dominant_emotion", "frustracao"),
            "intensity": float(emo.get("intensity") or 0.5),
            "evidence_type": ev.evidence_type or "dor",
            "awareness_stage": aw_stage,
            "unspoken_flag": unspoken_flag,
        }

        ann = PrismaAnnotation(
            study_id=study_id,
            tenant_id=tenant_id,
            evidence_id=ev.id,
            text_excerpt=ev.excerpt,
            platform=ev.platform,
            llm_labels=llm_labels,
            status="pending",
        )
        db.add(ann)
        created.append(ann)
        if len(created) >= max_items:
            break

    db.commit()
    all_rows = (
        db.query(PrismaAnnotation)
        .filter(PrismaAnnotation.study_id == study_id)
        .order_by(PrismaAnnotation.id.asc())
        .all()
    )
    return [serialize_annotation(r) for r in all_rows]


def serialize_annotation(row: PrismaAnnotation) -> Dict[str, Any]:
    return {
        "id": row.id,
        "study_id": row.study_id,
        "tenant_id": row.tenant_id,
        "evidence_id": row.evidence_id,
        "text_excerpt": row.text_excerpt,
        "platform": row.platform,
        "llm_labels": row.llm_labels or {},
        "human_labels": row.human_labels,
        "status": row.status,
        "reviewer_id": row.reviewer_id,
        "review_notes": row.review_notes,
        "reviewed_at": row.reviewed_at.isoformat() if row.reviewed_at else None,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


def review_annotation(
    db: Session,
    *,
    annotation_id: int,
    reviewer_id: Optional[int],
    decision: str,
    human_labels: Optional[Dict[str, Any]] = None,
    review_notes: Optional[str] = None,
    tenant_id_scope: Optional[int] = None,
) -> Dict[str, Any]:
    """Registra a revisão humana (`approve` | `correct` | `reject`) sobre um item anotado."""
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    norm_dec = (decision or "").strip().lower()
    if norm_dec not in ("approve", "correct", "reject"):
        raise ValueError("Decisão inválida. Use 'approve', 'correct' ou 'reject'.")

    q = db.query(PrismaAnnotation).filter(PrismaAnnotation.id == annotation_id)
    if tenant_id_scope is not None:
        q = q.filter(PrismaAnnotation.tenant_id == tenant_id_scope)
    row = q.first()
    if not row:
        raise LookupError("Anotação não encontrada.")

    now = datetime.now(timezone.utc)
    if norm_dec == "approve":
        row.status = "approved"
        row.human_labels = dict(row.llm_labels or {})
    elif norm_dec == "correct":
        merged = dict(row.llm_labels or {})
        if isinstance(human_labels, dict):
            merged.update(human_labels)
        row.status = "corrected"
        row.human_labels = merged
    else:
        row.status = "rejected"
        if isinstance(human_labels, dict):
            row.human_labels = human_labels

    row.reviewer_id = reviewer_id
    row.review_notes = review_notes
    row.reviewed_at = now
    db.commit()
    db.refresh(row)
    return serialize_annotation(row)


def export_classifier_dataset(
    db: Session,
    *,
    tenant_id: Optional[int] = None,
    study_id: Optional[int] = None,
    output_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Exporta o dataset supervisionado (`approved` + `corrected`) para treino do classificador
    e calcula a concordância exata LLM × Humano por dimensão.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    q = db.query(PrismaAnnotation).filter(PrismaAnnotation.status.in_(["approved", "corrected"]))
    if tenant_id is not None:
        q = q.filter(PrismaAnnotation.tenant_id == tenant_id)
    if study_id is not None:
        q = q.filter(PrismaAnnotation.study_id == study_id)

    rows = q.order_by(PrismaAnnotation.id.asc()).all()
    records: List[Dict[str, Any]] = []
    emo_matches = 0
    aw_matches = 0

    for r in rows:
        llm = r.llm_labels or {}
        hum = r.human_labels or llm
        if llm.get("emotion") == hum.get("emotion"):
            emo_matches += 1
        if llm.get("awareness_stage") == hum.get("awareness_stage"):
            aw_matches += 1

        records.append({
            "annotation_id": r.id,
            "text": r.text_excerpt,
            "platform": r.platform,
            "labels": hum,
            "llm_labels": llm,
            "review_status": r.status,
            "reviewed_at": r.reviewed_at.isoformat() if r.reviewed_at else None,
        })

    n = len(records)
    emo_agree = round(emo_matches / n, 4) if n > 0 else 1.0
    aw_agree = round(aw_matches / n, 4) if n > 0 else 1.0

    from .validation_annex import evaluate_annotation_agreement
    alpha_summary = evaluate_annotation_agreement(db, study_id=study_id, tenant_id=tenant_id)

    target_path = Path(output_path) if output_path else DEFAULT_GOLD_DATASET_PATH
    if records:
        os.makedirs(target_path.parent, exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    return {
        "total_verified": n,
        "emotion_agreement_rate": emo_agree,
        "awareness_agreement_rate": aw_agree,
        "krippendorff_alpha": alpha_summary["krippendorff_alpha"],
        "krippendorff_by_dimension": alpha_summary["by_dimension"],
        "alpha_source": alpha_summary["alpha_source"],
        "dataset_path": str(target_path) if records else None,
        "items": records,
    }
