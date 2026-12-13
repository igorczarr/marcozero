"""Testes de carteira real, vínculo obrigatório de @instagram, analytics profundo e anti-IDOR."""
from __future__ import annotations

import secrets
from datetime import date, datetime, timedelta, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.models import LinkpageEvent, Post, PostSnapshot, ProfileHistory, Tenant, TrackedProfile, User
from database.studio_v3_models import StudioPlan, StudioPlanGoal, ensure_studio_v3_schema
from modules.billing.access import invalidate as invalidate_access_cache
from modules.studio.agency import accessible_tenants
from routers.instagram import router as instagram_router
from routers.studio_extras import agency_router


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(instagram_router)
    app.include_router(agency_router)
    return TestClient(app)


def test_accessible_tenants_filters_lead_and_seed_duplicates_for_staff():
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        staff = User(email=f"staff_real_{sfx}@test.com", hashed_password="pw", role="admin", name="Staff Real")
        seed_user = User(email="gestor@marcozero.com", hashed_password="pw", role="gestor", name="Seed Gestor")
        # garante seed_user único em SQLite isolado
        existing_seed = db.query(User).filter(User.email == "gestor@marcozero.com").first()
        if existing_seed:
            seed_user = existing_seed
        else:
            db.add(seed_user)
            db.flush()

        db.add(staff)
        db.flush()

        t_real = Tenant(owner_id=staff.id, name=f"Clinica Real {sfx}", niche="Saúde", social_handle=f"@real_{sfx}")
        t_lead = Tenant(owner_id=seed_user.id, name="[LEAD] Liz Oliveira", niche="Design", social_handle="@liz")
        t_seed_dup = Tenant(owner_id=seed_user.id, name="Vrtice", niche="Marketing", social_handle="@igorvrtice")
        t_client = Tenant(owner_id=staff.id, name=f"Marca Cliente {sfx}", niche="B2B", social_handle=f"@cli_{sfx}")
        db.add_all([t_real, t_lead, t_seed_dup, t_client])
        db.commit()

        visible_ids = {t.id for t in accessible_tenants(db, staff)}
        assert t_real.id in visible_ids
        assert t_client.id in visible_ids
        assert t_lead.id not in visible_ids
        assert t_seed_dup.id not in visible_ids
    finally:
        db.close()


def test_create_workspace_requires_valid_instagram_and_creates_tracked_profile():
    client = _make_client()
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        partner = User(email=f"partner_{sfx}@test.com", hashed_password="pw", role="client", name="Partner")
        db.add(partner)
        db.flush()
        db.add(AccountEntitlement(user_id=partner.id, tier="partner", billing_status="active"))
        db.commit()
        invalidate_access_cache(partner.id)
        token = create_access_token({"sub": partner.email})
        headers = {"Authorization": f"Bearer {token}"}

        # 1) Sem social_handle -> rejeita (422)
        res_missing = client.post(
            "/api/studio/agency/workspaces",
            json={"name": "Cliente Sem IG", "niche": "Consultoria"},
            headers=headers,
        )
        assert res_missing.status_code == 422

        # 2) Handle inválido -> rejeita (400)
        res_invalid = client.post(
            "/api/studio/agency/workspaces",
            json={"name": "Cliente Inválido", "niche": "Consultoria", "social_handle": "handle invalido!!"},
            headers=headers,
        )
        assert res_invalid.status_code == 400

        # 3) Handle válido (inclusive URL) -> cria tenant + TrackedProfile
        res_ok = client.post(
            "/api/studio/agency/workspaces",
            json={
                "name": "Clínica Kwan",
                "niche": "Odontologia",
                "social_handle": f"https://www.instagram.com/clinicakwan_{sfx}/",
            },
            headers=headers,
        )
        assert res_ok.status_code == 201
        created = res_ok.json()
        assert created["social_handle"] == f"@clinicakwan_{sfx}"

        tp = (
            db.query(TrackedProfile)
            .filter(TrackedProfile.tenant_id == created["tenant_id"], TrackedProfile.is_client_account.is_(True))
            .first()
        )
        assert tp is not None
        assert tp.username == f"clinicakwan_{sfx}"
    finally:
        db.close()


def test_deep_instagram_profile_metrics_goals_and_idor_protection():
    ensure_studio_v3_schema(SessionLocal().bind, force=True)
    client = _make_client()
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        owner = User(email=f"deep_owner_{sfx}@test.com", hashed_password="pw", role="client", name="Owner")
        outsider = User(email=f"outsider_{sfx}@test.com", hashed_password="pw", role="client", name="Outsider")
        db.add_all([owner, outsider])
        db.flush()

        handle_clean = f"perfilreal_{sfx}"
        tenant = Tenant(
            owner_id=owner.id,
            name="Studio Real",
            niche="Consultoria B2B",
            social_handle=f"@{handle_clean}",
            linkpage_data={
                "instagram_real": {
                    "handle": f"@{handle_clean}",
                    "clean_handle": handle_clean,
                    "full_name": "Studio Real Oficial",
                    "biography": "Bio real auditada.",
                    "followers": 2500,
                    "following": 310,
                    "posts_count": 48,
                    "engagement_rate": 3.4,
                    "profile_pic_b64": "ZmFrZV9iNjRfY29udGVudF9mb3JfaGFzaF90ZXN0",
                    "last_synced_at": datetime.now(timezone.utc).isoformat(),
                }
            },
        )
        tenant_pending = Tenant(
            owner_id=owner.id,
            name="Cliente Sem Sync",
            niche="Arquitetura",
            social_handle=f"@sem_sync_{sfx}",
        )
        outsider_tenant = Tenant(
            owner_id=outsider.id,
            name="Outsider Brand",
            niche="Design",
            social_handle=f"@outsider_{sfx}",
        )
        db.add_all([tenant, tenant_pending, outsider_tenant])
        db.flush()

        now = datetime.now(timezone.utc)
        db.add_all([
            ProfileHistory(username=handle_clean, date=now - timedelta(days=20), followers=2200, following=300, posts_count=44),
            ProfileHistory(username=handle_clean, date=now, followers=2500, following=310, posts_count=48),
        ])

        p1 = Post(shortcode=f"sc1_{sfx}", username=handle_clean, published_at=now - timedelta(days=2), media_type="Reels", caption="Post Reels")
        p2 = Post(shortcode=f"sc2_{sfx}", username=handle_clean, published_at=now - timedelta(days=6), media_type="Carrossel", caption="Post Carrossel")
        db.add_all([p1, p2])
        db.flush()
        db.add_all([
            PostSnapshot(post_shortcode=p1.shortcode, date=now, likes=120, comments=20, views=1800),
            PostSnapshot(post_shortcode=p2.shortcode, date=now, likes=60, comments=10, views=0),
        ])
        db.add(LinkpageEvent(tenant_id=tenant.id, event_type="whatsapp_click", is_bot=False, is_test=False, created_at=now))

        plan = StudioPlan(
            tenant_id=tenant.id,
            horizon="12m",
            title="Plano Anual Real",
            business_model="consultative_b2b",
            primary_objective="Plano Anual Real",
            cadence_per_week=5,
            start_date=date.today() - timedelta(days=10),
            end_date=date.today() + timedelta(days=355),
            status="active",
        )
        db.add(plan)
        db.flush()
        db.add_all([
            StudioPlanGoal(plan_id=plan.id, tenant_id=tenant.id, metric_code="reach", family="brand", label="Contas Alcançadas no Período", target_value=108000, current_value=1200, unit="count"),
            StudioPlanGoal(plan_id=plan.id, tenant_id=tenant.id, metric_code="qualified_leads", family="activation", label="Leads / Interessados Qualificados", target_value=360, current_value=12, unit="count"),
        ])
        db.commit()

        owner_headers = {"Authorization": f"Bearer {create_access_token({'sub': owner.email})}"}
        outsider_headers = {"Authorization": f"Bearer {create_access_token({'sub': outsider.email})}"}

        # 1) Portfolio profiles lista ambos os clientes reais e inclui ?v= no avatar_url
        res_port = client.get("/api/instagram/portfolio-profiles", headers=owner_headers)
        assert res_port.status_code == 200
        port_data = res_port.json()
        assert port_data["total"] == 2
        synced_prof = next(p for p in port_data["profiles"] if p["tenant_id"] == tenant.id)
        assert synced_prof["avatar_url"].startswith(f"/api/instagram/avatar/{tenant.id}?v=")

        # 2) Deep profile do tenant sincronizado calcula breakdown, delta real e metas dual-horizon
        res_deep = client.get(f"/api/instagram/deep-profile?tenant_id={tenant.id}", headers=owner_headers)
        assert res_deep.status_code == 200
        deep = res_deep.json()
        assert deep["avatar_url"].startswith(f"/api/instagram/avatar/{tenant.id}?v=")
        assert deep["sync_status"] == "synced"
        assert deep["followers"] == 2500
        assert deep["growth"]["followers_delta_30d"] == 300
        assert deep["engagement"]["linkpage_clicks_30d"] == 1
        assert any(row["format"] == "Reels" and row["is_top_format"] is True for row in deep["format_breakdown"])
        assert len(deep["goals"]["long_term_brand"]) == 1
        assert len(deep["goals"]["short_term_activation"]) == 1

        # 3) Cliente não sincronizado não inventa 12840 / 1240
        res_pending = client.get(f"/api/instagram/deep-profile?tenant_id={tenant_pending.id}", headers=owner_headers)
        assert res_pending.status_code == 200
        pending = res_pending.json()
        assert pending["sync_status"] == "pending_sync"
        assert pending["followers"] is None
        assert pending["engagement"]["linkpage_clicks_30d"] == 0

        # 4) Anti-IDOR: outsider não acessa tenant do owner
        res_idor = client.get(f"/api/instagram/deep-profile?tenant_id={tenant.id}", headers=outsider_headers)
        assert res_idor.status_code == 403
    finally:
        db.close()


def test_avatar_migrates_legacy_id_persists_b64_and_never_caches_svg_immutable(monkeypatch, tmp_path):
    fake_router_file = tmp_path / "routers" / "instagram.py"
    fake_router_file.parent.mkdir(parents=True, exist_ok=True)
    fake_router_file.write_text("# test path anchor", encoding="utf-8")
    monkeypatch.setattr("routers.instagram.__file__", str(fake_router_file))

    avatar_dir = tmp_path / "storage" / "avatars"
    avatar_dir.mkdir(parents=True, exist_ok=True)
    # JPEG válido (> 512 bytes com magic FFD8FF)
    fake_jpeg = b"\xff\xd8\xff\xe0" + (b"\x11" * 700)

    client = _make_client()
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        owner = User(email=f"av_owner_{sfx}@test.com", hashed_password="pw", role="client", name="Avatar Owner")
        db.add(owner)
        db.flush()

        t_mig = Tenant(
            owner_id=owner.id,
            name="Vrtice Migrado",
            niche="Marketing",
            social_handle=f"@mig_{sfx}",
            linkpage_data={
                "instagram_real": {
                    "profile_pic_url": "/api/instagram/avatar/999999",
                }
            },
        )
        t_empty = Tenant(
            owner_id=owner.id,
            name="Sem Foto",
            niche="Consultoria",
            social_handle=f"@sem_{sfx}",
        )
        db.add_all([t_mig, t_empty])
        db.commit()

        (avatar_dir / "999999.jpg").write_bytes(fake_jpeg)

        # 1) Migra alias legado /api/instagram/avatar/999999 -> {t_mig.id}.jpg + profile_pic_b64 no Postgres
        res_1 = client.get(f"/api/instagram/avatar/{t_mig.id}")
        assert res_1.status_code == 200
        assert res_1.headers["content-type"].startswith("image/jpeg")
        assert res_1.content == fake_jpeg
        assert "immutable" not in res_1.headers.get("cache-control", "")
        assert (avatar_dir / f"{t_mig.id}.jpg").exists()

        db.expire_all()
        refreshed = db.query(Tenant).filter(Tenant.id == t_mig.id).first()
        assert refreshed is not None
        ig_real = refreshed.linkpage_data["instagram_real"]
        assert ig_real["profile_pic_url"] == f"/api/instagram/avatar/{t_mig.id}"
        assert ig_real.get("profile_pic_b64")

        # 2) Simula redeploy efêmero (disco apagado) -> re-hidrata JPEG real a partir do Postgres
        (avatar_dir / f"{t_mig.id}.jpg").unlink()
        (avatar_dir / "999999.jpg").unlink()
        res_2 = client.get(f"/api/instagram/avatar/{t_mig.id}")
        assert res_2.status_code == 200
        assert res_2.headers["content-type"].startswith("image/jpeg")
        assert res_2.content == fake_jpeg
        assert (avatar_dir / f"{t_mig.id}.jpg").exists()

        # 3) Fallback SVG jamais recebe Cache-Control immutable
        res_svg = client.get(f"/api/instagram/avatar/{t_empty.id}")
        assert res_svg.status_code == 200
        assert res_svg.headers["content-type"].startswith("image/svg+xml")
        assert "no-store" in res_svg.headers.get("cache-control", "")
    finally:
        db.close()


def test_avatar_proxy_fallback_no_store_and_no_cross_tenant_leak(monkeypatch, tmp_path):
    fake_router_file = tmp_path / "routers" / "instagram.py"
    fake_router_file.parent.mkdir(parents=True, exist_ok=True)
    fake_router_file.write_text("# test path anchor", encoding="utf-8")
    monkeypatch.setattr("routers.instagram.__file__", str(fake_router_file))

    avatar_dir = tmp_path / "storage" / "avatars"
    avatar_dir.mkdir(parents=True, exist_ok=True)
    other_tenant_bytes = b"\xff\xd8\xff\xe0" + (b"\x22" * 700)
    (avatar_dir / "888888.jpg").write_bytes(other_tenant_bytes)

    client = _make_client()
    res = client.get("/api/instagram/avatar-proxy?url=https://invalid.invalid/missing.jpg")
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("image/svg+xml")
    assert "no-store" in res.headers.get("cache-control", "")
    assert "immutable" not in res.headers.get("cache-control", "")
    assert res.content != other_tenant_bytes
