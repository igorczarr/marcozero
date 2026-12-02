"""Fase B: Trilha perene de 12 meses (jornada) sincronizada ao motor de missoes."""
from datetime import timedelta

from database.mission_models import ClientMission, ClientPlan
from modules.central.journey_catalog import JOURNEY_MISSIONS
from test_fase3_flow import client, create_fase3_tenant, db_session  # noqa: F401


def test_journey_has_12_phases_and_locks_future(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "journey_a")
    res = client.get("/api/central/journey", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert len(body["phases"]) == 12
    assert body["current_month"] == 1
    assert body["phases"][0]["state"] in ("current", "done")
    assert all(p["state"] == "locked" for p in body["phases"][1:])
    total_future = sum(p["total"] for p in body["phases"][1:])
    assert total_future == len(JOURNEY_MISSIONS)
    assert body["next_action"] is not None


def test_future_missions_do_not_pollute_today_or_plan(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "journey_b")
    client.get("/api/central/journey", headers=headers)
    today = client.get("/api/central/today", headers=headers).json()
    assert today["progress"]["total"] <= 20  # so o mes 1 esta "vivo"
    plan = client.get("/api/central/plan", headers=headers).json()
    assert plan["backlog"] == [] or all(m["month"] == 1 for m in plan["backlog"])


def test_journey_is_idempotent_and_releases_by_calendar(client, db_session):
    user, tenant, headers = create_fase3_tenant(db_session, "journey_c")
    client.get("/api/central/journey", headers=headers)
    client.get("/api/central/journey", headers=headers)
    n = db_session.query(ClientMission).filter(ClientMission.tenant_id == tenant.id).count()
    assert n in (12 + len(JOURNEY_MISSIONS), 20 + len(JOURNEY_MISSIONS))

    plan = db_session.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).one()
    plan.cycle_started_at = plan.cycle_started_at - timedelta(days=30)
    db_session.commit()
    body = client.get("/api/central/journey", headers=headers).json()
    assert body["current_month"] == 2
    month2 = body["phases"][1]
    assert month2["state"] == "current"
    # liberacao semanal: no dia 31 so a semana 5 esta liberada; semanas 6-8 seguem bloqueadas
    assert all(m["status"] != "BACKLOG" for m in month2["missions"] if m["week"] <= 5)
    assert all(m["status"] == "BACKLOG" for m in month2["missions"] if m["week"] > 5)
    assert body["phases"][2]["state"] == "locked"

