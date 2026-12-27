"""Testes offline da Etapa 3 do PEMEE (Saneamento Passo 01, Motor de Estudo, Gate Estudo, LGPD e CLI)."""
from __future__ import annotations

import json
import uuid
from pathlib import Path

import httpx
import pytest

from database.connection import SessionLocal
from database.models import Tenant, User
from database.pemee_models import (
    PemeeCompetitor,
    PemeeCreativeAsset,
    PemeeObservation,
    PemeeOffer,
)
from database.pemee_study_models import (
    PemeeClaim,
    PemeeCodedObservation,
    PemeeCounterclaim,
    PemeeJobToBeDone,
    PemeeParticipant,
    PemeeSegment,
)
from modules.pemee import (
    EPISTEMIC_DISCLAIMER,
    KnowledgeState,
    ResearchCharter,
    auto_code_project_observations,
    capture_public_funnel_url,
    cli,
    evaluate_project_study_gate,
    extract_funnel_signals,
    extract_root_domain,
    ingest_interview_transcript,
    ingest_manual_capture,
    init_research_project,
    register_claim,
    register_counterclaim,
    register_jtbd,
    register_participant,
    register_segment,
    render_study_deliverables_markdown,
    review_claim_human,
    segment_raw_text,
)
from modules.pemee.public_fetcher import detect_access_block, fetch_public_url
from modules.pemee.study_repository import load_study_bundle


def _make_tenant(db, label: str) -> int:
    suffix = uuid.uuid4().hex[:8]
    user = User(email=f"study_{label}_{suffix}@example.com", hashed_password="x", role="admin")
    db.add(user)
    db.flush()
    tenant = Tenant(owner_id=user.id, name=f"Study {label} {suffix}", social_handle=f"@study_{label}_{suffix}")
    db.add(tenant)
    db.commit()
    return tenant.id


def _make_charter(tenant_id: int, project_id: str) -> ResearchCharter:
    return ResearchCharter(
        tenant_id=tenant_id,
        project_id=project_id,
        problem_statement="Validar oferta de consultoria estrategica B2B de R$ 10.000.",
        target_audience_scope="Empresas B2B de servicos no Brasil",
        geography="Brasil",
        questions=["O que leva empresas B2B a contratar ou recusar consultoria?"],
    )


def _fake_fetcher_from_html(html: str):
    def _handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(200, text=html, headers={"content-type": "text/html; charset=utf-8"})

    def _fetch(url: str):
        with httpx.Client(transport=httpx.MockTransport(_handler)) as client:
            return fetch_public_url(url, client=client)

    return _fetch


def test_passo01_sanitizer_prices_dom_noise_and_ethical_recaptcha():
    noisy_html = """
    <!doctype html>
    <html lang="pt-BR">
      <head><title>Estudo PME 2026</title></head>
      <body>
        <nav>
          <button>Alto contraste</button>
          <a href="https://wa.me/5511999990000">WhatsApp</a>
          <ul><li>Conteúdos Gratuitos Arquivos Artigos eBooks Modelos de Documentos</li></ul>
        </nav>
        <main>
          <h1>Pesquisa Maturidade Digital dos Pequenos Negocios</h1>
          <p>O mercado digital de pequenos negocios movimentou R$ 13,5 bilhões em 2026 e espera-se 12x de R$ 980 por projeto medio.</p>
          <p>Operacao digital concentrada em uma unica pessoa em 59,2% dos casos analisados.</p>
          <a class="btn-cta" href="/diagnostico">Agendar Diagnóstico</a>
          <button>Enviar</button>
        </main>
        <footer><p>Política de privacidade e termos de uso da plataforma.</p></footer>
        <form action="/contato"><div class="g-recaptcha" data-sitekey="abc"></div></form>
      </body>
    </html>
    """
    rich_html = noisy_html.replace(
        "</main>",
        "<p>Empresas entrevistadas relataram gargalos operacionais recorrentes para integrar marketing e vendas de maneira previsivel e mensuravel.</p>"
        "<p>A maioria das microempresas atua em apenas um ou dois canais digitais, limitando geracao de demanda qualificada e retencao comercial.</p>"
        "<p>O estudo detalha praticas de gestao, capacitacao, adocao tecnologica e criterios de escolha de parceiros externos especializados.</p></main>",
    )
    assert detect_access_block(200, rich_html) is None
    assert detect_access_block(200, "<html><body><div class='cf-turnstile'>Verify</div></body></html>") is not None
    assert detect_access_block(403, rich_html) is not None
    assert detect_access_block(200, "<html><head><title>Captcha Check</title></head><body><div class='g-recaptcha'></div></body></html>") is not None
    assert detect_access_block(200, "<html><body><div class='g-recaptcha'></div><p>Curto.</p></body></html>") is not None

    signals = extract_funnel_signals(rich_html, "https://exemplo.com.br/")
    joined_prices = " | ".join(signals.price_mentions).lower()
    assert "r$ 13,5 bilhões" in joined_prices
    assert "12x de r$ 980" in joined_prices
    assert "Alto contraste" not in signals.ctas
    assert "Enviar" not in signals.ctas
    assert "Agendar Diagnóstico" in signals.ctas
    assert any("wa.me" in lnk for lnk in signals.funnel_links)
    assert not any("conteúdos gratuitos" in e.lower() for e in signals.excerpt_candidates)


def test_institutional_source_skips_competitor_and_segment_raw_text_no_500_truncation():
    db = SessionLocal()
    try:
        tid = _make_tenant(db, "inst")
        pid = f"inst_{uuid.uuid4().hex[:6]}"
        init_research_project(db, tenant_id=tid, slug=pid, name="Inst", category="B2B", charter=_make_charter(tid, pid))
        html = "<html><head><title>Sebrae</title></head><body><h1>Radar Digital</h1><p>Pequenos negocios enfrentam gargalos operacionais em marketing digital no Brasil.</p></body></html>"
        res_inst = capture_public_funnel_url(
            db, tenant_id=tid, project_id=pid, url="https://agenciasebrae.com.br/dados/radar-2026/",
            catalog_source_id="sebrae", surface="general", fetcher=_fake_fetcher_from_html(html),
        )
        assert res_inst["competitor_id"] is None
        assert res_inst["offer_id"] is None
        assert res_inst["creative_asset_id"] is None
        assert db.query(PemeeCompetitor).filter_by(tenant_id=tid, project_id=pid).count() == 0
        assert db.query(PemeeOffer).filter_by(tenant_id=tid, project_id=pid).count() == 0
        assert db.query(PemeeCreativeAsset).filter_by(tenant_id=tid, project_id=pid).count() == 0

        res_comp = capture_public_funnel_url(
            db, tenant_id=tid, project_id=pid, url="https://mkt4sales.com/",
            catalog_source_id="competitor_public_web", surface="site", competitor_name="Mkt4Sales",
            fetcher=_fake_fetcher_from_html("<html><head><title>Mkt4Sales</title></head><body><h1>Consultoria de vendas B2B</h1><p>Estruturamos maquina de vendas B2B e processo comercial para empresas de vendas complexas.</p></body></html>"),
        )
        assert res_comp["competitor_id"] is not None
        assert db.query(PemeeCompetitor).filter_by(tenant_id=tid, project_id=pid).count() == 1

        long_text = "\n\n".join([
            "Bloco 1: " + ("detalhe factual interno " * 18),
            "Bloco 2: " + ("oferta anterior e ticket medio " * 18),
            "Bloco 3: " + ("restricoes de capacidade e canais " * 18),
        ])
        assert len(long_text) > 1200
        blocks = segment_raw_text(long_text)
        assert len(blocks) >= 3
        ingest_manual_capture(
            db, tenant_id=tid, project_id=pid, catalog_source_id="client_first_party_crm",
            url_or_ref="neon://client_briefings/999", surface="crm", raw_text=long_text,
            has_explicit_permission=True,
        )
        crm_obs = db.query(PemeeObservation).filter_by(tenant_id=tid, project_id=pid, context_summary="Ingestao manual 'crm' (neon://client_briefings/999)").all()
        assert len(crm_obs) == len(blocks)
        assert "Bloco 3:" in " ".join(o.excerpt for o in crm_obs)
    finally:
        db.close()


def test_source_independence_auto_coder_lgpd_and_study_gate():
    db = SessionLocal()
    try:
        tid = _make_tenant(db, "study")
        pid = f"study_{uuid.uuid4().hex[:6]}"
        init_research_project(db, tenant_id=tid, slug=pid, name="Study Gate", category="Consultoria B2B", charter=_make_charter(tid, pid))
        assert extract_root_domain("https://www.demandconsultoria.com.br/lp") == "demandconsultoria.com.br"
        assert extract_root_domain("https://www.mkt4sales.com/sobre") == "mkt4sales.com"

        with pytest.raises(ValueError):
            register_participant(db, tenant_id=tid, project_id=pid, pseudonym="P01", lgpd_consent_ref="")
        with pytest.raises(ValueError):
            register_participant(db, tenant_id=tid, project_id=pid, pseudonym="joao@empresa.com", lgpd_consent_ref="lgpd-1")

        # 1P + 2 URLs Sebrae + 2 concorrentes distintos
        ingest_manual_capture(db, tenant_id=tid, project_id=pid, catalog_source_id="client_first_party_crm",
                              url_or_ref="neon://cb/1", surface="crm", raw_text="Ticket historico R$ 500; meta R$ 10.000.", has_explicit_permission=True)
        capture_public_funnel_url(db, tenant_id=tid, project_id=pid, url="https://agenciasebrae.com.br/a", catalog_source_id="sebrae",
                                  fetcher=_fake_fetcher_from_html("<html><body><p>Operacao digital concentrada em uma unica pessoa (59,2%) nos pequenos negocios brasileiros.</p></body></html>"))
        capture_public_funnel_url(db, tenant_id=tid, project_id=pid, url="https://sebraepr.com.br/b", catalog_source_id="sebrae",
                                  fetcher=_fake_fetcher_from_html("<html><body><p>Pesquisa maturidade digital de pequenos negocios e MEI atuando em um ou dois canais.</p></body></html>"))
        capture_public_funnel_url(db, tenant_id=tid, project_id=pid, url="https://www.mkt4sales.com/", catalog_source_id="competitor_public_web",
                                  competitor_name="Mkt4Sales", fetcher=_fake_fetcher_from_html("<html><body><h1>Consultoria em vendas B2B</h1><p>Maquina de vendas complexas e ABM com foco em diagnostico comercial.</p></body></html>"))
        capture_public_funnel_url(db, tenant_id=tid, project_id=pid, url="https://demandconsultoria.com.br/", catalog_source_id="competitor_public_web",
                                  competitor_name="Demand Consultoria", fetcher=_fake_fetcher_from_html("<html><body><h1>Geracao de demanda B2B</h1><p>Os leads chegam, mas nao geram vendas; agendar diagnostico gratuito.</p></body></html>"))

        # Auto-coder idempotente
        c1 = auto_code_project_observations(db, tenant_id=tid, project_id=pid)
        c2 = auto_code_project_observations(db, tenant_id=tid, project_id=pid)
        assert c1["codes_created"] >= 5
        assert c2["codes_created"] == 0

        bundle = load_study_bundle(db, tid, pid)
        src_cat = {s.id: s.catalog_source_id for s in bundle["sources"]}
        obs_1p = [o.id for o in bundle["observations"] if src_cat[o.source_id] == "client_first_party_crm"]
        obs_seb = [o.id for o in bundle["observations"] if src_cat[o.source_id] == "sebrae"]
        obs_comp = [o.id for o in bundle["observations"] if src_cat[o.source_id] == "competitor_public_web"]

        # 2 URLs Sebrae = 1 origem -> REJEITADO
        with pytest.raises(ValueError):
            register_claim(db, tenant_id=tid, project_id=pid, statement="Sebrae prova tudo sozinho.",
                           knowledge_state=KnowledgeState.CORROBORATED, supporting_observation_ids=obs_seb)
        # 1P + 1 Sebrae -> REJEITADO
        with pytest.raises(ValueError):
            register_claim(db, tenant_id=tid, project_id=pid, statement="1P e Sebrae corroboram.",
                           knowledge_state=KnowledgeState.CORROBORATED, supporting_observation_ids=[obs_1p[0], obs_seb[0]])

        # 1P observado recebe carimbo automatico
        clm_1p = register_claim(db, tenant_id=tid, project_id=pid, statement="Baseline interna declara ticket R$ 500 e meta R$ 10.000.",
                                knowledge_state=KnowledgeState.OBSERVED, supporting_observation_ids=obs_1p,
                                deliverable_id="01_consumer_intelligence", is_critical=True)
        assert "autodeclar" in clm_1p["limitations"].lower()

        # 2 dominios distintos -> ACEITO
        clm_comp = register_claim(db, tenant_id=tid, project_id=pid, statement="Concorrentes B2B convertem via diagnostico sem expor preco publico.",
                                  knowledge_state=KnowledgeState.CORROBORATED, supporting_observation_ids=obs_comp,
                                  deliverable_id="03_competitive_intelligence", limitations="Amostra publica limitada aos sites capturados.", is_critical=True)
        assert len(clm_comp["independent_source_ids"]) == 2

        seg = register_segment(db, tenant_id=tid, project_id=pid, name="PMEs B2B Servicos", limitations="Sem entrevistas primarias ainda.")
        register_jtbd(db, tenant_id=tid, project_id=pid, segment_id=seg["segment_id"],
                      trigger_circumstance="Leads nao viram vendas", desired_progress="Previsibilidade comercial",
                      supporting_observation_ids=obs_comp[:1])
        register_counterclaim(db, tenant_id=tid, project_id=pid, claim_id=clm_1p["claim_id"], observation_id=obs_comp[0],
                              contradiction_type="ticket_mismatch", severity="high",
                              resolution_notes="Meta de R$ 10.000 requer reposicionamento alem do ticket historico de R$ 500.")

        # Antes da revisao humana: Gate Estudo = FAIL
        g_fail = evaluate_project_study_gate(db, tenant_id=tid, project_id=pid)
        assert g_fail["evaluation"].passed is False
        assert g_fail["checklist"]["critical_claims_human_reviewed"] is False
        assert g_fail["checklist"]["independence_verified_for_corroboration"] is True
        assert any("0 participantes" in w for w in g_fail["evaluation"].warnings)

        # Rejeita revisor sintetico
        with pytest.raises(ValueError):
            review_claim_human(db, tenant_id=tid, project_id=pid, claim_id=clm_1p["claim_id"], reviewer_name="AI Agent")

        # Apos revisao humana sem entrevistas: PASS com warning obrigatorio + banner em 01
        review_claim_human(db, tenant_id=tid, project_id=pid, claim_id=clm_1p["claim_id"], reviewer_name="Igor (Fundador)", review_notes="Confirmado como 1P.")
        review_claim_human(db, tenant_id=tid, project_id=pid, claim_id=clm_comp["claim_id"], reviewer_name="Igor (Fundador)", review_notes="Conferido nos snapshots.")
        g_pass = evaluate_project_study_gate(db, tenant_id=tid, project_id=pid)
        assert g_pass["evaluation"].passed is True
        assert any("NAO CORROBORADAS" in w for w in g_pass["evaluation"].warnings)

        docs = render_study_deliverables_markdown(db, tenant_id=tid, project_id=pid)
        assert EPISTEMIC_DISCLAIMER in docs["01_consumer_intelligence.md"]
        assert "NAO CORROBORADO POR COMPRADORES REAIS" in docs["01_consumer_intelligence.md"]
        assert "Mkt4Sales" in docs["03_competitive_intelligence.md"]

        # Com 2 participantes distintos -> corroboracao primaria aceita e warning de 0 participantes some
        i1 = ingest_interview_transcript(db, tenant_id=tid, project_id=pid, pseudonym="P01", lgpd_consent_ref="lgpd-p01",
                                         transcript_text="Gatilho: perdeu dois contratos por falta de processo comercial claro.", segment_hint="B2B")
        i2 = ingest_interview_transcript(db, tenant_id=tid, project_id=pid, pseudonym="P02", lgpd_consent_ref="lgpd-p02",
                                         transcript_text="Gatilho: time dependia de indicacao e precisou estruturar maquina de vendas.", segment_hint="B2B")
        p_obs = [o.id for o in load_study_bundle(db, tid, pid)["observations"] if o.source_id in {i1["source_id"], i2["source_id"]}]
        register_claim(db, tenant_id=tid, project_id=pid, statement="Compradores relatam dependencia de indicacao como gatilho de busca.",
                       knowledge_state=KnowledgeState.CORROBORATED, supporting_observation_ids=p_obs, limitations="Amostra qualitativa n=2.")
        g_with_int = evaluate_project_study_gate(db, tenant_id=tid, project_id=pid)
        assert g_with_int["evaluation"].passed is True
        assert not g_with_int["evaluation"].warnings
        docs2 = render_study_deliverables_markdown(db, tenant_id=tid, project_id=pid)
        assert "NAO CORROBORADO POR COMPRADORES REAIS" not in docs2["01_consumer_intelligence.md"]
    finally:
        db.close()


def test_study_tenant_isolation_and_cli_end_to_end(tmp_path: Path):
    db = SessionLocal()
    try:
        t1 = _make_tenant(db, "t1")
        t2 = _make_tenant(db, "t2")
    finally:
        db.close()
    pid = f"cli_st_{uuid.uuid4().hex[:6]}"
    charter_path = tmp_path / "charter.json"
    charter_path.write_text(json.dumps(_make_charter(t1, pid).model_dump(mode="json")), encoding="utf-8")
    p1_txt = tmp_path / "p1.txt"
    p1_txt.write_text("Entrevista P01: gatilho foi gargalo operacional e leads sem venda.", encoding="utf-8")
    p2_txt = tmp_path / "p2.txt"
    p2_txt.write_text("Entrevista P02: buscou consultoria apos perda de contratos e falta de diagnostico.", encoding="utf-8")
    out_dir = tmp_path / "deliverables"

    assert cli.main(["init-project", "--tenant-id", str(t1), "--slug", pid, "--name", "CLI Study", "--category", "B2B", "--charter-json", str(charter_path)], session_factory=SessionLocal) == 0
    assert cli.main(["add-participant", "--tenant-id", str(t1), "--project-id", pid, "--pseudonym", "P01", "--consent-ref", "lgpd-01"], session_factory=SessionLocal) == 0
    assert cli.main(["ingest-interview", "--tenant-id", str(t1), "--project-id", pid, "--pseudonym", "P01", "--consent-ref", "lgpd-01", "--input-file", str(p1_txt)], session_factory=SessionLocal) == 0
    assert cli.main(["ingest-interview", "--tenant-id", str(t1), "--project-id", pid, "--pseudonym", "P02", "--consent-ref", "lgpd-02", "--input-file", str(p2_txt)], session_factory=SessionLocal) == 0
    assert cli.main(["auto-code", "--tenant-id", str(t1), "--project-id", pid], session_factory=SessionLocal) == 0

    db = SessionLocal()
    try:
        obs_ids = [o.id for o in load_study_bundle(db, t1, pid)["observations"]]
        assert len(obs_ids) >= 2
        study_json = tmp_path / "study.json"
        study_json.write_text(json.dumps({
            "segments": [{"name": "B2B Servicos", "limitations": "Amostra qualitativa inicial."}],
            "jtbds": [{"segment_name": "B2B Servicos", "trigger_circumstance": "Gargalo comercial", "desired_progress": "Previsibilidade", "supporting_observation_ids": [obs_ids[0]]}],
            "claims": [{"ref": "c1", "deliverable_id": "01_consumer_intelligence", "statement": "Dois entrevistados relatam gargalo comercial antes de contratar.", "knowledge_state": "corroborated", "supporting_observation_ids": obs_ids, "limitations": "n=2 qualitativo.", "is_critical": True}],
            "counterclaims": [{"claim_ref": "c1", "observation_id": obs_ids[0], "contradiction_type": "small_sample", "severity": "medium", "resolution_notes": "Ampliar entrevistas para n>=5 antes de generalizar."}],
        }), encoding="utf-8")
    finally:
        db.close()

    assert cli.main(["import-study", "--tenant-id", str(t1), "--project-id", pid, "--input-json", str(study_json)], session_factory=SessionLocal) == 0
    assert cli.main(["evaluate-study-gate", "--tenant-id", str(t1), "--project-id", pid], session_factory=SessionLocal) == 2

    db = SessionLocal()
    try:
        claim_id = db.query(PemeeClaim).filter_by(tenant_id=t1, project_id=pid).first().id
        # Isolation across all 6 new tables
        for model in (PemeeParticipant, PemeeCodedObservation, PemeeClaim, PemeeCounterclaim, PemeeSegment, PemeeJobToBeDone):
            assert db.query(model).filter_by(tenant_id=t1, project_id=pid).count() >= 1
            assert db.query(model).filter_by(tenant_id=t2, project_id=pid).count() == 0
    finally:
        db.close()

    assert cli.main(["review-claim", "--tenant-id", str(t1), "--project-id", pid, "--claim-id", claim_id, "--reviewer", "Igor (Fundador)", "--notes", "Validado."], session_factory=SessionLocal) == 0
    assert cli.main(["evaluate-study-gate", "--tenant-id", str(t1), "--project-id", pid], session_factory=SessionLocal) == 0
    assert cli.main(["render-deliverables", "--tenant-id", str(t1), "--project-id", pid, "--out-dir", str(out_dir)], session_factory=SessionLocal) == 0
    for fn in ("01_consumer_intelligence.md", "02_market_intelligence.md", "03_competitive_intelligence.md"):
        assert (out_dir / fn).exists()
