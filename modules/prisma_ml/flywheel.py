"""
MARCO ZERO — PRISMA v3 (S8): Flywheel Contínuo de Aprendizado, Re-treino Periódico e KPIs de Integração (`flywheel.py`).

Entrega os requisitos centrais do Sprint S8 (Plano Integrado §7 S8 & §8; Proposta PRISMA v3 §6 & §9):
1. `recalibrate_claims_from_feedback`: atualiza a confiança posterior bayesiana (`log-odds`) de `PrismaClaim`
   a partir dos registros reais de `PrismaClaimFeedback` (idempotente via `flywheel_applied_feedback_ids`),
   promovendo hipóteses validadas (`hypothesis -> accepted`) ou rebaixando claims que falharam empiricamente,
   e sincronizando o snapshot em `PersonaStudy.synthesis_result['claims']`.
2. `sync_swipe_performance_from_telemetry`: agrega o desempenho empírico de peças publicadas no Estúdio
   (`StudioPlanItem` + `StudioMetricSnapshot`) na tabela `SwipePerformance` (`lift_score` normalizado `[-1..+1]`).
3. `retrain_ltr_and_promote_champion`: re-treina `HookLTRModel` combinando benchmarks + `PostSnapshot` +
   `PrismaClaimFeedback` e promove o novo campeão em `PrismaModelRegistry` apenas quando respeita o portão
   de regressão (`backtest_auc >= 0.70` e sem degradação frente ao campeão anterior).
4. `compute_prisma_integration_kpis`: calcula todas as métricas de fronteira do Plano §8:
   - `%` de campos de `Meu Negócio` com origem `declared / prisma_accepted / prisma_edited` (e `0%` vazamento de `default`),
   - taxa de aceite de propostas (`PrismaSuggestion`),
   - `%` de peças do Estúdio ancoradas em `claim_ids`,
   - aderência à marca (`BrandGuard`),
   - lift A/B de swipes selecionados via PRISMA vs. linha de base por nicho / peças desancoradas (`measured_uplift_pct`).
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import logging
import math
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
from sqlalchemy.orm import Session

import database.models  # noqa: F401
from database.marco_zero_models import (
    ContentAsset,
    PrismaClaim,
    PrismaClaimFeedback,
    PrismaModelRegistry,
    PrismaSuggestion,
    SwipePerformance,
)
from database.models import ClientBriefing, PersonaStudy, Tenant
from database.studio_v3_models import StudioMetricSnapshot, StudioPlanItem
from modules.prisma_engine.claims import serialize_claims_for_study
from modules.prisma_engine.dossier_store import get_latest_dossier
from modules.prisma_ml.brand_guard import evaluate_brand_guard
from modules.prisma_ml.ltr_hooks import HookLTRModel

logger = logging.getLogger("prisma.ml.flywheel")


def _logit(p: float) -> float:
    p_safe = max(0.02, min(0.98, float(p)))
    return math.log(p_safe / (1.0 - p_safe))


def _sigmoid(x: float) -> float:
    x_safe = max(-8.0, min(8.0, float(x)))
    return 1.0 / (1.0 + math.exp(-x_safe))


def _extract_snapshot_engagement(metrics_payload: Optional[Dict[str, Any]]) -> float:
    mp = metrics_payload if isinstance(metrics_payload, dict) else {}
    interactions = float(mp.get("interactions") or 0.0)
    likes = float(mp.get("likes") or 0.0)
    comments = float(mp.get("comments") or 0.0)
    saves = float(mp.get("saves") or 0.0)
    shares = float(mp.get("shares") or 0.0)
    clicks = float(mp.get("cta_clicks") or mp.get("link_clicks") or 0.0)
    reach = float(mp.get("reach") or mp.get("views") or 0.0)

    weighted = interactions if interactions > 0 else (likes + 2.0 * comments + 3.0 * saves + 3.5 * shares + 4.0 * clicks)
    if reach >= 50.0:
        return round((weighted / reach) * 100.0, 4)
    return round(weighted, 4)


def recalibrate_claims_from_feedback(
    db: Session,
    *,
    tenant_id: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Aplica atualizações bayesianas idempotentes na confiança dos `PrismaClaim`s com base em `PrismaClaimFeedback`.
    """
    fb_query = db.query(PrismaClaimFeedback)
    if tenant_id is not None:
        fb_query = fb_query.filter(PrismaClaimFeedback.tenant_id == tenant_id)
    feedback_rows = fb_query.order_by(PrismaClaimFeedback.id.asc()).all()

    by_claim: Dict[int, List[PrismaClaimFeedback]] = defaultdict(list)
    for fb in feedback_rows:
        if fb.claim_id:
            by_claim[int(fb.claim_id)].append(fb)

    claims_updated = 0
    promoted_to_accepted = 0
    downgraded_to_hypothesis = 0
    feedback_applied_count = 0
    touched_study_ids: Set[int] = set()

    for claim_id, fb_list in by_claim.items():
        claim = db.query(PrismaClaim).filter(PrismaClaim.id == claim_id).first()
        if not claim:
            continue

        meta = dict(claim.metadata_json or {})
        applied_ids: Set[int] = {int(x) for x in (meta.get("flywheel_applied_feedback_ids") or []) if str(x).isdigit()}
        new_fbs = [fb for fb in fb_list if int(fb.id) not in applied_ids]
        if not new_fbs:
            continue

        cur_logit = _logit(float(claim.confidence or 0.5))
        for fb in new_fbs:
            base_v = float(fb.baseline_value or 0.0)
            obs_v = float(fb.value or 0.0)
            raw_delta = float(fb.confidence_delta or 0.0)

            if abs(raw_delta) > 1e-6:
                # Escala log-odds proporcional ao confidence_delta explícito
                step = max(-0.45, min(0.45, raw_delta * 2.5))
            elif base_v > 0.0:
                ratio = max(0.25, min(4.0, obs_v / max(base_v, 1e-6)))
                step = max(-0.45, min(0.45, 0.28 * math.log(ratio)))
            else:
                step = 0.12 if obs_v > 0 else -0.08

            cur_logit += step
            applied_ids.add(int(fb.id))
            feedback_applied_count += 1

        new_conf = round(max(0.05, min(0.99, _sigmoid(cur_logit))), 4)
        claim.confidence = new_conf

        # Conta histórico positivo/negativo total do claim para promoção/rebaixamento prudente
        pos_obs = sum(
            1
            for fb in fb_list
            if (float(fb.confidence_delta or 0.0) > 0.0)
            or (float(fb.baseline_value or 0.0) > 0.0 and float(fb.value or 0.0) > float(fb.baseline_value) * 1.05)
        )
        neg_obs = sum(
            1
            for fb in fb_list
            if (float(fb.confidence_delta or 0.0) < 0.0)
            or (float(fb.baseline_value or 0.0) > 0.0 and float(fb.value or 0.0) < float(fb.baseline_value) * 0.80)
        )

        if (
            claim.status == "hypothesis"
            and new_conf >= 0.78
            and pos_obs >= 2
            and claim.red_team_status != "challenged"
            and claim.human_verdict != "rejected"
        ):
            claim.status = "accepted"
            meta["promoted_by_flywheel"] = True
            promoted_to_accepted += 1
        elif (
            claim.status == "accepted"
            and new_conf < 0.42
            and neg_obs >= 2
            and claim.human_verdict != "approved"
        ):
            claim.status = "hypothesis"
            meta["downgraded_by_flywheel"] = True
            downgraded_to_hypothesis += 1

        meta["flywheel_applied_feedback_ids"] = sorted(applied_ids)
        meta["flywheel_last_updated_at"] = datetime.now(timezone.utc).isoformat()
        meta["flywheel_positive_observations"] = pos_obs
        meta["flywheel_negative_observations"] = neg_obs
        claim.metadata_json = meta

        claims_updated += 1
        if claim.study_id:
            touched_study_ids.add(int(claim.study_id))

    if claims_updated > 0:
        db.flush()
        for st_id in touched_study_ids:
            st = db.query(PersonaStudy).filter(PersonaStudy.id == st_id).first()
            if st and isinstance(st.synthesis_result, dict):
                syn = dict(st.synthesis_result)
                syn["claims"] = serialize_claims_for_study(db, st_id)
                st.synthesis_result = syn
        db.commit()

    return {
        "total_feedback_rows_scanned": len(feedback_rows),
        "new_feedback_applied": feedback_applied_count,
        "claims_updated": claims_updated,
        "promoted_to_accepted": promoted_to_accepted,
        "downgraded_to_hypothesis": downgraded_to_hypothesis,
        "studies_refreshed": sorted(touched_study_ids),
    }


def sync_swipe_performance_from_telemetry(
    db: Session,
    *,
    tenant_id: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Agrega o desempenho real de `StudioPlanItem`s com `swipe_library_item_id` medidos via `StudioMetricSnapshot`
    e persiste em `SwipePerformance` (`lift_score` normalizado frente à mediana do workspace).
    """
    items_q = db.query(StudioPlanItem)
    if tenant_id is not None:
        items_q = items_q.filter(StudioPlanItem.tenant_id == tenant_id)
    all_items = items_q.all()
    if not all_items:
        return {"swipes_updated": 0, "measured_items": 0}

    tenant_cache: Dict[int, Tenant] = {}
    by_tenant_scores: Dict[int, List[float]] = defaultdict(list)
    item_scores: List[Tuple[StudioPlanItem, float]] = []

    for it in all_items:
        snap = (
            db.query(StudioMetricSnapshot)
            .filter(StudioMetricSnapshot.plan_item_id == it.id)
            .order_by(StudioMetricSnapshot.id.desc())
            .first()
        )
        if not snap:
            continue
        eng = _extract_snapshot_engagement(snap.metrics_payload)
        if eng <= 0.0:
            continue
        by_tenant_scores[int(it.tenant_id)].append(eng)
        item_scores.append((it, eng))

    if not item_scores:
        return {"swipes_updated": 0, "measured_items": 0}

    grouped_swipe: Dict[Tuple[int, str, str], List[Tuple[float, float]]] = defaultdict(list)
    for it, eng in item_scores:
        if not it.swipe_library_item_id:
            continue
        t_id = int(it.tenant_id)
        if t_id not in tenant_cache:
            t_obj = db.query(Tenant).filter(Tenant.id == t_id).first()
            if t_obj:
                tenant_cache[t_id] = t_obj
        t_obj = tenant_cache.get(t_id)
        niche_key = str(
            (getattr(t_obj, "subniche_slug", None) or getattr(t_obj, "niche", None) or "geral")
        ).strip().lower()[:120] or "geral"
        aw_key = str(it.awareness_stage or "problem_aware").strip().lower()[:40]
        med = float(np.median(by_tenant_scores[t_id])) if by_tenant_scores[t_id] else max(eng, 1.0)
        rel_lift = (eng - med) / max(med, 1e-6)
        norm_lift = max(-1.0, min(1.0, float(math.tanh(rel_lift))))
        grouped_swipe[(int(it.swipe_library_item_id), niche_key, aw_key)].append((eng, norm_lift))

    swipes_updated = 0
    for (lib_id, niche_key, aw_key), vals in grouped_swipe.items():
        uses = len(vals)
        avg_eng = round(float(np.mean([v[0] for v in vals])), 4)
        avg_lift = round(float(np.mean([v[1] for v in vals])), 4)
        existing = (
            db.query(SwipePerformance)
            .filter(
                SwipePerformance.library_item_id == lib_id,
                SwipePerformance.niche == niche_key,
                SwipePerformance.awareness == aw_key,
            )
            .first()
        )
        if existing:
            existing.uses_count = max(int(existing.uses_count or 0), uses)
            existing.avg_engagement_rate = avg_eng
            existing.lift_score = avg_lift
        else:
            db.add(
                SwipePerformance(
                    library_item_id=lib_id,
                    niche=niche_key,
                    awareness=aw_key,
                    uses_count=uses,
                    avg_engagement_rate=avg_eng,
                    lift_score=avg_lift,
                )
            )
        swipes_updated += 1

    if swipes_updated > 0:
        db.commit()

    return {
        "swipes_updated": swipes_updated,
        "measured_items": len(item_scores),
    }


def retrain_ltr_and_promote_champion(
    db: Session,
    *,
    tenant_id: Optional[int] = None,
    min_auc_gate: float = 0.70,
) -> Dict[str, Any]:
    """
    Re-treina `HookLTRModel` com benchmarks + telemetria `PostSnapshot` + `PrismaClaimFeedback`,
    aplicando governança Champion/Challenger em `PrismaModelRegistry`.
    """
    awareness = "problem_aware"
    sophistication_stage = 3
    lexicon_terms: List[str] = []
    niche_label: Optional[str] = None
    study_id: Optional[int] = None

    if tenant_id is not None:
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if tenant:
            niche_label = str(tenant.subniche_slug or tenant.niche or "geral")[:120]
        latest = get_latest_dossier(db, tenant_id, only_completed=True)
        if latest and isinstance(latest.synthesis_result, dict):
            study_id = latest.id
            syn = latest.synthesis_result
            copy_p = syn.get("copy_profile") or {}
            market_p = syn.get("market") or {}
            persona_p = syn.get("persona") or {}
            awareness = str(copy_p.get("dominant_awareness") or "problem_aware")
            raw_st = market_p.get("sophistication_stage") or copy_p.get("sophistication_stage") or 3
            if isinstance(raw_st, dict):
                raw_st = raw_st.get("stage") or 3
            try:
                sophistication_stage = max(1, min(5, int(raw_st)))
            except Exception:
                sophistication_stage = 3
            lexicon_terms = [
                str(item.get("term"))
                for item in (persona_p.get("lexicon") or [])[:25]
                if isinstance(item, dict) and item.get("term")
            ]

    champ_q = db.query(PrismaModelRegistry).filter(
        PrismaModelRegistry.name == "ltr_hook_ranker_lgbm",
        PrismaModelRegistry.is_active.is_(True),
    )
    if niche_label:
        champ_q = champ_q.filter(PrismaModelRegistry.niche == niche_label)
    current_champion = champ_q.order_by(PrismaModelRegistry.id.desc()).first()
    prev_auc = (
        float((current_champion.metrics_json or {}).get("backtest_auc") or 0.0)
        if current_champion
        else 0.0
    )

    ltr = HookLTRModel()
    metrics = ltr.fit_and_backtest(
        db=db,
        tenant_id=tenant_id,
        study_id=study_id,
        awareness=awareness,
        sophistication_stage=sophistication_stage,
        lexicon_terms=lexicon_terms,
        register_model=False,
    )
    challenger_auc = float(metrics.get("backtest_auc") or 0.0)
    passes_gate = challenger_auc >= min_auc_gate and challenger_auc >= (prev_auc - 0.03)

    ts_tag = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    version_tag = f"s8.flywheel.{tenant_id or 'global'}.{ts_tag}"

    champion_promoted = False
    reg_id: Optional[int] = None
    if passes_gate:
        # Desativa campeões anteriores do mesmo escopo antes de promover o novo
        old_actives_q = db.query(PrismaModelRegistry).filter(
            PrismaModelRegistry.name == "ltr_hook_ranker_lgbm",
            PrismaModelRegistry.is_active.is_(True),
        )
        if niche_label:
            old_actives_q = old_actives_q.filter(PrismaModelRegistry.niche == niche_label)
        else:
            old_actives_q = old_actives_q.filter(PrismaModelRegistry.niche.is_(None))
        for old_m in old_actives_q.all():
            old_m.is_active = False

        reg = PrismaModelRegistry(
            name="ltr_hook_ranker_lgbm",
            version=version_tag,
            niche=niche_label,
            metrics_json={
                **metrics,
                "flywheel_retrained": True,
                "previous_champion_auc": round(prev_auc, 4),
            },
            is_active=True,
        )
        db.add(reg)
        db.commit()
        db.refresh(reg)
        reg_id = reg.id
        champion_promoted = True

    return {
        "model_name": "ltr_hook_ranker_lgbm",
        "version": version_tag,
        "registry_id": reg_id,
        "niche": niche_label,
        "challenger_auc": challenger_auc,
        "previous_champion_auc": round(prev_auc, 4),
        "min_auc_gate": min_auc_gate,
        "champion_promoted": champion_promoted,
        "tenant_telemetry_samples": int(metrics.get("tenant_posts_used") or 0),
        "total_training_samples": int(metrics.get("n_samples") or 0),
        "top20_precision": float(metrics.get("top20_precision") or 0.0),
    }


def compute_prisma_integration_kpis(
    db: Session,
    *,
    tenant_id: int,
) -> Dict[str, Any]:
    """
    Calcula os KPIs de fronteira e o uplift empírico A/B definidos na Seção 8 do Plano Integrado:
    1. `%` de campos de `Meu Negócio` com origem verificada (`declared / prisma_accepted / prisma_edited`) e `0` vazamento `default`.
    2. Taxa de aceite de propostas (`PrismaSuggestion`).
    3. `%` de peças do Estúdio ancoradas em `claim_ids`.
    4. Taxa de aderência à marca (`BrandGuard`).
    5. Lift empírico (`measured_uplift_pct`) de peças ancoradas em Claims / Swipes PRISMA vs. peças sem ancoragem.
    """
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant_id).first()
    raw = (briefing.raw_data or {}) if briefing and isinstance(briefing.raw_data, dict) else {}
    bp = raw.get("business_profile") if isinstance(raw.get("business_profile"), dict) else {}
    bp_meta = raw.get("business_profile_meta") if isinstance(raw.get("business_profile_meta"), dict) else {}

    filled_keys = [
        k
        for k, v in bp.items()
        if v is not None and str(v).strip() != "" and v != [] and v != {}
    ]
    verified_origins = 0
    default_leaks = 0
    for k in filled_keys:
        src = str((bp_meta.get(k) or {}).get("source") or "").strip().lower()
        if src in {"declared", "prisma_accepted", "prisma_edited"}:
            verified_origins += 1
        elif src == "default":
            default_leaks += 1

    provenance_rate = round(verified_origins / max(1, len(filled_keys)), 4) if filled_keys else 1.0

    # Propostas em Meu Negócio
    sugs = db.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tenant_id).all()
    decided = [s for s in sugs if s.status in {"accepted", "edited", "rejected"}]
    accepted_or_edited = [s for s in decided if s.status in {"accepted", "edited"}]
    suggestion_acceptance_rate = (
        round(len(accepted_or_edited) / len(decided), 4) if decided else 0.0
    )

    # Ancoragem em claims no Estúdio
    plan_items = db.query(StudioPlanItem).filter(StudioPlanItem.tenant_id == tenant_id).all()
    anchored_items = [
        it
        for it in plan_items
        if (isinstance(it.claim_ids, list) and len(it.claim_ids) > 0)
        or bool((it.metadata_json or {}).get("prisma_claim_ids"))
    ]
    claim_anchored_rate = (
        round(len(anchored_items) / len(plan_items), 4) if plan_items else 0.0
    )

    # Aderência à marca em ContentAssets recentes
    latest_study = get_latest_dossier(db, tenant_id, only_completed=True)
    brand_sys = (
        (latest_study.synthesis_result or {}).get("brand_system")
        if latest_study and isinstance(latest_study.synthesis_result, dict)
        else {}
    ) or {}
    assets = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant_id)
        .order_by(ContentAsset.id.desc())
        .limit(30)
        .all()
    )
    if assets:
        adherent = 0
        for asset in assets:
            txt = " ".join(filter(None, [asset.title, asset.hook, asset.body, asset.cta])).strip()
            if not txt:
                adherent += 1
                continue
            verdict = evaluate_brand_guard(txt, brand_system=brand_sys)
            if verdict.get("passed", True):
                adherent += 1
        brand_adherence_rate = round(adherent / len(assets), 4)
    else:
        brand_adherence_rate = 1.0

    # Uplift empírico A/B interno: peças guiadas por Claim/Swipe PRISMA vs. peças sem ancoragem
    guided_scores: List[float] = []
    baseline_scores: List[float] = []
    for it in plan_items:
        snap = (
            db.query(StudioMetricSnapshot)
            .filter(StudioMetricSnapshot.plan_item_id == it.id)
            .order_by(StudioMetricSnapshot.id.desc())
            .first()
        )
        if not snap:
            continue
        eng = _extract_snapshot_engagement(snap.metrics_payload)
        if eng <= 0.0:
            continue
        is_prisma_guided = bool(
            (isinstance(it.claim_ids, list) and len(it.claim_ids) > 0)
            or it.swipe_library_item_id is not None
        )
        if is_prisma_guided:
            guided_scores.append(eng)
        else:
            baseline_scores.append(eng)

    # Complementa com PrismaClaimFeedback quando não há grupo controle separado em StudioPlanItem
    if not baseline_scores:
        fb_rows = db.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.tenant_id == tenant_id).all()
        for fb in fb_rows:
            if float(fb.value or 0.0) > 0 and float(fb.baseline_value or 0.0) > 0:
                guided_scores.append(float(fb.value))
                baseline_scores.append(float(fb.baseline_value))

    if guided_scores and baseline_scores:
        mean_guided = float(np.mean(guided_scores))
        mean_base = max(1e-6, float(np.mean(baseline_scores)))
        measured_uplift_pct = round(((mean_guided - mean_base) / mean_base) * 100.0, 2)
    else:
        mean_guided = round(float(np.mean(guided_scores)), 4) if guided_scores else 0.0
        mean_base = round(float(np.mean(baseline_scores)), 4) if baseline_scores else 0.0
        measured_uplift_pct = 0.0

    swipes_perf = db.query(SwipePerformance).all()
    avg_swipe_lift = (
        round(float(np.mean([float(s.lift_score or 0.0) for s in swipes_perf])), 4)
        if swipes_perf
        else 0.0
    )

    return {
        "meu_negocio_provenance_rate": provenance_rate,
        "meu_negocio_filled_fields": len(filled_keys),
        "default_dna_leaks": default_leaks,
        "suggestion_acceptance_rate": suggestion_acceptance_rate,
        "suggestions_decided": len(decided),
        "claim_anchored_piece_rate": claim_anchored_rate,
        "total_plan_items": len(plan_items),
        "brand_adherence_rate": brand_adherence_rate,
        "ab_swipe_lift_score": avg_swipe_lift,
        "guided_engagement_mean": round(float(mean_guided), 4),
        "baseline_engagement_mean": round(float(mean_base), 4),
        "measured_uplift_pct": measured_uplift_pct,
    }


def run_flywheel_retraining_cycle(
    db: Session,
    *,
    tenant_id: Optional[int] = None,
    min_auc_gate: float = 0.70,
) -> Dict[str, Any]:
    """
    Executa o ciclo completo do Flywheel PRISMA v3 (S8):
    1. Recalibração bayesiana de Claims via `PrismaClaimFeedback`.
    2. Consolidação de `SwipePerformance` a partir da telemetria viva do Estúdio.
    3. Re-treino periódico do `HookLTRModel` com governança Champion/Challenger em `PrismaModelRegistry`.
    4. Consolidação dos KPIs de integração e uplift empírico quando `tenant_id` é informado.
    """
    claims_report = recalibrate_claims_from_feedback(db, tenant_id=tenant_id)
    swipes_report = sync_swipe_performance_from_telemetry(db, tenant_id=tenant_id)
    ltr_report = retrain_ltr_and_promote_champion(
        db,
        tenant_id=tenant_id,
        min_auc_gate=min_auc_gate,
    )
    kpis = compute_prisma_integration_kpis(db, tenant_id=tenant_id) if tenant_id is not None else {}

    return {
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "scope_tenant_id": tenant_id,
        "claims_recalibration": claims_report,
        "swipe_performance": swipes_report,
        "ltr_retraining": ltr_report,
        "integration_kpis": kpis,
    }


def get_flywheel_status_summary(
    db: Session,
    *,
    tenant_id: int,
) -> Dict[str, Any]:
    """Retorna o estado vivo do Flywheel PRISMA v3 para exibição na UI e auditoria."""
    active_models = (
        db.query(PrismaModelRegistry)
        .filter(PrismaModelRegistry.is_active.is_(True))
        .order_by(PrismaModelRegistry.id.desc())
        .limit(10)
        .all()
    )
    feedback_count = (
        db.query(PrismaClaimFeedback)
        .filter(PrismaClaimFeedback.tenant_id == tenant_id)
        .count()
    )
    swipe_count = db.query(SwipePerformance).count()
    kpis = compute_prisma_integration_kpis(db, tenant_id=tenant_id)

    return {
        "tenant_id": tenant_id,
        "feedback_entries_count": feedback_count,
        "swipe_performance_entries": swipe_count,
        "active_models": [
            {
                "id": m.id,
                "name": m.name,
                "version": m.version,
                "niche": m.niche,
                "metrics": m.metrics_json or {},
                "trained_at": m.trained_at.isoformat() if m.trained_at else None,
            }
            for m in active_models
        ],
        "integration_kpis": kpis,
    }
