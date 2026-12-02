"""
MARCO ZERO - Suíte de Testes da Fase 3 (Conversão Pragmática, Cofre LGPD, Fãs Verdadeiros & Relatório Assinatura).

Valida:
1. Cofre de Prova Social: bloqueio LGPD de provas 'pendente' e injeção automática de provas autorizadas na Triangulação.
2. Calculadora de Fãs Verdadeiros (Kevin Kelly / Li Jin): matemática exata e meta semanal.
3. Kit de Conversão Palavra-Mágica: link wa.me codificado, UTM rastreável e fluxo DM em 3 passos.
4. Loop de Atribuição: registro de retorno por peça -> Ranking do Swipe File + Mix 60/40 + Relatório Semanal WhatsApp.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.marco_zero_models import ContentAsset
from database.models import SelfReportedMetric, Tenant, User
from modules.conversion import (
    OutcomeStore,
    ProofVaultStore,
    build_conversion_kit,
    build_weekly_signature_report,
    compute_swipe_leaderboard,
    compute_true_fans_plan,
    record_piece_outcome,
)
from modules.triangulation import StyleMemoryStore, TriangulationEngine


@pytest.fixture
def db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def pilot_tenant_f3(db_session: Session):
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"fase3_pilot_{tag}@marcozero.test",
        hashed_password="hashed_test_password",
        role="client",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Piloto Fase 3 {tag}",
        social_handle=f"@piloto_f3_{tag}",
        niche="Marketing & Gestão",
        maior_medo="já tentei agência e social media antes e não deu retorno",
        falsa_crenca="achar que postar sem método traz cliente qualificado",
        transformacao_desejada="gerar clientes previsíveis via Instagram e WhatsApp",
    )
    db_session.add(tenant)
    db_session.commit()
    db_session.refresh(tenant)

    yield tenant

    db_session.query(SelfReportedMetric).filter(SelfReportedMetric.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(ContentAsset).filter(ContentAsset.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.id == tenant.id).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == user.id).delete(synchronize_session=False)
    db_session.commit()


def test_proof_vault_lgpd_blocks_pending_and_injects_authorized_into_triangulation(
    db_session: Session,
    pilot_tenant_f3: Tenant,
    tmp_path: Path,
):
    vault = ProofVaultStore(vault_dir=str(tmp_path / "vault"))
    style = StyleMemoryStore(memory_dir=str(tmp_path / "style"))

    # Prova pendente de consentimento LGPD -> NUNCA pode ser injetada
    vault.add_proof(
        tenant_id=pilot_tenant_f3.id,
        title="Depoimento sem autorização",
        quote="Nunca publique isto sem termo assinado.",
        objection_tag="ja_tentei_antes",
        lgpd_consent="pendente",
    )
    assert vault.match_proof_for_context(pilot_tenant_f3.id, "já tentei agência antes") is None

    # Prova anonimizada LGPD -> deve casar e ser injetada automaticamente na Triangulação
    authorized = vault.add_proof(
        tenant_id=pilot_tenant_f3.id,
        title="Consultoria trocou agência por processo autoral",
        quote="Em 30 dias aplicando os roteiros com nossa voz, fechamos 2 contratos direto do Direct.",
        objection_tag="ja_tentei_antes",
        client_context="Consultoria B2B · BA",
        result_metric="2 contratos via Direct",
        lgpd_consent="anonimizado",
    )

    engine = TriangulationEngine(style_memory=style, proof_vault=vault)
    res = engine.generate(
        db=db_session,
        tenant=pilot_tenant_f3,
        format_type="reels",
        objective="quebrar_objecao",
        topic="Por que já tentei agência antes e não funcionou",
        reference_id="elite-wsj-two-men",
        use_llm=False,
    )

    assert res["xray"]["social_proof_injected"] is not None
    assert res["xray"]["social_proof_injected"]["id"] == authorized["id"]
    assert "fechamos 2 contratos direto do Direct" in res["body"]
    assert "Nunca publique isto" not in res["body"]

    # Verifica incremento do contador de uso
    reloaded = [p for p in vault.list_proofs(pilot_tenant_f3.id) if p["id"] == authorized["id"]][0]
    assert reloaded["usage_count"] == 1


def test_true_fans_calculator_math_and_operational_targets():
    plan = compute_true_fans_plan(
        monthly_revenue_goal=30000.0,
        average_ticket=2500.0,
        purchases_per_year=2.0,
        current_active_fans=12,
        dm_to_client_rate=0.15,
    )
    assert plan["annual_revenue_goal"] == 360000.0
    assert plan["annual_ltv_per_fan"] == 5000.0
    assert plan["true_fans_needed"] == 72
    assert plan["gap_to_goal"] == 60
    assert plan["coverage_percent"] == 16.7
    assert plan["monthly_plan"]["new_fans_target"] == 5
    assert plan["monthly_plan"]["dm_conversations_per_week"] >= 1


def test_conversion_dm_kit_generates_wa_link_utm_and_3_step_script():
    kit = build_conversion_kit(
        brand_name="Marco Zero Piloto",
        offer_name="Diagnóstico de Posicionamento",
        keyword="metodo!",
        whatsapp_number="(75) 99999-8888",
        destination_url="https://marcozero.app/p/piloto",
        objection_hint="falta de tempo",
    )
    assert kit["keyword"] == "METODO"
    assert kit["whatsapp_link"].startswith("https://wa.me/5575999998888?text=")
    assert "utm_source=instagram&utm_medium=dm_keyword" in kit["tracked_destination_url"]
    assert len(kit["messages"]) == 3
    assert "METODO" in kit["messages"][0]["text"]


def test_outcome_attribution_swipe_leaderboard_mix_and_weekly_signature_report(
    db_session: Session,
    pilot_tenant_f3: Tenant,
    tmp_path: Path,
):
    outcomes = OutcomeStore(outcomes_dir=str(tmp_path / "outcomes"))
    vault = ProofVaultStore(vault_dir=str(tmp_path / "vault"))
    style = StyleMemoryStore(memory_dir=str(tmp_path / "style"))

    vault.add_proof(
        tenant_id=pilot_tenant_f3.id,
        title="Caso validado",
        quote="A clareza do processo reduziu nosso tempo de produção pela metade.",
        objection_tag="tempo",
        lgpd_consent="autorizado_escrito",
    )

    engine = TriangulationEngine(style_memory=style, proof_vault=vault)
    gen_act = engine.generate(
        db=db_session,
        tenant=pilot_tenant_f3,
        format_type="carrossel",
        objective="gerar_conversas",
        topic="Oferta e diagnóstico comercial",
        reference_id="elite-wsj-two-men",
        use_llm=False,
    )
    piece_act = ContentAsset(
        tenant_id=pilot_tenant_f3.id,
        title=gen_act["title"],
        channel="instagram",
        format="carrossel",
        status="published",
        concept="Ativação · Oferta",
        angle=gen_act["angle"],
        hook=gen_act["hook"],
        body=gen_act["body"],
        cta=gen_act["cta"],
        sources_cited=gen_act["sources_cited"],
    )
    piece_brand = ContentAsset(
        tenant_id=pilot_tenant_f3.id,
        title="Tese de Autoridade em Marketing & Gestão",
        channel="instagram",
        format="reels",
        status="approved",
        concept="Tese e Bastidor de Marca",
        angle="Autoridade técnica",
        hook="Por que consistência vence improviso.",
        body="Bastidor editorial...",
        cta="Salve para consultar depois.",
        sources_cited=[],
    )
    db_session.add_all([piece_act, piece_brand])
    db_session.commit()
    db_session.refresh(piece_act)

    record_piece_outcome(
        db=db_session,
        tenant_id=pilot_tenant_f3.id,
        piece_id=piece_act.id,
        dm_conversations=5,
        leads=2,
        sales=1,
        revenue_brl=2500.0,
        saves=34,
        shares=12,
        notes="Cliente fechou após comentar ROTEIRO",
        outcome_store=outcomes,
    )

    lb = compute_swipe_leaderboard(db_session, pilot_tenant_f3.id, outcome_store=outcomes)
    assert lb["total_outcomes_recorded"] == 1
    assert len(lb["leaderboard"]) >= 1
    top = lb["leaderboard"][0]
    assert top["swipe_id"] == "elite-wsj-two-men"
    assert top["sales"] == 1
    assert top["leads"] == 2
    assert top["dm_conversations"] == 5
    assert top["revenue_brl"] == 2500.0
    assert lb["editorial_mix_30d"]["total_pieces"] == 2
    assert lb["editorial_mix_30d"]["brand_pct"] == 50.0
    assert lb["editorial_mix_30d"]["activation_pct"] == 50.0

    rep = build_weekly_signature_report(
        db=db_session,
        tenant=pilot_tenant_f3,
        days=7,
        proof_vault=vault,
        outcome_store=outcomes,
        style_memory=style,
    )
    assert rep["metrics"]["pieces_created"] == 2
    assert rep["metrics"]["dm_conversations_reported"] == 5
    assert rep["metrics"]["sales_reported"] == 1
    assert rep["metrics"]["revenue_reported_brl"] == 2500.0
    assert rep["metrics"]["publishable_proofs_count"] == 1
    assert "RELATÓRIO SEMANAL MARCO ZERO" in rep["whatsapp_share_text"]
    assert "O Conto dos Dois Homens" in rep["whatsapp_share_text"]
