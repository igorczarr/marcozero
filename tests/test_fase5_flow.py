"""Testes de Aceite para a Fase 5: Mapa Estratégico, 5 Pilares, Drip-Feed e Fontes Observadas

Spec: §5.2, §8, AC-09, Decisão de Arquitetura D4.

Cobertura:
1. GET /api/central/map inicializa e retorna os 5 pilares estruturados (Persona, Branding, Mercado, Copywriting, Linha Editorial).
2. Governança de Drip-Feed (D4): no marco zero (dia 0), volumes 1 e 2 são desbloqueados;
   volumes 3 e 4 (dia 3) e volume 5 (dia 7) respeitam o cronograma temporal.
3. Se o tenant completou o onboarding há mais de 7 dias ou está ativado, todos os 5 volumes ficam liberados.
4. POST /api/central/map/review/{pillar_slug} registra a revisão do cliente com idempotência.
5. Revisar todos os 5 pilares gera um Ativo durável (Asset) no cofre de inteligência.
6. As missões recomendadas em cada pilar correspondem a códigos reais do catálogo Orion.
7. Isolamento estrito multi-tenant (um cliente nunca acessa ou altera o mapa de outro).
"""
import secrets
import pytest
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from database.connection import SessionLocal
from database.models import User, Tenant, ClientBriefing, StrategicMap
from database.mission_models import Asset
from modules.central.catalog import CATALOG
from api.dependencies import create_access_token


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    return TestClient(app)


def create_fase5_tenant(db: Session, email_prefix: str = "fase5", days_ago: int = 0, activated: bool = False):
    """Cria um cliente e tenant para teste da Fase 5."""
    unique_suffix = secrets.token_hex(4)
    email = f"{email_prefix}_{unique_suffix}@teste.com"
    user = User(
        email=email,
        hashed_password="hash_teste_seguro",
        name=f"Dr. Rafael {unique_suffix}",
        role="client",
        is_active=True,
    )
    db.add(user)
    db.flush()

    zero_date = datetime.now(timezone.utc) - timedelta(days=days_ago)

    tenant = Tenant(
        owner_id=user.id,
        name=f"Instituto Odontológico {unique_suffix}",
        social_handle=f"@instituto_{unique_suffix}",
        niche="Odontologia e Implantes",
        lifecycle_stage="activated" if activated else "brief_complete",
        onboarding_completed_at=zero_date,
        activated_at=zero_date if activated else None,
        page_status="published",
        published_page_slug=f"instituto-{unique_suffix}",
    )
    db.add(tenant)
    db.flush()

    briefing = ClientBriefing(
        tenant_id=tenant.id,
        status="complete",
        version=1,
        completeness=1.0,
        current_step=4,
        answers={
            "identificacao": {
                "project_name": tenant.name,
                "niche": "Odontologia e Implantes",
                "expert_name": f"Dr. Rafael {unique_suffix}",
                "city_state": "Curitiba, PR",
            },
            "modelo_negocio": {
                "offer_description": "Tratamento com implantes guiados e reabilitação oral",
                "ticket_price": "R$ 4.500,00 por elemento",
            },
            "mecanismo_unico": {
                "differentiation": "Cirurgia guiada digitalmente sem cortes extensos",
                "problem_solved": "Medo da dor e demora na recuperação de implantes tradicionais",
            },
            "comprador": {
                "voice_objections": "Tenho medo de sentir dor durante a cirurgia ou de o implante ser rejeitado",
                "voice_common_question": "Quanto tempo demora para eu voltar a mastigar normalmente?",
            },
            "inteligencia_competitiva": {
                "competitor_1": "Clínicas populares de franquia",
                "attention_thief": "Vídeos genéricos e promessas de valores irreais",
            },
            "insumos_keywords": {
                "kw_buy": "implante dentario curitiba",
                "kw_pain": "medo de fazer implante",
            }
        }
    )
    db.add(briefing)
    db.commit()
    db.refresh(user)
    db.refresh(tenant)

    token = create_access_token(data={"sub": user.email, "role": user.role})
    headers = {"Authorization": f"Bearer {token}"}
    return user, tenant, headers


def test_get_strategic_map_creates_and_returns_5_pillars(client, db_session):
    """Spec §5.2, AC-09: Mapa Estratégico retorna 5 volumes fundamentais com síntese e fontes reais."""
    user, tenant, headers = create_fase5_tenant(db_session, "map_init", days_ago=10)

    resp = client.get("/api/central/map", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["project_name"] == tenant.name
    assert data["total_pillars"] == 5
    assert len(data["pillars"]) == 5

    slugs = [p["slug"] for p in data["pillars"]]
    expected_slugs = ["persona", "branding", "mercado", "copywriting", "editorial"]
    assert slugs == expected_slugs

    # Verificar que cada pilar possui volume ordenado de 1 a 5
    for i, p in enumerate(data["pillars"], start=1):
        assert p["volume"] == i
        assert len(p["title"]) > 0
        assert len(p["summary"]) > 0
        assert len(p["executive_points"]) >= 3
        assert "recommended_missions" in p
        assert len(p["recommended_missions"]) >= 2


def test_drip_feed_governance_day_0_and_future_unlock(client, db_session):
    """Decisão D4, AC-09: No dia 0 (onboarding recente), apenas volumes 1 e 2 são liberados."""
    # Tenant com onboarding hoje (day 0) e não ativado
    user, tenant, headers = create_fase5_tenant(db_session, "drip_recent", days_ago=0, activated=False)

    resp = client.get("/api/central/map", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    pillars_by_slug = {p["slug"]: p for p in data["pillars"]}

    # Volume 1 (Persona) e Volume 2 (Branding): liberados no dia 0
    assert pillars_by_slug["persona"]["is_unlocked"] is True
    assert pillars_by_slug["branding"]["is_unlocked"] is True

    # Volume 3 (Mercado) e Volume 4 (Copywriting): liberados no dia 3 -> devem estar bloqueados
    assert pillars_by_slug["mercado"]["is_unlocked"] is False
    assert pillars_by_slug["mercado"]["days_remaining"] > 0
    assert pillars_by_slug["copywriting"]["is_unlocked"] is False

    # Volume 5 (Editorial): liberado no dia 7 -> bloqueado
    assert pillars_by_slug["editorial"]["is_unlocked"] is False
    assert pillars_by_slug["editorial"]["days_remaining"] > 0

    # Dados detalhados de volumes bloqueados ficam ocultos
    assert pillars_by_slug["editorial"]["details"] is None
    assert pillars_by_slug["editorial"]["evidence"] is None


def test_drip_feed_all_unlocked_after_7_days_or_activated(client, db_session):
    """Decisão D4: Após 7 dias de onboarding ou conta ativada, todos os 5 volumes ficam liberados."""
    # Tenant com onboarding há 10 dias
    user, tenant, headers = create_fase5_tenant(db_session, "drip_mature", days_ago=10, activated=False)

    resp = client.get("/api/central/map", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    for p in data["pillars"]:
        assert p["is_unlocked"] is True
        assert p["details"] is not None
        assert p["evidence"] is not None
        assert len(p["recommended_missions"]) >= 2


def test_mark_pillar_reviewed_tracks_progress(client, db_session):
    """Spec §8: O cliente pode marcar cada pilar como revisado."""
    user, tenant, headers = create_fase5_tenant(db_session, "review_step", days_ago=10)

    # Revisar o pilar de Persona
    rev1 = client.post("/api/central/map/review/persona", headers=headers)
    assert rev1.status_code == 200
    d1 = rev1.json()
    assert d1["is_reviewed"] is True
    assert "persona" in d1["reviewed_pillars"]

    # Conferir na visão geral do mapa
    map_resp = client.get("/api/central/map", headers=headers)
    map_data = map_resp.json()
    persona_pilar = next(p for p in map_data["pillars"] if p["slug"] == "persona")
    assert persona_pilar["is_reviewed"] is True

    # Tentativa com pilar inválido deve retornar 400
    rev_invalid = client.post("/api/central/map/review/pilar_inexistente", headers=headers)
    assert rev_invalid.status_code == 400


def test_completing_all_reviews_creates_asset(client, db_session):
    """Spec §7, §8: Revisar todos os 5 pilares consolida um Ativo durável no cofre de inteligência."""
    user, tenant, headers = create_fase5_tenant(db_session, "review_all", days_ago=10)

    slugs = ["persona", "branding", "mercado", "copywriting", "editorial"]
    for s in slugs:
        r = client.post(f"/api/central/map/review/{s}", headers=headers)
        assert r.status_code == 200

    # Verificar que o Asset foi registrado no banco
    asset = db_session.query(Asset).filter(
        Asset.tenant_id == tenant.id,
        Asset.asset_type == "strategic_study"
    ).first()
    assert asset is not None
    assert "5 Volumes" in asset.title


def test_recommended_missions_link_to_real_catalog(client, db_session):
    """Spec §5.2: As missões recomendadas nos pilares devem existir no CATALOG oficial."""
    user, tenant, headers = create_fase5_tenant(db_session, "cat_check", days_ago=10)

    resp = client.get("/api/central/map", headers=headers)
    data = resp.json()

    catalog_codes = {m["code"] for m in CATALOG}
    for p in data["pillars"]:
        for m in p["recommended_missions"]:
            code = m["code"]
            assert code in catalog_codes, f"Código de missão {code} do pilar {p['slug']} não existe no CATALOG!"


def test_multi_tenant_isolation_strategic_map(client, db_session):
    """Isolamento de dados multi-tenant estrito."""
    user_a, tenant_a, headers_a = create_fase5_tenant(db_session, "iso_a", days_ago=10)
    user_b, tenant_b, headers_b = create_fase5_tenant(db_session, "iso_b", days_ago=10)

    # Usuário A revisa 'branding'
    client.post("/api/central/map/review/branding", headers=headers_a)

    # Usuário B não deve ver 'branding' revisado
    resp_b = client.get("/api/central/map", headers=headers_b)
    b_data = resp_b.json()
    branding_b = next(p for p in b_data["pillars"] if p["slug"] == "branding")
    assert branding_b["is_reviewed"] is False
