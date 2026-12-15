"""Suíte da Sprint T3 — Decisões Estratégicas, Brand Health 2 Camadas e Overview Cockpit (RF-01, RF-04, CA-05, CA-06)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.marco_zero_2_models import BrandHealthSnapshot, BrandMemoryEntry
from database.marco_zero_models import Opportunity
from database.models import LinkpageEvent, Tenant, User
from modules.billing.access import invalidate as invalidate_access_cache
from routers.brand_health import router as brand_health_router
from routers.decisions import router as decisions_router
from routers.overview_v2 import router as overview_router


def _build_client() -> TestClient:
    app = FastAPI()
    for r in (decisions_router, brand_health_router, overview_router):
        app.include_router(r)
    return TestClient(app)


def _create_account(*, billing_status: str = "active", niche: str = "Arquitetura") -> tuple[User, Tenant, dict[str, str]]:
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(email=f"t3_{tag}@marcozero.test", hashed_password="pw", role="client", name=f"U{tag}", is_active=True)
        db.add(user)
        db.flush()
        tenant = Tenant(owner_id=user.id, name=f"Marca {tag}", niche=niche, social_handle="")
        db.add(tenant)
        db.flush()
        now = datetime.now(timezone.utc)
        db.add(
            AccountEntitlement(
                user_id=user.id,
                tenant_id=tenant.id,
                tier="pro",
                billing_status=billing_status,
                paid_until=now + timedelta(days=30) if billing_status == "active" else None,
                source="test",
            )
        )
        db.commit()
        db.refresh(user)
        db.refresh(tenant)
        invalidate_access_cache(user.id)
        return user, tenant, {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}
    finally:
        db.close()


def test_decisions_crud_opportunity_link_validation_and_guards(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant_a, hdr_a = _create_account()
    _, tenant_b, _ = _create_account()
    _, _, hdr_susp = _create_account(billing_status="suspended")

    bad = client.post(
        f"/api/decisions?tenant_id={tenant_a.id}",
        headers=hdr_a,
        json={"title": "Sem justificativa", "objective": "", "rationale": "x", "success_criteria": "y"},
    )
    assert bad.status_code == 422

    db = SessionLocal()
    try:
        opp = Opportunity(
            tenant_id=tenant_a.id,
            title="Atacar objeção de prazo",
            summary="Recorrência em comentários",
            prisma_claim_id="E014",
            status="new",
        )
        db.add(opp)
        db.commit()
        db.refresh(opp)
        opp_id = opp.id
    finally:
        db.close()

    created = client.post(
        f"/api/decisions?tenant_id={tenant_a.id}",
        headers=hdr_a,
        json={
            "title": "Priorizar provas de prazo em pré-obra",
            "objective": "Elevar pedidos de diagnóstico",
            "rationale": "14 citações reais [E014]",
            "success_criteria": "8 reuniões em 30 dias",
            "opportunity_id": opp_id,
        },
    )
    assert created.status_code == 201
    dec = created.json()["decision"]
    assert "E014" in dec["evidence_ids"]
    assert dec["horizon_mix"]["brand_building_pct"] == 60

    db = SessionLocal()
    try:
        assert db.query(Opportunity).filter(Opportunity.id == opp_id).first().status == "accepted"
    finally:
        db.close()

    patched = client.patch(
        f"/api/decisions/{dec['id']}?tenant_id={tenant_a.id}",
        headers=hdr_a,
        json={"status": "completed"},
    )
    assert patched.status_code == 200 and patched.json()["decision"]["status"] == "completed"

    assert client.get(f"/api/decisions?tenant_id={tenant_b.id}", headers=hdr_a).status_code == 403
    assert client.get("/api/decisions", headers=hdr_susp).status_code == 402


def test_ca05_ca06_brand_health_two_layers_and_insufficient_data(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    user, tenant, hdr = _create_account()

    empty_res = client.get(f"/api/brand-health/summary?tenant_id={tenant.id}", headers=hdr)
    assert empty_res.status_code == 200
    body0 = empty_res.json()
    assert len(body0["category_a_health"]) == 5
    assert len(body0["category_b_performance"]) == 4
    assert "overall_score" not in body0
    for dim in body0["category_b_performance"]:
        assert dim["status"] == "insufficient_data"
        assert dim["data_origin"] == "insufficient"
        assert dim["reading"] == "Dados insuficientes"
        assert dim["missing_to_unlock"]

    db = SessionLocal()
    try:
        for blk, key, val in (
            ("essence", "business_goal", {"text": "12 reuniões"}),
            ("positioning", "unique_value_proposition", {"text": "Método pré-obra"}),
            ("identity", "tone_of_voice", {"text": "Técnico e direto"}),
            ("audience", "target_audience", {"text": "Famílias alto padrão"}),
            ("proofs_lgpd", "case_lago", {"text": "Entrega sem aditivos"}),
        ):
            db.add(
                BrandMemoryEntry(
                    tenant_id=tenant.id,
                    block=blk,
                    field_key=key,
                    value_json=val,
                    origin="declared",
                    validation_status="approved",
                    confidence_level="high",
                    owner_user_id=user.id,
                )
            )
        db.add(LinkpageEvent(tenant_id=tenant.id, event_type="whatsapp_click", is_bot=False, is_test=False))
        db.commit()
    finally:
        db.close()

    rich = client.get(f"/api/brand-health/summary?tenant_id={tenant.id}&persist=true", headers=hdr)
    assert rich.status_code == 200
    body1 = rich.json()
    assert body1["snapshot_id"] is not None
    cat_b = {d["key"]: d for d in body1["category_b_performance"]}
    assert cat_b["commercial_activation"]["status"] == "evaluated"
    assert cat_b["commercial_activation"]["data_origin"] == "integrated"
    assert cat_b["results"]["status"] == "evaluated"
    assert cat_b["results"]["data_origin"] == "manual"
    assert cat_b["relationship"]["status"] == "insufficient_data"

    db = SessionLocal()
    try:
        assert db.query(BrandHealthSnapshot).filter(BrandHealthSnapshot.id == body1["snapshot_id"]).first() is not None
    finally:
        db.close()


def test_rf01_overview_cockpit_deterministic_nba_and_alert_cap(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    user, tenant_a, hdr_a = _create_account()
    _, tenant_b, _ = _create_account()

    c0 = client.get(f"/api/overview/cockpit?tenant_id={tenant_a.id}", headers=hdr_a)
    assert c0.status_code == 200
    assert c0.json()["maturity_stage"] == "first_access"
    assert c0.json()["next_best_action"]["code"] == "COMPLETE_FIRST_ACCESS"
    assert len(c0.json()["alerts"]) <= 3

    db = SessionLocal()
    try:
        db.add(
            BrandMemoryEntry(
                tenant_id=tenant_a.id,
                block="essence",
                field_key="business_goal",
                value_json={"text": "Crescer com previsibilidade"},
                origin="declared",
                validation_status="approved",
                confidence_level="high",
                owner_user_id=user.id,
            )
        )
        pending = BrandMemoryEntry(
            tenant_id=tenant_a.id,
            block="audience",
            field_key="hidden_pain",
            value_json={"text": "Medo de atraso"},
            origin="inferred",
            validation_status="pending",
            confidence_level="medium",
            evidence_ids_json=["E014"],
        )
        db.add(pending)
        db.add(Opportunity(tenant_id=tenant_a.id, title="Nova oportunidade Radar", summary="Dor real", status="new"))
        db.commit()
        db.refresh(pending)
        pending_id = pending.id
    finally:
        db.close()

    c1 = client.get(f"/api/overview/cockpit?tenant_id={tenant_a.id}", headers=hdr_a).json()
    assert c1["next_best_action"]["code"] == "REVIEW_INFERRED_MEMORY"
    assert c1["next_best_action"]["target_area"] == "marca"
    assert len(c1["alerts"]) <= 3

    db = SessionLocal()
    try:
        row = db.query(BrandMemoryEntry).filter(BrandMemoryEntry.id == pending_id).first()
        row.validation_status = "approved"
        db.commit()
    finally:
        db.close()

    c2 = client.get(f"/api/overview/cockpit?tenant_id={tenant_a.id}", headers=hdr_a).json()
    assert c2["next_best_action"]["code"] == "CONVERT_TOP_OPPORTUNITY"
    assert client.get(f"/api/overview/cockpit?tenant_id={tenant_b.id}", headers=hdr_a).status_code == 403
