"""
MARCO ZERO - Suíte de Testes da Fase 4 (Planos v2.1, Modo Partner White-Label, PMF Sean Ellis & Benchmarks LGPD).

Valida:
1. Catálogo canônico de planos (Pro R$ 247, Studio R$ 597, Partner R$ 1.497) + matriz de acesso + limites de workspaces.
2. Cota multi-workspace no Modo Partner e Exportação White-Label 100% limpa (zero menção à plataforma).
3. Survey PMF Sean Ellis (cálculo de %, marco >= 40% e breakdown por nicho).
4. Benchmarks Anonimizados por Nicho (LGPD: zero vazamento de nome/handle/PII).
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.marco_zero_models import ContentAsset
from database.models import Tenant, User
from modules.billing.access import TIER_FEATURES
from modules.billing.plans import DUNNING_POLICY, PLANS_CATALOG, get_workspace_limit
from modules.conversion.attribution_loop import OutcomeStore, record_piece_outcome
from modules.conversion.proof_vault import ProofVaultStore
from modules.scale import (
    PMFSurveyStore,
    compute_niche_benchmarks,
    create_partner_client_workspace,
    export_white_label_dossier_markdown,
    list_partner_workspaces,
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
def partner_user(db_session: Session):
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"partner_f4_{tag}@marcozero.test",
        hashed_password="hashed_test_password",
        role="client",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    yield user

    tenants = db_session.query(Tenant).filter(Tenant.owner_id == user.id).all()
    for t in tenants:
        db_session.query(ContentAsset).filter(ContentAsset.tenant_id == t.id).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.owner_id == user.id).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == user.id).delete(synchronize_session=False)
    db_session.commit()


def test_commercial_plans_catalog_and_tier_workspace_limits():
    ids = [p["id"] for p in PLANS_CATALOG]
    assert ids == ["pro", "growth", "partner", "consultoria_avulsa"]

    by_id = {p["id"]: p for p in PLANS_CATALOG}
    assert by_id["pro"]["monthly_brl"] == 49.0
    assert by_id["pro"]["annual_total_brl"] == 490.0
    assert by_id["growth"]["monthly_brl"] == 147.0
    assert by_id["growth"]["annual_total_brl"] == 1470.0
    assert by_id["consultoria_avulsa"]["annual_total_brl"] == 1000.0
    assert by_id["consultoria_avulsa"]["annual_only"] is True
    assert by_id["partner"]["monthly_brl"] == 297.0
    assert by_id["partner"]["annual_total_brl"] == 2970.0
    assert by_id["partner"]["white_label"] is True
    assert "PIX_RECORRENTE" in by_id["pro"]["payment_methods"]
    assert DUNNING_POLICY["pix_recorrente_enabled"] is True

    assert get_workspace_limit("pro") == 1
    assert get_workspace_limit("growth") == 2
    assert get_workspace_limit("studio") == 3
    assert get_workspace_limit("partner") == 15
    assert "white_label_export" in TIER_FEATURES["partner"]
    assert "white_label_export" not in TIER_FEATURES["pro"]


def test_partner_workspace_quota_and_clean_white_label_export(
    db_session: Session,
    partner_user: User,
    tmp_path: Path,
):
    # 1. Plano 'pro' permite 1 workspace e bloqueia o 2º
    t1 = create_partner_client_workspace(
        db=db_session,
        user=partner_user,
        tier="pro",
        client_name="Clínica Modelo Alfa",
        niche="Marketing & Gestão",
        social_handle="@clinica_alfa_f4",
        main_pain="falta de previsibilidade na agenda",
    )
    assert t1.id is not None

    with pytest.raises(ValueError, match="Limite de 1 workspace"):
        create_partner_client_workspace(
            db=db_session,
            user=partner_user,
            tier="pro",
            client_name="Segundo Cliente Bloqueado",
            niche="Marketing & Gestão",
        )

    # 2. Plano 'partner' permite criar novos clientes na carteira
    t2 = create_partner_client_workspace(
        db=db_session,
        user=partner_user,
        tier="partner",
        client_name="Escritório Modelo Beta",
        niche="Marketing & Gestão",
        social_handle="@beta_f4",
    )
    listing = list_partner_workspaces(db_session, partner_user, tier="partner")
    assert listing["workspaces_used"] == 2
    assert listing["workspace_limit"] == 15
    assert listing["can_create_more"] is True

    # 3. Exportação White-Label oculta 100% da marca da plataforma
    pv = ProofVaultStore(vault_dir=str(tmp_path / "vault"))
    sm = StyleMemoryStore(memory_dir=str(tmp_path / "style"))
    export = export_white_label_dossier_markdown(
        db=db_session,
        tenant=t2,
        agency_name="Ápice Advisory",
        agency_tagline="Estratégia & Demanda Qualificada",
        hide_platform_branding=True,
        proof_vault=pv,
        style_memory=sm,
    )
    md = export["markdown"]
    assert export["white_label_clean"] is True
    assert "Ápice Advisory" in md
    assert "Escritório Modelo Beta" in md
    for forbidden in ("Marco Zero", "MARCO ZERO", "Vrtice", "Orion"):
        assert forbidden not in md


def test_pmf_sean_ellis_survey_scoring_and_niche_breakdown(tmp_path: Path):
    store = PMFSurveyStore(file_path=str(tmp_path / "pmf.json"))
    samples = [
        (1, 10, "Marketing & Gestão", "very_disappointed"),
        (2, 11, "Marketing & Gestão", "very_disappointed"),
        (3, 12, "Marketing & Gestão", "very_disappointed"),
        (4, 13, "Clínicas de Saúde", "somewhat_disappointed"),
        (5, 14, "Clínicas de Saúde", "not_disappointed"),
    ]
    for uid, tid, niche, lvl in samples:
        store.record_response(uid, tid, niche, lvl, main_benefit="Raio-X do Swipe File")

    summary = store.summary()
    assert summary["total_responses"] == 5
    assert summary["sean_ellis_score_pct"] == 60.0
    assert summary["pmf_reached"] is True
    assert summary["status"] == "pmf_validado"
    assert summary["by_niche"][0]["niche"] == "Marketing & Gestão"
    assert summary["by_niche"][0]["sean_ellis_score_pct"] == 100.0


def test_niche_benchmarks_anonymized_lgpd(
    db_session: Session,
    partner_user: User,
    tmp_path: Path,
):
    secret_name = "NomeConfidencialPrivado999"
    secret_handle = "@handle_secreto_999"
    t = create_partner_client_workspace(
        db=db_session,
        user=partner_user,
        tier="partner",
        client_name=secret_name,
        niche="Marketing & Gestão",
        social_handle=secret_handle,
    )

    outcomes = OutcomeStore(outcomes_dir=str(tmp_path / "outcomes"))
    engine = TriangulationEngine(
        style_memory=StyleMemoryStore(memory_dir=str(tmp_path / "style")),
        proof_vault=ProofVaultStore(vault_dir=str(tmp_path / "vault")),
    )
    gen = engine.generate(
        db=db_session,
        tenant=t,
        format_type="reels",
        reference_id="elite-wsj-two-men",
        use_llm=False,
    )
    piece = ContentAsset(
        tenant_id=t.id,
        title=gen["title"],
        channel="instagram",
        format="reels",
        status="published",
        concept=gen["concept"],
        angle=gen["angle"],
        hook=gen["hook"],
        body=gen["body"],
        cta=gen["cta"],
        sources_cited=gen["sources_cited"],
    )
    db_session.add(piece)
    db_session.commit()
    db_session.refresh(piece)

    record_piece_outcome(
        db=db_session,
        tenant_id=t.id,
        piece_id=piece.id,
        dm_conversations=8,
        leads=3,
        sales=1,
        revenue_brl=3000.0,
        outcome_store=outcomes,
    )

    bm = compute_niche_benchmarks(db_session, "Marketing & Gestão", outcome_store=outcomes)
    serialized = json.dumps(bm, ensure_ascii=False)
    assert bm["lgpd_anonymized"] is True
    assert bm["sample_tenants"] >= 1
    assert bm["sample_pieces"] >= 1
    assert secret_name not in serialized
    assert secret_handle not in serialized


def test_asaas_checkout_resolution_and_tier_detection(monkeypatch):
    from modules.billing.event_processor import determine_tier, is_annual_cycle
    from modules.billing.plans import get_plans_catalog_with_checkout, resolve_plan_checkout_url

    # 1. Sem URL configurada -> fallback elegante para /trial preservando plano e ciclo
    monkeypatch.delenv("ASAAS_CHECKOUT_STUDIO_ANNUAL", raising=False)
    monkeypatch.delenv("ASAAS_CHECKOUT_CONSULTORIA_AVULSA", raising=False)
    fallback = resolve_plan_checkout_url("studio", "annual")
    assert fallback["is_asaas_direct"] is False
    assert fallback["checkout_url"] == "/trial?plan=studio&cycle=annual"
    assert fallback["external_reference"] == "mz_studio_monthly"
    assert fallback["charge_brl"] == 1000.0

    # 2. Com URL Asaas configurada -> checkout direto Asaas
    monkeypatch.setenv("ASAAS_CHECKOUT_STUDIO_ANNUAL", "https://www.asaas.com/c/mz-studio-anual")
    direct = resolve_plan_checkout_url("studio", "annual")
    assert direct["is_asaas_direct"] is True
    assert direct["checkout_url"] == "https://www.asaas.com/c/mz-studio-anual"

    catalog = {p["id"]: p for p in get_plans_catalog_with_checkout()}
    assert catalog["consultoria_avulsa"]["checkout_configured"] is True
    assert catalog["consultoria_avulsa"]["checkout_urls"]["annual"] == "https://www.asaas.com/c/mz-studio-anual"

    # 3. Webhook Asaas identifica corretamente pro / studio / partner + ciclo anual vs mensal
    assert determine_tier({"externalReference": "mz_partner_annual", "value": 14364.0}) == "partner"
    assert is_annual_cycle({"externalReference": "mz_partner_annual", "value": 14364.0}, tier="partner") is True
    assert determine_tier({"externalReference": "mz_studio_monthly", "value": 597.0}) == "studio"
    assert is_annual_cycle({"externalReference": "mz_studio_monthly", "value": 597.0}, tier="studio") is False
    assert determine_tier({"externalReference": "mz_pro_annual", "value": 2364.0}) == "pro"
    assert is_annual_cycle({"externalReference": "mz_pro_annual", "value": 2364.0}, tier="pro") is True
    assert determine_tier({"description": "Assinatura Mensal Legada", "value": 197.0}) == "recurring"
