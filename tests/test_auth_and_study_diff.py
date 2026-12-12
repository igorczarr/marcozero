"""Testes de regressão para `/api/prisma/studies/diff` e `/api/auth/login-access-code`."""
from __future__ import annotations

import secrets
import time
from datetime import datetime, timedelta, timezone

import pyotp
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.connection import SessionLocal
from database.models import PersonaStudy, Tenant, User
from routers.auth import router as auth_router
from routers.prisma_study import router as prisma_router


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(auth_router)
    app.include_router(prisma_router)
    return TestClient(app)


def test_prisma_studies_diff_route_order_and_safe_tenant_fallback():
    client = _make_client()
    db = SessionLocal()
    try:
        # 1) Usuário admin sem Tenant cadastrado -> deve retornar 200 (não 422 nem 500)
        suffix = secrets.token_hex(4)
        admin_no_tenant = User(
            email=f"diff_admin_{suffix}@test.com",
            hashed_password="pw",
            role="admin",
            name="Admin Diff",
        )
        db.add(admin_no_tenant)
        db.commit()
        db.refresh(admin_no_tenant)

        token_no_tenant = create_access_token({"sub": admin_no_tenant.email})
        res_empty = client.get(
            "/api/prisma/studies/diff",
            headers={"Authorization": f"Bearer {token_no_tenant}"},
        )
        assert res_empty.status_code == 200
        body_empty = res_empty.json()
        assert body_empty["has_comparison"] is False
        assert body_empty["status"] == "no_studies"

        # 2) Usuário com Tenant e 2 estudos concluídos -> deve retornar diff_ready (200)
        user_with_tenant = User(
            email=f"diff_owner_{suffix}@test.com",
            hashed_password="pw",
            role="client",
            name="Owner Diff",
        )
        db.add(user_with_tenant)
        db.flush()
        tenant = Tenant(
            owner_id=user_with_tenant.id,
            name=f"Empresa Diff {suffix}",
            niche="Odontologia",
            social_handle=f"@diff_{suffix}",
        )
        db.add(tenant)
        db.flush()

        now = datetime.now(timezone.utc)
        s_prev = PersonaStudy(
            tenant_id=tenant.id,
            platforms_config={"method": "PRISMA"},
            status="completed",
            completed_at=now - timedelta(days=10),
            synthesis_result={
                "market": {"white_spaces": [{"title": "Espaço antigo"}]},
                "persona": {"lexicon": [{"term": "termo antigo"}]},
            },
        )
        s_curr = PersonaStudy(
            tenant_id=tenant.id,
            platforms_config={"method": "PRISMA"},
            status="completed",
            completed_at=now,
            synthesis_result={
                "market": {"white_spaces": [{"title": "Espaço antigo"}, {"title": "Novo espaço azul"}]},
                "persona": {"lexicon": [{"term": "termo antigo"}, {"term": "novo termo"}]},
            },
        )
        db.add_all([s_prev, s_curr])
        db.commit()

        token_owner = create_access_token({"sub": user_with_tenant.email})
        res_diff = client.get(
            "/api/prisma/studies/diff",
            headers={"Authorization": f"Bearer {token_owner}"},
        )
        assert res_diff.status_code == 200
        body_diff = res_diff.json()
        assert body_diff["has_comparison"] is True
        assert body_diff["status"] == "diff_ready"
        assert "Novo espaço azul" in body_diff["changes"]["new_white_spaces"]
    finally:
        db.close()


def test_login_access_code_accepts_valid_window_2_and_rejects_invalid_code():
    client = _make_client()
    db = SessionLocal()
    try:
        suffix = secrets.token_hex(4)
        secret = pyotp.random_base32()
        staff = User(
            email=f"staff_totp_{suffix}@test.com",
            hashed_password="pw",
            role="admin",
            name="Staff TOTP",
            totp_secret=secret,
            is_totp_enabled=True,
        )
        db.add(staff)
        db.commit()
        db.refresh(staff)

        totp = pyotp.TOTP(secret)
        # Simula código digitado há ~60s durante cold start (valid_window=2)
        code_60s_ago = totp.at(int(time.time()) - 60)
        res_ok = client.post(
            "/api/auth/login-access-code",
            json={"email": staff.email, "code": code_60s_ago},
        )
        assert res_ok.status_code == 200
        assert res_ok.json()["access_token"]

        # Código claramente expirado / inválido deve retornar 401
        code_far_past = totp.at(int(time.time()) - 300)
        bad_code = "000000" if code_far_past != "000000" else "999999"
        res_bad = client.post(
            "/api/auth/login-access-code",
            json={"email": staff.email, "code": bad_code},
        )
        assert res_bad.status_code == 401
    finally:
        db.close()


def test_clerk_exchange_returns_require_totp_without_403_for_admin(monkeypatch):
    client = _make_client()
    db = SessionLocal()
    try:
        suffix = secrets.token_hex(4)
        admin_email = f"admin_clerk_{suffix}@test.com"
        admin_user = User(
            email=admin_email,
            hashed_password="pw",
            role="admin",
            name="Admin Clerk",
        )
        db.add(admin_user)
        db.commit()

        monkeypatch.setattr(
            "modules.auth.clerk_service.verify_clerk_session_token",
            lambda _tok: {"email": admin_email, "name": "Admin Clerk", "image_url": ""},
        )

        res = client.post(
            "/api/auth/clerk-exchange",
            json={"clerk_token": "fake-clerk-token"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "requires_totp"
        assert body["action"] == "require_totp"
        assert body["email"] == admin_email
        assert "access_token" not in body
    finally:
        db.close()
