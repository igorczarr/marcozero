"""
MARCO ZERO — Motor de Memória Estratégica Contínua (`study_diff.py` — P1.4).

Compara o diagnóstico mais recente de um workspace com o diagnóstico anterior
para responder em linguagem executiva: "O que mudou no seu mercado desde o último estudo?"
"""
from __future__ import annotations

from typing import Any, Dict, List, Set

from sqlalchemy import desc
from sqlalchemy.orm import Session

from database.models import PersonaStudy


def _extract_terms(study: PersonaStudy) -> Dict[str, Set[str]]:
    res = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    pains: Set[str] = set()
    objections: Set[str] = set()
    white_spaces: Set[str] = set()
    rising_themes: Set[str] = set()

    # Persona v2 / Fase I
    persona = res.get("persona") or {}
    for vb in (persona.get("voice_bank") or [])[:20]:
        if isinstance(vb, dict) and vb.get("quote"):
            pains.add(str(vb["quote"])[:90].strip())
    for seg in (res.get("fase_i") or {}).get("segments") or []:
        if isinstance(seg, dict):
            if seg.get("anxieties"):
                objections.add(str(seg["anxieties"])[:90].strip())
            if seg.get("trigger_event"):
                rising_themes.add(str(seg["trigger_event"])[:90].strip())

    # Mercado / White-spaces
    market = res.get("market") or {}
    for ws in (market.get("white_spaces") or [])[:10]:
        if isinstance(ws, dict) and ws.get("title"):
            white_spaces.add(str(ws["title"]).strip())
        elif isinstance(ws, str):
            white_spaces.add(ws.strip())

    # Léxico distintivo
    for lex in (persona.get("lexicon") or [])[:15]:
        if isinstance(lex, dict) and lex.get("term"):
            rising_themes.add(str(lex["term"]).strip())

    return {
        "pains": pains,
        "objections": objections,
        "white_spaces": white_spaces,
        "rising_themes": rising_themes,
    }


def compute_study_temporal_diff(db: Session, tenant_id: int) -> Dict[str, Any]:
    """Compara os dois estudos concluídos mais recentes do workspace e destaca mudanças de mercado."""
    studies: List[PersonaStudy] = (
        db.query(PersonaStudy)
        .filter(
            PersonaStudy.tenant_id == tenant_id,
            PersonaStudy.status.in_(["complete", "completed"]),
        )
        .order_by(desc(PersonaStudy.completed_at), desc(PersonaStudy.id))
        .limit(2)
        .all()
    )

    if not studies:
        return {
            "has_comparison": False,
            "status": "no_studies",
            "summary": "Conclua seu primeiro diagnóstico de mercado para iniciar a memória estratégica contínua.",
            "changes": {},
        }

    latest = studies[0]
    if len(studies) == 1:
        return {
            "has_comparison": False,
            "status": "baseline_established",
            "latest_study_id": latest.id,
            "latest_completed_at": latest.completed_at.isoformat() if latest.completed_at else None,
            "summary": "Linha de base estabelecida. Na próxima atualização (Estudo Delta), mostraremos exatamente o que mudou no seu mercado.",
            "changes": {
                "new_objections": [],
                "resolved_or_faded_objections": [],
                "new_white_spaces": [],
                "emerging_terms": [],
            },
        }

    previous = studies[1]
    cur = _extract_terms(latest)
    prev = _extract_terms(previous)

    new_objections = sorted(cur["objections"] - prev["objections"])[:5]
    faded_objections = sorted(prev["objections"] - cur["objections"])[:5]
    new_white_spaces = sorted(cur["white_spaces"] - prev["white_spaces"])[:5]
    emerging_terms = sorted(cur["rising_themes"] - prev["rising_themes"])[:8]

    total_shifts = len(new_objections) + len(new_white_spaces) + len(emerging_terms)
    headline = (
        f"Identificamos {total_shifts} movimentações relevantes no seu mercado desde o diagnóstico anterior."
        if total_shifts > 0
        else "Seu mercado manteve estabilidade nos padrões observados desde o último diagnóstico."
    )

    return {
        "has_comparison": True,
        "status": "diff_ready",
        "latest_study_id": latest.id,
        "previous_study_id": previous.id,
        "latest_completed_at": latest.completed_at.isoformat() if latest.completed_at else None,
        "previous_completed_at": previous.completed_at.isoformat() if previous.completed_at else None,
        "summary": headline,
        "changes": {
            "new_objections": new_objections,
            "resolved_or_faded_objections": faded_objections,
            "new_white_spaces": new_white_spaces,
            "emerging_terms": emerging_terms,
        },
    }
