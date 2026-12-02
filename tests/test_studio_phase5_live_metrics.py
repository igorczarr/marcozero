"""Testes da Fase 5: métricas vivas híbridas, reconciliação ao plano, semáforo, aprendizado e recalibração."""
import uuid
from datetime import date

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import ContentAsset
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import StudioPlanItem, StudioMetricSnapshot, ensure_studio_v3_schema
from modules.studio import PlanItemStatus
from routers.studio_extras import (
    ManualMetricIn,
    RecalibrateIn,
    metrics_dashboard,
    metrics_manual,
    metrics_recalibrate,
)
from routers.studio_plans import GeneratePlanRequest, create_strategic_plan_suite
from routers.studio_production import (
    BatchGenerateRequest,
    BatchStatusTransitionRequest,
    batch_generate_week_endpoint,
    batch_transition_status_endpoint,
)


@pytest.fixture
def db_session():
    ensure_studio_v3_schema(engine, force=True)
    s = SessionLocal()
    try:
        yield s
    finally:
        s.rollback()
        s.close()


def _tenant(db: Session):
    tag = uuid.uuid4().hex[:8]
    user = User(email=f"f5_{tag}@test.com", hashed_password="pw", role="client", name="Métricas F5")
    db.add(user)
    db.flush()
    t = Tenant(owner_id=user.id, name=f"Marca F5 {tag}", social_handle=f"@f5_{tag}", niche="Consultoria B2B")
    db.add(t)
    db.flush()
    ceps = [f"Quando acontece o cenário número {i} de gestão" for i in range(1, 7)]
    db.add_all([
        AccountEntitlement(user_id=user.id, tenant_id=t.id, tier="consultoria_anual", billing_status="active"),
        ClientBriefing(tenant_id=t.id, project_name=t.name, niche=t.niche, answers={
            "identificacao": {"brand_name": t.name, "niche": t.niche},
            "modelo_negocio": {"offer_description": "Mentoria de gestão", "tangible_result": "margem previsível"},
            "mecanismo_unico": {"differentiation": "Sistema de Rituais", "common_enemy": "improviso"},
            "comprador": {"problem_solved": "incêndios diários"}}),
        PersonaStudy(tenant_id=t.id, study_name="PRISMA", platforms_config={"method": "PRISMA"}, status="complete",
                     synthesis_result={
                         "briefing_summary": {"study_name": t.name, "business_type": t.niche},
                         "fase_p": {"commercial_bottleneck": "sem cadência"},
                         "fase_i": {"segments": [{"segment_name": "Dono", "anxieties": "incêndios"}]},
                         "fase_s": {"positioning_options": [{"name": "Rituais", "thesis": "Rituais vencem esforço.", "right_to_win": "Sistema de Rituais"}],
                                    "category_entry_points": [{"cep": c, "trigger": "x", "mental_availability": t.name} for c in ceps]},
                         "fase_m": {"editorial_territories": [{"name": "Rituais", "hook": "h", "angle": "a"}]}}),
    ])
    db.commit()
    return user, t


def test_phase5_live_metrics_semaphore_reconciliation_and_recalibration(db_session: Session):
    user, tenant = _tenant(db_session)
    suite = create_strategic_plan_suite(
        GeneratePlanRequest(primary_objective="Gerar 60 reuniões", start_date=date(2026, 3, 2),
                            cadence_per_week=5, tenant_id=tenant.id),
        current_user=user, db=db_session)
    plan_12m = suite["plans_by_horizon"]["12m"]["id"]
    plan_1m = suite["plans_by_horizon"]["1m"]["id"]

    # Semana 1 produzida; 3 peças aprovadas e 2 em monitoramento
    batch = batch_generate_week_endpoint(plan_id=plan_1m, payload=BatchGenerateRequest(week_monday=date(2026, 3, 2)),
                                         current_user=user, db=db_session)
    ids = [q["item_id"] for q in batch["queue"]]
    assert len(ids) == 5
    batch_transition_status_endpoint(plan_id=plan_1m, payload=BatchStatusTransitionRequest(
        item_ids=ids, target_status=PlanItemStatus.APPROVED), current_user=user, db=db_session)
    batch_transition_status_endpoint(plan_id=plan_1m, payload=BatchStatusTransitionRequest(
        item_ids=ids[:2], target_status=PlanItemStatus.READY_MONITORING), current_user=user, db=db_session)

    # Camada 3: registro manual assistido
    metrics_manual(ManualMetricIn(metric_type="lead", quantity=7, tenant_id=tenant.id), current_user=user, db=db_session)
    metrics_manual(ManualMetricIn(metric_type="meeting", quantity=2, tenant_id=tenant.id), current_user=user, db=db_session)
    metrics_manual(ManualMetricIn(metric_type="sale", quantity=1, revenue_brl=4500.0, tenant_id=tenant.id), current_user=user, db=db_session)
    with pytest.raises(HTTPException) as bad:
        metrics_manual(ManualMetricIn(metric_type="invalido", tenant_id=tenant.id), current_user=user, db=db_session)
    assert bad.value.status_code == 422

    # Camada 1: um post real do Instagram com a 1ª linha da legenda de uma peça monitorada
    first_asset = db_session.query(ContentAsset).filter(ContentAsset.plan_item_id == ids[0]).first()
    tenant = db_session.query(Tenant).filter(Tenant.id == tenant.id).first()
    tenant.linkpage_data = {"instagram_real": {"followers": 1200, "recent_posts": [{
        "shortcode": "ABC123", "url": "https://instagram.com/p/ABC123/",
        "caption": first_asset.hook + "\n\ncorpo", "likes": 150, "comments": 20}]}}
    db_session.commit()

    dash = metrics_dashboard(plan_id=plan_12m, current_user=user, db=db_session)
    gm = {g["metric_code"]: g for g in dash["goals_semaphore"]}

    # Realizado alimentado pelas camadas
    assert gm["qualified_leads"]["current_value"] == 7
    assert gm["scheduled_meetings"]["current_value"] == 2
    assert gm["closed_sales_brl"]["current_value"] == 4500.0
    assert gm["cep_coverage_pct"]["current_value"] > 0
    assert all(g["pace_status"] in {"ahead", "on_track", "at_risk", "behind"} for g in gm.values())
    assert all(g["trend"] in {"up", "steady", "down"} for g in gm.values())

    # Reconciliação ao item do plano: peça publicada + snapshot por item
    assert dash["data_sources_status"]["newly_reconciled_plan_items"] >= 1
    item = db_session.query(StudioPlanItem).filter(StudioPlanItem.id == ids[0]).first()
    assert item.status == "published"
    snap = db_session.query(StudioMetricSnapshot).filter(StudioMetricSnapshot.plan_item_id == ids[0]).first()
    assert snap and snap.metrics_payload["likes"] == 150

    # Aprendizado e critério de saída: >= 3 sugestões acionáveis
    assert dash["persona_learnings"]["measured_items_count"] >= 1
    sugg = dash["recalibration_suggestions"]
    assert len(sugg) >= 3
    assert all(s["evidence"] and s["proposed_change"] and s["apply_action"]["action_type"] for s in sugg)

    # Recalibração: nunca sem confirmação
    s0 = sugg[0]
    with pytest.raises(HTTPException) as noconf:
        metrics_recalibrate(plan_id=plan_1m, payload=RecalibrateIn(
            suggestion_id=s0["id"], action_type=s0["apply_action"]["action_type"],
            new_brand_pct=s0["apply_action"].get("new_brand_pct"), target_format=s0["apply_action"].get("target_format"),
            ceps=s0["apply_action"].get("ceps")), current_user=user, db=db_session)
    assert noconf.value.status_code == 422

    before = {i.id: (i.status, i.format) for i in db_session.query(StudioPlanItem).filter(StudioPlanItem.plan_id == plan_1m).all()}
    res = metrics_recalibrate(plan_id=plan_1m, payload=RecalibrateIn(
        suggestion_id="manual-test", action_type="prioritize_format", target_format="carrossel", max_slots=2, confirmed=True),
        current_user=user, db=db_session)
    assert res["success"] and res["new_version"] == 2 and res["changes_made"] >= 1
    after = {i.id: (i.status, i.format) for i in db_session.query(StudioPlanItem).filter(StudioPlanItem.plan_id == plan_1m).all()}
    for iid, (st, fmt) in before.items():
        if st != "planned":
            assert after[iid] == (st, fmt)  # peças já aprovadas/publicadas jamais são alteradas
