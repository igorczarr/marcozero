"""Suíte da Sprint T5 — Copilot Contextual v2 (Preview, Risco x Tier x RBAC, Idempotência, Undo, CA-04/07/08)."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import uuid

from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.marco_zero_2_models import (
    BrandDecision,
    BrandMemoryEntry,
    BrandMemoryRevision,
    CopilotActionLog,
)
from database.marco_zero_models import ContentAsset
from database.mission_models import ClientMission
from database.models import Tenant, User
from database.studio_v3_models import StudioPlan, StudioPlanItem, WorkspaceMember
from modules.billing.access import invalidate as invalidate_access_cache
from routers.copilot_v2 import router as copilot_router


def _build_client() -> TestClient:
    app = FastAPI()
    app.include_router(copilot_router)
    return TestClient(app)


def _create_account(*, tier: str = "partner", billing_status: str = "active", role: str = "client"):
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(email=f"t5_{tag}@marcozero.test", hashed_password="pw", role=role, name=f"U{tag}", is_active=True)
        db.add(user)
        db.flush()
        tenant = Tenant(owner_id=user.id, name=f"Marca {tag}", niche="Consultoria", social_handle="")
        db.add(tenant)
        db.flush()
        now = datetime.now(timezone.utc)
        db.add(
            AccountEntitlement(
                user_id=user.id,
                tenant_id=tenant.id,
                tier=tier,
                billing_status=billing_status,
                paid_until=now + timedelta(days=30) if billing_status == "active" else None,
                trial_ends_at=(now + timedelta(days=7)) if tier == "trial" else None,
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


def _preview(client: TestClient, hdr: dict, tenant_id: int, op: str, payload: dict):
    return client.post(f"/api/copilot/preview?tenant_id={tenant_id}", headers=hdr, json={"operation_type": op, "payload": payload})


def _exec(client: TestClient, hdr: dict, tenant_id: int, key: str, token: str, op: str, payload: dict, **extra):
    body = {"preview_token": token, "operation_type": op, "payload": payload, **extra}
    return client.post(f"/api/copilot/execute?tenant_id={tenant_id}", headers={**hdr, "Idempotency-Key": key}, json=body)


def test_alembic_dag_has_single_head_fase17():
    cfg = Config("alembic.ini")
    script = ScriptDirectory.from_config(cfg)
    heads = script.get_heads()
    assert len(heads) == 1, f"Alembic DAG deve manter um único head linear, encontrado: {heads}"
    ancestors = {r.revision for r in script.walk_revisions(base="base", head=heads[0])}
    assert "fase17_merge_mz2_heads" in ancestors


def test_copilot_preview_is_readonly_and_token_tamper_proof(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant_a, hdr_a = _create_account(tier="partner")
    _, tenant_b, hdr_b = _create_account(tier="partner")

    payload = {"title": "Peca Teste", "channel": "instagram", "format": "carrossel"}
    prev = _preview(client, hdr_a, tenant_a.id, "create_draft_asset", payload)
    assert prev.status_code == 200
    token = prev.json()["preview_token"]

    db = SessionLocal()
    try:
        assert db.query(ContentAsset).filter(ContentAsset.tenant_id == tenant_a.id).count() == 0
        assert db.query(CopilotActionLog).filter(CopilotActionLog.tenant_id == tenant_a.id).count() == 0
    finally:
        db.close()

    tampered = _exec(client, hdr_a, tenant_a.id, f"k-{uuid.uuid4().hex[:8]}", token, "create_draft_asset", {**payload, "title": "Alterado"})
    assert tampered.status_code == 422

    cross = _exec(client, hdr_b, tenant_b.id, f"k-{uuid.uuid4().hex[:8]}", token, "create_draft_asset", payload)
    assert cross.status_code == 403


def test_copilot_risk_matrix_tier_and_rbac(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, t_trial, h_trial = _create_account(tier="trial")
    _, t_pro, h_pro = _create_account(tier="pro")
    _, t_growth, h_growth = _create_account(tier="growth")
    owner_p, t_partner, h_partner = _create_account(tier="partner")

    assert _preview(client, h_trial, t_trial.id, "read_overview_cockpit", {}).status_code == 200
    assert _preview(client, h_trial, t_trial.id, "create_draft_asset", {"title": "X"}).status_code == 403
    assert _preview(client, h_pro, t_pro.id, "create_draft_asset", {"title": "X"}).status_code == 200
    assert _preview(client, h_pro, t_pro.id, "create_decision", {"title": "D", "objective": "O", "rationale": "R", "success_criteria": "S"}).status_code == 403
    assert _preview(client, h_growth, t_growth.id, "create_decision", {"title": "D", "objective": "O", "rationale": "R", "success_criteria": "S"}).status_code == 200
    assert _preview(client, h_growth, t_growth.id, "archive_decision", {"decision_id": 1}).status_code == 403

    copy_user, _, h_copy = _create_account(tier="partner")
    db = SessionLocal()
    try:
        db.add(WorkspaceMember(tenant_id=t_partner.id, user_id=copy_user.id, role="copywriter", is_active=True, invited_by=owner_p.id))
        db.commit()
    finally:
        db.close()

    assert _preview(client, h_copy, t_partner.id, "create_draft_asset", {"title": "Copy ok"}).status_code == 200
    assert _preview(client, h_copy, t_partner.id, "create_decision", {"title": "D", "objective": "O", "rationale": "R", "success_criteria": "S"}).status_code == 403
    assert _preview(client, h_partner, t_partner.id, "create_decision", {"title": "D", "objective": "O", "rationale": "R", "success_criteria": "S"}).status_code == 200


def test_copilot_idempotency_conflict_and_post_timeout_reconciliation(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    user, tenant, hdr = _create_account(tier="growth")

    payload = {"title": "Focar em prova social", "objective": "Elevar DM", "rationale": "[E014]", "success_criteria": "+15% respostas"}
    tok = _preview(client, hdr, tenant.id, "create_decision", payload).json()["preview_token"]

    no_hdr = client.post(f"/api/copilot/execute?tenant_id={tenant.id}", headers=hdr, json={"preview_token": tok, "operation_type": "create_decision", "payload": payload})
    assert no_hdr.status_code == 422

    idem_key = f"idem-{uuid.uuid4().hex[:10]}"
    r1 = _exec(client, hdr, tenant.id, idem_key, tok, "create_decision", payload)
    assert r1.status_code == 200
    assert r1.json()["replayed"] is False

    r2 = _exec(client, hdr, tenant.id, idem_key, tok, "create_decision", payload)
    assert r2.status_code == 200
    assert r2.json()["replayed"] is True
    assert r2.json()["operation_id"] == r1.json()["operation_id"]

    rec = client.get(f"/api/copilot/operations/{idem_key}?tenant_id={tenant.id}", headers=hdr)
    assert rec.status_code == 200 and rec.json()["found"] is True and rec.json()["revert_available"] is True
    missing = client.get(f"/api/copilot/operations/nonexistent-{uuid.uuid4().hex[:6]}?tenant_id={tenant.id}", headers=hdr)
    assert missing.status_code == 200 and missing.json()["found"] is False

    pending_key = f"pend-{uuid.uuid4().hex[:10]}"
    db = SessionLocal()
    try:
        assert db.query(BrandDecision).filter(BrandDecision.tenant_id == tenant.id).count() == 1
        db.add(CopilotActionLog(idempotency_key=pending_key, tenant_id=tenant.id, actor_user_id=user.id, risk_level=3, operation_type="create_decision", status="pending"))
        db.commit()
    finally:
        db.close()

    conflict = _exec(client, hdr, tenant.id, pending_key, tok, "create_decision", payload)
    assert conflict.status_code == 409


def test_copilot_l2_and_l3_lifecycle_and_undo(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant, hdr = _create_account(tier="growth")

    def run_op(op: str, payload: dict):
        tok = _preview(client, hdr, tenant.id, op, payload).json()["preview_token"]
        res = _exec(client, hdr, tenant.id, f"k-{uuid.uuid4().hex[:8]}", tok, op, payload)
        assert res.status_code == 200, res.text
        return res.json()

    # L2 asset + undo
    a_res = run_op("create_draft_asset", {"title": "Carrossel Prova"})
    u_a = client.post(f"/api/copilot/operations/{a_res['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr)
    assert u_a.status_code == 200 and u_a.json()["status"] == "reverted"
    assert client.post(f"/api/copilot/operations/{a_res['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr).status_code == 409

    # L2 task + undo
    t_res = run_op("create_project_task", {"title": "Revisar funil"})
    assert client.post(f"/api/copilot/operations/{t_res['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr).status_code == 200

    # L3 BrandMemory upsert + undo preserves append-only revisions
    run_op("upsert_brand_memory_entry", {"block": "positioning", "field_key": "uvp", "value_json": {"text": "V1"}})
    up2 = run_op("upsert_brand_memory_entry", {"block": "positioning", "field_key": "uvp", "value_json": {"text": "V2"}})
    assert client.post(f"/api/copilot/operations/{up2['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr).status_code == 200

    # L3 review + undo
    db = SessionLocal()
    try:
        revs = db.query(BrandMemoryRevision).filter(BrandMemoryRevision.tenant_id == tenant.id).count()
        assert revs >= 4
        active = db.query(BrandMemoryEntry).filter(BrandMemoryEntry.tenant_id == tenant.id, BrandMemoryEntry.validation_status == "approved").all()
        assert len(active) == 1 and active[0].value_json == {"text": "V1"}
        assert db.query(ContentAsset).filter(ContentAsset.tenant_id == tenant.id).count() == 0
        assert db.query(ClientMission).filter(ClientMission.tenant_id == tenant.id).count() == 0
        inf = BrandMemoryEntry(tenant_id=tenant.id, block="audience", field_key="icp", value_json={"text": "PME"}, origin="inferred", validation_status="pending")
        db.add(inf)
        db.commit()
        db.refresh(inf)
        inf_id = inf.id
    finally:
        db.close()

    rev_res = run_op("review_brand_memory_entry", {"entry_id": inf_id, "action": "approve"})
    assert client.post(f"/api/copilot/operations/{rev_res['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr).status_code == 200

    # L3 decision create/update + undo
    d_res = run_op("create_decision", {"title": "D1", "objective": "O1", "rationale": "R1", "success_criteria": "S1"})
    dec_id = d_res["result_payload"]["decision"]["id"]
    upd_res = run_op("update_decision", {"decision_id": dec_id, "patch": {"title": "D1-Edit"}})
    assert client.post(f"/api/copilot/operations/{upd_res['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr).status_code == 200
    assert client.post(f"/api/copilot/operations/{d_res['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr).status_code == 200


def test_copilot_l4_strong_confirmation_ca04_and_external_approval(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenant, hdr = _create_account(tier="partner")

    db = SessionLocal()
    try:
        pub = ContentAsset(tenant_id=tenant.id, title="Publicado", status="published")
        draft = ContentAsset(tenant_id=tenant.id, title="Rascunho", status="draft")
        plan = StudioPlan(
            tenant_id=tenant.id,
            horizon="1m",
            title="Plano T5",
            primary_objective="Elevar autoridade",
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 31),
        )
        db.add_all([pub, draft, plan])
        db.flush()
        item = StudioPlanItem(plan_id=plan.id, tenant_id=tenant.id, scheduled_date=date(2026, 12, 10), status="drafting", title="Post 1")
        db.add(item)
        db.commit()
        pub_id, draft_id, plan_id, item_id = pub.id, draft.id, plan.id, item.id
    finally:
        db.close()

    assert _preview(client, hdr, tenant.id, "delete_draft_asset", {"asset_id": pub_id}).status_code == 422

    tok_del = _preview(client, hdr, tenant.id, "delete_draft_asset", {"asset_id": draft_id}).json()["preview_token"]
    weak = _exec(client, hdr, tenant.id, f"k-{uuid.uuid4().hex[:8]}", tok_del, "delete_draft_asset", {"asset_id": draft_id}, strong_confirmation=False)
    assert weak.status_code == 422

    ok_del = _exec(client, hdr, tenant.id, f"k-{uuid.uuid4().hex[:8]}", tok_del, "delete_draft_asset", {"asset_id": draft_id}, strong_confirmation=True, confirmation_phrase="CONFIRMAR")
    assert ok_del.status_code == 200
    assert client.post(f"/api/copilot/operations/{ok_del.json()['operation_id']}/undo?tenant_id={tenant.id}", headers=hdr).status_code == 422

    link_payload = {"plan_id": plan_id, "item_ids": [item_id], "reviewer_name": "Cliente"}
    tok_link = _preview(client, hdr, tenant.id, "issue_external_approval_link", link_payload).json()["preview_token"]
    ok_link = _exec(client, hdr, tenant.id, f"k-{uuid.uuid4().hex[:8]}", tok_link, "issue_external_approval_link", link_payload, strong_confirmation=True, confirmation_phrase="CONFIRMAR")
    assert ok_link.status_code == 200
    assert ok_link.json()["result_payload"]["approval_link"]["public_path"].startswith("/aprovacao/")


def test_copilot_multi_tenant_anti_idor(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, t_a, h_a = _create_account(tier="partner")
    _, t_b, h_b = _create_account(tier="partner")

    tok = _preview(client, h_b, t_b.id, "create_draft_asset", {"title": "Secreto B"}).json()["preview_token"]
    op_id = _exec(client, h_b, t_b.id, f"kb-{uuid.uuid4().hex[:8]}", tok, "create_draft_asset", {"title": "Secreto B"}).json()["operation_id"]

    assert _preview(client, h_a, t_b.id, "read_overview_cockpit", {}).status_code == 403
    assert client.get(f"/api/copilot/operations?tenant_id={t_b.id}", headers=h_a).status_code == 403
    assert client.post(f"/api/copilot/operations/{op_id}/undo?tenant_id={t_b.id}", headers=h_a).status_code == 403
    assert client.post(f"/api/copilot/operations/{op_id}/undo?tenant_id={t_a.id}", headers=h_a).status_code == 404
