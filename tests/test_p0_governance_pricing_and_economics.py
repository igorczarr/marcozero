"""
MARCO ZERO — Testes Automatizados da Fase P0 (Governança de Fontes, Unit Economics,
Separação SaaS vs. Consultoria Avulsa R$ 1.000, Swipe File 230+, Calibração Epistêmica e Higiene P0.5).
"""
from pathlib import Path

from database.connection import SessionLocal, init_db
from modules.billing.access import FEATURE_LABELS
from modules.billing.plans import PLANS_CATALOG, get_plan_by_id, resolve_plan_checkout_url
from modules.prisma_engine.collectors.apify_budget import ApifyQuotaController
from modules.prisma_engine.collectors.sources import (
    DATA_GOVERNANCE_MATRIX,
    TikTokPublicCollector,
    _ddgs_fallback,
    is_strict_commercial_mode,
)
from modules.prisma_engine.render import render_markdown
from modules.telemetry.cost_ledger import (
    estimate_operation_cost_usd,
    get_unit_economics_summary,
    get_worker_heartbeats,
    record_usage,
    record_worker_heartbeat,
)


def test_p0_1_strict_commercial_governance_and_tiktok_budget_fix(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("COLLECTOR_COMPLIANCE_MODE", raising=False)
    assert is_strict_commercial_mode() is True
    assert _ddgs_fallback("odontologia estetica") == []
    assert len(DATA_GOVERNANCE_MATRIX) == 9

    # TikTok não deve debitar cota Apify quando não invoca ator Apify
    budget_file = tmp_path / "apify_budget.json"
    qc = ApifyQuotaController(budget_file=budget_file, apify_token="fake_token_for_test")
    collector = TikTokPublicCollector(quota_controller=qc)
    monkeypatch.setattr("modules.prisma_engine.collectors.sources._serper_search", lambda *a, **kw: [])
    signals, deg = collector._collect_single_query(
        "@concorrente",
        limit=3,
        context={"is_competitor": True, "allow_live_apify": True, "study_id": 999},
    )
    assert signals == []
    assert deg == "tiktok_public_index_only_commercial_policy"
    assert qc._load_ledger()["monthly_spent_usd"] == 0.0


def test_p0_2_cost_ledger_and_worker_heartbeats():
    init_db()
    est = estimate_operation_cost_usd(
        prompt_tokens=10_000,
        completion_tokens=4_000,
        serper_queries=15,
        apify_usd=0.06,
        pdf_renders=1,
    )
    assert est > 0.07

    db = SessionLocal()
    try:
        row = record_usage(
            db,
            tenant_id=None,
            study_id=999999,
            operation_type="prisma_study",
            provider="openai+collectors",
            prompt_tokens=8000,
            completion_tokens=3000,
            serper_queries=10,
            youtube_units=200,
            apify_usd=0.0,
            metadata={"test": "p0"},
        )
        assert row is not None
        assert row.estimated_cost_brl > 0

        summary = get_unit_economics_summary(db, days=30)
        assert summary["total_events"] >= 1
        assert "pro" in summary["estimated_gross_margin_pct_by_plan"]

        record_worker_heartbeat(
            db,
            worker_name="p0_test_worker",
            status="ok",
            duration_ms=120,
            details={"ok": True},
        )
        hbs = get_worker_heartbeats(db)
        assert any(h["worker_name"] == "p0_test_worker" and h["status"] == "ok" for h in hbs)
    finally:
        db.close()


def test_p0_3_pricing_separation_and_swipe_floor_integrity():
    # Nenhuma menção a "526+" em catálogo ou labels
    for p in PLANS_CATALOG:
        blob = str(p)
        assert "526+" not in blob
    for label in FEATURE_LABELS.values():
        assert "526+" not in label

    # Planos SaaS
    pro = get_plan_by_id("pro")
    assert pro["monthly_brl"] == 49.0
    assert pro["is_consulting"] is False
    assert pro["billing_model"] == "recurring_saas"

    growth = get_plan_by_id("growth")
    assert growth["monthly_brl"] == 147.0
    assert growth["is_consulting"] is False

    partner = get_plan_by_id("partner")
    assert partner["monthly_brl"] == 297.0
    assert partner["included_workspaces"] == 3
    assert partner["extra_workspace_monthly_brl"] == 59.0
    assert partner["billing_model"] == "recurring_per_workspace"

    # Consultoria High-Ticket Avulsa de R$ 1.000
    cons = get_plan_by_id("consultoria_avulsa")
    assert cons["is_consulting"] is True
    assert cons["one_time_brl"] == 1000.0
    assert cons["billing_model"] == "one_time_service"
    checkout = resolve_plan_checkout_url("consultoria_avulsa", "annual")
    assert checkout["charge_brl"] == 1000.0
    assert checkout["cycle"] == "one_time"


def test_p0_4_epistemic_framing_in_markdown_dossier():
    md = render_markdown({
        "briefing_summary": {"study_name": "Clínica Teste", "owner_name": "Dra. Ana"},
        "stats": {"total_evidences": 42, "territories_covered": 4, "platforms_analyzed": ["youtube"]},
    })
    assert "Nota de Rigor e Limites da Amostra" in md
    assert "padrões comportamentais observados" in md


def test_p0_5_strict_cors_without_wildcard():
    import main

    assert "*" not in main.origins
