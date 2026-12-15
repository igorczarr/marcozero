"""
MARCO ZERO — Seleção Explicada de Swipe File Completa (`swipe_selector.py` — S1 -> S6).

Evolução S6:
- Combina similaridade semântica/lexical (dor, desejo, CEP, léxico Monroe) + nível de consciência (`awareness`)
  + estágio de sofisticação (`1..5`) + tríade emocional (`emotion_primary`) + lift histórico real (`SwipePerformance`)
  − penalidade de fadiga de uso recente (`LibraryUsageRecord` nos últimos 30 dias).
- Re-ranqueamento com **Maximal Marginal Relevance (`MMR`, lambda = 0.78)** para diversificar mecanismos
  e frameworks consecutivos na grade editorial.
- Fornece `compute_library_study_fit` (zero N+1) para exibir `"Fit com seu estudo"` na Biblioteca e pré-popular
  `claim_id` + `cep_code` ao abrir `"Usar no Estúdio"`.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy import func
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.marco_zero_models import (
    LibraryItem,
    LibraryUsageRecord,
    PrismaClaim,
    SwipePerformance,
    SwipeProfile,
)
from modules.prisma_engine.dossier_store import get_latest_dossier
from modules.prisma_engine.flags import is_prisma_flag_enabled
from modules.studio.editorial_blueprint import get_swipe_highlights

_STOPWORDS = {
    "para", "como", "mais", "menos", "isso", "esse", "essa", "pelo", "pela",
    "quem", "qual", "onde", "quando", "porque", "sobre", "entre", "sempre",
    "todo", "toda", "fazer", "mercado", "negocio", "marca", "metodo", "sem",
    "evidencia",
}

_AWARENESS_LABELS_PT = {
    "unaware": "Inconsciente do Problema",
    "problem_aware": "Consciente do Problema",
    "solution_aware": "Consciente da Solução",
    "product_aware": "Consciente do Produto",
    "most_aware": "Pronto para Decisão",
}


def _tokens(text: str) -> set[str]:
    if not text or str(text).startswith("[sem evidência"):
        return set()
    nfkd = unicodedata.normalize("NFKD", str(text).lower())
    asc = nfkd.encode("ascii", "ignore").decode("ascii")
    return {w for w in re.findall(r"[a-z0-9]{4,}", asc) if w not in _STOPWORDS}


def _infer_swipe_awareness_fallback(item: Dict[str, Any]) -> str:
    hay = " ".join(
        str(item.get(k) or "")
        for k in ("awareness_level", "category", "framework", "title", "big_idea")
    ).lower()
    if any(w in hay for w in ("oferta", "front", "back", "fechamento", "agora", "urg")):
        return "most_aware"
    if any(w in hay for w in ("sistema", "mecanismo", "metodo", "solu")):
        return "solution_aware"
    if any(w in hay for w in ("hist", "hall da fama", "revela", "segredo")):
        return "unaware"
    return "problem_aware"


def _load_profiles_by_item_id(db: Optional[Session] = None) -> Dict[int, Dict[str, Any]]:
    mapping: Dict[int, Dict[str, Any]] = {}

    def _populate(sess: Session) -> None:
        rows = sess.query(SwipeProfile).filter(SwipeProfile.library_item_id.isnot(None)).all()
        for r in rows:
            if r.library_item_id is not None:
                mapping[int(r.library_item_id)] = {
                    "awareness_target": r.awareness_target,
                    "sophistication_stage": r.sophistication_stage,
                    "emotion_primary": r.emotion_primary,
                    "mechanism": r.mechanism,
                    "hook_type": r.hook_type,
                    "proof_type": r.proof_type,
                    "cta_type": r.cta_type,
                }

    try:
        if db is not None:
            _populate(db)
        else:
            with SessionLocal() as local_db:
                _populate(local_db)
    except Exception:
        pass
    return mapping


def _load_swipe_performance_lift(niche: str, db: Optional[Session] = None) -> Dict[int, float]:
    """Retorna `{library_item_id: lift_score}` priorizando o mesmo nicho e fallback global."""
    lifts: Dict[int, float] = {}
    niche_norm = (niche or "").strip().lower()

    def _populate(sess: Session) -> None:
        rows = sess.query(SwipePerformance).all()
        global_acc: Dict[int, List[float]] = {}
        niche_acc: Dict[int, List[float]] = {}
        for r in rows:
            lid = int(r.library_item_id)
            lv = float(r.lift_score if r.lift_score is not None else 1.0)
            global_acc.setdefault(lid, []).append(lv)
            if r.niche and str(r.niche).strip().lower() == niche_norm:
                niche_acc.setdefault(lid, []).append(lv)
        for lid, vals in global_acc.items():
            lifts[lid] = sum(vals) / len(vals)
        for lid, vals in niche_acc.items():
            lifts[lid] = sum(vals) / len(vals)

    try:
        if db is not None:
            _populate(db)
        else:
            with SessionLocal() as local_db:
                _populate(local_db)
    except Exception:
        pass
    return lifts


def _load_recent_usage_counts(tenant_id: Optional[int], days: int = 30, db: Optional[Session] = None) -> Dict[int, int]:
    """Conta quantas vezes cada `library_item_id` foi usado nos últimos `days` dias pelo tenant."""
    if not tenant_id:
        return {}
    counts: Dict[int, int] = {}
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    def _populate(sess: Session) -> None:
        rows = (
            sess.query(LibraryUsageRecord.library_item_id, func.count(LibraryUsageRecord.id))
            .filter(
                LibraryUsageRecord.tenant_id == int(tenant_id),
                LibraryUsageRecord.created_at >= cutoff,
            )
            .group_by(LibraryUsageRecord.library_item_id)
            .all()
        )
        for lid, cnt in rows:
            if lid is not None:
                counts[int(lid)] = int(cnt or 0)

    try:
        if db is not None:
            _populate(db)
        else:
            with SessionLocal() as local_db:
                _populate(local_db)
    except Exception:
        pass
    return counts


def _load_live_competitor_outliers(tenant_id: Optional[int], db: Optional[Session] = None) -> List[Dict[str, Any]]:
    if not tenant_id:
        return []
    out: List[Dict[str, Any]] = []

    def _populate(sess: Session) -> None:
        rows = (
            sess.query(LibraryItem)
            .filter(
                LibraryItem.tenant_id == int(tenant_id),
                LibraryItem.item_type == "competitor_outlier",
                LibraryItem.is_active.is_(True),
            )
            .order_by(LibraryItem.id.desc())
            .limit(12)
            .all()
        )
        for r in rows:
            meta = r.metadata_json if isinstance(r.metadata_json, dict) else {}
            out.append(
                {
                    "id": f"live_outlier_{r.id}",
                    "db_id": r.id,
                    "title": r.title,
                    "category": r.category or "Swipe Vivo (Outlier de Mercado)",
                    "framework": f"Outlier Estrutural · {meta.get('hook_archetype') or meta.get('hook_type') or 'Contraste'}",
                    "big_idea": r.description or r.body_text[:220],
                    "reusable_big_idea": r.body_text[:300],
                    "item_type": "competitor_outlier",
                    "rights_status": r.rights_status or "public_reference",
                    "is_live_outlier": True,
                    "outlier_ratio": float(meta.get("outlier_ratio") or 2.0),
                }
            )

    try:
        if db is not None:
            _populate(db)
        else:
            with SessionLocal() as local_db:
                _populate(local_db)
    except Exception:
        pass
    return out


def _mmr_diversify(
    candidates: List[Dict[str, Any]],
    *,
    limit: int,
    mmr_lambda: float = 0.78,
) -> List[Dict[str, Any]]:
    """
    Aplica Maximal Marginal Relevance (`MMR`) guloso sobre o topo dos candidatos para evitar
    concentração excessiva do mesmo mecanismo ou framework em itens consecutivos.
    """
    if len(candidates) <= 2:
        return candidates[:limit]

    pool_size = min(len(candidates), max(limit, 36))
    pool = [dict(c) for c in candidates[:pool_size]]
    remainder = [dict(c) for c in candidates[pool_size:]]

    selected: List[Dict[str, Any]] = []
    remaining = list(pool)

    while remaining and len(selected) < min(limit, pool_size):
        if not selected:
            first = remaining.pop(0)
            first["mmr_score"] = round(float(first.get("persona_fit_score") or 0.0), 4)
            selected.append(first)
            continue

        best_idx = 0
        best_mmr = -1e9
        for idx, cand in enumerate(remaining):
            rel = float(cand.get("persona_fit_score") or 0.0)
            c_mech = str((cand.get("swipe_profile") or {}).get("mechanism") or "")
            c_fw = str(cand.get("framework") or "")
            c_toks = cand.get("_sw_toks") or set()

            max_sim = 0.0
            # Maior peso para similaridade com os últimos 3 selecionados (anti-monotonia sequencial)
            for prev_offset, sel in enumerate(reversed(selected[-4:])):
                s_mech = str((sel.get("swipe_profile") or {}).get("mechanism") or "")
                s_fw = str(sel.get("framework") or "")
                s_toks = sel.get("_sw_toks") or set()

                mech_sim = 1.0 if (c_mech and c_mech == s_mech) else 0.0
                fw_sim = 1.0 if (c_fw and c_fw == s_fw) else 0.0
                union_len = len(c_toks | s_toks)
                jacc = (len(c_toks & s_toks) / union_len) if union_len > 0 else 0.0
                recency_decay = 1.0 if prev_offset == 0 else (0.75 if prev_offset == 1 else 0.5)
                sim = recency_decay * (0.55 * mech_sim + 0.30 * fw_sim + 0.15 * jacc)
                if sim > max_sim:
                    max_sim = sim

            mmr_val = mmr_lambda * rel - (1.0 - mmr_lambda) * max_sim
            if mmr_val > best_mmr:
                best_mmr = mmr_val
                best_idx = idx

        chosen = remaining.pop(best_idx)
        chosen["mmr_score"] = round(best_mmr, 4)
        selected.append(chosen)

    final_list = selected + remainder
    for it in final_list:
        it.pop("_sw_toks", None)
    return final_list[:limit]


def select_swipe(
    dna: Dict[str, Any],
    *,
    objective: str = "",
    cep_text: str = "",
    awareness: str = "",
    sophistication_stage: Optional[int] = None,
    role_family: str = "brand",
    limit: int = 80,
    mmr_lambda: float = 0.78,
    raw_flags: Optional[Dict[str, Any]] = None,
    db: Optional[Session] = None,
) -> List[Dict[str, Any]]:
    """
    Seleciona e ranqueia modelos do Swipe File para o DNA (v1/v2) do cliente com:
    - condicionamento 5×5 (`awareness × sophistication_stage`),
    - lift histórico real (`SwipePerformance`),
    - penalidade de fadiga de uso nos últimos 30 dias (`LibraryUsageRecord`),
    - e diversificação `MMR` (`mmr_lambda = 0.78`).
    """
    niche = str(dna.get("niche") or "Negócios")
    tenant_id = dna.get("tenant_id")
    base_items = list(get_swipe_highlights(niche, limit=max(limit, 80)) or [])
    live_outliers = _load_live_competitor_outliers(tenant_id, db=db)
    if live_outliers:
        base_items = live_outliers + base_items
    if not base_items:
        return []

    if not is_prisma_flag_enabled("PRISMA_V3_SWIPE", raw_data=raw_flags):
        return base_items[:limit]

    pain = str(dna.get("persona_pain") or "")
    desire = str(dna.get("persona_desire") or "")
    enemy = str(dna.get("common_enemy") or "")
    mechanism = str(dna.get("unique_mechanism") or "")

    lex_entries = dna.get("lexicon") if isinstance(dna.get("lexicon"), list) else []
    lex_terms = [str(lex.get("term") or lex) for lex in lex_entries[:15] if lex]
    lex_joined = " ".join(lex_terms)

    emo_block = dna.get("emotions") if isinstance(dna.get("emotions"), dict) else {}
    persona_emotions = set(emo_block.get("dominant_triad") or [])

    copy_prof = dna.get("copy_profile") if isinstance(dna.get("copy_profile"), dict) else {}
    emp_aw = str(
        copy_prof.get("dominant_awareness")
        or (copy_prof.get("awareness") or {}).get("dominant_stage")
        or ""
    ).lower()

    target_aw = (
        awareness.lower()
        if awareness
        else (emp_aw if emp_aw else ("most_aware" if role_family == "activation" else "problem_aware"))
    )

    market_block = dna.get("market") if isinstance(dna.get("market"), dict) else {}
    raw_soph = (
        sophistication_stage
        or copy_prof.get("sophistication_stage")
        or market_block.get("sophistication_stage")
        or 3
    )
    if isinstance(raw_soph, dict):
        target_soph = int(raw_soph.get("stage") or 3)
    else:
        try:
            target_soph = int(raw_soph)
        except Exception:
            target_soph = 3
    target_soph = max(1, min(5, target_soph))

    persona_toks = _tokens(f"{niche} {pain} {desire} {enemy} {mechanism} {cep_text} {objective} {lex_joined}")
    profiles_by_db_id = _load_profiles_by_item_id(db=db)
    lifts_by_db_id = _load_swipe_performance_lift(niche, db=db)
    recent_uses_by_db_id = _load_recent_usage_counts(tenant_id, days=30, db=db)

    scored: List[Dict[str, Any]] = []
    for rank_idx, raw_item in enumerate(base_items):
        item = dict(raw_item)
        db_id = item.get("db_id")
        int_db_id = int(db_id) if db_id is not None and str(db_id).isdigit() else None
        prof = profiles_by_db_id.get(int_db_id) if int_db_id else None

        sw_aw = prof["awareness_target"] if prof else _infer_swipe_awareness_fallback(item)
        sw_emo = prof["emotion_primary"] if prof else "esperanca"
        sw_mech = prof["mechanism"] if prof else "contraste"
        sw_soph = int(prof["sophistication_stage"]) if prof else 3

        item_text = " ".join(
            str(item.get(k) or "")
            for k in ("title", "category", "framework", "big_idea", "reusable_big_idea", "unique_mechanism")
        )
        sw_toks = _tokens(item_text)
        matched_words = sorted(persona_toks & sw_toks)

        aw_bonus = (
            0.26
            if sw_aw == target_aw
            else (0.13 if role_family == "brand" and sw_aw in ("unaware", "problem_aware", "solution_aware") else 0.04)
        )
        emo_bonus = 0.12 if (sw_emo in persona_emotions or (sw_emo == "desconfianca" and "medo_julgamento" in persona_emotions)) else 0.04

        soph_diff = abs(sw_soph - target_soph)
        soph_bonus = 0.12 if soph_diff == 0 else (0.08 if soph_diff == 1 else 0.02)

        lex_bonus = min(0.30, len(matched_words) * 0.08)
        base_rank_score = max(0.08, 0.20 - (rank_idx * 0.002))

        hist_lift = float(lifts_by_db_id.get(int_db_id, 1.0)) if int_db_id else 1.0
        if hist_lift > 1.02:
            lift_adj = min(0.16, (hist_lift - 1.0) * 0.14)
        elif hist_lift < 0.85:
            lift_adj = -0.06
        else:
            lift_adj = 0.0

        uses_30d = int(recent_uses_by_db_id.get(int_db_id, 0)) if int_db_id else 0
        fatigue_pen = min(0.24, uses_30d * 0.08)

        raw_fit = base_rank_score + aw_bonus + emo_bonus + soph_bonus + lex_bonus + lift_adj - fatigue_pen
        fit_score = round(min(0.99, max(0.05, raw_fit)), 3)

        fw_label = str(item.get("framework") or item.get("category") or "Resposta Direta Clássica").strip()
        aw_pt = _AWARENESS_LABELS_PT.get(sw_aw, "Consciente do Problema")
        anchor_hint = (
            f"léxico da persona ({', '.join(matched_words[:3])})"
            if matched_words
            else (
                f"dor mapeada ('{pain[:50]}...')"
                if pain and not pain.startswith("[sem evidência")
                else f"segmento '{niche}'"
            )
        )
        extra_notes: List[str] = []
        if hist_lift > 1.08:
            extra_notes.append(f"lift histórico +{int(round((hist_lift - 1.0) * 100))}%")
        if uses_30d > 0:
            extra_notes.append(f"usado {uses_30d}x nos últimos 30d")
        extra_suffix = f" [{', '.join(extra_notes)}]" if extra_notes else ""

        item["inferred_awareness"] = sw_aw
        item["swipe_profile"] = prof or {
            "awareness_target": sw_aw,
            "sophistication_stage": sw_soph,
            "emotion_primary": sw_emo,
            "mechanism": sw_mech,
        }
        item["historical_lift"] = round(hist_lift, 3)
        item["recent_uses_30d"] = uses_30d
        item["persona_fit_score"] = fit_score
        item["_sw_toks"] = sw_toks
        item["why_selected"] = (
            f"Mecanismo '{sw_mech}' (sofisticação {sw_soph}/5, emoção '{sw_emo}') em '{fw_label}', "
            f"indicado para '{aw_pt}' e conectado a {anchor_hint}.{extra_suffix}"
        )
        scored.append(item)

    scored.sort(key=lambda x: x["persona_fit_score"], reverse=True)
    return _mmr_diversify(scored, limit=limit, mmr_lambda=mmr_lambda)


def record_swipe_performance_from_telemetry(
    db: Session,
    *,
    library_item_id: int,
    niche: str,
    format_name: str = "reels",
    awareness: str = "problem_aware",
    persona_cluster: Optional[str] = None,
    metric_value: float = 0.0,
    baseline_value: float = 0.0,
) -> Optional[SwipePerformance]:
    """
    Atualiza o flywheel `SwipePerformance` com o lift observado pós-publicação (`1.0` = neutro, `>1.0` = ganho).
    """
    if not library_item_id:
        return None
    clean_niche = (niche or "geral").strip()[:120]
    clean_aw = (awareness or "problem_aware").strip().lower()[:40]
    clean_cluster = (persona_cluster or format_name or "geral").strip()[:120]

    observed_lift = (
        max(0.25, min(3.0, float(metric_value) / max(1.0, float(baseline_value))))
        if baseline_value > 0
        else (1.25 if metric_value >= 25.0 else (1.05 if metric_value > 0 else 0.90))
    )

    row = (
        db.query(SwipePerformance)
        .filter(
            SwipePerformance.library_item_id == int(library_item_id),
            SwipePerformance.niche == clean_niche,
            SwipePerformance.awareness == clean_aw,
        )
        .first()
    )
    if not row:
        row = SwipePerformance(
            library_item_id=int(library_item_id),
            niche=clean_niche,
            awareness=clean_aw,
            persona_cluster=clean_cluster,
            uses_count=1,
            avg_engagement_rate=round(float(metric_value), 4),
            lift_score=round(observed_lift, 4),
        )
        db.add(row)
    else:
        prev_n = max(1, int(row.uses_count or 1))
        prev_lift = float(row.lift_score or 1.0)
        prev_eng = float(row.avg_engagement_rate or metric_value)
        new_n = prev_n + 1
        row.uses_count = new_n
        row.lift_score = round(((prev_lift * prev_n) + observed_lift) / new_n, 4)
        row.avg_engagement_rate = round(((prev_eng * prev_n) + float(metric_value)) / new_n, 4)
        if clean_cluster:
            row.persona_cluster = clean_cluster

    db.flush()
    return row


def compute_library_study_fit(
    db: Session,
    *,
    tenant_id: int,
    serialized_items: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Anexa `study_fit` (`fit_score_pct`, `why_selected`, `recommended_claim_id`, `recommended_cep_code`)
    aos itens da Biblioteca sem queries N+1, permitindo ordenação por relevância real e
    pré-preenchimento direto no botão `"Usar no Estúdio"`.
    """
    items_out = [dict(it) for it in serialized_items]
    if not items_out or not tenant_id:
        return items_out

    study = get_latest_dossier(db, tenant_id, only_completed=True)
    if not study or not isinstance(study.synthesis_result, dict):
        return items_out

    syn = study.synthesis_result
    persona_v2 = syn.get("persona") if isinstance(syn.get("persona"), dict) else {}
    market_v2 = syn.get("market") if isinstance(syn.get("market"), dict) else {}
    copy_prof = syn.get("copy_profile") if isinstance(syn.get("copy_profile"), dict) else {}
    fase_s = syn.get("fase_s") if isinstance(syn.get("fase_s"), dict) else {}

    lex_terms = [str(x.get("term")) for x in (persona_v2.get("lexicon") or [])[:12] if isinstance(x, dict) and x.get("term")]
    pain = str((persona_v2.get("identity") or {}).get("core_pain") or study.main_objection_from_clients or "")
    study_toks = _tokens(f"{study.study_name or ''} {pain} {study.unique_mechanism or ''} {' '.join(lex_terms)}")

    dominant_aw = str(copy_prof.get("dominant_awareness") or (persona_v2.get("awareness_distribution") or {}).get("dominant") or "problem_aware")
    raw_soph = market_v2.get("sophistication_stage") or copy_prof.get("sophistication_stage") or 3
    target_soph = int(raw_soph.get("stage") or 3) if isinstance(raw_soph, dict) else int(raw_soph or 3)

    # Claims e CEPs do estudo em memória (1 query)
    claims = (
        db.query(PrismaClaim)
        .filter(PrismaClaim.study_id == study.id, PrismaClaim.kind != "client_hypothesis")
        .order_by(PrismaClaim.confidence.desc(), PrismaClaim.id.asc())
        .all()
    )
    default_claim_code = claims[0].code if claims else None
    claim_by_kind = {}
    for c in claims:
        claim_by_kind.setdefault(c.kind, c.code)

    ceps = fase_s.get("category_entry_points") if isinstance(fase_s.get("category_entry_points"), list) else []
    default_cep_code = "CEP-01" if ceps else None

    profiles_map = _load_profiles_by_item_id(db=db)
    lifts_map = _load_swipe_performance_lift(study.study_name or "", db=db)
    uses_map = _load_recent_usage_counts(tenant_id, days=30, db=db)

    for it in items_out:
        lid = it.get("id")
        int_id = int(lid) if lid is not None and str(lid).isdigit() else None
        prof = profiles_map.get(int_id) if int_id else None

        sw_aw = prof["awareness_target"] if prof else _infer_swipe_awareness_fallback(it)
        sw_soph = int(prof["sophistication_stage"]) if prof else 3
        sw_mech = prof["mechanism"] if prof else "contraste"

        blob = f"{it.get('title', '')} {it.get('category', '')} {it.get('description', '')} {' '.join(it.get('tags') or [])}"
        it_toks = _tokens(blob)
        overlap = sorted(study_toks & it_toks)

        aw_sc = 0.28 if sw_aw == dominant_aw else 0.14
        soph_sc = 0.18 if abs(sw_soph - target_soph) <= 1 else 0.06
        lex_sc = min(0.32, len(overlap) * 0.09)
        lift = float(lifts_map.get(int_id, 1.0)) if int_id else 1.0
        lift_sc = min(0.12, max(-0.05, (lift - 1.0) * 0.12))
        uses = int(uses_map.get(int_id, 0)) if int_id else 0
        fat_pen = min(0.18, uses * 0.06)

        fit_pct = int(round(min(99.0, max(38.0, (0.24 + aw_sc + soph_sc + lex_sc + lift_sc - fat_pen) * 100.0))))

        # Escolhe claim ideal compatível com o nível de consciência do swipe
        if sw_aw in ("unaware", "problem_aware"):
            rec_claim = claim_by_kind.get("dor") or claim_by_kind.get("inimigo_comum") or default_claim_code
        elif sw_aw == "solution_aware":
            rec_claim = claim_by_kind.get("mecanismo_unico") or claim_by_kind.get("oportunidade_oceano_azul") or default_claim_code
        else:
            rec_claim = claim_by_kind.get("proposta_valor") or claim_by_kind.get("objecao") or default_claim_code

        aw_pt = _AWARENESS_LABELS_PT.get(sw_aw, "Consciente do Problema")
        match_detail = f"termos em comum ({', '.join(overlap[:2])})" if overlap else f"sofisticação {sw_soph}/5"
        it["study_fit"] = {
            "study_id": study.id,
            "fit_score_pct": fit_pct,
            "awareness_target": sw_aw,
            "awareness_label": aw_pt,
            "sophistication_stage": sw_soph,
            "mechanism": sw_mech,
            "recommended_claim_id": rec_claim,
            "recommended_cep_code": default_cep_code,
            "why_selected": f"Encaixe de {fit_pct}% com '{study.study_name}': ideal para '{aw_pt}' ({match_detail}).",
        }

    return items_out
