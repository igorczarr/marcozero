"""Testes de resiliência do worker PRISMA: serialização de enriquecimento, boot recovery e reaper de heartbeat."""
from __future__ import annotations

import json
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from modules.billing.access import invalidate as invalidate_access_cache
from modules.prisma_engine.collectors.base import RawSignal
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.queue_manager import recover_orphaned_prisma_studies
from routers.prisma_study import router as prisma_router


def test_collect_enrichment_v2_unpacks_tuples_and_is_json_serializable(monkeypatch):
    db = SessionLocal()
    try:
        tenant = Tenant(
            name="Tenant Enrichment",
            niche="Consultoria de Branding",
            social_handle="@vrtice_test",
            linkpage_data={"instagram_real": {"followers": 1200, "username": "vrtice_test"}},
        )
        sig = RawSignal(
            platform="meta_ads_library",
            territory="concorrencia",
            source_url="https://facebook.com/ads/library/?id=1",
            source_title="Meta Ads · Teste",
            query="branding",
            text="Anúncio de teste suficientemente longo para validação.",
        )

        monkeypatch.setattr(
            "modules.prisma_engine.collectors.meta_ads_apify.capture_meta_ad_library",
            lambda *args, **kwargs: ({"captured": True, "total_ads": 1, "ads": [{"page_name": "Teste"}]}, [sig]),
        )
        monkeypatch.setattr(
            "modules.prisma_engine.collectors.seo_serp_collector.collect_seo_and_serp",
            lambda *args, **kwargs: ({"captured": True, "organic": [{"domain": "exemplo.com"}]}, [sig]),
        )

        pipe = PrismaPipeline(db)
        out = pipe._collect_enrichment_v2(
            {"subniche_name": "Consultoria de Branding", "city": "São Paulo"},
            tenant,
            allow_in_pytest=True,
        )

        assert isinstance(out["meta_ads"], dict)
        assert out["meta_ads"]["total_ads"] == 1
        assert isinstance(out["seo_dossier"], dict)
        assert out["seo_dossier"]["captured"] is True
        serialized = json.dumps(out, ensure_ascii=False)
        assert "exemplo.com" in serialized
    finally:
        db.close()


def test_recover_orphaned_prisma_studies_policies():
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        user = User(email=f"boot_rec_{sfx}@test.com", hashed_password="pw", role="client", name="Boot User")
        db.add(user)
        db.flush()

        tenant = Tenant(owner_id=user.id, name=f"Tenant Boot {sfx}", niche="Branding", social_handle=f"@boot_{sfx}")
        db.add(tenant)
        db.flush()

        now = datetime.now(timezone.utc)

        # (a) Órfão antigo (>30min, perfil do #284) -> marcado como erro persistido
        old_orphan = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Órfão Antigo",
            platforms_config={"method": "PRISMA", "depth": "avancado"},
            status="synthesizing",
            phase="Fase A · Plano de 90 Dias & Portão de Qualidade",
            started_at=now - timedelta(hours=12),
        )
        # (b) Órfão recente (<30min, retry=0) -> reenfileirado 1x
        recent_orphan = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Órfão Recente",
            platforms_config={"method": "PRISMA", "depth": "avancado", "last_heartbeat_at": (now - timedelta(minutes=4)).isoformat()},
            status="analyzing",
            phase="Fase I · Interpretação da Demanda",
            started_at=now - timedelta(minutes=5),
        )
        # (c) Órfão recente já re-tentado 1x -> erro (sem loop infinito)
        exhausted_orphan = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Órfão Sem Retry",
            platforms_config={
                "method": "PRISMA",
                "depth": "avancado",
                "worker_retry_count": 1,
                "last_heartbeat_at": (now - timedelta(minutes=2)).isoformat(),
            },
            status="extracting",
            phase="Fase R · Rastreamento",
            started_at=now - timedelta(minutes=3),
        )
        db.add_all([old_orphan, recent_orphan, exhausted_orphan])
        db.commit()

        summary = recover_orphaned_prisma_studies(db, start_worker=False, now=now)
        assert summary["requeued"] >= 1
        assert summary["marked_error"] >= 2

        db.refresh(old_orphan)
        db.refresh(recent_orphan)
        db.refresh(exhausted_orphan)

        assert old_orphan.status == "error"
        assert old_orphan.completed_at is not None
        assert old_orphan.error_log

        assert recent_orphan.status == "queued"
        assert recent_orphan.platforms_config["worker_retry_count"] == 1
        assert recent_orphan.started_at is None

        assert exhausted_orphan.status == "error"
        assert exhausted_orphan.completed_at is not None
    finally:
        db.close()


def test_stale_heartbeat_reaped_and_does_not_block_409(monkeypatch):
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        user = User(email=f"reap_{sfx}@test.com", hashed_password="pw", role="client", name="Reap User")
        db.add(user)
        db.flush()
        db.add(AccountEntitlement(user_id=user.id, tier="studio", billing_status="active"))

        tenant = Tenant(owner_id=user.id, name=f"Tenant Reap {sfx}", niche="Branding", social_handle=f"@reap_{sfx}")
        db.add(tenant)
        db.flush()

        db.add(
            ClientBriefing(
                tenant_id=tenant.id,
                raw_data={
                    "study_draft": {
                        "fields": {
                            "name": "Reap User",
                            "niche": "Branding",
                            "social_handle": f"@reap_{sfx}",
                            "business_type": "servico",
                            "promise": "Posicionamento estratégico premium",
                            "differentiation": "Diagnóstico com evidências reais",
                            "goal_short_term": "Fechar 5 contratos",
                            "target_persona": "Fundadores B2B",
                            "core_pains": "Guerra de preço",
                            "data_authorization": "sim",
                        }
                    }
                },
                answers={},
            )
        )

        now = datetime.now(timezone.utc)
        stale_study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Estudo Travado",
            platforms_config={
                "method": "PRISMA",
                "depth": "avancado",
                "last_heartbeat_at": (now - timedelta(minutes=25)).isoformat(),
            },
            status="synthesizing",
            phase="Fase A · Plano de 90 Dias & Portão de Qualidade",
            started_at=now - timedelta(minutes=30),
        )
        db.add(stale_study)
        db.commit()
        invalidate_access_cache(user.id)

        monkeypatch.setattr("routers.prisma_study.trigger_queue_worker", lambda: None)

        app = FastAPI()
        app.include_router(prisma_router)
        client = TestClient(app)
        headers = {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}

        # 1) Estudo anterior expirou (>20min sem heartbeat) -> reapado para 'error' e novo POST retorna 202
        r_202 = client.post("/api/prisma/studies", headers=headers, json={"depth": "avancado", "tenant_id": tenant.id})
        assert r_202.status_code == 202, r_202.text
        new_id = r_202.json()["study_id"]

        db.expire_all()
        db.refresh(stale_study)
        assert stale_study.status == "error"
        assert stale_study.completed_at is not None

        # 2) Novo estudo recém-enfileirado bloqueia duplicata com 409 contendo study_id
        r_409 = client.post("/api/prisma/studies", headers=headers, json={"depth": "avancado", "tenant_id": tenant.id})
        assert r_409.status_code == 409, r_409.text
        assert r_409.json()["detail"]["study_id"] == new_id
    finally:
        db.close()
