"""MARCO ZERO — RAG sob demanda sobre evidências [E0xx] e Swipe File (`retrieval.py`)."""
from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaEvidence
from database.models import PersonaStudy, Tenant
from modules.triangulation.swipe_indexer import SwipeBlueprintIndexer

logger = logging.getLogger("marco_zero.copywriter.retrieval")

_FORMAT_TO_OBJECTIVE = {
    "reels": "atrair_seguidores",
    "carrossel": "educar",
    "stories": "quebrar_objecao",
    "anuncio": "gerar_conversas",
    "email": "gerar_conversas",
    "pagina_vendas": "provar_metodo",
}

_PRIORITY_PLATFORMS = {"reclame_aqui", "youtube", "instagram", "reddit"}


def _norm_tokens(text: str) -> set[str]:
    nfkd = unicodedata.normalize("NFKD", (text or "").lower())
    ascii_txt = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return {tok for tok in re.findall(r"[a-z0-9]{3,}", ascii_txt)}


def retrieve_supporting_signals(
    db: Session,
    tenant: Tenant,
    query: str,
    format_focus: str = "reels",
    study_id: Optional[int] = None,
    niche_hint: str = "",
) -> Dict[str, Any]:
    """Recupera até 6 evidências `[E0xx]` relevantes do cliente e até 3 blueprints do Swipe File."""
    target_study_id = study_id
    if target_study_id is None:
        latest = (
            db.query(PersonaStudy.id)
            .filter(PersonaStudy.tenant_id == tenant.id)
            .order_by(PersonaStudy.id.desc())
            .first()
        )
        target_study_id = latest[0] if latest else None

    ev_query = db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tenant.id)
    if target_study_id is not None:
        ev_query = ev_query.filter(PrismaEvidence.study_id == target_study_id)
    rows = ev_query.order_by(PrismaEvidence.id.asc()).limit(120).all()

    q_tokens = _norm_tokens(f"{query} {format_focus}")
    scored_evs: List[tuple[float, Dict[str, Any]]] = []
    for idx, ev in enumerate(rows, start=1):
        code = str(getattr(ev, "code", None) or f"E{idx:03d}")
        excerpt = str(getattr(ev, "excerpt", "") or "").strip()
        if not excerpt:
            continue
        plat = str(getattr(ev, "platform", "web") or "web").lower()
        terr = str(getattr(ev, "territory", "geral") or "geral")
        overlap = len(q_tokens & _norm_tokens(f"{excerpt} {terr}"))
        score = float(overlap * 3.0) + (2.0 if plat in _PRIORITY_PLATFORMS else 0.5)
        scored_evs.append((score, {
            "code": code,
            "platform": plat,
            "territory": terr,
            "excerpt": excerpt[:280],
        }))

    scored_evs.sort(key=lambda pair: pair[0], reverse=True)
    top_evidences = [item for _, item in scored_evs[:6]]

    swipe_refs: List[Dict[str, Any]] = []
    try:
        objective = _FORMAT_TO_OBJECTIVE.get((format_focus or "").lower(), "gerar_conversas")
        picked = SwipeBlueprintIndexer().select_best(
            niche=niche_hint or tenant.niche or "",
            topic=query,
            objective=objective,
            k=3,
        )
        for sw in picked:
            swipe_refs.append({
                "id": str(sw.get("id") or ""),
                "title": str(sw.get("title") or ""),
                "framework": str(sw.get("framework") or ""),
                "big_idea": str(sw.get("big_idea") or "")[:180],
                "unique_mechanism": str(sw.get("unique_mechanism") or "")[:160],
                "cialdini_lever": str(sw.get("cialdini_lever") or ""),
                "schwartz_stage": str(sw.get("schwartz_stage") or ""),
            })
    except Exception as exc:
        logger.warning("Falha ao consultar Swipe File no retrieval para tenant %s: %s", tenant.id, exc)

    return {
        "evidences": top_evidences,
        "swipe_refs": swipe_refs,
    }
