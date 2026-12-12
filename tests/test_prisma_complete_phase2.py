"""Testes automatizados da Fase 2 — Estudo PRISMA Completo em 6 Módulos, PDF VRTICE e Anti-IDOR."""
from __future__ import annotations

import secrets
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.dependencies import create_access_token
from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from database.marco_zero_models import PrismaEvidence
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from modules.billing.access import invalidate as invalidate_access_cache
from modules.exports.prisma_complete_pdf import build_prisma_complete_html, render_prisma_complete_pdf_bytes
from modules.prisma_engine.complete_study_adapter import build_prisma_complete_modules
from routers.prisma_study import router as prisma_router


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(prisma_router)
    return TestClient(app)


def test_prisma_complete_6_modules_regulatory_audit_and_html_pdf():
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        user = User(email=f"prisma_p2_{sfx}@test.com", hashed_password="pw", role="client", name="Dra. Elisa")
        outsider = User(email=f"outsider_p2_{sfx}@test.com", hashed_password="pw", role="client", name="Externo")
        db.add_all([user, outsider])
        db.flush()
        db.add_all([
            AccountEntitlement(user_id=user.id, tier="studio", billing_status="active"),
            AccountEntitlement(user_id=outsider.id, tier="studio", billing_status="active"),
        ])

        tenant = Tenant(
            owner_id=user.id,
            name="Clínica Kwan",
            niche="Odontologia Estética",
            social_handle=f"@kwan_{sfx}",
            macro_niche_slug="odontologia",
            subniche_slug="lentes_biomimeticas",
        )
        outsider_tenant = Tenant(
            owner_id=outsider.id,
            name="Outro Negócio",
            niche="Varejo",
            social_handle=f"@outro_{sfx}",
        )
        db.add_all([tenant, outsider_tenant])
        db.flush()

        study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="PRISMA Completo Kwan",
            platforms_config={"method": "PRISMA", "depth": "avancado"},
            macro_niche_slug="odontologia",
            subniche_slug="lentes_biomimeticas",
            status="complete",
            completed_at=datetime.now(timezone.utc),
            synthesis_result={
                "taxonomy": {"macro_slug": "odontologia", "subniche_slug": "lentes_biomimeticas", "subniche_name": "Lentes Biomiméticas"},
                "fase_p": {"commercial_bottleneck": "Pacientes comparando preço sem critério clínico"},
                "fase_i": {"jtbd_summary": "Escolher tratamento seguro sem desgaste desnecessário", "segments": [{"segment_name": "Executiva 35+"}]},
                "fase_s": {
                    "positioning_options": [{"name": "Planejamento 3D", "thesis": "Simulação antes da intervenção", "right_to_win": "Teste em boca"}],
                    "category_entry_points": [{"cep": "Medo de dente artificial", "trigger": "Ver foto próxima"}],
                    "distinctive_assets": ["Dourado #C7A86F", "Diagnóstico em 3 etapas"],
                },
                "fase_m": {
                    "big_idea": "Simulação antes da decisão: garantimos sorriso natural em 1 dia",
                    "editorial_territories": [{"name": "Critério Clínico", "angle": "Como avaliar desgaste"}],
                    "topic_bank": [{"title": "Por que planejamento 3D evita arrependimento"}],
                },
                "fase_a": {"priorities": ["Atualizar bio com critério diagnóstico"]},
            },
        )
        db.add(study)
        db.flush()

        ev1 = PrismaEvidence(
            study_id=study.id,
            tenant_id=tenant.id,
            code="E001",
            territory="voz_consumidor",
            platform="youtube",
            excerpt="Tenho medo de desgastar dente saudável e ficar com aspecto artificial.",
            source_url="https://youtube.com/watch?v=123",
            confidence="alta",
            content_hash=f"hash1_{sfx}",
        )
        db.add(ev1)
        db.commit()
        invalidate_access_cache(user.id)
        invalidate_access_cache(outsider.id)

        # 1) Adapter monta os 6 módulos + voice_quotes + detecta 'garantimos' em nicho odontológico
        complete = build_prisma_complete_modules(study, tenant, [ev1])
        assert complete["schema"] == "prisma_complete_6_modules_v1"
        assert set(complete["modules"].keys()) == {
            "m1_voice_and_persona",
            "m2_competition_and_ads",
            "m3_positioning_and_offer",
            "m4_funnel_and_ceps",
            "m5_editorial_and_topics",
            "m6_action_and_goals",
        }
        assert complete["modules"]["m1_voice_and_persona"]["voice_quotes"][0]["code"] == "E001"
        assert complete["taxonomy"]["macro_niche_slug"] == "odontologia"
        assert complete["regulatory_audit"]["regulated"] is True
        assert complete["regulatory_audit"]["passed"] is False
        assert "garantimos" in complete["regulatory_audit"]["violations"]

        # 2) HTML VRTICE & PDF fallback
        html_out = build_prisma_complete_html(complete)
        assert "UM PRODUTO VRTICE" in html_out
        assert "dossiê" not in html_out.lower()
        assert "#090909" in html_out and "#EFEBE0" in html_out
        assert "E001" in html_out

        pdf_bytes, filename = render_prisma_complete_pdf_bytes(complete, engine="fpdf")
        assert pdf_bytes.startswith(b"%PDF-")
        assert filename.startswith("Estudo-PRISMA-Completo-VRTICE-")

        # 3) Endpoints REST + Anti-IDOR
        client = _make_client()
        owner_headers = {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}
        outsider_headers = {"Authorization": f"Bearer {create_access_token({'sub': outsider.email})}"}

        r_latest = client.get(f"/api/prisma/studies/latest?tenant_id={tenant.id}", headers=owner_headers)
        assert r_latest.status_code == 200
        assert r_latest.json()["id"] == study.id

        r_mods = client.get(f"/api/prisma/studies/{study.id}/complete-modules", headers=owner_headers)
        assert r_mods.status_code == 200
        assert r_mods.json()["stats"]["total_evidences"] == 1

        r_html = client.get(f"/api/prisma/studies/{study.id}/editorial-html", headers=owner_headers)
        assert r_html.status_code == 200
        assert "UM PRODUTO VRTICE" in r_html.text

        r_idor = client.get(f"/api/prisma/studies/{study.id}/complete-modules", headers=outsider_headers)
        assert r_idor.status_code == 403
    finally:
        db.close()


def test_prisma_launch_study_handles_data_authorization_consent(monkeypatch):
    db = SessionLocal()
    try:
        sfx = secrets.token_hex(4)
        user = User(email=f"prisma_auth_{sfx}@test.com", hashed_password="pw", role="client", name="Dra. Clara")
        db.add(user)
        db.flush()
        db.add(AccountEntitlement(user_id=user.id, tier="studio", billing_status="active"))

        tenant = Tenant(
            owner_id=user.id,
            name="Clínica Clara",
            niche="Odontologia Estética",
            social_handle=f"@clara_{sfx}",
        )
        db.add(tenant)
        db.flush()

        db.add(
            ClientBriefing(
                tenant_id=tenant.id,
                raw_data={
                    "study_draft": {
                        "fields": {
                            "name": "Dra. Clara",
                            "niche": "Odontologia Estética",
                            "social_handle": f"@clara_{sfx}",
                            "business_type": "saude",
                            "promise": "Reabilitação estética sem desgaste desnecessário",
                            "differentiation": "Planejamento 3D reversível",
                            "goal_short_term": "Agendar 20 avaliações qualificadas/mês",
                            "target_persona": "Executivas 30-50 anos",
                            "core_pains": "Medo de ficar com aspecto artificial",
                        }
                    }
                },
                answers={},
            )
        )
        db.commit()
        invalidate_access_cache(user.id)

        monkeypatch.setattr("routers.prisma_study.trigger_queue_worker", lambda: None)

        client = _make_client()
        headers = {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}

        # 1) Sem autorização: retorna 422 estruturado indicando exatamente data_authorization
        r_422 = client.post(
            "/api/prisma/studies",
            headers=headers,
            json={"depth": "avancado", "tenant_id": tenant.id},
        )
        assert r_422.status_code == 422, r_422.text
        detail = r_422.json()["detail"]
        assert detail["missing_required"] == ["data_authorization"]
        assert len(detail["missing_labels"]) == 1

        # 2) Com data_authorization=True: grava consentimento no briefing e enfileira estudo (202)
        r_202 = client.post(
            "/api/prisma/studies",
            headers=headers,
            json={"depth": "avancado", "tenant_id": tenant.id, "data_authorization": True},
        )
        assert r_202.status_code == 202, r_202.text
        assert r_202.json()["status"] == "queued"

        db.expire_all()
        refreshed = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        assert refreshed is not None
        assert refreshed.raw_data["data_authorization"] == "sim"
        assert refreshed.raw_data["study_draft"]["fields"]["data_authorization"] == "sim"
    finally:
        db.close()
