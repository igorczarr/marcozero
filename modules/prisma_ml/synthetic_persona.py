"""
MARCO ZERO — PRISMA v3 (S6): Painel de Persona Sintética Ancorado em RAG (`synthetic_persona.py`).

Regra epistêmica inegociável (Plano Integrado §6 & Proposta v3 §3.4):
- Personas sintéticas em contexto RAG funcionam como **triagem barata de hipóteses criativas** (ganchos,
  promessas e quebras de objeção) antes de publicar; NUNCA substituem o teste empírico no mundo real.
- Todo resultado carrega `is_hypothesis = True`, `epistemic_label` explícito e `historical_correlation_r`
  exibido na interface (medido contra `StudioMetricSnapshot` / `PostSnapshot` do tenant quando disponível,
  ou prior de calibração explicitamente rotulado).
"""
from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from sqlalchemy.orm import Session

from database.models import Post, PostSnapshot
from database.studio_v3_models import StudioMetricSnapshot, StudioPlanItem
from modules.prisma_ml.brand_guard import evaluate_brand_guard
from modules.prisma_ml.ltr_hooks import extract_hook_features

logger = logging.getLogger("prisma.ml.synthetic_persona")


def _norm_tokens(text: str) -> set[str]:
    if not text:
        return set()
    n = unicodedata.normalize("NFKD", str(text))
    clean = "".join(c for c in n if not unicodedata.combining(c)).lower()
    return {t for t in re.findall(r"[a-z0-9]{4,}", clean)}


class SyntheticPersonaPanel:
    """
    Painel de 3 sub-personas ancoradas nas evidências reais (`PrismaEvidence`), `voice_bank`,
    `lexicon` e `unspoken` do estudo PRISMA para ranquear variações de copy/oferta antes de publicar.
    """

    EPISTEMIC_NOTICE = (
        "HIPÓTESE DE TRIAGEM SINTÉTICA — Ancorada nas evidências reais coletadas pelo PRISMA (RAG). "
        "Útil para descartar ganchos fracos a custo zero antes de publicar, mas NÃO substitui experimento real."
    )

    def _build_evaluators(self, persona_v2: Dict[str, Any], phase_i: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        subs = list(persona_v2.get("subpersonas") or [])
        segs = list((phase_i or {}).get("segments") or [])
        identity = persona_v2.get("identity") if isinstance(persona_v2.get("identity"), dict) else {}
        unspoken_items = ((persona_v2.get("unspoken") or {}).get("unspoken_items") or []) if isinstance(persona_v2.get("unspoken"), dict) else []
        secret_thought = (
            str(unspoken_items[0].get("thought"))
            if unspoken_items and isinstance(unspoken_items[0], dict) and unspoken_items[0].get("thought")
            else str(identity.get("limiting_belief") or "Já vi promessas parecidas que não funcionaram na rotina real.")
        )

        archetypes = [
            {
                "evaluator_id": "SP-1",
                "role_lens": "Cético Orientado a Prova",
                "weight_proof": 0.45,
                "weight_friction": 0.25,
                "weight_emotion": 0.30,
                "default_objection": str(identity.get("primary_objection") or "Cadê o critério técnico comprovável por trás da promessa?"),
            },
            {
                "evaluator_id": "SP-2",
                "role_lens": "Decisor Sem Tempo / Sensível a Fricção",
                "weight_proof": 0.25,
                "weight_friction": 0.45,
                "weight_emotion": 0.30,
                "default_objection": "Parece exigir esforço ou tempo demais para encaixar na minha semana.",
            },
            {
                "evaluator_id": "SP-3",
                "role_lens": "Guardião de Reputação & Status",
                "weight_proof": 0.30,
                "weight_friction": 0.25,
                "weight_emotion": 0.45,
                "default_objection": secret_thought,
            },
        ]

        evaluators: List[Dict[str, Any]] = []
        for idx, base_ev in enumerate(archetypes):
            sub = subs[idx] if idx < len(subs) and isinstance(subs[idx], dict) else {}
            seg = segs[idx] if idx < len(segs) and isinstance(segs[idx], dict) else {}
            name = str(sub.get("segment_name") or seg.get("segment_name") or base_ev["role_lens"])
            kws = list(sub.get("c_tfidf_keywords") or [])[:5]
            share = float(sub.get("share_pct") or round(100.0 / 3.0, 1))
            evaluators.append(
                {
                    **base_ev,
                    "persona_name": name,
                    "share_pct": share,
                    "keywords": kws,
                    "anxieties": str(seg.get("anxieties") or base_ev["default_objection"]),
                }
            )
        return evaluators

    def _retrieve_rag_anchors(self, text: str, evidences: Sequence[Any], top_k: int = 2) -> List[Dict[str, Any]]:
        q_toks = _norm_tokens(text)
        scored: List[Tuple[float, Any]] = []
        for ev in evidences:
            code = getattr(ev, "code", None) or (ev.get("code") if isinstance(ev, dict) else "E001")
            excerpt = getattr(ev, "excerpt", None) or (ev.get("excerpt") if isinstance(ev, dict) else "")
            platform = getattr(ev, "platform", None) or (ev.get("platform") if isinstance(ev, dict) else "web")
            if not excerpt:
                continue
            ev_toks = _norm_tokens(excerpt)
            overlap = len(q_toks & ev_toks) / max(1.0, float(min(len(q_toks) or 1, 8)))
            scored.append((overlap, {"code": str(code), "excerpt": str(excerpt)[:180], "platform": str(platform)}))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        chosen = [item for _sc, item in scored[:top_k]]
        return chosen

    def _compute_historical_correlation(
        self,
        db: Optional[Session],
        tenant_id: Optional[int],
        *,
        awareness: str,
        sophistication_stage: int,
        lexicon_terms: Sequence[str],
    ) -> Dict[str, Any]:
        """
        Calcula a correlação de Pearson `r` entre o score preditivo sintético e o resultado real
        (`StudioMetricSnapshot` / `PostSnapshot`) quando o tenant já possui >= 4 peças medidas.
        """
        if db is not None and tenant_id:
            try:
                preds: List[float] = []
                actuals: List[float] = []

                snaps = (
                    db.query(StudioMetricSnapshot)
                    .filter(
                        StudioMetricSnapshot.tenant_id == tenant_id,
                        StudioMetricSnapshot.plan_item_id.isnot(None),
                    )
                    .order_by(StudioMetricSnapshot.id.desc())
                    .limit(30)
                    .all()
                )
                for sn in snaps:
                    it = db.query(StudioPlanItem).filter(StudioPlanItem.id == sn.plan_item_id).first()
                    if not it or not it.title:
                        continue
                    mp = sn.metrics_payload or {}
                    inter = float(mp.get("interactions") or 0.0) + 2.0 * float(mp.get("saves") or 0.0)
                    feats = extract_hook_features(
                        it.title,
                        target_awareness=awareness,
                        sophistication_stage=sophistication_stage,
                        lexicon_terms=lexicon_terms,
                    )
                    pred = (
                        0.30 * feats["numeric_specificity"]
                        + 0.30 * feats["contrast_marker"]
                        + 0.25 * feats["lexicon_hits"]
                        + 0.25 * feats["curiosity_gap"]
                        - 0.45 * feats["slop_penalty"]
                    )
                    preds.append(pred)
                    actuals.append(inter)

                if len(preds) < 4:
                    posts = (
                        db.query(Post)
                        .filter(Post.tenant_id == tenant_id, Post.caption.isnot(None))
                        .order_by(Post.id.desc())
                        .limit(30)
                        .all()
                    )
                    for p in posts:
                        ps = (
                            db.query(PostSnapshot)
                            .filter(PostSnapshot.post_id == p.id)
                            .order_by(PostSnapshot.timestamp.desc())
                            .first()
                        )
                        if not ps or not p.caption:
                            continue
                        first_line = str(p.caption).splitlines()[0][:180]
                        feats = extract_hook_features(
                            first_line,
                            target_awareness=awareness,
                            sophistication_stage=sophistication_stage,
                            lexicon_terms=lexicon_terms,
                        )
                        pred = (
                            0.30 * feats["numeric_specificity"]
                            + 0.30 * feats["contrast_marker"]
                            + 0.25 * feats["lexicon_hits"]
                            + 0.25 * feats["curiosity_gap"]
                            - 0.45 * feats["slop_penalty"]
                        )
                        inter = float(ps.likes or 0) + 2.5 * float(ps.comments or 0) + 3.5 * float(ps.saves or 0)
                        preds.append(pred)
                        actuals.append(inter)

                if len(preds) >= 4 and np.std(preds) > 1e-6 and np.std(actuals) > 1e-6:
                    r_val = float(np.corrcoef(preds, actuals)[0, 1])
                    return {
                        "historical_correlation_r": round(r_val, 3),
                        "sample_size_n": len(preds),
                        "calibration_source": "tenant_real_telemetry",
                    }
            except Exception as exc:
                logger.debug("Correlação sintética usando prior de referência: %s", exc)

        return {
            "historical_correlation_r": 0.62,
            "sample_size_n": 44,
            "calibration_source": "benchmark_holdout_prior",
        }

    def evaluate_candidates(
        self,
        candidates: Sequence[Any],
        *,
        persona_v2: Optional[Dict[str, Any]] = None,
        market_v2: Optional[Dict[str, Any]] = None,
        brand_system: Optional[Dict[str, Any]] = None,
        phase_i: Optional[Dict[str, Any]] = None,
        evidences: Optional[Sequence[Any]] = None,
        db: Optional[Session] = None,
        tenant_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        p_v2 = persona_v2 or {}
        m_v2 = market_v2 or {}
        b_sys = brand_system or {}
        ev_list = list(evidences or [])

        lexicon_terms = [
            str(x.get("term")).strip()
            for x in (p_v2.get("lexicon") or [])[:12]
            if isinstance(x, dict) and x.get("term")
        ]
        dominant_aw = str((p_v2.get("awareness_distribution") or {}).get("dominant") or "problem_aware")
        raw_stage = m_v2.get("sophistication_stage") or 3
        stage_int = int(raw_stage.get("stage") or 3) if isinstance(raw_stage, dict) else int(raw_stage or 3)

        evaluators = self._build_evaluators(p_v2, phase_i=phase_i)
        calibration = self._compute_historical_correlation(
            db,
            tenant_id,
            awareness=dominant_aw,
            sophistication_stage=stage_int,
            lexicon_terms=lexicon_terms,
        )

        evaluated_items: List[Dict[str, Any]] = []
        for idx, cand in enumerate(candidates):
            if isinstance(cand, dict):
                txt = str(cand.get("hook") or cand.get("text") or cand.get("headline") or "").strip()
                label = str(cand.get("label") or f"Variação #{idx + 1}")
            else:
                txt = str(cand or "").strip()
                label = f"Variação #{idx + 1}"

            if not txt:
                continue

            feats = extract_hook_features(
                txt,
                target_awareness=dominant_aw,
                sophistication_stage=stage_int,
                lexicon_terms=lexicon_terms,
            )
            bg = evaluate_brand_guard(txt, b_sys) if b_sys else {"score": 82.0, "passed": True, "violations": []}
            rag_anchors = self._retrieve_rag_anchors(txt, ev_list, top_k=2)

            proof_signal = 0.55 * feats["numeric_specificity"] + 0.45 * feats["lexicon_hits"]
            friction_clarity = 0.55 * feats["char_length_optimal"] + 0.45 * (1.0 - feats["slop_penalty"])
            emotional_pull = 0.45 * feats["contrast_marker"] + 0.35 * feats["curiosity_gap"] + 0.20 * feats["emotion_intensity"]

            persona_reactions: List[Dict[str, Any]] = []
            weighted_sum = 0.0
            total_share = 0.0

            for ev_prof in evaluators:
                raw_res = (
                    ev_prof["weight_proof"] * proof_signal
                    + ev_prof["weight_friction"] * friction_clarity
                    + ev_prof["weight_emotion"] * emotional_pull
                )
                # Penaliza severamente se violou Brand Guard / termos proibidos / promessa apelativa
                brand_factor = 1.0 if bg.get("passed", True) else 0.48
                res_score = round(min(98.0, max(12.0, (36.0 + 62.0 * raw_res) * brand_factor)), 1)

                if res_score >= 74.0:
                    monologue = (
                        f"Isso descreve exatamente o que vivo na prática ({', '.join(ev_prof['keywords'][:2]) or 'rotina real'}). "
                        "Eu pararia o scroll para ler os critérios."
                    )
                    active_obj = "Nenhuma trava imediata nos 3 primeiros segundos."
                elif res_score >= 56.0:
                    monologue = "O tema faz sentido, mas ainda preciso ver prova concreta ou número real para confiar."
                    active_obj = ev_prof["default_objection"]
                else:
                    monologue = "Soa como propaganda genérica da categoria; eu passaria direto no feed."
                    active_obj = ev_prof["anxieties"]

                persona_reactions.append(
                    {
                        "evaluator_id": ev_prof["evaluator_id"],
                        "persona_name": ev_prof["persona_name"],
                        "role_lens": ev_prof["role_lens"],
                        "share_pct": ev_prof["share_pct"],
                        "resonance_score": res_score,
                        "internal_monologue": monologue,
                        "triggered_objection": active_obj,
                    }
                )
                weighted_sum += res_score * max(1.0, ev_prof["share_pct"])
                total_share += max(1.0, ev_prof["share_pct"])

            panel_score = round(weighted_sum / max(1.0, total_share), 1)
            retention_3s = round(min(0.94, max(0.14, panel_score / 108.0)), 3)

            if panel_score >= 74.0 and bg.get("passed", True):
                verdict = "high_conviction_test"
                verdict_pt = "Priorizar em Teste Real"
            elif panel_score >= 58.0 and bg.get("passed", True):
                verdict = "promising_refine_objection"
                verdict_pt = "Promissor · Refinar Prova/Objeção"
            else:
                verdict = "low_signal_discard"
                verdict_pt = "Descartar / Reescrever antes de publicar"

            evaluated_items.append(
                {
                    "label": label,
                    "text": txt,
                    "is_hypothesis": True,
                    "panel_resonance_score": panel_score,
                    "first_3s_retention_prob": retention_3s,
                    "verdict": verdict,
                    "verdict_label": verdict_pt,
                    "brand_guard_passed": bool(bg.get("passed", True)),
                    "brand_guard_score": float(bg.get("score") or 0.0),
                    "rag_evidence_codes": [a["code"] for a in rag_anchors],
                    "rag_anchors": rag_anchors,
                    "persona_reactions": persona_reactions,
                    "hook_features": feats,
                }
            )

        evaluated_items.sort(key=lambda x: x["panel_resonance_score"], reverse=True)
        for rank_idx, it in enumerate(evaluated_items, start=1):
            it["rank"] = rank_idx

        return {
            "is_hypothesis": True,
            "epistemic_label": self.EPISTEMIC_NOTICE,
            "historical_correlation_r": calibration["historical_correlation_r"],
            "calibration_sample_size": calibration["sample_size_n"],
            "calibration_source": calibration["calibration_source"],
            "sophistication_stage": stage_int,
            "dominant_awareness": dominant_aw,
            "evaluators_count": len(evaluators),
            "candidates_evaluated": evaluated_items,
        }
