"""Testes offline do vertical slice Etapa 2 do PEMEE (Persistencia, Fetcher Etico, Funis, Gate e CLI)."""
from __future__ import annotations

import json
import uuid
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from database.connection import SessionLocal
from database.models import Tenant, User
from database.pemee_models import (
    PemeeCompetitor,
    PemeeCreativeAsset,
    PemeeGateEvaluation,
    PemeeObservation,
    PemeeOffer,
    PemeeSourceSnapshot,
)
from modules.pemee import (
    EPISTEMIC_DISCLAIMER,
    BlockedCaptureError,
    OfferPerformanceClass,
    ResearchCharter,
    capture_public_funnel_url,
    cli,
    evaluate_project_research_gate,
    extract_funnel_signals,
    fetch_public_url,
    ingest_manual_capture,
    init_research_project,
    render_research_audit_markdown,
)
from modules.pemee.public_fetcher import validate_public_url
from modules.pemee.repository import load_project_bundle

_SAMPLE_LP_HTML = """
<!doctype html>
<html lang="pt-BR">
  <head>
    <title>Consultoria Estrategica Alpha — Crescimento B2B</title>
    <meta name="description" content="Estruturamos posicionamento, oferta e maquina comercial previsivel." />
  </head>
  <body>
    <h1>Transforme sua consultoria em um sistema previsivel de aquisicao B2B</h1>
    <h2>Diagnostico completo de posicionamento, oferta e funil comercial</h2>
    <p>Nosso programa executivo acompanha empresas de servicos que desejam sair da indicacao passiva e escalar vendas com margem saudavel.</p>
    <p>Investimento unico de R$ 9.800 ou 12x de R$ 980 com implementacao guiada em 60 dias.</p>
    <p>Garantia incondicional de 15 dias caso o diagnostico inicial nao entregue clareza pratica.</p>
    <a class="btn-cta" href="/checkout/programa-alpha">Agendar diagnostico estrategico</a>
    <a href="https://wa.me/5511999990000">Falar no WhatsApp</a>
    <button>Garantir minha vaga</button>
  </body>
</html>
"""


def _make_tenant(db, label: str) -> int:
    suffix = uuid.uuid4().hex[:8]
    user = User(email=f"pemee_{label}_{suffix}@example.com", hashed_password="x", role="admin")
    db.add(user)
    db.flush()
    tenant = Tenant(owner_id=user.id, name=f"Tenant {label} {suffix}", social_handle=f"@pemee_{label}_{suffix}")
    db.add(tenant)
    db.commit()
    return tenant.id


def _make_charter(tenant_id: int, project_id: str) -> ResearchCharter:
    return ResearchCharter(
        tenant_id=tenant_id,
        project_id=project_id,
        problem_statement="Validar posicionamento e oferta de consultoria estrategica de R$ 10.000 para o piloto VRTICE.",
        products_and_services=["Consultoria Estrategica Completa"],
        revenue_model="Projeto fechado + acompanhamento",
        pricing_summary="R$ 10.000",
        target_audience_scope="Empresas B2B de servicos e especialistas no Brasil",
        acquisition_channels=["Instagram", "Outbound", "Indicacao"],
        known_competitors=["Alpha Consultoria"],
        commercial_objectives=["Fechar primeiros contratos com prova real de valor"],
        questions=["Por que empresas de servicos contratam ou recusam consultoria estrategica?"],
    )


def test_public_fetcher_robots_ssrf_and_antibot_guards():
    for bad_url in ("http://127.0.0.1/admin", "http://localhost:8000", "http://169.254.169.254/latest/meta-data", "file:///etc/passwd"):
        with pytest.raises(ValueError):
            validate_public_url(bad_url)

    def _handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /private\n")
        if path == "/private/offer":
            return httpx.Response(200, text="<h1>Area bloqueada por robots</h1>")
        if path == "/captcha":
            return httpx.Response(200, text="<html><body><div class='cf-turnstile'>Verify you are human</div></body></html>")
        if path == "/forbidden":
            return httpx.Response(403, text="Forbidden")
        if path == "/lp":
            return httpx.Response(200, text=_SAMPLE_LP_HTML, headers={"content-type": "text/html; charset=utf-8"})
        return httpx.Response(404)

    with httpx.Client(transport=httpx.MockTransport(_handler)) as client:
        with pytest.raises(PermissionError):
            fetch_public_url("https://example.org/private/offer", client=client)
        with pytest.raises(BlockedCaptureError):
            fetch_public_url("https://example.org/captcha", client=client)
        with pytest.raises(BlockedCaptureError):
            fetch_public_url("https://example.org/forbidden", client=client)
        res = fetch_public_url("https://example.org/lp", client=client)

    assert res.status_code == 200
    assert res.robots_allowed is True
    assert len(res.content_hash) == 64
    signals = extract_funnel_signals(res.raw_html, res.final_url)
    assert "R$ 9.800" in " ".join(signals.price_mentions)
    assert any("garantia" in g.lower() for g in signals.guarantee_mentions)
    assert any("checkout" in lnk for lnk in signals.funnel_links)
    assert any("wa.me" in lnk for lnk in signals.funnel_links)


def test_funnel_capture_deduplication_and_signal_extraction():
    db = SessionLocal()
    try:
        tid = _make_tenant(db, "vrtice")
        pid = f"vrtice_{uuid.uuid4().hex[:6]}"
        init_research_project(
            db, tenant_id=tid, slug=pid, name="Piloto VRTICE",
            category="Consultoria Estrategica", charter=_make_charter(tid, pid), is_pilot=True,
        )

        def _handler(request: httpx.Request) -> httpx.Response:
            if request.url.path == "/robots.txt":
                return httpx.Response(404)
            return httpx.Response(200, text=_SAMPLE_LP_HTML, headers={"content-type": "text/html; charset=utf-8"})

        def _fake_fetcher(url: str):
            with httpx.Client(transport=httpx.MockTransport(_handler)) as client:
                return fetch_public_url(url, client=client)

        first = capture_public_funnel_url(
            db, tenant_id=tid, project_id=pid, url="https://alpha-consult.example.org/lp",
            surface="paginas_vendas", competitor_name="Alpha Consultoria", fetcher=_fake_fetcher,
        )
        second = capture_public_funnel_url(
            db, tenant_id=tid, project_id=pid, url="https://alpha-consult.example.org/lp",
            surface="paginas_vendas", competitor_name="Alpha Consultoria", fetcher=_fake_fetcher,
        )

        assert first["deduplicated"] is False
        assert second["deduplicated"] is True
        assert first["snapshot_id"] == second["snapshot_id"]
        assert first["observations_created"] >= 3
        assert second["observations_created"] == 0
        assert db.query(PemeeSourceSnapshot).filter_by(tenant_id=tid, project_id=pid).count() == 1
        assert db.query(PemeeCompetitor).filter_by(tenant_id=tid, project_id=pid).count() == 1
        offer = db.query(PemeeOffer).filter_by(tenant_id=tid, project_id=pid).first()
        assert offer is not None
        assert offer.performance_class == OfferPerformanceClass.UNKNOWN_RESULT.value
        assert db.query(PemeeCreativeAsset).filter_by(tenant_id=tid, project_id=pid).count() == 1
    finally:
        db.close()


def test_manual_ingest_compliance_and_epistemic_guards():
    db = SessionLocal()
    try:
        tid = _make_tenant(db, "comp")
        pid = f"comp_{uuid.uuid4().hex[:6]}"
        init_research_project(
            db, tenant_id=tid, slug=pid, name="Compliance Test",
            category="Consultoria", charter=_make_charter(tid, pid),
        )
        with pytest.raises(PermissionError):
            ingest_manual_capture(
                db, tenant_id=tid, project_id=pid, catalog_source_id="reddit_data_api",
                url_or_ref="reddit://r/marketing", surface="comentarios", raw_text="Discussao publica.",
            )
        with pytest.raises(PermissionError):
            ingest_manual_capture(
                db, tenant_id=tid, project_id=pid, catalog_source_id="authorized_funnel_material",
                url_or_ref="email://seq-01", surface="emails_autorizados", raw_text="Email sem consentimento.",
                has_explicit_permission=False,
            )
        with pytest.raises(PermissionError):
            ingest_manual_capture(
                db, tenant_id=tid, project_id=pid, catalog_source_id="client_first_party_crm",
                url_or_ref="crm://export-2026", surface="crm", raw_text="Win/loss sem consentimento.",
                has_explicit_permission=False,
            )
        with pytest.raises(ValidationError):
            ingest_manual_capture(
                db, tenant_id=tid, project_id=pid, catalog_source_id="authorized_funnel_material",
                url_or_ref="vsl://alpha-01", surface="vsl_lsl", raw_text="Transcricao autorizada de VSL.",
                has_explicit_permission=True,
                offer_data={"offer_name": "Oferta Sem Prova", "performance_class": "verified_commercial_result"},
            )
        ok = ingest_manual_capture(
            db, tenant_id=tid, project_id=pid, catalog_source_id="client_first_party_crm",
            url_or_ref="crm://win-loss-vrtice", surface="crm",
            raw_text="Cliente pseudonimizado P01 fechou apos diagnostico objetivo e recusou relatorio generico.",
            has_explicit_permission=True,
            excerpts=["Cliente P01 fechou apos diagnostico objetivo."],
            offer_data={"offer_name": "Consultoria VRTICE v1", "price_structure": "R$ 10.000", "performance_class": "acceptance_signal"},
        )
        assert ok["deduplicated"] is False
        assert ok["observations_created"] == 1
        assert ok["offer_id"] is not None
    finally:
        db.close()


def test_automatic_research_gate_non_compensatory_and_audit_report():
    db = SessionLocal()
    try:
        tid = _make_tenant(db, "gate")
        pid = f"gate_{uuid.uuid4().hex[:6]}"
        init_research_project(
            db, tenant_id=tid, slug=pid, name="Gate Piloto VRTICE",
            category="Consultoria Estrategica", charter=_make_charter(tid, pid), is_pilot=True,
        )
        fail_res = evaluate_project_research_gate(db, tenant_id=tid, project_id=pid)
        assert fail_res["evaluation"].passed is False
        assert len(fail_res["evaluation"].blocking_failures) >= 2

        ingest_manual_capture(
            db, tenant_id=tid, project_id=pid, catalog_source_id="client_first_party_crm",
            url_or_ref="crm://piloto-vrtice", surface="crm",
            raw_text="Entrevista win/loss pseudonimizada confirmando dor de previsibilidade comercial.",
            has_explicit_permission=True,
            limitations="Amostra inicial interna; nao representa todo o mercado brasileiro.",
        )
        pass_res = evaluate_project_research_gate(
            db, tenant_id=tid, project_id=pid, essential_source_ids=["client_first_party_crm"]
        )
        assert pass_res["evaluation"].passed is True
        assert db.query(PemeeGateEvaluation).filter_by(tenant_id=tid, project_id=pid).count() == 2

        md = render_research_audit_markdown(db, tenant_id=tid, project_id=pid)
        assert EPISTEMIC_DISCLAIMER in md
        assert "**PASS**" in md
        assert "client_first_party_crm" in md
        assert "Amostra inicial interna" in md
    finally:
        db.close()


def test_tenant_and_project_isolation():
    db = SessionLocal()
    try:
        t1 = _make_tenant(db, "iso1")
        t2 = _make_tenant(db, "iso2")
        p1 = f"iso_a_{uuid.uuid4().hex[:6]}"
        p1_t2 = f"{p1}_t2"
        p2 = f"iso_b_{uuid.uuid4().hex[:6]}"
        init_research_project(db, tenant_id=t1, slug=p1, name="P1", category="B2B", charter=_make_charter(t1, p1))
        init_research_project(db, tenant_id=t2, slug=p1, name="P1-T2", category="B2B", charter=_make_charter(t2, p1_t2), project_id=p1_t2)
        init_research_project(db, tenant_id=t1, slug=p2, name="P2", category="B2B", charter=_make_charter(t1, p2))

        ingest_manual_capture(
            db, tenant_id=t1, project_id=p1, catalog_source_id="primary_human_research",
            url_or_ref="entrevista://t1-p1", surface="entrevistas", raw_text="Segredo privado do tenant 1 projeto 1.",
            has_explicit_permission=True,
        )
        b_t1_p1 = load_project_bundle(db, t1, p1)
        b_t2_own = load_project_bundle(db, t2, p1_t2)
        b_t1_p2 = load_project_bundle(db, t1, p2)
        assert len(b_t1_p1["observations"]) == 1
        assert len(b_t2_own["observations"]) == 0
        assert len(b_t1_p2["observations"]) == 0
        with pytest.raises(LookupError):
            load_project_bundle(db, t2, p1)
        assert db.query(PemeeObservation).filter_by(tenant_id=t1, project_id=p1).count() == 1
    finally:
        db.close()


def test_cli_end_to_end_smoke(tmp_path: Path):
    db = SessionLocal()
    try:
        tid = _make_tenant(db, "cli")
    finally:
        db.close()
    pid = f"cli_{uuid.uuid4().hex[:6]}"
    charter_path = tmp_path / "charter.json"
    charter_path.write_text(json.dumps(_make_charter(tid, pid).model_dump(mode="json")), encoding="utf-8")
    input_path = tmp_path / "capture.txt"
    input_path.write_text("Entrevista de cliente real: decidiu pela clareza de escopo e garantia viavel.", encoding="utf-8")
    report_path = tmp_path / "audit.md"

    assert cli.main(
        ["init-project", "--tenant-id", str(tid), "--slug", pid, "--name", "CLI VRTICE",
         "--category", "Consultoria", "--charter-json", str(charter_path), "--pilot"],
        session_factory=SessionLocal,
    ) == 0
    assert cli.main(
        ["evaluate-gate", "--tenant-id", str(tid), "--project-id", pid],
        session_factory=SessionLocal,
    ) == 2
    assert cli.main(
        ["ingest-manual", "--tenant-id", str(tid), "--project-id", pid,
         "--source-id", "primary_human_research", "--url-or-ref", "entrevista://01",
         "--surface", "entrevistas", "--input-file", str(input_path), "--permission-verified"],
        session_factory=SessionLocal,
    ) == 0
    assert cli.main(
        ["evaluate-gate", "--tenant-id", str(tid), "--project-id", pid],
        session_factory=SessionLocal,
    ) == 0
    assert cli.main(
        ["report", "--tenant-id", str(tid), "--project-id", pid, "--out", str(report_path)],
        session_factory=SessionLocal,
    ) == 0
    content = report_path.read_text(encoding="utf-8")
    assert "**PASS**" in content
    assert "CLI VRTICE" in content
