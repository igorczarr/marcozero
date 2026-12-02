"""
MARCO ZERO — Motor Híbrido de Métricas em Tempo Real, Aprendizado e Plano Vivo (Fase 5).

Implementa a ADR-001 e a Seção 3.5 / Fase 5 do plano mestre:
1. Coleta Híbrida Desacoplada em 3 Camadas:
   - Camada 1 (`apify_radar`): Reconciliação de posts do Instagram via 1ª linha da legenda / `MZ-XXXX` + `PostSnapshot` + `ProfileHistory`.
   - Camada 2 (`meta_graph_api`): Insights oficiais OAuth (`IntegrationStatus` provider `meta_instagram`) com fallback transparente.
   - Camada 3 (`first_party_linkpage` + `manual_self_reported`): Cliques auditados da Linkpage + registro assistido de Directs, leads, reuniões e vendas.
2. Evolução do Radar à Espreita: vincula publicações detectadas diretamente ao `StudioPlanItem`, marcando `published`
   e gravando `StudioMetricSnapshot` por peça e por perfil.
3. Semáforo Vivo por Meta (`ahead | on_track | at_risk | behind`) + direção de tendência (`up | steady | down`).
4. Aprendizado Empírico da Persona: ranking real por formato, carta do Swipe File, gancho e CEP.
5. Recalibração Sugerida do Plano Vivo: gera >= 3 ajustes acionáveis baseados no desempenho real, aplicados apenas mediante confirmação explícita do usuário.
"""
from __future__ import annotations

import json
import urllib.request
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy import desc
from sqlalchemy.orm import Session

from api.utils import clean_db_username
from database.marco_zero_models import ContentAsset, IntegrationStatus
from database.models import (
    LinkpageEvent,
    PostSnapshot,
    ProfileHistory,
    SelfReportedMetric,
    Tenant,
    User,
)
from database.studio_v3_models import (
    StudioMetricSnapshot,
    StudioPlan,
    StudioPlanGoal,
    StudioPlanItem,
)
from modules.analytics.content_attribution import (
    audit_and_reconcile_studio,
    calculate_similarity,
    extract_first_line,
    normalize_text,
)
from modules.studio.domain_vocabulary import (
    FORMAT_PLATFORM_SPECS,
    ContentRoleFamily,
    GoalPaceStatus,
    MetricSource,
    PlanItemStatus,
    StudioFormat,
    evaluate_goal_pace,
)


def _dt_bounds(start_d: date, end_d: date) -> Tuple[datetime, datetime]:
    return (
        datetime.combine(start_d, time.min, tzinfo=timezone.utc),
        datetime.combine(end_d, time.max, tzinfo=timezone.utc),
    )


def _fetch_optional_meta_graph_insights(
    db: Session,
    tenant: Tenant,
) -> Dict[str, Any]:
    """
    Camada 2 (ADR-001): Lê insights da Meta Graph API se a integração `meta_instagram` estiver ativa.
    Opera de forma 100% resiliente: lê cache/metadados sincronizados ou consulta OAuth com timeout curto,
    caindo graciosamente para Apify/Radar se desconectado.
    """
    integ = (
        db.query(IntegrationStatus)
        .filter(
            IntegrationStatus.tenant_id == tenant.id,
            IntegrationStatus.provider == "meta_instagram",
        )
        .first()
    )
    if not integ or not integ.is_connected or integ.status != "active":
        return {"connected": False, "metrics": {}}

    meta = integ.metadata_json if isinstance(integ.metadata_json, dict) else {}
    cached_insights = meta.get("insights") if isinstance(meta.get("insights"), dict) else {}

    # Se houver token OAuth real e ig_user_id configurados em metadata_json, tenta atualizar com timeout seguro (4s)
    access_token = meta.get("access_token")
    ig_user_id = meta.get("ig_user_id") or integ.account_identifier
    if access_token and ig_user_id and str(ig_user_id).isdigit():
        url = (
            f"https://graph.facebook.com/v20.0/{ig_user_id}/insights"
            f"?metric=reach,accounts_engaged&period=day&access_token={access_token}"
        )
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                for entry in payload.get("data") or []:
                    name = entry.get("name")
                    vals = entry.get("values") or []
                    if name and vals:
                        cached_insights[name] = sum(float(v.get("value") or 0) for v in vals)
        except Exception:
            pass

    return {
        "connected": True,
        "account_identifier": integ.account_identifier,
        "last_sync_at": integ.last_sync_at.isoformat() if integ.last_sync_at else None,
        "metrics": cached_insights,
    }


def _collect_items_in_plan_scope(db: Session, plan: StudioPlan) -> List[StudioPlanItem]:
    """
    Coleta todos os `StudioPlanItem` pertencentes ao plano ou aos seus horizontes filhos
    dentro da janela `[plan.start_date, plan.end_date]` do mesmo workspace (`tenant_id`).
    Garante que o painel de `12m`, `6m`, `3m` e `1m` agregue todas as peças reais do período.
    """
    if plan.items:
        return list(plan.items)
    return (
        db.query(StudioPlanItem)
        .filter(
            StudioPlanItem.tenant_id == plan.tenant_id,
            StudioPlanItem.scheduled_date >= plan.start_date,
            StudioPlanItem.scheduled_date <= plan.end_date,
        )
        .order_by(StudioPlanItem.scheduled_date.asc(), StudioPlanItem.slot_order.asc())
        .all()
    )


def _reconcile_posts_to_plan_items(
    db: Session,
    *,
    tenant: Tenant,
    plan: StudioPlan,
    audit_data: Dict[str, Any],
) -> int:
    """
    Evolução do Radar à Espreita:
    1. Se um post reconciliado pelo Estúdio (`matched_piece_id`) pertence a um `ContentAsset` com `plan_item_id`,
       promove automaticamente o `StudioPlanItem` para `published` e grava snapshot de métricas da peça!
    2. Se um post ainda não atribuído casar diretamente (>= 0.65) com o título de um `StudioPlanItem` do plano,
       vincula e promove o `StudioPlanItem` para `published`!
    """
    plan_items = _collect_items_in_plan_scope(db, plan)
    if not plan_items:
        return 0

    items_by_id = {it.id: it for it in plan_items}
    assets = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant.id)
        .all()
    )
    assets_by_id = {a.id: a for a in assets}

    today = date.today()
    linked_count = 0

    for post_row in audit_data.get("audit_items") or []:
        shortcode = str(post_row.get("shortcode") or "")[:80] or None
        likes = int(post_row.get("likes") or 0)
        comments = int(post_row.get("comments") or 0)
        matched_piece_id = post_row.get("matched_piece_id")

        matched_plan_item: Optional[StudioPlanItem] = None
        matched_asset: Optional[ContentAsset] = assets_by_id.get(matched_piece_id) if matched_piece_id else None

        if matched_asset and matched_asset.plan_item_id and matched_asset.plan_item_id in items_by_id:
            matched_plan_item = items_by_id[matched_asset.plan_item_id]
        else:
            # Tenta casar diretamente a 1ª linha da legenda com os itens do plano ativo
            norm_hook = normalize_text(post_row.get("first_line_hook") or "")
            if norm_hook:
                best_item = None
                best_score = 0.0
                for it in plan_items:
                    score = calculate_similarity(norm_hook, normalize_text(it.title))
                    if score > best_score:
                        best_score = score
                        best_item = it
                if best_item and best_score >= 0.65:
                    matched_plan_item = best_item
                    if matched_asset and matched_asset.plan_item_id is None:
                        matched_asset.plan_item_id = best_item.id

        if matched_plan_item:
            if matched_plan_item.status != PlanItemStatus.PUBLISHED.value:
                matched_plan_item.status = PlanItemStatus.PUBLISHED.value
                linked_count += 1

            # Busca views/saves do PostSnapshot caso exista no banco
            views_val = 0
            saves_val = 0
            if shortcode:
                snap_db = (
                    db.query(PostSnapshot)
                    .filter(PostSnapshot.post_shortcode == shortcode)
                    .order_by(desc(PostSnapshot.date))
                    .first()
                )
                if snap_db:
                    views_val = int(snap_db.views or 0)
                    saves_val = int(snap_db.saves or 0)

            est_reach = views_val if views_val > 0 else max(likes * 12, (likes + comments) * 10)
            saves_rate = round((saves_val / est_reach) * 100.0, 2) if est_reach > 0 else 0.0

            existing_snap = (
                db.query(StudioMetricSnapshot)
                .filter(
                    StudioMetricSnapshot.tenant_id == tenant.id,
                    StudioMetricSnapshot.plan_item_id == matched_plan_item.id,
                    StudioMetricSnapshot.snapshot_date == today,
                )
                .first()
            )
            payload_metrics = {
                "likes": likes,
                "comments": comments,
                "reach": est_reach,
                "saves": saves_val,
                "saves_per_reach_pct": saves_rate,
                "interactions": likes + comments + saves_val,
            }
            if existing_snap:
                existing_snap.metrics_payload = payload_metrics
                existing_snap.external_post_shortcode = shortcode
            else:
                db.add(
                    StudioMetricSnapshot(
                        tenant_id=tenant.id,
                        plan_id=plan.id,
                        plan_item_id=matched_plan_item.id,
                        content_asset_id=matched_asset.id if matched_asset else None,
                        snapshot_date=today,
                        source=MetricSource.APIFY_RADAR.value,
                        metrics_payload=payload_metrics,
                        external_post_shortcode=shortcode,
                    )
                )

    return linked_count


def _calculate_cep_execution_coverage(
    db: Session,
    plan: StudioPlan,
) -> Tuple[float, List[str], List[str]]:
    """
    Calcula a cobertura REAL de CEPs executados/em monitoramento vs. CEPs planejados,
    identificando quais CEPs do estudo PRISMA ainda não saíram do papel!
    """
    target_ceps = [
        (c.get("cep") if isinstance(c, dict) else str(c)).strip()
        for c in (plan.cep_targets or [])
        if c
    ]
    if not target_ceps:
        return 100.0, [], []

    scoped_items = _collect_items_in_plan_scope(db, plan)
    active_statuses = {
        PlanItemStatus.APPROVED.value,
        PlanItemStatus.SCHEDULED.value,
        PlanItemStatus.READY_MONITORING.value,
        PlanItemStatus.PUBLISHED.value,
    }
    executed_ceps_low = {
        (it.cep_trigger or "").strip().lower()
        for it in scoped_items
        if it.status in active_statuses and it.cep_trigger
    }

    covered: List[str] = []
    uncovered: List[str] = []
    for cep_str in target_ceps:
        if cep_str.lower() in executed_ceps_low:
            covered.append(cep_str)
        else:
            uncovered.append(cep_str)

    pct = round((len(covered) / len(target_ceps)) * 100.0, 1)
    return pct, covered, uncovered


def compute_persona_performance_learnings(
    db: Session,
    *,
    tenant: Tenant,
    plan: StudioPlan,
) -> Dict[str, Any]:
    """
    Analisa os snapshots das peças do plano para descobrir empiricamente:
    - Quais formatos trazem mais alcance e interações para esta persona;
    - Quais cartas do Swipe File performam melhor;
    - Quais ganchos/títulos e CEPs lideram os resultados.
    """
    item_snaps = (
        db.query(StudioMetricSnapshot)
        .filter(
            StudioMetricSnapshot.tenant_id == tenant.id,
            StudioMetricSnapshot.plan_item_id.isnot(None),
        )
        .order_by(desc(StudioMetricSnapshot.snapshot_date), desc(StudioMetricSnapshot.id))
        .all()
    )
    latest_by_item: Dict[int, StudioMetricSnapshot] = {}
    for sn in item_snaps:
        if sn.plan_item_id and sn.plan_item_id not in latest_by_item:
            latest_by_item[sn.plan_item_id] = sn

    scoped_items = _collect_items_in_plan_scope(db, plan)
    items_by_id = {it.id: it for it in scoped_items}
    by_format: Dict[str, Dict[str, float]] = defaultdict(
        lambda: {"count": 0, "reach": 0.0, "interactions": 0.0, "saves": 0.0}
    )
    by_swipe: Dict[str, Dict[str, float]] = defaultdict(
        lambda: {"count": 0, "reach": 0.0, "interactions": 0.0}
    )
    top_pieces: List[Dict[str, Any]] = []

    for item_id, snap in latest_by_item.items():
        it = items_by_id.get(item_id)
        if not it:
            continue
        mp = snap.metrics_payload or {}
        reach = float(mp.get("reach") or 0)
        interactions = float(mp.get("interactions") or (mp.get("likes", 0) + mp.get("comments", 0)))
        saves = float(mp.get("saves") or 0)

        fmt = it.format or "reels"
        by_format[fmt]["count"] += 1
        by_format[fmt]["reach"] += reach
        by_format[fmt]["interactions"] += interactions
        by_format[fmt]["saves"] += saves

        sw_label = it.swipe_study_label or "Swipe File Marco Zero"
        by_swipe[sw_label]["count"] += 1
        by_swipe[sw_label]["reach"] += reach
        by_swipe[sw_label]["interactions"] += interactions

        top_pieces.append({
            "item_id": it.id,
            "title": it.title,
            "format": fmt,
            "library_item_id": getattr(it, "swipe_library_item_id", None),
            "swipe_study_label": sw_label,
            "cep_trigger": it.cep_trigger,
            "claim_ids": list(it.claim_ids or (it.metadata_json or {}).get("claim_ids") or []),
            "reach": int(reach),
            "interactions": int(interactions),
            "saves": int(saves),
            "_snap_id": snap.id,
        })

    # Loop fechado PRISMA v3 (S1 + S6): realimenta a confiança dos claims e o lift histórico de SwipePerformance
    claim_feedback_updates: List[Dict[str, Any]] = []
    if top_pieces:
        from modules.prisma_engine.claims import record_claim_telemetry_feedback
        from modules.prisma_engine.swipe_selector import record_swipe_performance_from_telemetry

        avg_interactions = sum(p["interactions"] for p in top_pieces) / len(top_pieces)
        baseline_inter = avg_interactions if len(top_pieces) >= 2 else 0.0
        niche_name = str(getattr(tenant, "subniche_slug", None) or getattr(tenant, "nicho", None) or "geral")
        for p in top_pieces:
            c_ids = p.get("claim_ids") or []
            if c_ids:
                updates = record_claim_telemetry_feedback(
                    db,
                    tenant_id=tenant.id,
                    claim_refs=c_ids,
                    metric="interactions",
                    value=float(p["interactions"]),
                    baseline_value=float(baseline_inter),
                    plan_item_id=p["item_id"],
                    source="studio_live_metrics",
                    observation_window="plan_snapshot",
                    dedupe_key=f"live_snap:{p['_snap_id']}:item:{p['item_id']}",
                )
                claim_feedback_updates.extend(updates)
            if p.get("library_item_id"):
                record_swipe_performance_from_telemetry(
                    db,
                    library_item_id=int(p["library_item_id"]),
                    niche=niche_name,
                    format_name=str(p.get("format") or "reels"),
                    metric_value=float(p["interactions"]),
                    baseline_value=float(baseline_inter),
                )
        db.commit()
        for p in top_pieces:
            p.pop("_snap_id", None)

    format_rankings = [
        {
            "format": fmt,
            "pieces_measured": int(vals["count"]),
            "avg_reach": round(vals["reach"] / vals["count"], 1) if vals["count"] else 0.0,
            "avg_interactions": round(vals["interactions"] / vals["count"], 1) if vals["count"] else 0.0,
            "total_saves": int(vals["saves"]),
        }
        for fmt, vals in by_format.items()
    ]
    format_rankings.sort(key=lambda x: (x["avg_interactions"], x["avg_reach"]), reverse=True)

    swipe_rankings = [
        {
            "swipe_study_label": sw,
            "pieces_measured": int(vals["count"]),
            "avg_interactions": round(vals["interactions"] / vals["count"], 1) if vals["count"] else 0.0,
            "total_reach": int(vals["reach"]),
        }
        for sw, vals in by_swipe.items()
    ]
    swipe_rankings.sort(key=lambda x: (x["avg_interactions"], x["total_reach"]), reverse=True)
    top_pieces.sort(key=lambda x: (x["interactions"], x["reach"]), reverse=True)

    return {
        "measured_items_count": len(top_pieces),
        "best_format": format_rankings[0]["format"] if format_rankings else None,
        "best_swipe_letter": swipe_rankings[0]["swipe_study_label"] if swipe_rankings else None,
        "format_rankings": format_rankings,
        "swipe_rankings": swipe_rankings[:5],
        "top_performing_pieces": top_pieces[:5],
        "claim_feedback_updates": claim_feedback_updates,
    }


def generate_recalibration_suggestions(
    *,
    plan: StudioPlan,
    goals_evaluated: Sequence[Dict[str, Any]],
    uncovered_ceps: Sequence[str],
    learnings: Dict[str, Any],
    db: Optional[Session] = None,
) -> List[Dict[str, Any]]:
    """
    Critério central da Fase 5:
    Gera ao menos 3 propostas acionáveis e fundamentadas para recalibrar o trimestre/mês,
    NUNCA alterando o plano sozinho sem confirmação explícita do usuário.
    """
    suggestions: List[Dict[str, Any]] = []

    brand_lagging = [
        g for g in goals_evaluated
        if g["family"] == "brand" and g["pace_status"] in {GoalPaceStatus.BEHIND.value, GoalPaceStatus.AT_RISK.value}
    ]
    act_lagging = [
        g for g in goals_evaluated
        if g["family"] == "activation" and g["pace_status"] in {GoalPaceStatus.BEHIND.value, GoalPaceStatus.AT_RISK.value}
    ]

    # Sugestão 1: Desequilíbrio de Ativação vs. Marca
    if act_lagging:
        worst_act = act_lagging[0]
        next_act_pct = min(65, plan.activation_mix_pct + 10)
        next_brand_pct = 100 - next_act_pct
        suggestions.append({
            "id": "recal-boost-activation",
            "category": "activation_boost",
            "severity": "high",
            "title": f"Acelerar Ativação Comercial (+10% em ofertas e CTAs para destravar '{worst_act['label']}')",
            "evidence": (
                f"A meta de curto prazo '{worst_act['label']}' está em {worst_act['achievement_pct']}% "
                f"(status: {worst_act['pace_status']}). Segundo Binet & Field, janelas táticas de ativação convertem a demanda já acumulada."
            ),
            "proposed_change": (
                f"Ajustar o Mix do plano de {plan.brand_mix_pct}/{plan.activation_mix_pct} para "
                f"{next_brand_pct}% Marca / {next_act_pct}% Ativação nos próximos itens ainda planejados."
            ),
            "apply_action": {
                "action_type": "adjust_brand_mix",
                "new_brand_pct": next_brand_pct,
            },
        })
    else:
        suggestions.append({
            "id": "recal-protect-brand-60-40",
            "category": "mix_adjustment",
            "severity": "opportunity",
            "title": "Reforçar Construção de Marca de Longo Prazo (Penetração em Não-Seguidores)",
            "evidence": (
                f"Suas metas comerciais estão sob controle, abrindo janela para expandir disponibilidade mental "
                f"(atualmente {plan.brand_mix_pct}% Marca / {plan.activation_mix_pct}% Ativação)."
            ),
            "proposed_change": (
                f"Converter o próximo slot pendente de topo de funil em Reels de descoberta ampla (Byron Sharp)."
            ),
            "apply_action": {
                "action_type": "prioritize_format",
                "target_format": StudioFormat.REELS.value,
                "max_slots": 2,
            },
        })

    # Sugestão 2: Cobertura de CEPs não executados (Jenni Romaniuk)
    if uncovered_ceps:
        sample_cep = uncovered_ceps[0]
        suggestions.append({
            "id": "recal-cover-missing-ceps",
            "category": "cep_gap",
            "severity": "medium",
            "title": f"Cobrir {len(uncovered_ceps)} Gatilhos de Entrada (CEPs) do PRISMA ainda não publicados",
            "evidence": (
                f"Restam {len(uncovered_ceps)} situações reais de compra sem peça aprovada/publicada — ex.: \"{sample_cep}\"."
            ),
            "proposed_change": (
                "Priorizar os CEPs descobertos nos próximos itens 'planned' da fila para atingir 100% de disponibilidade mental."
            ),
            "apply_action": {
                "action_type": "prioritize_uncovered_ceps",
                "ceps": list(uncovered_ceps[:3]),
            },
        })
    else:
        suggestions.append({
            "id": "recal-deepen-carousels-authority",
            "category": "format_shift",
            "severity": "opportunity",
            "title": "Aprofundar Autoridade com Carrosséis Salváveis nos CEPs já cobertos",
            "evidence": (
                "100% dos CEPs prioritários já entraram na esteira; o próximo passo é elevar salvamentos por alcance."
            ),
            "proposed_change": (
                "Converter até 2 pautas futuras de educação em Carrossel estruturado de 12 lâminas."
            ),
            "apply_action": {
                "action_type": "prioritize_format",
                "target_format": StudioFormat.CARROSSEL.value,
                "max_slots": 2,
            },
        })

    # Sugestão 3: Aprendizado Empírico por Formato / Carta do Swipe File (ou Alcance se ainda sem posts medidos)
    best_fmt = learnings.get("best_format")
    best_swipe = learnings.get("best_swipe_letter")
    if best_fmt and learnings.get("measured_items_count", 0) > 0:
        suggestions.append({
            "id": "recal-double-down-winner",
            "category": "swipe_winner",
            "severity": "opportunity",
            "title": f"Escalar o formato campeão '{best_fmt}' e a estrutura '{best_swipe}'",
            "evidence": (
                f"Nos conteúdos já medidos da sua conta, '{best_fmt}' aliado a '{best_swipe}' liderou as interações reais da persona."
            ),
            "proposed_change": (
                f"Aplicar o formato '{best_fmt}' em até 2 próximos slots compatíveis sem quebrar a regra anti-fadiga (máx. 2 seguidos)."
            ),
            "apply_action": {
                "action_type": "prioritize_format",
                "target_format": best_fmt,
                "max_slots": 2,
            },
        })
    elif brand_lagging:
        worst_b = brand_lagging[0]
        suggestions.append({
            "id": "recal-sprint-reels-reach",
            "category": "format_shift",
            "severity": "high",
            "title": f"Ativar Mini-Sprint de Reels para recuperar '{worst_b['label']}'",
            "evidence": (
                f"O indicador '{worst_b['label']}' está em {worst_b['achievement_pct']}% da meta ({worst_b['pace_status']}). "
                "No Instagram (Mosseri), Reels com retenção e envios por DM são o motor primário de alcance não-seguidor."
            ),
            "proposed_change": (
                "Direcionar os próximos 2 slots pendentes de Marca para formato Reels com gancho de contraste nos 3 primeiros segundos."
            ),
            "apply_action": {
                "action_type": "prioritize_format",
                "target_format": StudioFormat.REELS.value,
                "max_slots": 2,
            },
        })
    else:
        suggestions.append({
            "id": "recal-stories-direct-bridge",
            "category": "activation_boost",
            "severity": "medium",
            "title": "Inserir Ponte Semanal de Stories com Palavra-Chave para Conversas no Direct",
            "evidence": (
                "Sequências de 5 Stories conectam o alcance semanal dos Reels/Carrosséis diretamente em diagnósticos e vendas."
            ),
            "proposed_change": (
                "Garantir formato Stories de diagnóstico nos próximos slots de Ativação da quinzena."
            ),
            "apply_action": {
                "action_type": "prioritize_format",
                "target_format": StudioFormat.STORIES.value,
                "max_slots": 2,
            },
        })

    # Sugestão 4 (Sprint S7): Recalibração Fechada de Claim / Gancho LTR / Swipe File
    if db is not None and getattr(plan, "tenant_id", None):
        try:
            from database.marco_zero_models import PrismaClaim, SwipePerformance
            from modules.prisma_engine.dossier_store import get_latest_dossier

            latest_st = get_latest_dossier(db, plan.tenant_id, only_completed=True)
            if latest_st:
                st_claims = (
                    db.query(PrismaClaim)
                    .filter(PrismaClaim.study_id == latest_st.id, PrismaClaim.status != "rejected")
                    .order_by(PrismaClaim.confidence.desc(), PrismaClaim.id.asc())
                    .all()
                )
                survived_claims = [c for c in st_claims if c.red_team_status == "survived"]
                challenged_claims = [c for c in st_claims if c.red_team_status == "challenged"]
                best_claim = survived_claims[0] if survived_claims else (st_claims[0] if st_claims else None)
                weak_claim = challenged_claims[0] if challenged_claims else None

                syn_st = latest_st.synthesis_result if isinstance(latest_st.synthesis_result, dict) else {}
                ranked_hooks = (((syn_st.get("copy_profile") or {}).get("ltr_ranking") or {}).get("ranked_hooks") or [])
                top_hook = str(ranked_hooks[0].get("hook")) if ranked_hooks and isinstance(ranked_hooks[0], dict) else None

                top_perf_swipe = (
                    db.query(SwipePerformance)
                    .order_by(SwipePerformance.lift_score.desc())
                    .first()
                )
                swipe_lbl = learnings.get("best_swipe_letter") or "Contraste de Mecanismo (Swipe Vencedor)"

                if best_claim:
                    ev_txt = (
                        f"O claim '{best_claim.code}' sobreviveu ao Red Team com {round(float(best_claim.confidence or 0)*100)}% de confiança"
                        + (f", enquanto '{weak_claim.code}' sofreu contestação empírica." if weak_claim else ".")
                    )
                    suggestions.append({
                        "id": "recal-claim-hook-swipe",
                        "category": "claim_hook_swipe_shift",
                        "severity": "high" if weak_claim else "opportunity",
                        "title": f"Ancorar próximas pautas no Claim validado '{best_claim.code}' + Gancho LTR",
                        "evidence": ev_txt,
                        "proposed_change": (
                            f"Atualizar os próximos slots planejados com o claim '{best_claim.code}', estrutura '{swipe_lbl}' "
                            "e gravar override auditável no DNA do Estúdio / Meu Negócio."
                        ),
                        "apply_action": {
                            "action_type": "update_claim_hook_swipe",
                            "target_claim_id": best_claim.code,
                            "replace_claim_id": weak_claim.code if weak_claim else None,
                            "target_swipe_label": swipe_lbl,
                            "target_swipe_library_item_id": top_perf_swipe.library_item_id if top_perf_swipe else None,
                            "recommended_hook": top_hook,
                            "max_slots": 2,
                        },
                    })
        except Exception:
            pass

    return suggestions


def sync_live_plan_metrics_dashboard(
    db: Session,
    *,
    tenant: Tenant,
    current_user: User,
    plan: StudioPlan,
) -> Dict[str, Any]:
    """
    Sincroniza todas as 3 camadas de dados reais para o `plan` informado:
    - Executa reconciliação Apify/Radar <-> `ContentAsset` <-> `StudioPlanItem`;
    - Lê Meta Graph API (se conectada), `LinkpageEvent` e `SelfReportedMetric`;
    - Atualiza `StudioPlanGoal` e grava `StudioMetricSnapshot` diário do perfil;
    - Devolve Semáforo completo, Tendências, Aprendizado da Persona e >= 3 Sugestões de Recalibração.
    """
    # 1. Camada 1: Apify / Radar à Espreita + ProfileHistory
    audit_data = audit_and_reconcile_studio(db, tenant, current_user)
    newly_linked_items = _reconcile_posts_to_plan_items(
        db,
        tenant=tenant,
        plan=plan,
        audit_data=audit_data,
    )

    clean_handle = clean_db_username(tenant.social_handle or "")
    lp_ig = ((tenant.linkpage_data or {}).get("instagram_real") or {}) if isinstance(tenant.linkpage_data, dict) else {}

    net_followers_apify = int(lp_ig.get("net_new_followers") or 0)
    current_followers = int(lp_ig.get("followers") or 0)
    if clean_handle:
        hist_rows = (
            db.query(ProfileHistory)
            .filter(ProfileHistory.username.in_([clean_handle, f"@{clean_handle}"]))
            .order_by(ProfileHistory.date.asc())
            .all()
        )
        if hist_rows:
            current_followers = max(current_followers, int(hist_rows[-1].followers or 0))
            if len(hist_rows) >= 2:
                net_followers_apify = max(net_followers_apify, int(hist_rows[-1].followers or 0) - int(hist_rows[0].followers or 0))

    # Soma alcance e salvamentos dos itens medidos
    item_snaps = (
        db.query(StudioMetricSnapshot)
        .filter(
            StudioMetricSnapshot.tenant_id == tenant.id,
            StudioMetricSnapshot.plan_item_id.isnot(None),
        )
        .all()
    )
    measured_reach_sum = sum(int((s.metrics_payload or {}).get("reach") or 0) for s in item_snaps)
    if measured_reach_sum == 0:
        total_inter = int((audit_data.get("performance") or {}).get("total_interactions") or 0)
        measured_reach_sum = total_inter * 10

    # 2. Camada 2: Meta Graph API oficial (opcional)
    meta_oauth = _fetch_optional_meta_graph_insights(db, tenant)
    meta_metrics = meta_oauth.get("metrics") or {}
    effective_reach = float(meta_metrics.get("reach") or measured_reach_sum)
    effective_new_followers = float(meta_metrics.get("net_new_followers") or net_followers_apify)

    # 3. Camada 3: First-Party Linkpage + Registro Manual Assistido (`SelfReportedMetric`)
    dt_start, dt_end = _dt_bounds(plan.start_date, plan.end_date)
    lp_events = (
        db.query(LinkpageEvent)
        .filter(
            LinkpageEvent.tenant_id == tenant.id,
            LinkpageEvent.is_bot.is_(False),
            LinkpageEvent.is_test.is_(False),
            LinkpageEvent.created_at >= dt_start,
            LinkpageEvent.created_at <= dt_end,
        )
        .all()
    )
    lp_clicks = sum(
        1 for ev in lp_events if ev.event_type in {"cta_click", "whatsapp_click", "external_destination_click"}
    )
    lp_form_leads = sum(1 for ev in lp_events if ev.event_type == "form_submit")

    manual_rows = (
        db.query(SelfReportedMetric)
        .filter(
            SelfReportedMetric.tenant_id == tenant.id,
            SelfReportedMetric.reported_at >= dt_start,
            SelfReportedMetric.reported_at <= dt_end,
        )
        .all()
    )
    manual_leads = sum(int(r.quantity or 0) for r in manual_rows if r.metric_type == "lead")
    manual_convs = sum(int(r.quantity or 0) for r in manual_rows if r.metric_type in {"conversation", "dm"})
    manual_meetings = sum(int(r.quantity or 0) for r in manual_rows if r.metric_type == "meeting")
    manual_keywords = sum(int(r.quantity or 0) for r in manual_rows if r.metric_type == "keyword")
    manual_sales_brl = sum(float(r.revenue or 0.0) for r in manual_rows if r.metric_type == "sale")

    # 4. Cobertura Real de CEPs Executados
    exec_cep_pct, covered_ceps, uncovered_ceps = _calculate_cep_execution_coverage(db, plan)

    realized_map: Dict[str, float] = {
        "reach": effective_reach,
        "net_new_followers": effective_new_followers,
        "cep_coverage_pct": exec_cep_pct,
        "link_clicks": float(lp_clicks + int(meta_metrics.get("link_clicks") or 0)),
        "dm_conversations": float(manual_convs),
        "keyword_triggers": float(manual_keywords),
        "qualified_leads": float(lp_form_leads + manual_leads),
        "scheduled_meetings": float(manual_meetings),
        "closed_sales_brl": round(manual_sales_brl, 2),
    }

    # Grava snapshot consolidado do perfil/plano de hoje e calcula tendência frente ao snapshot anterior
    today = date.today()
    prev_profile_snap = (
        db.query(StudioMetricSnapshot)
        .filter(
            StudioMetricSnapshot.tenant_id == tenant.id,
            StudioMetricSnapshot.plan_id == plan.id,
            StudioMetricSnapshot.plan_item_id.is_(None),
            StudioMetricSnapshot.snapshot_date < today,
        )
        .order_by(desc(StudioMetricSnapshot.snapshot_date), desc(StudioMetricSnapshot.id))
        .first()
    )
    prev_payload = (prev_profile_snap.metrics_payload or {}) if prev_profile_snap else {}

    today_profile_snap = (
        db.query(StudioMetricSnapshot)
        .filter(
            StudioMetricSnapshot.tenant_id == tenant.id,
            StudioMetricSnapshot.plan_id == plan.id,
            StudioMetricSnapshot.plan_item_id.is_(None),
            StudioMetricSnapshot.snapshot_date == today,
        )
        .first()
    )
    active_source = (
        MetricSource.META_GRAPH_API.value if meta_oauth["connected"] else MetricSource.APIFY_RADAR.value
    )
    if today_profile_snap:
        today_profile_snap.metrics_payload = realized_map
        today_profile_snap.source = active_source
    else:
        db.add(
            StudioMetricSnapshot(
                tenant_id=tenant.id,
                plan_id=plan.id,
                plan_item_id=None,
                snapshot_date=today,
                source=active_source,
                metrics_payload=realized_map,
            )
        )

    # 5. Atualiza `StudioPlanGoal` com Semáforo Vivo e Tendência
    total_days = max(1, (plan.end_date - plan.start_date).days + 1)
    elapsed_days = max(0, min(total_days, (today - plan.start_date).days))
    elapsed_ratio = round(elapsed_days / total_days, 3)

    goals_out: List[Dict[str, Any]] = []
    for g in plan.goals or []:
        if g.metric_code in realized_map:
            g.current_value = realized_map[g.metric_code]

        pace = evaluate_goal_pace(
            metric_code=g.metric_code,
            target_value=max(0.01, float(g.target_value)),
            current_value=float(g.current_value or 0.0),
            elapsed_ratio=elapsed_ratio,
        )
        g.pace_status = pace.pace_status.value

        prev_val = float(prev_payload.get(g.metric_code, g.current_value or 0.0))
        if float(g.current_value or 0.0) > prev_val:
            trend = "up"
        elif float(g.current_value or 0.0) < prev_val:
            trend = "down"
        else:
            trend = "steady"

        goals_out.append({
            "id": g.id,
            "metric_code": g.metric_code,
            "family": g.family,
            "label": g.label,
            "target_value": g.target_value,
            "current_value": g.current_value,
            "unit": g.unit,
            "achievement_pct": pace.achievement_pct,
            "expected_by_now": pace.expected_by_now,
            "pace_ratio": pace.pace_ratio,
            "pace_status": pace.pace_status.value,
            "trend": trend,
            "primary_source": g.primary_source,
            "recommended_action": pace.recommended_action,
        })

    db.commit()

    learnings = compute_persona_performance_learnings(db, tenant=tenant, plan=plan)
    suggestions = generate_recalibration_suggestions(
        plan=plan,
        goals_evaluated=goals_out,
        uncovered_ceps=uncovered_ceps,
        learnings=learnings,
        db=db,
    )

    return {
        "plan_id": plan.id,
        "plan_title": plan.title,
        "horizon": plan.horizon,
        "version": plan.version,
        "elapsed_ratio_pct": round(elapsed_ratio * 100.0, 1),
        "data_sources_status": {
            "apify_radar_active": True,
            "meta_graph_oauth_connected": meta_oauth["connected"],
            "first_party_linkpage_events": len(lp_events),
            "manual_self_reported_entries": len(manual_rows),
            "newly_reconciled_plan_items": newly_linked_items,
        },
        "current_followers": current_followers,
        "cep_execution": {
            "executed_coverage_pct": exec_cep_pct,
            "covered_count": len(covered_ceps),
            "uncovered_count": len(uncovered_ceps),
            "uncovered_ceps": uncovered_ceps,
        },
        "goals_semaphore": goals_out,
        "persona_learnings": learnings,
        "recalibration_suggestions": suggestions,
        "recalibration_history": plan.recalibration_notes or [],
        "studio_attribution": audit_data,
    }


def record_assisted_manual_metric(
    db: Session,
    *,
    tenant: Tenant,
    metric_type: str,
    quantity: int = 1,
    revenue_brl: float = 0.0,
    channel: str = "instagram",
    notes: Optional[str] = None,
    reported_date: Optional[date] = None,
) -> SelfReportedMetric:
    """
    Registra de forma assistida conversas no Direct, leads, reuniões agendadas, palavras-chave ou vendas
    fechadas (`SelfReportedMetric`) para alimentar imediatamente o Semáforo de Ativação.
    """
    allowed_types = {"lead", "sale", "conversation", "meeting", "keyword"}
    clean_type = (metric_type or "").strip().lower()
    if clean_type not in allowed_types:
        raise ValueError(f"metric_type inválido: '{metric_type}'. Use um de {sorted(allowed_types)}.")

    rep_dt = (
        datetime.combine(reported_date, time(12, 0), tzinfo=timezone.utc)
        if reported_date
        else datetime.now(timezone.utc)
    )
    entry = SelfReportedMetric(
        tenant_id=tenant.id,
        metric_type=clean_type,
        quantity=max(0, int(quantity)),
        revenue=max(0.0, float(revenue_brl)),
        channel=(channel or "instagram").strip().lower(),
        notes=notes,
        reported_at=rep_dt,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def apply_confirmed_recalibration(
    db: Session,
    *,
    plan: StudioPlan,
    user: User,
    suggestion_id: str,
    action_type: str,
    new_brand_pct: Optional[int] = None,
    target_format: Optional[str] = None,
    ceps: Optional[List[str]] = None,
    target_claim_id: Optional[str] = None,
    replace_claim_id: Optional[str] = None,
    target_swipe_label: Optional[str] = None,
    target_swipe_library_item_id: Optional[int] = None,
    recommended_hook: Optional[str] = None,
    max_slots: int = 2,
) -> Dict[str, Any]:
    """
    Aplica um ajuste de recalibração APENAS após confirmação humana explícita:
    - Atualiza apenas itens futuros ainda em estado `planned` (nunca sobrescreve peças já aprovadas/publicadas!);
    - Incrementa `plan.version` e registra trilha auditável em `plan.recalibration_notes`.
    """
    scoped_items = _collect_items_in_plan_scope(db, plan)
    planned_items = sorted(
        [it for it in scoped_items if it.status == PlanItemStatus.PLANNED.value],
        key=lambda x: (x.scheduled_date, x.slot_order),
    )

    changes_made = 0
    summary_text = ""

    if action_type == "adjust_brand_pct" or action_type == "adjust_brand_mix":
        b_pct = max(20, min(85, int(new_brand_pct if new_brand_pct is not None else 50)))
        plan.brand_mix_pct = b_pct
        plan.activation_mix_pct = 100 - b_pct
        # Ajusta até `max_slots` itens planejados para refletir o novo peso
        desired_family = (
            ContentRoleFamily.ACTIVATION.value if plan.activation_mix_pct >= 50 else ContentRoleFamily.BRAND.value
        )
        for it in planned_items:
            if it.role_family != desired_family and changes_made < max_slots:
                it.role_family = desired_family
                changes_made += 1
        summary_text = f"Mix recalibrado para {plan.brand_mix_pct}% Marca / {plan.activation_mix_pct}% Ativação ({changes_made} slots ajustados)."

    elif action_type == "prioritize_format" and target_format:
        fmt_clean = target_format.strip().lower()
        for idx, it in enumerate(planned_items):
            if changes_made >= max_slots:
                break
            if it.format != fmt_clean:
                it.format = fmt_clean
                spec = FORMAT_PLATFORM_SPECS.get(StudioFormat(fmt_clean)) if fmt_clean in {f.value for f in StudioFormat} else None
                if spec:
                    sig = spec["primary_signals"][0]
                    it.target_kpi = "reach" if sig == "watch_time" else sig
                changes_made += 1
        summary_text = f"Formato '{fmt_clean}' priorizado em {changes_made} próximos slots planejados."

    elif action_type == "prioritize_uncovered_ceps" and ceps:
        for idx, cep_str in enumerate(ceps):
            if idx >= len(planned_items):
                break
            planned_items[idx].cep_trigger = cep_str[:295]
            changes_made += 1
        summary_text = f"{changes_made} CEPs descobertos alocados nos próximos slots da esteira."

    elif action_type == "update_claim_hook_swipe" and (target_claim_id or target_swipe_label or recommended_hook):
        from database.marco_zero_models import PrismaClaim, PrismaSuggestion
        from database.models import ClientBriefing
        from modules.prisma_engine.dossier_store import get_latest_dossier

        clean_claim = (target_claim_id or "").strip().upper() or None
        for idx, it in enumerate(planned_items):
            if changes_made >= max_slots:
                break
            if clean_claim:
                it.claim_ids = [clean_claim]
            if target_swipe_label:
                it.swipe_study_label = target_swipe_label.strip()[:250]
            if target_swipe_library_item_id:
                it.swipe_library_item_id = int(target_swipe_library_item_id)
            if recommended_hook and idx == 0:
                it.title = recommended_hook.strip()[:295]
            meta_it = dict(it.metadata_json or {})
            meta_it["recalibrated_at"] = datetime.now(timezone.utc).isoformat()
            if replace_claim_id:
                meta_it["replaced_claim_id"] = replace_claim_id
            it.metadata_json = meta_it
            changes_made += 1

        # Persiste overrides auditáveis no DNA do cliente (`ClientBriefing.raw_data["studio_dna_overrides"]`)
        briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == plan.tenant_id).first()
        if not briefing:
            briefing = ClientBriefing(tenant_id=plan.tenant_id, raw_data={})
            db.add(briefing)
            db.flush()
        raw_b = dict(briefing.raw_data or {})
        dna_overrides = dict(raw_b.get("studio_dna_overrides") or {})
        if clean_claim:
            pref_list = list(dict.fromkeys([clean_claim] + list(dna_overrides.get("preferred_claim_ids") or [])))
            dna_overrides["preferred_claim_ids"] = pref_list[:6]
        if replace_claim_id:
            avoid_list = list(dict.fromkeys([replace_claim_id.upper()] + list(dna_overrides.get("avoided_claim_ids") or [])))
            dna_overrides["avoided_claim_ids"] = avoid_list[:6]
        if target_swipe_label:
            dna_overrides["preferred_swipe_label"] = target_swipe_label.strip()[:200]
        if recommended_hook:
            dna_overrides["preferred_hook_lead"] = recommended_hook.strip()[:260]
        dna_overrides["updated_at"] = datetime.now(timezone.utc).isoformat()
        raw_b["studio_dna_overrides"] = dna_overrides
        briefing.raw_data = raw_b

        # Propaga aprendizado empírico confirmado para `prisma_suggestions` (Meu Negócio)
        latest_st = get_latest_dossier(db, plan.tenant_id, only_completed=True)
        if latest_st and clean_claim:
            c_obj = (
                db.query(PrismaClaim)
                .filter(PrismaClaim.study_id == latest_st.id, PrismaClaim.code == clean_claim)
                .first()
            )
            if c_obj:
                kind_to_field = {
                    "dor": ("core_pain", "Dor Central da Persona"),
                    "objecao": ("sales_objection", "Principal Objeção de Compra"),
                    "mecanismo_unico": ("unique_mechanism", "Mecanismo Único da Oferta"),
                    "oportunidade_oceano_azul": ("unique_mechanism", "Mecanismo Único da Oferta"),
                    "posicionamento": ("core_promise", "Promessa Central de Valor"),
                    "proposta_valor": ("core_promise", "Promessa Central de Valor"),
                }
                f_key, f_lbl = kind_to_field.get(c_obj.kind, ("core_promise", "Promessa Central de Valor"))
                existing_sug = (
                    db.query(PrismaSuggestion)
                    .filter(
                        PrismaSuggestion.tenant_id == plan.tenant_id,
                        PrismaSuggestion.field == f_key,
                        PrismaSuggestion.status == "pending",
                    )
                    .first()
                )
                if existing_sug:
                    existing_sug.proposed_value = c_obj.text
                    existing_sug.claim_ids = [c_obj.code]
                    existing_sug.confidence = float(c_obj.confidence or 0.8)
                    existing_sug.red_team_status = c_obj.red_team_status or "survived"
                    existing_sug.rationale = "Promovido após confirmação humana na Recalibração Empírica do Plano Vivo (S7)."
                else:
                    db.add(
                        PrismaSuggestion(
                            tenant_id=plan.tenant_id,
                            study_id=latest_st.id,
                            field=f_key,
                            field_label=f_lbl,
                            proposed_value=c_obj.text,
                            rationale="Promovido após confirmação humana na Recalibração Empírica do Plano Vivo (S7).",
                            claim_ids=[c_obj.code],
                            evidence_codes=list((c_obj.metadata_json or {}).get("evidence_codes") or [])[:6],
                            confidence=float(c_obj.confidence or 0.8),
                            red_team_status=c_obj.red_team_status or "survived",
                            status="pending",
                        )
                    )

        summary_text = (
            f"Recalibração PRISMA aplicada em {changes_made} slot(s): claim '{clean_claim or 'atual'}', "
            f"swipe '{target_swipe_label or 'mantido'}' e overrides sincronizados no DNA e Meu Negócio."
        )

    else:
        raise ValueError(f"Ação de recalibração desconhecida ou incompleta: '{action_type}'.")

    plan.version = int(plan.version or 1) + 1
    history = list(plan.recalibration_notes or [])
    note_entry = {
        "version": plan.version,
        "suggestion_id": suggestion_id,
        "action_type": action_type,
        "summary": summary_text,
        "applied_by_user_id": user.id,
        "applied_at": datetime.now(timezone.utc).isoformat(),
    }
    history.append(note_entry)
    plan.recalibration_notes = history

    db.commit()
    db.refresh(plan)
    return {
        "success": True,
        "plan_id": plan.id,
        "new_version": plan.version,
        "changes_made": changes_made,
        "applied_note": note_entry,
    }
