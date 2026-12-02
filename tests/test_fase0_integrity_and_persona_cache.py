"""
MARCO ZERO - Suíte de Testes da Fase 0 (Integridade de Dados, Radar Vivo e Blindagem de Persona VoC).

Valida:
1. Tolerância zero a oportunidades hardcoded/fakes no Radar (`purge_legacy_fake_opportunities` + `sync_real_opportunities_for_tenant`).
2. Promoção verificável de sinais reais do `ScoutItemHistory` preservando proveniência e URLs.
3. Cache de Inteligência de Nicho com anonimização LGPD, TTL e reuso de cache `deep` no modo `express`.
4. Isolamento de falhas por fonte no `UniversalDataCollector` (Amazon, YouTube, Reddit, X, Reclame Aqui, SEO).
5. Normalização de Amazon Reviews, Reddit e X no `DeepPersonaPipeline._load_and_flatten_comments`.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import pytest
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.marco_zero_models import Opportunity, ScoutItemHistory
from database.models import Tenant, User
from modules.persona_engine.deep_persona_pipeline import DeepPersonaPipeline
from modules.persona_engine.niche_cache import (
    NicheIntelligenceCache,
    anonymize_voc_payload,
    build_niche_cache_key,
)
from modules.persona_engine.universal_data_collector import UniversalDataCollector
from modules.radar.engine import (
    SCORING_VERSION_VERIFIED,
    purge_legacy_fake_opportunities,
    sync_real_opportunities_for_tenant,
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
def pilot_tenant(db_session: Session):
    """Cria tenant efêmero no nicho-piloto ('Marketing & Gestão') e limpa ao final."""
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"fase0_pilot_{tag}@marcozero.test",
        hashed_password="hashed_test_password",
        role="client",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Piloto Marco Zero {tag}",
        social_handle=f"@piloto_{tag}",
        niche="Marketing & Gestão",
    )
    db_session.add(tenant)
    db_session.commit()
    db_session.refresh(tenant)

    yield tenant

    # Limpeza explícita para não poluir o banco compartilhado
    db_session.query(Opportunity).filter(Opportunity.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(ScoutItemHistory).filter(ScoutItemHistory.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.id == tenant.id).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == user.id).delete(synchronize_session=False)
    db_session.commit()


def test_radar_purges_legacy_fake_opportunities_and_never_fabricates(db_session: Session, pilot_tenant: Tenant):
    """Garante que manchetes hardcoded antigas são removidas e nunca recriadas."""
    fake_rows = [
        Opportunity(
            tenant_id=pilot_tenant.id,
            title="Valor Econômico: Empresas de Marketing & Gestão com autoridade autoral faturam até 3.4x mais",
            summary="Fake legacy seed",
            opportunity_type="materia_jornal",
            evidence_sources=[],
            confidence_level="high",
            relevance_score=92.0,
            scoring_version="radar-v2",
            recommended_action={},
            suggested_formats=["Carrossel"],
            estimated_effort_minutes=30,
            hypothesis="Fake",
            primary_metric="contact_initiated",
            status="new",
        ),
        Opportunity(
            tenant_id=pilot_tenant.id,
            title="Google AdWords Pulse: Disparo de +210% nas buscas por 'Precificação por Valor'",
            summary="Fake legacy seed 2",
            opportunity_type="seo_adwords",
            evidence_sources=[],
            confidence_level="high",
            relevance_score=91.0,
            scoring_version="radar-v2",
            recommended_action={},
            suggested_formats=["Reels"],
            estimated_effort_minutes=25,
            hypothesis="Fake",
            primary_metric="contact_initiated",
            status="new",
        ),
    ]
    db_session.add_all(fake_rows)
    db_session.commit()

    purged = purge_legacy_fake_opportunities(db_session, pilot_tenant.id)
    assert purged == 2

    # Sem sinais reais no Scout e com allow_live_fetch=False: NÃO inventa nada
    opps = sync_real_opportunities_for_tenant(db_session, pilot_tenant.id, allow_live_fetch=False)
    assert opps == []


def test_radar_promotes_verified_scout_items_preserving_provenance(db_session: Session, pilot_tenant: Tenant):
    """Promove sinais reais do ScoutItemHistory mantendo URL e versão verificada."""
    now = datetime.now(timezone.utc)
    db_session.add_all([
        ScoutItemHistory(
            tenant_id=pilot_tenant.id,
            external_id=f"epmc_{pilot_tenant.id}_1",
            pillar="autoridade",
            title="Europe PMC: Estudo sobre confiança de consumidores em especialistas digitais",
            summary="Artigo revisado por pares analisando intenção de compra.",
            source="Europe PMC",
            source_url="https://europepmc.org/article/MED/38901234",
            format="Carrossel Analítico",
            hook="O que a ciência revela sobre autoridade digital.",
            why_it_works="Conecta diretamente ao nicho Marketing & Gestão.",
            analytics={"fit": 91, "items": [{"label": "DOI", "value": "10.1016/test"}]},
            cycle_number=1,
            cycle_day=1,
            captured_date=now.date(),
            captured_at=now,
        ),
        ScoutItemHistory(
            tenant_id=pilot_tenant.id,
            external_id=f"gnews_{pilot_tenant.id}_2",
            pillar="narrativa",
            title="Google Notícias: Pequenas empresas ampliam uso de vídeo curto para aquisição",
            summary="Tendência de adoção orgânica em serviços.",
            source="Google Notícias",
            source_url="https://news.google.com/articles/verified-002",
            format="Reels",
            hook="Por que o vídeo autoral está vencendo anúncios frios.",
            why_it_works="Reforça a tese de conteúdo orgânico.",
            analytics={"fit": 86, "items": []},
            cycle_number=1,
            cycle_day=1,
            captured_date=now.date(),
            captured_at=now,
        ),
    ])
    db_session.commit()

    opps = sync_real_opportunities_for_tenant(db_session, pilot_tenant.id, allow_live_fetch=False)
    assert len(opps) == 2
    for opp in opps:
        assert opp.scoring_version == SCORING_VERSION_VERIFIED
        assert opp.evidence_sources and opp.evidence_sources[0]["verified"] is True
        assert opp.evidence_sources[0]["url"].startswith("https://")
        assert "seo_data" not in (opp.recommended_action or {})


def test_niche_cache_anonymizes_pii_and_respects_ttl(tmp_path: Path):
    """Garante anonimização LGPD, cache hit, reuso de deep por express e expiração TTL."""
    cache = NicheIntelligenceCache(cache_dir=str(tmp_path), default_ttl_hours=24)
    raw = {
        "metadata": {"study_name": "Marketing & Gestão"},
        "amazon_reviews": [
            {"author": "joao.silva", "reviewer_name": "João Silva", "text": "Livro excelente, faltou prática."}
        ],
        "reddit_comments": [
            {"username": "u/marqueteiro_sp", "email": "x@y.com", "text": "Cansado de agência genérica."}
        ],
    }

    # Checa anonimização direta
    sanitized = anonymize_voc_payload(raw)
    assert sanitized["amazon_reviews"][0]["author"] == "anonimizado"
    assert sanitized["amazon_reviews"][0]["reviewer_name"] == "anonimizado"
    assert sanitized["reddit_comments"][0]["username"] == "anonimizado"
    assert sanitized["reddit_comments"][0]["email"] == "anonimizado"
    assert sanitized["amazon_reviews"][0]["text"] == "Livro excelente, faltou prática."

    key = cache.put("Marketing & Gestão", ["marketing digital", "posicionamento"], raw, mode="deep")
    assert key == build_niche_cache_key("Marketing & Gestão", ["posicionamento", "marketing digital"], mode="deep")

    # Hit no modo deep
    hit_deep = cache.get("Marketing & Gestão", ["marketing digital", "posicionamento"], mode="deep")
    assert hit_deep is not None
    assert hit_deep["metadata"]["cache_hit"] is True
    assert hit_deep["amazon_reviews"][0]["author"] == "anonimizado"

    # Express aproveita cache deep fresco do mesmo nicho
    hit_express = cache.get("Marketing & Gestão", ["marketing digital", "posicionamento"], mode="express")
    assert hit_express is not None
    assert hit_express["metadata"]["cache_source_mode"] == "deep"

    # TTL expirado -> miss
    miss_expired = cache.get("Marketing & Gestão", ["marketing digital", "posicionamento"], mode="deep", ttl_hours=0)
    assert miss_expired is None


def test_persona_collector_isolates_failures_and_caches_voc(tmp_path: Path):
    """Falha em X e Reclame Aqui não quebra a coleta; Amazon, YouTube, Reddit e SEO seguem intactos."""
    cache = NicheIntelligenceCache(cache_dir=str(tmp_path / "cache"))
    collector = UniversalDataCollector(output_dir=str(tmp_path / "out"), cache=cache, lazy_init=True)

    class _MockYT:
        def extract_multi(self, kws, language="pt", market="BR"):
            return {
                "all_comments": [
                    {"text": "Posto todo dia e não vendo nada", "author": "user1", "like_count": 12}
                ],
                "most_viewed": [],
                "most_relevant": [],
                "top_tags": ["marketing"],
                "top_headlines": ["Como vender no Instagram"],
            }

    class _MockAmazon:
        def extract(self, kw, products_limit=3, reviews_per_product=10):
            return {
                "reviews": [
                    {"text": "Queria um passo a passo real, não teoria vazia", "reviewer": "Maria", "rating": 3}
                ]
            }

    class _MockReddit:
        def extract(self, niche=None, keywords=None, target_count=120):
            return [{"text": "Como transformar seguidores em clientes pagantes?", "author": "dev_br", "likes": 19}]

    class _FailingX:
        def extract(self, keywords=None, target_count=80):
            raise RuntimeError("X rate limit / captcha")

    class _FailingRA:
        def extract(self, kw, max_complaints=30):
            raise TimeoutError("Reclame Aqui timeout")

    class _MockAutocomplete:
        def extract(self, kw):
            return [f"{kw} para pequenas empresas", f"{kw} como começar"]

    class _MockTrends:
        def extract(self, kw):
            return {"interest": "stable"}

    collector.yt_extractor = _MockYT()
    collector.amazon_extractor = _MockAmazon()
    collector.reddit_extractor = _MockReddit()
    collector.x_extractor = _FailingX()
    collector.ra_extractor = _FailingRA()
    collector.autocomplete = _MockAutocomplete()
    collector.trends = _MockTrends()
    # Desabilita os demais para teste determinístico
    collector.gmb_extractor = None
    collector.keyword_localizer = None
    collector.audience_intel = None

    config = {
        "keywords": ["marketing e gestão"],
        "mode": "deep",
        "use_cache": True,
        "platforms": {
            "youtube": True,
            "amazon": True,
            "reddit": True,
            "x": True,
            "reclame_aqui": True,
            "trends": True,
            "google_business": False,
            "audience_intelligence": False,
        },
    }

    out_path = collector.collect("Marketing & Gestão", config)
    data = json.loads(Path(out_path).read_text(encoding="utf-8"))

    diag = data["source_diagnostics"]
    assert diag["youtube_br"]["status"] == "ok" and diag["youtube_br"]["items_collected"] == 1
    assert diag["amazon_reviews"]["status"] == "ok" and diag["amazon_reviews"]["items_collected"] == 1
    assert diag["reddit"]["status"] == "ok" and diag["reddit"]["items_collected"] == 1
    assert diag["seo_and_trends"]["status"] == "ok" and diag["seo_and_trends"]["items_collected"] >= 2
    assert diag["x"]["status"] == "failed" and "captcha" in (diag["x"]["error"] or "")
    assert diag["reclame_aqui"]["status"] == "failed" and "timeout" in (diag["reclame_aqui"]["error"] or "")
    assert data["metadata"]["cache_hit"] is False

    # Segunda execução no modo express deve dar cache HIT instantâneo sem acionar extratores
    out_path_2 = collector.collect("Marketing & Gestão", {**config, "mode": "express"})
    data_2 = json.loads(Path(out_path_2).read_text(encoding="utf-8"))
    assert data_2["metadata"]["cache_hit"] is True
    assert data_2["amazon_reviews"][0]["reviewer"] == "anonimizado"


def test_deep_persona_pipeline_flattens_amazon_reddit_x():
    """Garante que Amazon, Reddit e X entram na normalização da esteira de síntese."""
    pipeline = DeepPersonaPipeline.__new__(DeepPersonaPipeline)
    raw = {
        "youtube_br": {"comments": [{"text": "Comentário YT", "like_count": 5}]},
        "amazon_reviews": [{"text": "Review Amazon real", "helpful_votes": 8, "product_title": "Livro X", "rating": 4}],
        "reddit_comments": [{"text": "Debate Reddit real", "likes": 15, "subreddit": "marketing"}],
        "x_comments": [{"text": "Opinião real no X", "favorite_count": 22}],
        "reclame_aqui_complaints": [{"text": "Reclamação real RA", "votes": 3}],
        "google_business_reviews": {"all_reviews_flat": [{"text": "Avaliação GMB", "stars": 5}]},
    }
    all_comments, counts, _, _, _ = pipeline._load_and_flatten_comments(raw)
    assert counts["YOUTUBE_BR"] == 1
    assert counts["AMAZON_REVIEWS"] == 1
    assert counts["REDDIT"] == 1
    assert counts["X"] == 1
    assert counts["RECLAME_AQUI"] == 1
    assert counts["GOOGLE_BUSINESS"] == 1
    assert len(all_comments) == 6
