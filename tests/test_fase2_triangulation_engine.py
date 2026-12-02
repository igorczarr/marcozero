"""
MARCO ZERO - Suíte de Testes da Fase 2 (Motor de Triangulação, Swipe Indexer, STEPPS & Style Memory).

Valida ponta a ponta no nicho-piloto ('Marketing & Gestão'):
1. Indexação dos 526+ blueprints do Swipe File com inferência de Cialdini e Schwartz.
2. Avaliador STEPPS (Jonah Berger) e detector anti-AI-slop.
3. Style Memory capturando Delta de Edição (rascunho IA -> texto final do cliente).
4. Motor de Triangulação gerando Reels, Carrossel, Linha Editorial (60/40) e Plano Semanal
   a partir de Persona VoC real + Radar Vivo verificado + Swipe File com Raio-X completo.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.marco_zero_models import PrismaEvidence, ScoutItemHistory
from database.models import PersonaStudy, Tenant, User
from modules.triangulation import (
    StyleMemoryStore,
    SwipeBlueprintIndexer,
    TriangulationEngine,
    evaluate_stepps_and_slop,
)


@pytest.fixture
def db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def pilot_tenant_with_evidence(db_session: Session):
    """Cria tenant efêmero no nicho-piloto 'Marketing & Gestão' com VoC real + Radar verificado."""
    tag = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc)

    user = User(
        email=f"fase2_pilot_{tag}@marcozero.test",
        hashed_password="hashed_test_password",
        role="client",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Piloto Marketing & Gestão {tag}",
        social_handle=f"@piloto_f2_{tag}",
        niche="Marketing & Gestão",
        falsa_crenca="achar que postar dicas soltas todo dia gera clientes de alto valor",
        maior_medo="trabalhar horas criando conteúdo e continuar sem leads no WhatsApp",
        transformacao_desejada="transformar seguidores em fãs e clientes previsíveis",
    )
    db_session.add(tenant)
    db_session.flush()

    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name=f"Estudo Piloto {tag}",
        platforms_config={"youtube": True, "amazon": True, "reddit": True},
        audience_keywords=["marketing e gestão"],
        status="complete",
    )
    db_session.add(study)
    db_session.flush()

    ev = PrismaEvidence(
        tenant_id=tenant.id,
        study_id=study.id,
        code=f"EV-{tag}",
        territory="objeções_de_compra",
        platform="YouTube BR",
        source_url="https://www.youtube.com/watch?v=test_pilot",
        source_title="Comentário real de empreendedor sobre conteúdo",
        excerpt="Posto quase todo dia usando IA, ganho curtida de colegas, mas ninguém chama no WhatsApp para contratar.",
        confidence="alta",
        content_hash=f"sha_{tag}",
        weight=95.0,
    )
    db_session.add(ev)

    scout = ScoutItemHistory(
        tenant_id=tenant.id,
        external_id=f"radar_f2_{tag}",
        pillar="autoridade",
        title="Europe PMC: Estudo analisa impacto de credibilidade autoral na intenção de compra digital",
        summary="Evidência revisada por pares sobre vínculo parassocial e confiança.",
        source="Europe PMC",
        source_url="https://europepmc.org/article/MED/99887766",
        format="Carrossel Analítico",
        hook="Por que autenticidade verificável supera estética artificial.",
        why_it_works="Conecta diretamente ao posicionamento de Marketing & Gestão.",
        analytics={"fit": 92, "items": []},
        cycle_number=1,
        cycle_day=1,
        captured_date=now.date(),
        captured_at=now,
    )
    db_session.add(scout)
    db_session.commit()
    db_session.refresh(tenant)

    yield tenant

    # Limpeza determinística
    db_session.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(ScoutItemHistory).filter(ScoutItemHistory.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.id == tenant.id).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == user.id).delete(synchronize_session=False)
    db_session.commit()


def test_swipe_indexer_loads_catalog_and_maps_cialdini_schwartz():
    indexer = SwipeBlueprintIndexer()
    all_items = indexer.load_all()
    assert len(all_items) >= 500, "Deve indexar os 526+ itens reais do Swipe File."

    wsj = indexer.get_by_id("elite-wsj-two-men")
    assert wsj is not None
    assert "Dois Homens" in wsj["title"]
    assert wsj["cialdini_lever"] != ""
    assert "Nível" in wsj["schwartz_stage"]

    ranked = indexer.select_best(
        niche="Marketing & Gestão",
        topic="como converter seguidores em clientes de consultoria",
        objective="gerar_conversas",
        k=3,
    )
    assert len(ranked) == 3
    assert all("cialdini_lever" in it and "schwartz_stage" in it for it in ranked)


def test_stepps_evaluator_penalizes_ai_slop_and_rewards_autoral_structure():
    slop_eval = evaluate_stepps_and_slop(
        hook="No mundo atual, você já parou para pensar em como mergulhar fundo?",
        body="Na era digital de hoje, revolucione sua jornada e descubra os segredos para elevar seu nível. Em suma, tudo muda.",
        cta="Curta.",
        has_persona_evidence=False,
        has_radar_signal=False,
    )
    assert len(slop_eval["ai_slop_flags"]) >= 3
    assert slop_eval["passed_quality_gate"] is False
    assert slop_eval["score"] < 70

    good_eval = evaluate_stepps_and_slop(
        hook="Por que dois especialistas igualmente competentes têm agendas completamente opostas?",
        body=(
            "1. O erro caro: repetir dicas soltas enquanto o cliente compara você por preço.\n"
            "2. O mito destruído: o estudo revisado com DOI prova que confiança nasce de clareza de método.\n"
            "3. Passo prático no dia a dia da reunião comercial e no WhatsApp.\n"
            "[SEU TOQUE AUTORAL]: conte 1 caso real de cliente desta semana que decidiu fechar após o diagnóstico."
        ),
        cta="Salve este guia e comente METODO no post para receber o roteiro direto no Direct.",
        has_persona_evidence=True,
        has_radar_signal=True,
    )
    assert good_eval["ai_slop_flags"] == []
    assert good_eval["has_author_slot"] is True
    assert good_eval["passed_quality_gate"] is True
    assert good_eval["score"] >= 80


def test_style_memory_captures_edit_delta_and_learns_voice(tmp_path: Path):
    store = StyleMemoryStore(memory_dir=str(tmp_path))
    profile0 = store.get_profile(9999)
    assert profile0["learned_edits_count"] == 0

    ai_draft = "Utilize estratégias inovadoras de engajamento corporativo para alavancar sua presença."
    client_final = "Use diagnóstico direto e bastidor honesto para atrair clientes decididos no WhatsApp."
    profile1 = store.record_edit_delta(
        tenant_id=9999,
        piece_id=42,
        format_type="reels",
        ai_draft=ai_draft,
        client_final=client_final,
        hook_final="Diagnóstico direto vence engajamento vazio",
    )

    assert profile1["learned_edits_count"] == 1
    assert "diagnostico" in profile1["preferred_terms"] or "bastidor" in profile1["preferred_terms"]
    assert "inovadoras" in profile1["avoided_terms"] or "corporativo" in profile1["avoided_terms"]
    assert len(profile1["recent_approved_examples"]) == 1


@pytest.mark.parametrize(
    "fmt",
    ["reels", "carrossel", "linha_editorial", "plano_conteudo"],
)
def test_triangulation_engine_end_to_end_all_formats_on_pilot_niche(
    db_session: Session,
    pilot_tenant_with_evidence: Tenant,
    tmp_path: Path,
    fmt: str,
):
    store = StyleMemoryStore(memory_dir=str(tmp_path))
    engine = TriangulationEngine(style_memory=store)

    res = engine.generate(
        db=db_session,
        tenant=pilot_tenant_with_evidence,
        format_type=fmt,
        objective="gerar_conversas",
        pillar="Autoridade Técnica",
        topic="Converter seguidores em clientes sem virar produtor de conteúdo",
        reference_id="elite-wsj-two-men",
        use_llm=False,
    )

    assert res["format"] == fmt
    assert "[SEU TOQUE AUTORAL]" in res["body"]

    xray = res["xray"]
    assert xray["persona_evidence"]["verified"] is True
    assert len(xray["persona_evidence"]["quotes"]) >= 1
    assert xray["radar_signal"]["verified"] is True
    assert xray["radar_signal"]["url"].startswith("https://europepmc.org/")
    assert xray["swipe_blueprint"]["id"] == "elite-wsj-two-men"
    assert xray["swipe_blueprint"]["cialdini_lever"] != ""
    assert xray["execution_guide"]["conversion_cta_keyword"] != ""
    assert xray["execution_guide"]["dm_opening_script"] != ""
    assert xray["stepps"]["ai_slop_flags"] == []
    assert xray["stepps"]["score"] >= 80
