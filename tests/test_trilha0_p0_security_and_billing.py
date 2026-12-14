"""
MARCO ZERO - Suíte de Regressão P0 da Trilha 0 (Segurança, Billing Guards e Integrações).

Cobre:
- MZ-P0-02: AccessContext.is_consulting falso quando bloqueado + guards em routers/consultoria.py.
- MZ-P0-03: Guards de billing e features em radar, scale, community, conversion, projects,
            integrations, branding e 3 rotas autenticadas de prisma_study.
- MZ-P0-04: Fluxo real GET/POST/DELETE em routers/integrations.py sem credenciais no frontend.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.models import Tenant, User
from modules.billing.access import invalidate as invalidate_access_cache, resolve_access
from routers.branding import router as branding_router
from routers.community import router as community_router
from routers.consultoria import router as consultoria_router
from routers.conversion import router as conversion_router
from routers.integrations import router as integrations_router
from routers.prisma_study import router as prisma_router
from routers.projects import router as projects_router
from routers.radar import router as radar_router
from routers.scale import router as scale_router


def _build_client() -> TestClient:
    app = FastAPI()
    for r in (
        consultoria_router,
        radar_router,
        scale_router,
        community_router,
        conversion_router,
        projects_router,
        integrations_router,
        branding_router,
        prisma_router,
    ):
        app.include_router(r)
    return TestClient(app)


def _create_account(
    *,
    tier: str,
    billing_status: str = "active",
    role: str = "client",
    trial_days_delta: int = 5,
    manual_override: str | None = None,
) -> tuple[User, Tenant, dict[str, str]]:
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(
            email=f"t0_{tier}_{tag}@marcozero.test",
            hashed_password="hashed_pw_test",
            role=role,
            name=f"Tester {tag}",
            is_active=True,
        )
        db.add(user)
        db.flush()

        tenant = Tenant(
            owner_id=user.id,
            name=f"Marca Teste {tag}",
            niche="Marketing & Gestão",
            social_handle=f"@marca_{tag}",
        )
        db.add(tenant)
        db.flush()

        now = datetime.now(timezone.utc)
        ent = AccountEntitlement(
            user_id=user.id,
            tenant_id=tenant.id,
            tier=tier,
            billing_status=billing_status,
            trial_started_at=now - timedelta(days=2) if tier == "trial" else None,
            trial_ends_at=(now + timedelta(days=trial_days_delta)) if tier == "trial" else None,
            paid_until=(now + timedelta(days=30)) if billing_status == "active" and tier != "trial" else None,
            manual_override=manual_override,
            source="test",
        )
        db.add(ent)
        db.commit()
        db.refresh(user)
        db.refresh(tenant)
        invalidate_access_cache(user.id)

        token = create_access_token({"sub": user.email})
        return user, tenant, {"Authorization": f"Bearer {token}"}
    finally:
        db.close()


def test_mz_p0_02_is_consulting_false_when_suspended_and_consultoria_guarded(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()

    # 1. Consultoria suspensa -> is_consulting deve ser False e rotas devem retornar 402
    user_susp, _tenant_susp, hdr_susp = _create_account(tier="consultoria_anual", billing_status="suspended")
    db = SessionLocal()
    try:
        ctx_susp = resolve_access(db, user_susp, use_cache=False)
        assert ctx_susp.blocked is True
        assert ctx_susp.is_consulting is False
    finally:
        db.close()

    for method, url, kwargs in (
        ("GET", "/api/consultoria/overview", {}),
        ("GET", "/api/consultoria/presentation", {}),
        ("GET", "/api/consultoria/eixo/persona", {}),
        ("POST", "/api/consultoria/meeting", {"json": {"status": "agendada"}}),
        ("POST", "/api/consultoria/sync", {}),
    ):
        res = client.request(method, url, headers=hdr_susp, **kwargs)
        assert res.status_code == 402, f"Esperado 402 em {method} {url}, veio {res.status_code}"

    # 2. Plano pro ativo nao pode acionar POST /sync (403)
    _user_pro, _tenant_pro, hdr_pro = _create_account(tier="pro", billing_status="active")
    res_pro_sync = client.post("/api/consultoria/sync", headers=hdr_pro)
    assert res_pro_sync.status_code == 403

    # 3. Consultoria anual ativa acessa overview, presentation e sync (200)
    _user_ok, _tenant_ok, hdr_ok = _create_account(tier="consultoria_anual", billing_status="active")
    assert client.get("/api/consultoria/overview", headers=hdr_ok).status_code == 200
    assert client.get("/api/consultoria/presentation", headers=hdr_ok).status_code == 200
    assert client.post("/api/consultoria/sync", headers=hdr_ok).status_code == 200

    # 4. Staff acessa console administrativo (200)
    _admin, _tenant_admin, hdr_admin = _create_account(tier="staff", billing_status="active", role="admin")
    assert client.get("/api/consultoria/admin/clients", headers=hdr_admin).status_code == 200


def test_mz_p0_03_suspended_account_blocked_across_all_guarded_routers(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "true")
    client = _build_client()
    _user, tenant, headers = _create_account(tier="partner", billing_status="suspended")

    suspended_requests = [
        ("GET", "/api/radar/opportunities", {}),
        ("POST", "/api/radar/scout/script", {"json": {"item": {"title": "Teste"}}}),
        ("GET", "/api/scale/partner/workspaces", {}),
        (
            "POST",
            f"/api/scale/partner/workspaces/{tenant.id}/white-label-export",
            {"json": {"agency_name": "Agência Teste"}},
        ),
        ("GET", "/api/scale/benchmarks", {}),
        ("GET", "/api/community/feed", {}),
        ("POST", "/api/community/market", {"json": {"title": "Vaga", "description": "Desc"}}),
        ("GET", "/api/conversion/proofs", {}),
        ("GET", "/api/projects/tasks", {}),
        ("GET", "/api/integrations", {}),
        ("GET", f"/api/branding/{tenant.id}", {}),
        ("GET", "/api/prisma/taxonomy/pre-study", {}),
        ("GET", "/api/prisma/briefing/integrity", {}),
        ("GET", "/api/prisma/studies/diff", {}),
    ]

    for method, url, kwargs in suspended_requests:
        res = client.request(method, url, headers=headers, **kwargs)
        assert res.status_code == 402, f"Esperado 402 para suspenso em {method} {url}, veio {res.status_code}"


def test_mz_p0_03_trial_active_and_expired_policy_and_public_referral_track(monkeypatch):
    monkeypatch.setenv("BILLING_ENFORCE", "false")
    client = _build_client()

    # 1. Trial ativo: features pagas bloqueadas com 403 FEATURE_LOCKED
    _user_trial, tenant_trial, hdr_trial = _create_account(tier="trial", billing_status="trial", trial_days_delta=5)

    locked_for_trial = [
        ("POST", "/api/radar/opportunities/sync", {}),
        ("GET", "/api/radar/feeds", {}),
        ("GET", "/api/radar/scout", {}),
        ("POST", "/api/radar/scout/script", {"json": {"item": {"title": "Gancho"}}}),
        (
            "POST",
            f"/api/scale/partner/workspaces/{tenant_trial.id}/white-label-export",
            {"json": {"agency_name": "Agência"}},
        ),
        ("GET", "/api/scale/benchmarks", {}),
        ("POST", "/api/community/market", {"json": {"title": "Oferta", "description": "Detalhes"}}),
        ("POST", "/api/community/posts/1/comments", {"json": {"content": "Comentário"}}),
    ]
    for method, url, kwargs in locked_for_trial:
        res = client.request(method, url, headers=hdr_trial, **kwargs)
        assert res.status_code == 403, f"Esperado 403 em {method} {url} para trial ativo, veio {res.status_code}"
        assert res.json()["detail"]["code"] == "FEATURE_LOCKED"

    # 2. Trial ativo: leituras base retornam 200 e GET /opportunities NAO dispara coleta externa
    called_live_sync = {"count": 0}

    def _forbid_sync(*args, **kwargs):  # noqa: ANN002, ANN003
        called_live_sync["count"] += 1
        return []

    monkeypatch.setattr("routers.radar.sync_real_opportunities_for_tenant", _forbid_sync)

    for url in (
        "/api/community/feed",
        "/api/integrations",
        "/api/conversion/proofs",
        "/api/prisma/briefing/integrity",
        "/api/radar/opportunities",
    ):
        res = client.get(url, headers=hdr_trial)
        assert res.status_code == 200, f"Esperado 200 em {url} para trial ativo, veio {res.status_code}"
    assert called_live_sync["count"] == 0

    # 3. Trial expirado bloqueia com 402 TRIAL_EXPIRED mesmo com BILLING_ENFORCE=false
    _user_exp, _tenant_exp, hdr_exp = _create_account(tier="trial", billing_status="trial", trial_days_delta=-1)
    for url in (
        "/api/community/feed",
        "/api/integrations",
        "/api/conversion/proofs",
        "/api/projects/tasks",
        "/api/prisma/briefing/integrity",
    ):
        res = client.get(url, headers=hdr_exp)
        assert res.status_code == 402, f"Esperado 402 para trial expirado em {url}, veio {res.status_code}"
        assert res.json()["detail"]["code"] == "TRIAL_EXPIRED"

    # 4. Rota publica de tracking continua acessivel sem token (200)
    res_track = client.post("/api/scale/partner/referrals/track?referral_code=DEMO123")
    assert res_track.status_code == 200


def test_mz_p0_04_integrations_connect_list_disconnect_and_validations():
    client = _build_client()
    _user, _tenant, headers = _create_account(tier="pro", billing_status="active")

    # Estado inicial: meta_instagram desconectado
    res_init = client.get("/api/integrations", headers=headers)
    assert res_init.status_code == 200
    ig_init = next(i for i in res_init.json()["integrations"] if i["provider"] == "meta_instagram")
    assert ig_init["is_connected"] is False

    # Provedor desconhecido -> 400
    res_bad_prov = client.post(
        "/api/integrations/desconhecido/connect",
        headers=headers,
        json={"account_identifier": "@marca.teste", "scopes": []},
    )
    assert res_bad_prov.status_code == 400

    # account_identifier vazio -> 422
    res_empty_acc = client.post(
        "/api/integrations/meta_instagram/connect",
        headers=headers,
        json={"account_identifier": "   ", "scopes": ["instagram_basic"]},
    )
    assert res_empty_acc.status_code == 422

    # Conectar meta_instagram -> persiste e aparece no GET
    res_conn = client.post(
        "/api/integrations/meta_instagram/connect",
        headers=headers,
        json={"account_identifier": "@marca.teste", "scopes": ["instagram_basic", "instagram_manage_insights"]},
    )
    assert res_conn.status_code == 200
    conn_body = res_conn.json()
    assert conn_body["success"] is True
    assert conn_body["account_identifier"] == "@marca.teste"
    assert conn_body["last_sync_at"] is not None

    res_after_conn = client.get("/api/integrations", headers=headers)
    assert res_after_conn.status_code == 200
    ig_conn = next(i for i in res_after_conn.json()["integrations"] if i["provider"] == "meta_instagram")
    assert ig_conn["is_connected"] is True
    assert ig_conn["status"] == "active"
    assert ig_conn["account_identifier"] == "@marca.teste"

    # Desconectar meta_instagram -> status disconnected no GET seguinte
    res_disc = client.delete("/api/integrations/meta_instagram/disconnect", headers=headers)
    assert res_disc.status_code == 200
    assert res_disc.json()["success"] is True

    res_after_disc = client.get("/api/integrations", headers=headers)
    assert res_after_disc.status_code == 200
    ig_disc = next(i for i in res_after_disc.json()["integrations"] if i["provider"] == "meta_instagram")
    assert ig_disc["is_connected"] is False
    assert ig_disc["status"] == "disconnected"
