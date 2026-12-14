"""Suíte de verificação da Sprint T1 — Fundação Técnica (Marco Zero 2.0)."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from alembic.operations import Operations
from alembic.runtime.migration import MigrationContext
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.marco_zero_2_models import (
    BrandDecision,
    BrandHealthSnapshot,
    BrandMemoryEntry,
    BrandMemoryRevision,
    CopilotActionLog,
)
from database.models import Base, Tenant, User
from modules.billing.access import invalidate as invalidate_access_cache
from routers.business_memory import router as business_memory_router
from routers.central import router as central_router
from routers.conversion import router as conversion_router
from routers.integrations import router as integrations_router
from routers.projects import router as projects_router
from routers.radar import router as radar_router

ROOT = Path(__file__).resolve().parents[1]


def _build_client() -> TestClient:
    app = FastAPI()
    for router in (
        business_memory_router,
        central_router,
        projects_router,
        radar_router,
        conversion_router,
        integrations_router,
    ):
        app.include_router(router)
    return TestClient(app)


def _create_multi_tenant_user(tenant_count: int = 1) -> tuple[User, list[Tenant], dict[str, str]]:
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(
            email=f"t1_{tag}@marcozero.test",
            hashed_password="hashed_pw_test",
            role="client",
            name=f"Owner {tag}",
            is_active=True,
        )
        db.add(user)
        db.flush()

        tenants: list[Tenant] = []
        for idx in range(tenant_count):
            t = Tenant(
                owner_id=user.id,
                name=f"Marca {idx + 1} {tag}",
                niche="Marketing & Gestão",
                social_handle=f"@marca_{idx + 1}_{tag}",
            )
            db.add(t)
            db.flush()
            tenants.append(t)

        now = datetime.now(timezone.utc)
        ent = AccountEntitlement(
            user_id=user.id,
            tenant_id=tenants[0].id,
            tier="partner",
            billing_status="active",
            paid_until=now + timedelta(days=30),
            source="test",
        )
        db.add(ent)
        db.commit()
        for t in tenants:
            db.refresh(t)
        db.refresh(user)
        invalidate_access_cache(user.id)
        token = create_access_token({"sub": user.email})
        return user, tenants, {"Authorization": f"Bearer {token}"}
    finally:
        db.close()


def test_canonical_models_and_copilot_idempotency_unique():
    for table in (
        "brand_memory_entries",
        "brand_memory_revisions",
        "brand_decisions",
        "copilot_action_logs",
        "brand_health_snapshots",
    ):
        assert table in Base.metadata.tables

    user, tenants, _ = _create_multi_tenant_user(1)
    tenant = tenants[0]
    db = SessionLocal()
    try:
        entry = BrandMemoryEntry(
            tenant_id=tenant.id,
            block="positioning",
            field_key="core_promise",
            value_json={"text": "Crescimento previsível"},
            origin="declared",
            validation_status="approved",
            confidence_level="high",
            owner_user_id=user.id,
        )
        db.add(entry)
        db.flush()

        db.add(
            BrandMemoryRevision(
                entry_id=entry.id,
                tenant_id=tenant.id,
                version=1,
                previous_value_json=None,
                new_value_json={"text": "Crescimento previsível"},
                previous_status=None,
                new_status="approved",
                actor_user_id=user.id,
            )
        )
        db.add(
            BrandDecision(
                tenant_id=tenant.id,
                title="Focar em prova social semanal",
                owner_user_id=user.id,
            )
        )
        db.add(BrandHealthSnapshot(tenant_id=tenant.id, window_days=30))

        idem_key = f"idem-{uuid.uuid4().hex[:12]}"
        db.add(
            CopilotActionLog(
                idempotency_key=idem_key,
                tenant_id=tenant.id,
                actor_user_id=user.id,
                risk_level=2,
                operation_type="draft_campaign",
                status="completed",
            )
        )
        db.commit()

        db.add(
            CopilotActionLog(
                idempotency_key=idem_key,
                tenant_id=tenant.id,
                actor_user_id=user.id,
                risk_level=2,
                operation_type="draft_campaign",
                status="pending",
            )
        )
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    finally:
        db.close()


def test_fase10_alembic_migration_idempotent_upgrade_and_downgrade(tmp_path):
    mig_path = ROOT / "alembic" / "versions" / "fase10_marco_zero_2_canonical.py"
    spec = importlib.util.spec_from_file_location("fase10_m", mig_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert mod.revision == "fase10_marco_zero_2_canonical"
    assert mod.down_revision == "fase9_prisma_s0_collector_runs"

    db_file = tmp_path / "alembic_fase10.db"
    eng = create_engine(f"sqlite:///{db_file}")
    with eng.begin() as conn:
        for ddl in (
            "CREATE TABLE users (id INTEGER PRIMARY KEY)",
            "CREATE TABLE tenants (id INTEGER PRIMARY KEY)",
            "CREATE TABLE studio_plan_items (id INTEGER PRIMARY KEY)",
            "CREATE TABLE studio_campaigns (id INTEGER PRIMARY KEY)",
            "CREATE TABLE content_assets (id INTEGER PRIMARY KEY)",
            "CREATE TABLE opportunities (id INTEGER PRIMARY KEY)",
        ):
            conn.execute(text(ddl))

        ctx = MigrationContext.configure(conn)
        with Operations.context(ctx):
            mod.upgrade()
            mod.upgrade()  # idempotente

    insp = inspect(eng)
    tables = set(insp.get_table_names())
    for expected in (
        "brand_memory_entries",
        "brand_memory_revisions",
        "brand_decisions",
        "copilot_action_logs",
        "brand_health_snapshots",
    ):
        assert expected in tables

    for tbl in ("studio_plan_items", "studio_campaigns", "content_assets", "opportunities"):
        col_names = {c["name"] for c in insp.get_columns(tbl)}
        assert "decision_id" in col_names
    opp_cols = {c["name"] for c in insp.get_columns("opportunities")}
    assert "relevance_feedback" in opp_cols

    with eng.begin() as conn:
        ctx = MigrationContext.configure(conn)
        with Operations.context(ctx):
            mod.downgrade()

    tables_after = set(inspect(eng).get_table_names())
    assert "brand_memory_entries" not in tables_after
    assert "brand_decisions" not in tables_after
    eng.dispose()


def test_multi_tenant_switching_and_anti_idor_across_6_routers(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _, tenants_a, hdr_a = _create_multi_tenant_user(2)
    _, tenants_b, _ = _create_multi_tenant_user(1)

    t_a1, t_a2 = tenants_a[0].id, tenants_a[1].id
    t_b1 = tenants_b[0].id

    endpoints = (
        "/api/business-memory/business-profile",
        "/api/central/today",
        "/api/projects/tasks",
        "/api/radar/opportunities",
        "/api/conversion/proofs",
        "/api/integrations",
    )

    for path in endpoints:
        r1 = client.get(f"{path}?tenant_id={t_a1}", headers=hdr_a)
        assert r1.status_code == 200, f"{path} A1 failed: {r1.status_code} {r1.text}"
        r2 = client.get(f"{path}?tenant_id={t_a2}", headers=hdr_a)
        assert r2.status_code == 200, f"{path} A2 failed: {r2.status_code} {r2.text}"
        r_idor = client.get(f"{path}?tenant_id={t_b1}", headers=hdr_a)
        assert r_idor.status_code == 403, f"{path} IDOR leaked: {r_idor.status_code}"


def test_wcag_gold_contrast_and_adr04_hygiene():
    globals_css = (ROOT / "frontend" / "app" / "globals.css").read_text(encoding="utf-8")
    assert "--mz-gold-text: #6E5020;" in globals_css
    assert "--theme-gold-deep: #6E5020;" in globals_css

    raio_x = (ROOT / "frontend" / "app" / "raio-x" / "page.tsx").read_text(encoding="utf-8")
    assert "text-[#8A6832]" not in raio_x

    plans_py = (ROOT / "modules" / "billing" / "plans.py").read_text(encoding="utf-8")
    assert "Dossiê" not in plans_py.split("PLANS_CATALOG", 1)[1]
    assert "dossiê" not in plans_py.split("PLANS_CATALOG", 1)[1]

    comunicacao = (ROOT / "frontend" / "app" / "dashboard" / "comunicacao" / "page.tsx").read_text(
        encoding="utf-8"
    )
    assert "Equipe Orion" not in comunicacao
    assert "ao Orion" not in comunicacao

    partner_hub = (
        ROOT / "frontend" / "components" / "dashboard" / "marco-zero" / "PartnerScaleHub.tsx"
    ).read_text(encoding="utf-8")
    assert "DOSSIÊ WHITE-LABEL" not in partner_hub
    assert "do dossiê" not in partner_hub

    prisma_panel = (
        ROOT / "frontend" / "components" / "dashboard" / "marco-zero" / "PrismaStudyPanel.tsx"
    ).read_text(encoding="utf-8")
    assert "Dossiê PRISMA" not in prisma_panel
    assert "Dossiê Estratégico" not in prisma_panel
