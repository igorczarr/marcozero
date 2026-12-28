"""Testes offline de Netnografia Etica & VoC Social (Opcoes A + B) no PEMEE."""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

import httpx
import pytest

from database.connection import SessionLocal
from database.models import Tenant, User
from modules.pemee import (
    BlockedCaptureError,
    KnowledgeState,
    ResearchCharter,
    VocSignal,
    auto_code_project_observations,
    cli,
    collect_and_ingest_instagram_voc,
    collect_and_ingest_public_reviews,
    collect_and_ingest_x_voc,
    collect_and_ingest_youtube_voc,
    evaluate_project_study_gate,
    init_research_project,
    pseudonymize_author,
    register_claim,
    register_counterclaim,
    register_segment,
    render_study_deliverables_markdown,
    review_claim_human,
    scrub_voc_pii,
)
from modules.pemee.public_fetcher import fetch_public_url
from modules.pemee.study_coder import is_voc_spam_or_noise
from modules.pemee.study_repository import load_study_bundle
from modules.pemee.voc_collectors import collect_x_voc_apify
from modules.pemee.voc_service import ingest_voc_signals


def _make_tenant(db, label: str) -> int:
    suffix = uuid.uuid4().hex[:8]
    user = User(email=f"voc_{label}_{suffix}@example.com", hashed_password="x", role="admin")
    db.add(user)
    db.flush()
    tenant = Tenant(owner_id=user.id, name=f"VoC {label} {suffix}", social_handle=f"@voc_{label}_{suffix}")
    db.add(tenant)
    db.commit()
    return tenant.id


def _make_charter(tenant_id: int, project_id: str) -> ResearchCharter:
    return ResearchCharter(
        tenant_id=tenant_id,
        project_id=project_id,
        problem_statement="Entender dores e objecoes publicas de compradores B2B no Brasil.",
        target_audience_scope="Empresarios e gestores B2B de servicos",
        geography="Brasil",
        questions=["Quais frustracoes com agencias e consultorias aparecem em VoC publico?"],
    )


class _FakeDataset:
    def __init__(self, items: List[Dict[str, Any]]):
        self._items = items

    def iterate_items(self):
        return iter(self._items)


class _FakeActor:
    def __init__(self, run_id: str):
        self._run_id = run_id

    def call(self, run_input: Dict[str, Any], timeout_secs: int = 60):
        assert timeout_secs <= 60
        return {"defaultDatasetId": self._run_id}


class _FakeApifyClient:
    def __init__(self, items_by_dataset: Dict[str, List[Dict[str, Any]]]):
        self._items = items_by_dataset

    def actor(self, actor_id: str):
        return _FakeActor("ds_x" if "tweet" in actor_id else "ds_ig")

    def dataset(self, dataset_id: str):
        return _FakeDataset(self._items.get(dataset_id, []))


def _youtube_mock_client() -> httpx.Client:
    def _handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/search"):
            return httpx.Response(200, json={
                "items": [
                    {"id": {"videoId": "vid1"}, "snippet": {"title": "Agencia nao da resultado"}},
                    {"id": {"videoId": "vid2"}, "snippet": {"title": "Consultoria B2B vendas"}},
                ]
            })
        if request.url.path.endswith("/commentThreads"):
            vid = request.url.params.get("videoId")
            return httpx.Response(200, json={
                "items": [
                    {
                        "id": f"th_spam_{vid}",
                        "snippet": {"topLevelComment": {"snippet": {
                            "authorDisplayName": "Spam Promo",
                            "textDisplay": "Entre agora para o curso de vendas consultivas https://curso.example.com/inscricao e clique aqui!",
                            "publishedAt": "2026-10-01T11:00:00Z",
                            "likeCount": 0,
                        }}},
                    },
                    {
                        "id": f"th_{vid}",
                        "snippet": {"topLevelComment": {"snippet": {
                            "authorDisplayName": f"Joao Silva {vid}",
                            "textDisplay": f"Contratei agencia (@agencia_{vid}), email joao@corp.com.br, CPF 123.456.789-00 e tel (11) 98888-7777, mas nao deu resultado e achei caro demais.",
                            "publishedAt": "2026-10-01T12:00:00Z",
                            "likeCount": 14,
                        }}},
                    },
                ]
            })
        return httpx.Response(404)

    return httpx.Client(transport=httpx.MockTransport(_handler))


def test_pseudonymization_pii_scrubbing_and_reddit_block():
    p1 = pseudonymize_author("youtube", "Maria Souza")
    p2 = pseudonymize_author("youtube", "maria souza")
    assert p1 == p2
    assert p1.startswith("yt_")
    assert "maria" not in p1.lower()

    dirty = "Fale com @joaosilva no email joao@empresa.com.br CPF 123.456.789-01 ou +55 11 98765-4321."
    clean = scrub_voc_pii(dirty)
    assert "@" not in clean
    assert "joao@empresa" not in clean
    assert "123.456.789-01" not in clean
    assert "98765-4321" not in clean
    assert is_voc_spam_or_noise("Entre agora para o curso https://spam.example.com") is True
    assert is_voc_spam_or_noise("Fumaram um antes de gravar? Kkkkkkkk") is True
    assert is_voc_spam_or_noise("Contratei agencia e nao gerou vendas nem ICP qualificado.") is False

    db = SessionLocal()
    try:
        tid = _make_tenant(db, "blk")
        pid = f"blk_{uuid.uuid4().hex[:6]}"
        init_research_project(db, tenant_id=tid, slug=pid, name="Blk", category="B2B", charter=_make_charter(tid, pid))
        with pytest.raises(PermissionError):
            ingest_voc_signals(
                db, tenant_id=tid, project_id=pid,
                signals=[VocSignal(
                    platform="reddit", catalog_source_id="reddit_data_api",
                    source_url="https://reddit.com/r/marketing/1",
                    text="Discussao publica no Reddit sem permissao comercial.",
                    pseudonymized_author="rd_1234567890",
                )],
                permissions_verified=False,
            )
    finally:
        db.close()


def test_youtube_x_instagram_reviews_voc_and_platform_independence(monkeypatch):
    monkeypatch.delenv("APIFY_TOKEN", raising=False)
    with pytest.raises(PermissionError):
        collect_x_voc_apify(["consultoria b2b"], apify_token="")

    db = SessionLocal()
    try:
        tid = _make_tenant(db, "voc")
        pid = f"voc_{uuid.uuid4().hex[:6]}"
        init_research_project(db, tenant_id=tid, slug=pid, name="VoC Pilot", category="B2B", charter=_make_charter(tid, pid))

        with _youtube_mock_client() as yt_client:
            yt1 = collect_and_ingest_youtube_voc(
                db, tenant_id=tid, project_id=pid, queries=["agencia marketing"],
                api_key="fake_yt_key", client=yt_client,
            )
            yt2 = collect_and_ingest_youtube_voc(
                db, tenant_id=tid, project_id=pid, queries=["agencia marketing"],
                api_key="fake_yt_key", client=yt_client,
            )
        assert yt1["observations_created"] == 2
        assert yt2["observations_created"] == 0
        assert yt2["snapshots_deduplicated"] == 2

        fake_apify = _FakeApifyClient({
            "ds_x": [{
                "id": "tx1", "url": "https://x.com/user/status/1",
                "full_text": "Agencia prometeu leads mas nao deu resultado nenhum e so gerou trafego sem venda para @empresa.",
                "author": {"userName": "real_x_handle"},
                "createdAt": "Wed Oct 10 20:19:24 +0000 2026", "likeCount": 8,
            }],
            "ds_ig": [{
                "url": "https://www.instagram.com/p/abc/", "ownerUsername": "perfil_b2b",
                "caption": "Por que sua consultoria B2B perde tempo fazendo tudo sozinho sem processo comercial?",
                "latestComments": [{"id": "c1", "ownerUsername": "lead_real", "text": "Concordo, ja paguei caro em agencia que nao trouxe retorno real."}],
                "likesCount": 42,
            }],
        })
        rx = collect_and_ingest_x_voc(db, tenant_id=tid, project_id=pid, queries=["agencia"], apify_client=fake_apify)
        rig = collect_and_ingest_instagram_voc(db, tenant_id=tid, project_id=pid, targets=["perfil_b2b"], apify_client=fake_apify)
        assert rx["observations_created"] == 1
        assert rig["observations_created"] == 2

        def _rev_handler(request: httpx.Request) -> httpx.Response:
            if request.url.path == "/robots.txt":
                return httpx.Response(404)
            if request.url.path == "/blocked":
                return httpx.Response(200, text="<html><body><div class='cf-turnstile'>Verify</div></body></html>")
            return httpx.Response(200, text="<html><head><title>Reviews</title></head><body><p>A consultoria demorou para responder e o escopo nao ficou claro antes da assinatura.</p></body></html>")

        def _rev_fetch(url: str):
            with httpx.Client(transport=httpx.MockTransport(_rev_handler)) as c:
                return fetch_public_url(url, client=c)

        with pytest.raises(BlockedCaptureError):
            collect_and_ingest_public_reviews(db, tenant_id=tid, project_id=pid, url="https://reviews.example.org/blocked", fetcher=_rev_fetch)
        rrev = collect_and_ingest_public_reviews(db, tenant_id=tid, project_id=pid, url="https://reviews.example.org/ok", fetcher=_rev_fetch)
        assert rrev["observations_created"] == 1

        coded = auto_code_project_observations(db, tenant_id=tid, project_id=pid)
        assert coded["codes_created"] >= 6

        bundle = load_study_bundle(db, tid, pid)
        src_cat = {s.id: s.catalog_source_id for s in bundle["sources"]}
        obs_yt = [o.id for o in bundle["observations"] if src_cat[o.source_id] == "youtube_public_voc"]
        obs_x = [o.id for o in bundle["observations"] if src_cat[o.source_id] == "x_social_licensed"]
        for o in bundle["observations"]:
            assert o.pseudonymized_author is not None
            assert "@" not in o.excerpt
            assert "joao@corp.com.br" not in o.excerpt

        # 2 videos do YouTube = 1 origem -> REJEITADO
        with pytest.raises(ValueError):
            register_claim(db, tenant_id=tid, project_id=pid, statement="YouTube sozinho corrobora frustracao.",
                           knowledge_state=KnowledgeState.CORROBORATED, supporting_observation_ids=obs_yt)

        # YouTube + X = 2 origens independentes -> ACEITO
        clm = register_claim(
            db, tenant_id=tid, project_id=pid,
            statement="Comentarios publicos no YouTube e no X relatam frustracao com agencias que nao geram vendas.",
            knowledge_state=KnowledgeState.CORROBORATED, supporting_observation_ids=[obs_yt[0], obs_x[0]],
            deliverable_id="01_consumer_intelligence",
            limitations="Netnografia publica; nao comprova WTP nem representatividade B2B.", is_critical=True,
        )
        assert sorted(clm["independent_source_ids"]) == ["social_voc:x_social_licensed", "social_voc:youtube_public_voc"]

        register_segment(db, tenant_id=tid, project_id=pid, name="PMEs B2B Servicos", limitations="VoC publico sem entrevistas primarias.")
        register_counterclaim(
            db, tenant_id=tid, project_id=pid, claim_id=clm["claim_id"], observation_id=obs_yt[0],
            contradiction_type="voc_audience_bias", severity="high",
            resolution_notes="Comentaristas de redes sociais nao equivalem necessariamente aos decisores que pagam R$ 10.000.",
        )
        review_claim_human(db, tenant_id=tid, project_id=pid, claim_id=clm["claim_id"], reviewer_name="Igor (Fundador)", review_notes="Conferido.")
        g_res = evaluate_project_study_gate(db, tenant_id=tid, project_id=pid)
        assert g_res["evaluation"].passed is True
        assert g_res["inventory"]["has_social_voc_research"] is True
        assert any("Netnografia/VoC" in w and "NAO CORROBORADAS" in w for w in g_res["evaluation"].warnings)

        docs = render_study_deliverables_markdown(db, tenant_id=tid, project_id=pid)
        d1 = docs["01_consumer_intelligence.md"]
        assert "Voz do Mercado & Netnografia" in d1
        assert "WTP E DECISAO DE COMPRA NAO CORROBORADAS" in d1
        assert "youtube_public_voc" in d1
        assert "x_social_licensed" in d1
        assert "Spam Promo" not in d1
        assert "curso de vendas consultivas" not in d1.lower()
    finally:
        db.close()


def test_voc_cli_dispatch_smoke(monkeypatch):
    db = SessionLocal()
    try:
        tid = _make_tenant(db, "voccli")
        pid = f"voccli_{uuid.uuid4().hex[:6]}"
        init_research_project(db, tenant_id=tid, slug=pid, name="VoC CLI", category="B2B", charter=_make_charter(tid, pid))
    finally:
        db.close()

    monkeypatch.setattr("modules.pemee.study_cli.collect_and_ingest_youtube_voc", lambda *a, **kw: {"platform": "youtube", "observations_created": 1})
    monkeypatch.setattr("modules.pemee.study_cli.collect_and_ingest_x_voc", lambda *a, **kw: {"platform": "x", "observations_created": 1})
    monkeypatch.setattr("modules.pemee.study_cli.collect_and_ingest_public_reviews", lambda *a, **kw: {"platform": "reviews", "observations_created": 1})

    assert cli.main(["collect-youtube-voc", "--tenant-id", str(tid), "--project-id", pid, "--query", "b2b"], session_factory=SessionLocal) == 0
    assert cli.main(["collect-x-voc", "--tenant-id", str(tid), "--project-id", pid, "--query", "b2b"], session_factory=SessionLocal) == 0
    assert cli.main(["collect-reviews-url", "--tenant-id", str(tid), "--project-id", pid, "--url", "https://example.org/reviews"], session_factory=SessionLocal) == 0
