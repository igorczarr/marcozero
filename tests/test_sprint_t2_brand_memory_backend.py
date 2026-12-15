"""Suíte da Sprint T2 — Brand Memory Governada Backend (CA-02, CA-03, CA-04, RBAC e Backfill)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.marco_zero_2_models import BrandMemoryEntry
from database.marco_zero_models import ContentAsset, PrismaSuggestion
from database.models import BrandIdentity, ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import WorkspaceMember
from modules.billing.access import invalidate as invalidate_access_cache
from routers.brand_memory_v2 import router as brand_memory_v2_router
from scripts.backfill_brand_memory import backfill_tenant_brand_memory


def _build_client() -> TestClient:
    app = FastAPI()
    app.include_router(brand_memory_v2_router)
    return TestClient(app)


def _create_account(*, billing_status: str = "active", tier: str = "pro", with_tenant: bool = True):
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(email=f"t2_{tag}@marcozero.test", hashed_password="pw", role="client", name=f"U{tag}", is_active=True)
        db.add(user)
        db.flush()
        tenant = None
        if with_tenant:
            tenant = Tenant(owner_id=user.id, name=f"Marca {tag}", niche="Consultoria", social_handle="")
            db.add(tenant)
            db.flush()
        now = datetime.now(timezone.utc)
        db.add(
            AccountEntitlement(
                user_id=user.id,
                tenant_id=tenant.id if tenant else None,
                tier=tier,
                billing_status=billing_status,
                paid_until=now + timedelta(days=30) if billing_status == "active" else None,
                source="test",
            )
        )
        db.commit()
        db.refresh(user)
        if tenant:
            db.refresh(tenant)
        invalidate_access_cache(user.id)
        return user, tenant, {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}
    finally:
        db.close()


def test_ca02_sufficiency_checklist_and_no_ig_preliminary(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant, hdr = _create_account()
    assert tenant is not None

    r0 = client.get(f"/api/brand-memory/sufficiency?tenant_id={tenant.id}", headers=hdr)
    assert r0.status_code == 200
    gates0 = r0.json()["gates"]
    assert gates0["preliminary"]["instagram_required"] is False
    assert gates0["prisma_complete"]["ready"] is False
    missing_keys = {m["field_key"] for m in gates0["prisma_complete"]["missing_fields"]}
    assert {"business_goal", "target_audience", "unique_value_proposition", "core_offer"} <= missing_keys
    assert gates0["channel_performance"]["status"] == "insufficient_data"

    for blk, key, val in (
        ("essence", "business_goal", {"text": "Fechar 10 clientes/mês"}),
        ("audience", "target_audience", {"text": "Fundadores B2B"}),
        ("positioning", "unique_value_proposition", {"text": "Diagnóstico com dados reais"}),
        ("offer", "core_offer", {"text": "Programa de 90 dias"}),
    ):
        assert client.put(f"/api/brand-memory/entries/{blk}/{key}?tenant_id={tenant.id}", headers=hdr, json={"value_json": val}).status_code == 200

    gates1 = client.get(f"/api/brand-memory/sufficiency?tenant_id={tenant.id}", headers=hdr).json()["gates"]
    assert gates1["preliminary"]["ready"] is True
    assert gates1["prisma_complete"]["ready"] is True
    assert gates1["health_consistency"]["ready"] is True
    assert gates1["channel_performance"]["status"] == "insufficient_data"


def test_ca03_inferred_never_overwrites_declared_and_review_workflow(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant, hdr = _create_account()
    assert tenant is not None

    declared_id = client.put(
        f"/api/brand-memory/entries/positioning/core_promise?tenant_id={tenant.id}",
        headers=hdr,
        json={"value_json": {"text": "Posicionamento declarado original"}},
    ).json()["entry"]["id"]

    prop = client.post(
        f"/api/brand-memory/entries/propose?tenant_id={tenant.id}",
        headers=hdr,
        json={
            "block": "positioning",
            "field_key": "core_promise",
            "value_json": {"text": "Nova promessa sugerida pela IA"},
            "confidence_level": "medium",
            "confidence_reason": "12 relatos [E014]",
            "evidence_ids": ["E014"],
        },
    )
    assert prop.status_code == 201
    prop_entry = prop.json()["entry"]
    assert prop_entry["origin"] == "inferred" and prop_entry["validation_status"] == "pending"

    listed = client.get(f"/api/brand-memory/entries?tenant_id={tenant.id}&block=positioning", headers=hdr).json()
    assert listed["pending_count"] == 1
    approved_rows = [e for e in listed["entries"] if e["validation_status"] == "approved"]
    assert len(approved_rows) == 1 and approved_rows[0]["id"] == declared_id

    rev = client.post(
        f"/api/brand-memory/entries/{prop_entry['id']}/review?tenant_id={tenant.id}",
        headers=hdr,
        json={"action": "edit_and_approve", "edited_value": {"text": "Promessa refinada"}, "reason": "Evidência E014"},
    )
    assert rev.status_code == 200 and rev.json()["entry"]["validation_status"] == "approved" and rev.json()["entry"]["origin"] == "declared"
    revs = client.get(f"/api/brand-memory/entries/{declared_id}/revisions?tenant_id={tenant.id}", headers=hdr).json()["revisions"]
    assert revs[-1]["new_status"] == "superseded"

    prop2 = client.post(f"/api/brand-memory/entries/propose?tenant_id={tenant.id}", headers=hdr, json={"block": "audience", "field_key": "fear", "value_json": {"text": "Medo fraco"}})
    rej = client.post(f"/api/brand-memory/entries/{prop2.json()['entry']['id']}/review?tenant_id={tenant.id}", headers=hdr, json={"action": "reject", "reason": "Fora do ICP"})
    assert rej.status_code == 200 and rej.json()["entry"]["validation_status"] == "rejected"


def test_ca04_retroactive_immutability_preserves_approved_content_assets(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant, hdr = _create_account()
    assert tenant is not None

    db = SessionLocal()
    try:
        asset = ContentAsset(tenant_id=tenant.id, title="Post aprovado", status="approved", body="Texto congelado")
        db.add(asset)
        db.commit()
        db.refresh(asset)
        asset_id = asset.id
    finally:
        db.close()

    assert client.put(f"/api/brand-memory/entries/identity/tone_of_voice?tenant_id={tenant.id}", headers=hdr, json={"value_json": {"text": "Tom direto e técnico"}}).status_code == 200
    db = SessionLocal()
    try:
        refreshed = db.query(ContentAsset).filter(ContentAsset.id == asset_id).first()
        briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        assert refreshed is not None and refreshed.body == "Texto congelado"
        assert briefing is not None and briefing.answers.get("tone_of_voice") == "Tom direto e técnico"
    finally:
        db.close()


def test_multi_tenant_idor_billing_guard_and_rbac_scopes(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant_a, hdr_a = _create_account()
    user_copy, _, hdr_copy = _create_account(with_tenant=False)
    user_app, _, hdr_app = _create_account(with_tenant=False)
    _, _, hdr_susp = _create_account(billing_status="suspended")
    _, tenant_b, _ = _create_account()
    assert tenant_a is not None and tenant_b is not None

    db = SessionLocal()
    try:
        db.add(WorkspaceMember(tenant_id=tenant_a.id, user_id=user_copy.id, role="copywriter", is_active=True))
        db.add(WorkspaceMember(tenant_id=tenant_a.id, user_id=user_app.id, role="client_approver", is_active=True))
        db.commit()
    finally:
        db.close()

    assert client.get(f"/api/brand-memory/entries?tenant_id={tenant_b.id}", headers=hdr_a).status_code == 403
    assert client.get("/api/brand-memory/entries", headers=hdr_susp).status_code == 402

    prop = client.post(f"/api/brand-memory/entries/propose?tenant_id={tenant_a.id}", headers=hdr_copy, json={"block": "communication", "field_key": "hook_style", "value_json": {"text": "Contraste"}})
    assert prop.status_code == 201
    entry_id = prop.json()["entry"]["id"]
    assert client.post(f"/api/brand-memory/entries/{entry_id}/review?tenant_id={tenant_a.id}", headers=hdr_copy, json={"action": "approve"}).status_code == 403
    assert client.put(f"/api/brand-memory/entries/essence/business_goal?tenant_id={tenant_a.id}", headers=hdr_app, json={"value_json": {"text": "Invalido"}}).status_code == 403
    assert client.post(f"/api/brand-memory/entries/{entry_id}/review?tenant_id={tenant_a.id}", headers=hdr_app, json={"action": "approve"}).status_code == 200


def test_idempotent_backfill_from_briefing_identity_and_prisma_suggestions():
    _, tenant, _ = _create_account()
    assert tenant is not None
    db = SessionLocal()
    try:
        db.add(
            ClientBriefing(
                tenant_id=tenant.id,
                business_goal="Escalar vendas",
                target_audience_raw="Clínicas",
                unique_value_proposition_raw="Gestão ética",
                answers={"tone_of_voice": "Sobriedade técnica"},
            )
        )
        db.add(BrandIdentity(tenant_id=tenant.id, dna_payload={"archetype": "Sábio"}))
        study = PersonaStudy(tenant_id=tenant.id, study_name="Backfill", platforms_config={})
        db.add(study)
        db.flush()
        db.add(
            PrismaSuggestion(
                tenant_id=tenant.id,
                study_id=study.id,
                field="target_audience",
                field_label="Público",
                proposed_value="Clínicas particulares",
                confidence=0.82,
                evidence_codes=["E009"],
                status="pending",
            )
        )
        db.commit()

        s1 = backfill_tenant_brand_memory(db, tenant_id=tenant.id)
        assert s1["declared_created"] == 5 and s1["inferred_created"] == 1
        s2 = backfill_tenant_brand_memory(db, tenant_id=tenant.id)
        assert s2["declared_created"] == 0 and s2["inferred_created"] == 0
        assert db.query(BrandMemoryEntry).filter(BrandMemoryEntry.tenant_id == tenant.id).count() == 6
    finally:
        db.close()
