"""
Testes automatizados da Fase 2 — PRISMA Harvest 2.0:
- youtube_deep (filtro PT-BR no título antes de baixar comentários + paginação)
- GooglePlayReviewsCollector (`buyer_review`, notas 1-5)
- reddit_deep (Arctic Shift `link_id` / subreddit escopado, remoção de `[deleted]`)
- SecondaryResearchCollector (OpenAlex `abstract_inverted_index`, IBGE -> Classe C)
- primary_ingestion (Classes A/B -> elevação de `modality` + `generate_field_instruments`)
- harvest_vertical_corpus (consolidação multi-fonte em DuckDB/Parquet com 0% espanhol)
"""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Dict, List

from database.connection import SessionLocal, engine
from database.marco_zero_models import (
    PrismaEvidence,
    PrismaEvidenceEdge,
    PrismaEvidenceNode,
)
from database.models import PersonaStudy, Tenant, User
from modules.prisma_engine.collectors.app_reviews import GooglePlayReviewsCollector
from modules.prisma_engine.collectors.base import RawSignal
from modules.prisma_engine.collectors.query_planner import HarvestQueryPlan
from modules.prisma_engine.collectors.reddit_deep import collect_reddit_deep
from modules.prisma_engine.collectors.secondary_research import (
    SecondaryResearchCollector,
    reconstruct_openalex_abstract,
)
from modules.prisma_engine.collectors.youtube_deep import extract_youtube_deep_signals
from modules.prisma_engine.corpus_harvester import harvest_vertical_corpus
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.primary_ingestion import (
    generate_field_instruments,
    ingest_structured_evidence,
)
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema


class _FakeYTExtractor:
    youtube = object()

    def _search_videos(self, query: str, **kw):
        return ["ES_VID_1", "PT_VID_2"]

    def _get_videos_details(self, video_ids):
        return {
            "ES_VID_1": {
                "title": "Cómo iniciar un PEQUEÑO negocio que no FRACASE",
                "description": "Consejos para emprendedores sobre cómo crear una empresa.",
            },
            "PT_VID_2": {
                "title": "Como organizar uma pequena empresa de serviços sem planilhas",
                "description": "Gestão financeira, CRM e clientes em um sistema simples.",
            },
        }

    def _get_comments(self, video_id, max_comments):
        return []


def test_youtube_deep_skips_spanish_videos_before_downloading_comments():
    downloaded_urls: List[str] = []

    def fake_dl(url: str, max_c: int):
        downloaded_urls.append(url)
        return [
            {
                "text": "Preciso muito sair das planilhas porque perco controle dos clientes toda semana.",
                "author": "empresario_br",
                "like_count": 42,
                "published_at": "2026-10-12",
            }
        ]

    sigs = extract_youtube_deep_signals(
        "organizar pequena empresa",
        extractor=_FakeYTExtractor(),  # type: ignore[arg-type]
        downloader_fn=fake_dl,
    )
    assert len(downloaded_urls) == 1
    assert "PT_VID_2" in downloaded_urls[0]
    assert "ES_VID_1" not in downloaded_urls[0]
    assert len(sigs) == 1
    assert sigs[0].signal_class == "spontaneous_voice"
    assert sigs[0].evidence_class == "D_digital"

    # Fallback via Serper quando YouTube API retorna vazio (429 quota exceeded)
    class _Quota429YTExtractor:
        youtube = object()

        def _search_videos(self, query: str, **kw):
            return []

        def _get_videos_details(self, video_ids):
            return {}

        def _get_comments(self, video_id, max_comments):
            return []

    sigs_fb = extract_youtube_deep_signals(
        "organizar pequena empresa",
        extractor=_Quota429YTExtractor(),  # type: ignore[arg-type]
        downloader_fn=fake_dl,
        serper_video_fn=lambda q, n: [
            {"video_id": "FB_PT_99", "title": "Como organizar uma empresa de serviços", "description": "Gestão simples"}
        ],
    )
    assert len(sigs_fb) == 1
    assert "FB_PT_99" in sigs_fb[0].source_url


def test_google_play_reviews_collector_maps_buyer_review_by_rating(tmp_path: Path):
    def fake_search(q: str, **kw):
        return [{"appId": "br.com.omie", "title": "Omie ERP"}]

    def fake_reviews(app_id: str, **kw):
        sf = kw.get("filter_score_with")
        if sf in (1, 2):
            return (
                [
                    {
                        "content": f"Nota {sf} estrelas: péssimo suporte para implantação, fiquei travado no cadastro financeiro e sem retorno.",
                        "score": sf,
                        "thumbsUpCount": 14,
                        "userName": "Carlos",
                        "at": "2026-11-01 10:00:00",
                    }
                ],
                None,
            )
        if sf == 3:
            return (
                [
                    {
                        "content": "Funciona para boletos, mas ainda é difícil acompanhar tarefas da equipe no dia a dia.",
                        "score": 3,
                        "thumbsUpCount": 5,
                        "userName": "Ana",
                        "at": "2026-11-02 10:00:00",
                    }
                ],
                None,
            )
        return (
            [
                {
                    "content": "Centralizou contas a pagar e fluxo de caixa da empresa com muita facilidade.",
                    "score": 5,
                    "thumbsUpCount": 20,
                    "userName": "Marcos",
                    "at": "2026-11-03 10:00:00",
                }
            ],
            None,
        )

    col = GooglePlayReviewsCollector(search_fn=fake_search, reviews_fn=fake_reviews, cache_dir=tmp_path / "gp")
    res = col.collect(["Omie"], limit_per_query=20, use_cache=False)
    assert res.status == "ok"
    assert len(res.signals) == 4
    by_type = {s.evidence_type for s in res.signals}
    assert {"objecao", "dor", "criterio"}.issubset(by_type)
    assert all(s.signal_class == "buyer_review" and s.evidence_class == "D_digital" for s in res.signals)


def test_reddit_deep_arctic_shift_link_id_and_deleted_filtering():
    calls: List[Dict[str, Any]] = []

    class _Resp:
        def __init__(self, payload: Dict[str, Any]):
            self.status_code = 200
            self._payload = payload

        def json(self):
            return self._payload

    def fake_get(url: str, params=None, headers=None, timeout=12):
        calls.append({"url": url, "params": params})
        return _Resp(
            {
                "data": [
                    {"id": "c1", "body": "[deleted]", "author": "a1"},
                    {"id": "c2", "body": "[removed]", "author": "a2"},
                    {
                        "id": "c3",
                        "body": "Aqui no escritório tentamos planilha mas perdemos orçamentos no WhatsApp toda semana.",
                        "author": "fundador_sp",
                        "score": 18,
                        "created_utc": 1730000000,
                        "permalink": "/r/empreendedorismo/comments/1n1etxa/c3/",
                    },
                ]
            }
        )

    sigs, deg = collect_reddit_deep(
        "organizar empresa",
        limit=10,
        threads_override=[("empreendedorismo", "1n1etxa", "https://www.reddit.com/r/empreendedorismo/comments/1n1etxa/", "Thread sobre financeiro manual")],
        get_fn=fake_get,
    )
    assert deg is None
    assert len(sigs) == 2
    assert calls[0]["params"]["link_id"] == "1n1etxa"
    assert all("[deleted]" not in s.text and "[removed]" not in s.text for s in sigs)


def test_secondary_research_openalex_and_ibge(tmp_path: Path):
    abstract = reconstruct_openalex_abstract({"CRM": [0], "improves": [1], "retention": [2], "in": [3], "SMEs": [4]})
    assert abstract == "CRM improves retention in SMEs"

    class _Resp:
        def __init__(self, payload):
            self.status_code = 200
            self._p = payload

        def json(self):
            return self._p

    def fake_http(url: str, params=None, headers=None, timeout=10):
        if "openalex.org" in url:
            return _Resp(
                {
                    "results": [
                        {
                            "display_name": "Operational CRM adoption in small service firms",
                            "publication_year": 2025,
                            "cited_by_count": 48,
                            "doi": "https://doi.org/10.1000/crm-sme",
                            "language": "en",
                            "abstract_inverted_index": {"Standardized": [0], "workflows": [1], "reduce": [2], "churn.": [3]},
                        }
                    ]
                }
            )
        if "ibge.gov.br" in url:
            return _Resp(
                {
                    "items": [
                        {
                            "titulo": "Pesquisa Anual de Serviços",
                            "introducao": "Empresas de pequeno porte concentram maior rotatividade quando operam sem controle formal.",
                            "link": "https://agenciadenoticias.ibge.gov.br/pas",
                            "data_publicacao": "2026-08-10",
                        }
                    ]
                }
            )
        return _Resp({})

    sec = SecondaryResearchCollector(http_get=fake_http, cache_dir=tmp_path / "sec")
    res = sec.collect(["CRM pequenas empresas"], limit_per_query=6, use_cache=False)
    assert res.status == "ok"
    assert {s.platform for s in res.signals} == {"ibge", "openalex"}
    assert all(s.evidence_class == "C_secondary" for s in res.signals)


def test_primary_ingestion_elevates_modality_and_generates_instruments(tmp_path: Path):
    ensure_prisma_v3_s1_schema(engine, force=True)
    db = SessionLocal()
    t_id = None
    u_id = None
    try:
        tag = uuid.uuid4().hex[:8]
        u = User(email=f"p2_{tag}@marcozero.test", hashed_password="x", role="client", name="Tester P2", is_active=True)
        db.add(u)
        db.flush()
        u_id = u.id
        t = Tenant(owner_id=u.id, name=f"Vrtice P2 {tag}", social_handle=f"@p2_{tag}", niche="Gestão")
        db.add(t)
        db.flush()
        t_id = t.id
        study = PersonaStudy(
            tenant_id=t.id,
            study_name="Estruturação Operacional",
            business_type="servico",
            platforms_config={"method": "PRISMA", "depth": "profundo"},
            synthesis_result={
                "briefing_summary": {"study_name": "Estruturação Operacional", "unique_mechanism": "Método 80/20"},
                "taxonomy": {"subniche_slug": "estruturacao_operacional_crm_pme"},
                "fase_s": {"positioning_options": [{"name": "Implantação Guiada", "core_promise": "Ordem operacional"}]},
                "fase_a": {"experiments": [{"experiment": "E1", "hypothesis": "H1", "metric": "CTR"}]},
                "stats": {"collector_runs": [], "lake_summary": {"bronze_count": 20}},
            },
        )
        db.add(study)
        db.flush()

        res = ingest_structured_evidence(
            db,
            study=study,
            source_class="A_primary",
            has_quant_experiment=True,
            lake=PrismaDataLake(lake_dir=tmp_path / "p2_lake"),
            items=[
                {
                    "platform": "interview",
                    "excerpt": "Entrevistado #1: Paguei 900 reais por mês num ERP complexo e minha equipe abandonou em 3 semanas.",
                    "participant_id": "entrevistado_01",
                },
                {
                    "platform": "maxdiff",
                    "excerpt": "Prioridade #1 no MaxDiff (68% dos votantes): implantação guiada com equipe em vez de tutorial gravado.",
                },
            ],
        )
        assert res["added_count"] == 2
        assert res["modality"] == "validated_intelligence"
        assert res["evidence_graph"]["nodes_count"] >= 4

        instruments = generate_field_instruments({"study_name": "Estruturação Operacional"})
        assert len(instruments["jtbd_switch_interview_guide"]) == 5
        assert len(instruments["maxdiff_survey_blueprint"]["items_to_prioritize"]) >= 4
    finally:
        db.rollback()
        if t_id is not None:
            db.query(PrismaEvidenceEdge).filter(
                PrismaEvidenceEdge.study_id.in_(db.query(PersonaStudy.id).filter(PersonaStudy.tenant_id == t_id))
            ).delete(synchronize_session=False)
            db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.tenant_id == t_id).delete(synchronize_session=False)
            db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == t_id).delete(synchronize_session=False)
            db.query(PersonaStudy).filter(PersonaStudy.tenant_id == t_id).delete(synchronize_session=False)
            db.query(Tenant).filter(Tenant.id == t_id).delete(synchronize_session=False)
        if u_id is not None:
            db.query(User).filter(User.id == u_id).delete(synchronize_session=False)
        if t_id is not None or u_id is not None:
            db.commit()
        db.close()


def test_harvest_vertical_corpus_integrates_sources_with_zero_spanish(tmp_path: Path):
    lake = PrismaDataLake(lake_dir=tmp_path / "harv_lake")
    plan = HarvestQueryPlan(
        vertical_id="estruturacao_operacional_crm_pme",
        intent_detected="ops_crm_pme",
        pain_queries=["organizar pequena empresa"],
        competitor_queries=["Omie"],
        seo_base_term="sistema gestao pequenas empresas",
    )

    fake_gp = GooglePlayReviewsCollector(
        search_fn=lambda q, **kw: [{"appId": "br.com.omie", "title": "Omie"}],
        reviews_fn=lambda aid, **kw: (
            [{"content": f"Faltam relatórios simples de projetos para nossa empresa #{kw.get('filter_score_with')}.", "score": kw.get("filter_score_with") or 2, "thumbsUpCount": 9, "userName": "U", "at": "2026-10-01"}],
            None,
        ),
        cache_dir=tmp_path / "gp_cache",
    )
    fake_sec = SecondaryResearchCollector(
        http_get=lambda url, **kw: type("R", (), {
            "status_code": 200,
            "json": lambda self: {"results": [{"display_name": "CRM SME Study", "publication_year": 2025, "cited_by_count": 30, "doi": "https://doi.org/10.1/a", "language": "en", "abstract_inverted_index": {"CRM": [0], "helps": [1]}}]} if "openalex" in url else {"items": []},
        })(),
        cache_dir=tmp_path / "sec_cache",
    )

    summary = harvest_vertical_corpus(
        plan,
        lake=lake,
        gplay_collector=fake_gp,
        yt_fn=lambda q, **kw: [
            RawSignal(
                platform="youtube",
                territory="voz_consumidor",
                source_url="https://youtube.com/watch?v=PT1",
                source_title="Como organizar pequena empresa",
                query=q,
                text="Eu já perdi orçamento por controlar tudo no WhatsApp sem sistema.",
                engagement=15,
            ),
            RawSignal(
                platform="youtube",
                territory="voz_consumidor",
                source_url="https://youtube.com/watch?v=CaeH6BUROqU",
                source_title="Cómo iniciar un PEQUEÑO negocio",
                query=q,
                text="Yo solo quería dejar mi trabajo ahora tendré que competir.",
                engagement=10,
            ),
        ],
        reddit_fn=lambda q, **kw: (
            [
                RawSignal(
                    platform="reddit",
                    territory="voz_consumidor",
                    source_url="https://www.reddit.com/r/empreendedorismo/1",
                    source_title="r/empreendedorismo",
                    query=q,
                    text="Não consigo acompanhar demandas de clientes quando a equipe cresce.",
                    engagement=20,
                )
            ],
            None,
        ),
        secondary_collector=fake_sec,
    )

    assert summary["cleaning"]["digital_foreign_removed"] == 1
    ls = summary["lake_summary"]
    assert ls["total"] >= 4
    assert "es" not in ls["by_lang"]
    assert ls["by_evidence_class"].get("C_secondary", 0) >= 1
    assert ls["by_signal_class"].get("buyer_review", 0) >= 1
