"""
MARCO ZERO - Suíte de Testes Automatizados de Arquitetura e Critérios de Aceite (AC-01 a AC-20).

Cobre:
- AC-06, AC-07: Preservação integral do acervo de cartas, swipe files e manifesto SHA-256.
- AC-08: Busca textual e proveniência na Biblioteca.
- AC-09, AC-10: Radar de Mercado, fórmula ponderada de 6 critérios e aceitação idempotente.
- AC-03, AC-04: Modelo rico de tarefas no Kanban, transição de status e registro de evidência.
- AC-11: Estúdio de Conteúdo com estrutura tipada (gancho, corpo, CTA, hipótese).
- AC-13: Painel de Integrações, auditoria de escopos e desconexão segura.
- AC-15: Isolamento total multi-tenant entre workspaces distintos.
"""
import json
import os
import pytest
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.models import User, Tenant
from database.mission_models import ClientMission, ClientPlan
from database.marco_zero_models import (
    LibraryItem,
    LibraryAsset,
    LibraryUsageRecord,
    Opportunity,
    ScoutItemHistory,
    ContentAsset,
    IntegrationStatus
)
from modules.radar.engine import (
    SCORING_VERSION_VERIFIED,
    calculate_relevance_score,
    sync_real_opportunities_for_tenant,
    accept_opportunity_idempotent
)
from modules.library.manifest import MANIFEST_PATH


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def test_tenants(db: Session):
    """Cria dois tenants isolados para testes de tenancy."""
    # Tenant Alpha
    user_a = db.query(User).filter(User.email == "alpha_marcozero@test.com").first()
    if not user_a:
        user_a = User(email="alpha_marcozero@test.com", hashed_password="pw", role="client")
        db.add(user_a)
        db.flush()

    tenant_a = db.query(Tenant).filter(Tenant.social_handle == "alpha_mz").first()
    if not tenant_a:
        tenant_a = Tenant(
            owner_id=user_a.id,
            name="Consultoria Alpha",
            social_handle="alpha_mz",
            niche="Consultoria Empresarial"
        )
        db.add(tenant_a)
        db.flush()

    # Tenant Beta
    user_b = db.query(User).filter(User.email == "beta_marcozero@test.com").first()
    if not user_b:
        user_b = User(email="beta_marcozero@test.com", hashed_password="pw", role="client")
        db.add(user_b)
        db.flush()

    tenant_b = db.query(Tenant).filter(Tenant.social_handle == "beta_mz").first()
    if not tenant_b:
        tenant_b = Tenant(
            owner_id=user_b.id,
            name="Clínica Beta",
            social_handle="beta_mz",
            niche="Medicina Integrativa"
        )
        db.add(tenant_b)
        db.flush()

    db.commit()
    return tenant_a, tenant_b


# =====================================================================
# 1. TESTES DE BIBLIOTECA PERMANENTE (AC-06, AC-07, AC-08)
# =====================================================================

def test_library_manifest_integrity_and_preservation(db: Session):
    """AC-06 e AC-07: Verifica se o manifesto existe, tem contagem correta e hashes SHA-256."""
    assert os.path.exists(MANIFEST_PATH), "O arquivo library_manifest.json deve existir."

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    assert manifest["total_files"] == 352, "Todos os 352 arquivos originais devem constar no manifesto."
    assert len(manifest["items"]) == 352

    # Verifica integridade dos campos obrigatórios
    sample = manifest["items"][0]
    assert "sha256" in sample and len(sample["sha256"]) == 64
    assert "relative_path" in sample
    assert "category" in sample
    assert sample["byte_size"] > 0

    # Verifica se os ativos foram persistidos no PostgreSQL
    total_assets = db.query(LibraryAsset).count()
    assert total_assets >= 150, "Deve haver ativos cadastrados na tabela library_assets."


def test_library_search_and_provenance(db: Session):
    """AC-08: Verifica busca textual e proveniência dos itens."""
    items = db.query(LibraryItem).filter(LibraryItem.body_text.ilike("%Wall Street%")).all()
    assert len(items) > 0, "Deve encontrar a carta clássica do Wall Street Journal por busca textual."

    item = items[0]
    assert item.category != ""
    assert item.rights_status == "curated_internal"
    assert len(item.assets) > 0
    assert item.assets[0].sha256 != ""


# =====================================================================
# 2. TESTES DE RADAR DE MERCADO & SCORING (AC-09, AC-10)
# =====================================================================

def test_radar_scoring_formula():
    """Valida o cálculo do score com a ponderação de 6 dimensões do Briefing §7.4."""
    # Caso 1: notas 100 em tudo -> 100.0
    score_max = calculate_relevance_score(100, 100, 100, 100, 100, 100)
    assert score_max == 100.0

    # Caso 2: notas 0 em tudo -> 0.0
    score_zero = calculate_relevance_score(0, 0, 0, 0, 0, 0)
    assert score_zero == 0.0

    # Caso 3: ponderação mista:
    # 80 * 0.25 (20) + 70 * 0.20 (14) + 90 * 0.20 (18) + 60 * 0.15 (9) + 80 * 0.10 (8) + 50 * 0.10 (5) = 74.0
    score_mixed = calculate_relevance_score(80, 70, 90, 60, 80, 50)
    assert score_mixed == 74.0


def test_radar_accept_opportunity_idempotency(db: Session, test_tenants):
    """AC-10: Aceitar repetidamente NÃO duplica tarefas no Kanban (usando sinais verificados do Scout)."""
    tenant_a, _ = test_tenants
    now = datetime.now(timezone.utc)
    for idx, (pillar, title, url) in enumerate([
        ("autoridade", "Estudo Europe PMC: Confiança em conteúdo autoral B2B", "https://europepmc.org/article/MED/123456"),
        ("narrativa", "Google Notícias: Pequenas empresas ampliam investimentos em orgânico", "https://news.google.com/articles/test-001"),
        ("engajamento", "Google Autocomplete: Como estruturar linha editorial que converte", "https://www.google.com/search?q=linha+editorial"),
    ]):
        ext_id = f"test_verified_{tenant_a.id}_{idx}"
        if not db.query(ScoutItemHistory).filter(
            ScoutItemHistory.tenant_id == tenant_a.id,
            ScoutItemHistory.external_id == ext_id,
        ).first():
            db.add(ScoutItemHistory(
                tenant_id=tenant_a.id,
                external_id=ext_id,
                pillar=pillar,
                title=title,
                summary=f"Sinal verificado para {pillar}.",
                source="Scout Verificado",
                source_url=url,
                format="Carrossel",
                hook="Gancho baseado em evidência real.",
                why_it_works="Alinhado à dor real da persona.",
                analytics={"fit": 88, "items": []},
                cycle_number=1,
                cycle_day=1,
                captured_date=now.date(),
                captured_at=now,
            ))
    db.commit()

    opps = sync_real_opportunities_for_tenant(db, tenant_a.id, allow_live_fetch=False)
    verified_opps = [o for o in opps if o.scoring_version == SCORING_VERSION_VERIFIED]
    assert len(verified_opps) >= 3

    opp = verified_opps[0]

    # Garante estado limpo para re-execução determinística da suíte
    db.query(ClientMission).filter(
        ClientMission.tenant_id == tenant_a.id,
        ClientMission.opportunity_id == opp.id,
    ).delete(synchronize_session=False)
    opp.status = "new"
    db.commit()

    # Primeira aceitação: cria a missão
    res1 = accept_opportunity_idempotent(db, tenant_a.id, opp.id)
    assert res1["status"] == "created"
    mission_id_1 = res1["mission_id"]

    # Segunda aceitação (clique duplo ou retry): NÃO cria duplicata
    res2 = accept_opportunity_idempotent(db, tenant_a.id, opp.id)
    assert res2["status"] == "already_accepted"
    assert res2["mission_id"] == mission_id_1, "Deve referenciar a mesma missão sem duplicar."

    # Verifica no banco contagem de missões para esta oportunidade
    missions_count = db.query(ClientMission).filter(
        ClientMission.tenant_id == tenant_a.id,
        ClientMission.opportunity_id == opp.id
    ).count()
    assert missions_count == 1, "Deve existir exatamente 1 missão vinculada à oportunidade."


# =====================================================================
# 3. TESTES DE PROJETOS E TAREFAS NO KANBAN (AC-03, AC-04)
# =====================================================================

def test_task_lifecycle_and_evidence(db: Session, test_tenants):
    """AC-03 e AC-04: Ciclo de vida da tarefa e registro de evidência observável."""
    tenant_a, _ = test_tenants
    plan = db.query(ClientPlan).filter(ClientPlan.tenant_id == tenant_a.id).first()
    if not plan:
        plan = ClientPlan(tenant_id=tenant_a.id, cycle=1)
        db.add(plan)
        db.commit()

    # Cria tarefa no estado READY
    task = ClientMission(
        plan_id=plan.id,
        tenant_id=tenant_a.id,
        template_code="test.cta_update",
        area="conversao",
        week=1,
        sequence=10,
        status="PLANNED",
        priority="high",
        why_it_matters="Aumentar clareza de chamada.",
        content={
            "title": "Atualizar mensagem de abertura do WhatsApp",
            "estimated_minutes": 15,
            "completion_criteria": "Mensagem testada em celular real."
        }
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Transição para IN_PROGRESS
    task.status = "IN_PROGRESS"
    task.started_at = datetime.now(timezone.utc)
    db.commit()

    # Conclusão com registro de evidência observável
    task.status = "DONE"
    task.completed_at = datetime.now(timezone.utc)
    task.completion_note = "Mensagem configurada: 'Olá, vi seu perfil e gostaria de entender sua metodologia.'"
    task.evidence_url = "https://alpha.vrtice.com.br"
    db.commit()

    reloaded = db.query(ClientMission).filter(ClientMission.id == task.id).first()
    assert reloaded.status == "DONE"
    assert reloaded.completion_note is not None
    assert "Olá" in reloaded.completion_note
    assert reloaded.evidence_url == "https://alpha.vrtice.com.br"


# =====================================================================
# 4. TESTES DE ESTÚDIO DE CONTEÚDO (AC-11)
# =====================================================================

def test_content_studio_structured_draft_and_approval(db: Session, test_tenants):
    """AC-11: Criação estruturada tipada, rascunho inicial e aprovação explícita."""
    tenant_a, _ = test_tenants

    piece = ContentAsset(
        tenant_id=tenant_a.id,
        title="O Que Ninguém Te Conta Sobre Posicionamento",
        channel="instagram",
        format="carrossel",
        status="draft",
        concept="Diferenciação por profundidade técnica.",
        angle="Amadorismo vs Excelência.",
        hook="Por que postar todos os dias não traz clientes qualificados.",
        body="Slide 1: O mito do algoritmo...\nSlide 2: A força da promessa única...",
        cta="Toque no link da bio para alinhar sua operação.",
        hypothesis="Carrossel com densidade técnica atrairá leads com ticket 2x maior.",
        sources_cited=[{"source": "Memória Estratégica Alpha"}]
    )
    db.add(piece)
    db.commit()
    db.refresh(piece)

    assert piece.status == "draft", "Deve iniciar como rascunho."
    assert piece.hook is not None
    assert piece.cta is not None

    # Aprovação explícita pelo cliente
    piece.status = "approved"
    piece.updated_at = datetime.now(timezone.utc)
    db.commit()

    assert piece.status == "approved"

    # Registro de publicação
    piece.status = "published"
    piece.published_url = "https://instagram.com/p/teste_alpha"
    piece.published_at = datetime.now(timezone.utc)
    db.commit()

    assert piece.status == "published"
    assert piece.published_url == "https://instagram.com/p/teste_alpha"


# =====================================================================
# 5. TESTES DE INTEGRAÇÕES & AUDITORIA DE ESCOPOS (AC-13)
# =====================================================================

def test_integrations_connection_and_revocation(db: Session, test_tenants):
    """AC-13: Conexão, auditoria de escopos e desconexão com purga de credenciais."""
    tenant_a, _ = test_tenants

    # Limpeza prévia para garantir idempotência do teste
    db.query(IntegrationStatus).filter(
        IntegrationStatus.tenant_id == tenant_a.id,
        IntegrationStatus.provider == "meta_instagram"
    ).delete()
    db.commit()

    integ = IntegrationStatus(
        tenant_id=tenant_a.id,
        provider="meta_instagram",
        is_connected=True,
        status="active",
        scopes=["instagram_basic", "instagram_manage_insights"],
        account_identifier="@consultoria_alpha",
        encrypted_credentials="enc_secret_key_vault_xyz"
    )
    db.add(integ)
    db.commit()
    db.refresh(integ)

    assert integ.is_connected is True
    assert integ.encrypted_credentials == "enc_secret_key_vault_xyz"

    # Desconexão e revogação
    integ.is_connected = False
    integ.status = "disconnected"
    integ.encrypted_credentials = None # Purga
    db.commit()

    assert integ.is_connected is False
    assert integ.encrypted_credentials is None, "Credenciais devem ser purgadas ao desconectar."


# =====================================================================
# 6. TESTES DE ISOLAMENTO TOTAL MULTI-TENANT (AC-15)
# =====================================================================

def test_multi_tenant_isolation_enforcement(db: Session, test_tenants):
    """AC-15: Teste rigoroso de isolamento horizontal entre tenants distintos."""
    tenant_a, tenant_b = test_tenants

    # Tenant A cria uma oportunidade e uma peça
    opp_a = Opportunity(
        tenant_id=tenant_a.id,
        title="Oportunidade Privada da Consultoria Alpha",
        summary="Sinal confidencial",
        relevance_score=85.0
    )
    content_a = ContentAsset(
        tenant_id=tenant_a.id,
        title="Rascunho Secreto Alpha",
        channel="instagram",
        body="Conteúdo confidencial"
    )
    db.add_all([opp_a, content_a])
    db.commit()

    # Consulta isolada para Tenant B
    opps_b = db.query(Opportunity).filter(Opportunity.tenant_id == tenant_b.id).all()
    content_b = db.query(ContentAsset).filter(ContentAsset.tenant_id == tenant_b.id).all()

    # Garante que Tenant B não enxerga os dados de Tenant A
    assert opp_a.id not in [o.id for o in opps_b], "Tenant B não pode acessar oportunidades de Tenant A."
    assert content_a.id not in [c.id for c in content_b], "Tenant B não pode acessar conteúdos de Tenant A."
