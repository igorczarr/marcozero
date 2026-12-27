"""Regressao da aposentadoria & isolamento nao-destrutivo do PRISMA (`PRISMA_ENABLED=false`)."""
from __future__ import annotations

from pathlib import Path
import uuid

from fastapi.testclient import TestClient

from database.connection import SessionLocal
from database.models import ClientBriefing, Tenant, User
from main import app as main_app
from modules.copywriter_agent.context_assembler import assemble_client_context
from modules.prisma_engine.flags import is_prisma_enabled
from modules.studio.editorial_blueprint import extract_study_dna_and_gate

_ROOT = Path(__file__).resolve().parents[1]


def test_prisma_retired_by_default_and_zero_routes_mounted(monkeypatch):
    monkeypatch.delenv("PRISMA_ENABLED", raising=False)
    assert is_prisma_enabled() is False

    paths = [getattr(r, "path", "") for r in main_app.routes]
    assert not any(p.startswith("/api/prisma") for p in paths)
    assert not any(p.startswith("/api/persona") for p in paths)


def test_retired_prisma_legacy_endpoints_return_410_gone():
    client = TestClient(main_app)
    r_sug = client.get("/api/business-memory/prisma-suggestions")
    r_dos = client.get("/api/studio/dossier/prisma")
    assert r_sug.status_code == 410
    assert r_dos.status_code == 410


def test_studio_unlocks_from_business_briefing_without_prisma_study(monkeypatch):
    monkeypatch.delenv("PRISMA_ENABLED", raising=False)
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(email=f"ret_{tag}@test.local", hashed_password="pw", role="client", name="Cliente")
        db.add(user)
        db.flush()
        tenant = Tenant(owner_id=user.id, name=f"Negocio {tag}", social_handle=f"@neg_{tag}", niche="Servicos B2B")
        db.add(tenant)
        db.commit()

        gate_locked = extract_study_dna_and_gate(db, tenant, user)
        assert gate_locked["studio_unlocked"] is False
        msg = gate_locked["prerequisites"]["missing_message"] or ""
        assert "PRISMA" not in msg.upper()

        briefing = ClientBriefing(
            tenant_id=tenant.id,
            project_name=tenant.name,
            niche=tenant.niche,
            raw_data={
                "project_name": tenant.name,
                "niche": tenant.niche,
                "offer_description": "Consultoria operacional B2B",
                "business_profile": {"brand_name": tenant.name, "niche": tenant.niche, "flagship_offer_name": "Diagnostico"},
                "business_profile_meta": {"brand_name": {"source": "declared"}, "niche": {"source": "declared"}, "flagship_offer_name": {"source": "declared"}},
            },
        )
        db.add(briefing)
        db.commit()

        gate_open = extract_study_dna_and_gate(db, tenant, user)
        assert gate_open["studio_unlocked"] is True
    finally:
        db.close()


def test_olavo_context_assembler_has_zero_prisma_leak_when_disabled(monkeypatch):
    monkeypatch.delenv("PRISMA_ENABLED", raising=False)
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(email=f"olavo_ret_{tag}@test.local", hashed_password="pw", role="client", name="Cliente Olavo")
        db.add(user)
        db.flush()
        tenant = Tenant(owner_id=user.id, name=f"Clinica {tag}", social_handle=f"@cli_{tag}", niche="Servicos B2B")
        db.add(tenant)
        db.commit()

        assembled = assemble_client_context(db, tenant, user=user)
        summary = assembled["context_summary"]
        assert summary["prisma"]["has_study"] is False
        assert summary["valid_evidence_codes"] == []
        for warning in summary["warnings"]:
            assert "PRISMA" not in warning.upper(), f"Vazamento PRISMA no warning do Olavo: {warning}"
    finally:
        db.close()


def test_active_frontend_has_zero_prisma_calls_routes_or_copy():
    active_files = [
        "frontend/components/dashboard/BottomNavDock.tsx",
        "frontend/components/dashboard/SubNavPills.tsx",
        "frontend/components/dashboard/TopBar.tsx",
        "frontend/app/page.tsx",
        "frontend/app/layout.tsx",
        "frontend/app/termos/page.tsx",
        "frontend/app/raio-x/page.tsx",
        "frontend/app/dashboard/prisma/page.tsx",
        "frontend/app/dashboard/persona/page.tsx",
        "frontend/app/dashboard/configuracoes/page.tsx",
        "frontend/components/dashboard/NorthStarAndDiffPanel.tsx",
        "frontend/components/dashboard/marco-zero/StrategyHub.tsx",
        "frontend/components/dashboard/marco-zero/cockpit/ActiveDecisionsAndOlavoCard.tsx",
        "frontend/components/dashboard/marco-zero/cockpit/copyTranslator.ts",
        "frontend/components/dashboard/marco-zero/cockpit/QuickDecisionForm.tsx",
        "frontend/components/dashboard/estudio-v3/OlavoStudioPanel.tsx",
        "frontend/components/dashboard/copywriter/LiveContextDrawer.tsx",
        "frontend/components/dashboard/copywriter/CopywriterChatStage.tsx",
        "frontend/components/landing/InlineMarketXRay.tsx",
    ]
    for rel in active_files:
        txt = (_ROOT / rel).read_text(encoding="utf-8")
        assert "/api/prisma" not in txt, f"/api/prisma encontrado em {rel}"
        assert "/dashboard/prisma" not in txt, f"/dashboard/prisma encontrado em {rel}"
        assert "PRISMA" not in txt, f"Menção PRISMA encontrada em {rel}"
