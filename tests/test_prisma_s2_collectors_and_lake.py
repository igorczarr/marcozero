"""
Testes automatizados do Sprint S2 — Coleta Unificada (9 Fontes), Data Lake Medalhão (DuckDB + Parquet),
Índice Vetorial Semântico (ChromaDB) e Controlador de Cota Apify Free Tier.
"""
from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import (
    ContentAsset,
    LibraryUsageRecord,
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaClaimFeedback,
    PrismaCollectorRun,
    PrismaEvidence,
    PrismaSuggestion,
)
from database.models import ClientBriefing, PersonaStudy, StrategicMap, Tenant, User
from database.studio_v3_models import StudioMetricSnapshot, StudioPlan, StudioPlanItem
from modules.persona_engine.niche_cache import NicheIntelligenceCache
from modules.prisma_engine.collectors.apify_budget import ApifyQuotaController
from modules.prisma_engine.collectors.base import (
    CircuitBreaker,
    Collector,
    RawSignal,
    hash_author,
    sanitize_public_text,
)
from modules.prisma_engine.collectors.sources import (
    InstagramPublicCollector,
    TikTokPublicCollector,
)
from modules.prisma_engine.lake import HAS_DUCKDB, PrismaDataLake
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.queue_manager import get_collector_health_panel
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_engine.vector_store import PrismaVectorStore
from routers.prisma_study import get_evidence, get_study_lake_analytics


@pytest.fixture()
def db_session():
    ensure_prisma_v3_s1_schema(engine, force=True)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def s2_workspace(db_session: Session, tmp_path: Path):
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"s2_lake_{tag}@marcozero.test",
        hashed_password="x",
        role="client",
        name="Dr. Eduardo S2",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Instituto Ortopedia S2 {tag}",
        social_handle=f"@ortopedia_{tag}",
        niche="Ortopedia Esportiva e Reabilitação",
        competitors=["@clinica_rival_s2"],
        falsa_crenca="Pacientes acreditam que toda dor no joelho exige cirurgia imediata",
    )
    db_session.add(tenant)
    db_session.flush()

    ent = AccountEntitlement(
        user_id=user.id,
        tenant_id=tenant.id,
        tier="studio",
        billing_status="active",
    )
    briefing = ClientBriefing(
        tenant_id=tenant.id,
        project_name=tenant.name,
        niche=tenant.niche,
        raw_data={
            "project_name": tenant.name,
            "niche": tenant.niche,
            "offer_description": "Reabilitação Articular Sem Cirurgia",
        },
    )
    db_session.add_all([ent, briefing])
    db_session.commit()
    db_session.refresh(tenant)

    tid = tenant.id
    uid = user.id
    yield user, tenant, tmp_path

    # Teardown limpo respeitando FKs e artefatos temporários do Lake
    study_ids = [s.id for s in db_session.query(PersonaStudy.id).filter(PersonaStudy.tenant_id == tid).all()]
    db_session.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.tenant_id == tid).delete(synchronize_session=False)
    claim_ids = [c.id for c in db_session.query(PrismaClaim.id).filter(PrismaClaim.tenant_id == tid).all()]
    if claim_ids:
        db_session.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(claim_ids)).delete(synchronize_session=False)
    db_session.query(PrismaClaim).filter(PrismaClaim.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(LibraryUsageRecord).filter(LibraryUsageRecord.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StudioMetricSnapshot).filter(StudioMetricSnapshot.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(ContentAsset).filter(ContentAsset.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StudioPlanItem).filter(StudioPlanItem.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StudioPlan).filter(StudioPlan.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StrategicMap).filter(StrategicMap.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PersonaStudy).filter(PersonaStudy.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(ClientBriefing).filter(ClientBriefing.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(AccountEntitlement).filter(AccountEntitlement.user_id == uid).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.id == tid).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == uid).delete(synchronize_session=False)
    db_session.commit()

    lake = PrismaDataLake()
    for layer in ("bronze", "silver"):
        t_dir = lake.lake_dir / layer / f"tenant={tid}"
        if t_dir.exists():
            shutil.rmtree(t_dir, ignore_errors=True)
    vs = PrismaVectorStore()
    try:
        client, _ = vs._ensure_chroma()
        for sid in study_ids:
            try:
                client.delete_collection(f"prisma_study_{sid}")
            except Exception:
                pass
    except Exception:
        pass


class _FlakyCollector(Collector):
    source = "flaky_test"
    territory = "voz_consumidor"

    def __init__(self, fail_times: int = 1, **kwargs: Any):
        super().__init__(**kwargs)
        self.fail_times = fail_times
        self.calls = 0

    def _collect_single_query(
        self, query: str, limit: int, context: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[RawSignal], Optional[str]]:
        self.calls += 1
        if self.calls <= self.fail_times:
            raise ConnectionError("Falha transitória simulada")
        return [
            RawSignal(
                platform=self.source,
                territory=self.territory,
                source_url="https://example.org/post/1",
                source_title="Discussão Pública",
                query=query,
                text=f"Contato joao@gmail.com ou (11) 98888-7777 com @handle_pessoal sobre {query} muito importante.",
                author_hash=hash_author("joao_silva"),
                engagement=35,
            )
        ], None


def test_collector_contract_retry_cache_and_circuit_breaker(tmp_path: Path):
    """Valida retry automático, cache por query, sanitização LGPD e abertura do CircuitBreaker."""
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout_s=60)
    col = _FlakyCollector(
        fail_times=1,
        max_retries=2,
        retry_backoff_s=0.01,
        cache_dir=tmp_path / "cache",
        circuit_breaker=cb,
    )

    # 1ª chamada: falha na tentativa 1, recupera no retry (tentativa 2) e higieniza PII
    res1 = col.collect(["fisioterapia esportiva"], limit_per_query=5, use_cache=True)
    assert res1.status == "ok"
    assert res1.coverage == 1.0
    assert res1.cache_hit is False
    assert col.calls == 2
    sig = res1.signals[0]
    assert "[e-mail protegido]" in sig.text
    assert "[telefone protegido]" in sig.text
    assert "[usuário]" in sig.text
    assert sig.author_hash.startswith("au_") and "joao" not in sig.author_hash

    # 2ª chamada idêntica: deve retornar do cache sem nova chamada externa
    res2 = col.collect(["fisioterapia esportiva"], limit_per_query=5, use_cache=True)
    assert res2.status == "ok"
    assert res2.cache_hit is True
    assert col.calls == 2

    # 3ª etapa: falhas consecutivas disparam o CircuitBreaker -> `status == "degraded"`
    always_fail = _FlakyCollector(
        fail_times=99,
        max_retries=0,
        retry_backoff_s=0.01,
        cache_dir=tmp_path / "cache2",
        circuit_breaker=cb,
    )
    r_err1 = always_fail.collect(["q1"], use_cache=False)
    r_err2 = always_fail.collect(["q2"], use_cache=False)
    assert r_err1.status == "error"
    assert r_err2.status == "error"
    assert cb.is_open("flaky_test") is True

    r_deg = always_fail.collect(["q3"], use_cache=False)
    assert r_deg.status == "degraded"
    assert r_deg.degradation_reason == "circuit_breaker_open"


def test_apify_quota_controller_competitor_priority_and_degradation(tmp_path: Path, monkeypatch):
    """Valida priorização de concorrentes, reserva de 20% da cota mensal e degradação transparente."""
    budget_file = tmp_path / "apify_budget.json"
    qc = ApifyQuotaController(
        budget_file=budget_file,
        monthly_cap_usd=0.25,
        per_study_cap_usd=0.12,
        apify_token="apify_test_token_ok",
    )

    ordered = qc.prioritize_targets(
        competitor_targets=["@rival_direto_1", "@rival_direto_2"],
        keyword_targets=["reabilitacao joelho", "ortopedista"],
        max_total=3,
    )
    assert ordered == [
        ("@rival_direto_1", True),
        ("@rival_direto_2", True),
        ("reabilitacao joelho", False),
    ]

    # Alocação 1 e 2 para concorrentes no estudo 101 (2 x $0.06 = $0.12 == per_study_cap_usd)
    a1 = qc.request_allocation(source="instagram", target="@rival_direto_1", study_id=101, estimated_cost_usd=0.06, is_competitor=True)
    a2 = qc.request_allocation(source="tiktok", target="@rival_direto_1", study_id=101, estimated_cost_usd=0.06, is_competitor=True)
    assert a1.granted is True
    assert a2.granted is True

    # 3ª tentativa no mesmo estudo estoura `per_study_cap_usd`
    a3 = qc.request_allocation(source="instagram", target="@rival_direto_2", study_id=101, estimated_cost_usd=0.06, is_competitor=True)
    assert a3.granted is False
    assert a3.reason == "apify_study_budget_cap_reached"

    # Verifica degradação suave do `InstagramPublicCollector` quando cota do estudo esgotou
    monkeypatch.setattr(
        "modules.prisma_engine.collectors.sources._serper_search",
        lambda q, **kw: [
            {
                "link": "https://www.instagram.com/p/C9xyz/",
                "title": "Rival Direto Oficial",
                "snippet": "Nosso protocolo de fisioterapia avançada promete recuperação rápida sem cirurgia no joelho.",
            }
        ],
    )
    ig_col = InstagramPublicCollector(quota_controller=qc, cache_dir=tmp_path / "ig_cache")
    ig_res = ig_col.collect(
        ["@rival_direto_2"],
        limit_per_query=4,
        use_cache=False,
        context={"study_id": 101, "is_competitor": True, "allow_live_apify": True},
    )
    assert ig_res.status == "ok"
    assert len(ig_res.signals) == 1
    assert ig_res.degradation_reason == "apify_study_budget_cap_reached"

    # Em outro estudo (102), gasta mais $0.10 -> sobra $0.03 (< 20% de $0.25 = $0.05)
    a4 = qc.request_allocation(source="instagram", target="@rival_direto_2", study_id=102, estimated_cost_usd=0.10, is_competitor=True)
    assert a4.granted is True
    # Keyword genérica deve ser bloqueada pela reserva exclusiva de concorrentes!
    a_kw = qc.request_allocation(source="instagram", target="termo generico", study_id=102, estimated_cost_usd=0.02, is_competitor=False)
    assert a_kw.granted is False
    assert a_kw.reason == "apify_reserved_for_direct_competitors"

    # E tentativa de $0.06 quando sobram apenas $0.03 mensais aciona `apify_monthly_free_quota_exhausted`
    ig_res_month = ig_col.collect(
        ["@rival_direto_2"],
        limit_per_query=4,
        use_cache=False,
        context={"study_id": 102, "is_competitor": True, "allow_live_apify": True},
    )
    assert ig_res_month.degradation_reason == "apify_monthly_free_quota_exhausted"


def test_medallion_lake_bronze_to_silver_dedupe_spam_and_duckdb(tmp_path: Path):
    """Valida pipeline Bronze -> Silver (HTML, spam/bots, near-dup Jaccard >= 0.85, idioma e DuckDB SQL)."""
    assert HAS_DUCKDB is True, "DuckDB deve estar instalado e ativo no ambiente S2!"
    lake = PrismaDataLake(lake_dir=tmp_path / "lake")

    raw_batch = [
        # 1. Sinal válido em PT com HTML sujo
        RawSignal(
            platform="reddit",
            territory="voz_consumidor",
            source_url="https://reddit.com/r/brasil/1",
            source_title="Dor crônica no joelho",
            query="dor no joelho",
            text="<p>Já passei em três médicos e <b>não consigo</b> voltar a correr sem sentir muita dor no joelho.</p>",
            author_hash="au_123456",
            engagement=42,
        ),
        # 2. Quase-duplicata do sinal 1 na mesma plataforma (Jaccard de shingles >= 0.85) -> deve ser deduplicada!
        RawSignal(
            platform="reddit",
            territory="voz_consumidor",
            source_url="https://reddit.com/r/brasil/2",
            source_title="Dor crônica no joelho repost",
            query="dor no joelho",
            text="Já passei em três médicos e não consigo voltar a correr sem sentir muita dor no joelho!",
            author_hash="au_999999",
            engagement=10,
        ),
        # 3. Spam promocional / bot -> deve ser removido!
        RawSignal(
            platform="x",
            territory="voz_consumidor",
            source_url="https://x.com/spam/1",
            source_title="Bot",
            query="dor no joelho",
            text="Ganhe dinheiro rápido com pix na hora clique no link bit.ly/golpe123 agora mesmo!",
            engagement=1,
        ),
        # 4. Sinal curto/ruído -> deve ser removido!
        RawSignal(
            platform="youtube",
            territory="voz_consumidor",
            source_url="https://youtube.com/watch?v=1",
            source_title="Curto",
            query="dor no joelho",
            text="muito bom!!!",
            engagement=2,
        ),
        # 5. Sinal válido em Inglês (pesquisa internacional de benchmark)
        RawSignal(
            platform="amazon",
            territory="experiencias",
            source_url="https://amazon.com/dp/B001",
            source_title="Knee Brace Review",
            query="knee rehab",
            text="This knee support really helped with recovery, though the straps would slip during heavy squats.",
            author_hash="au_abcdef",
            engagement=28,
        ),
    ]

    silver, summary = lake.write_study_medallion(
        tenant_id=77,
        study_id=501,
        niche_name="Ortopedia Esportiva",
        raw_signals=raw_batch,
    )
    assert summary["duckdb_enabled"] is True
    assert summary["bronze_count"] == 5
    assert summary["spam_removed"] == 1
    assert summary["short_removed"] == 1
    assert summary["duplicates_removed"] == 1
    assert summary["silver_count"] == 2
    assert len(silver) == 2

    by_plat = {s.platform: s for s in silver}
    assert "<p>" not in by_plat["reddit"].text
    assert by_plat["reddit"].lang == "pt"
    assert by_plat["amazon"].lang == "en"

    # Consulta analítica via DuckDB sobre Parquet Silver do estudo
    agg = lake.query_study_silver_summary(tenant_id=77, study_id=501)
    assert agg["total"] == 2
    assert agg["by_platform"] == {"amazon": 1, "reddit": 1}

    # Verifica anonimização estrita LGPD na partição compartilhada do nicho (`author_hash == "anon"`)
    niche_rows = lake.read_niche_silver("Ortopedia Esportiva", limit=10)
    assert len(niche_rows) == 2
    assert all(r.author_hash == "anon" for r in niche_rows)


def test_vector_store_and_niche_intelligence_cache_lake_integration(tmp_path: Path):
    """Valida indexação e busca semântica no ChromaDB + ponte `NicheIntelligenceCache` <-> Data Lake."""
    vs = PrismaVectorStore(chroma_dir=tmp_path / "chroma")
    signals = [
        RawSignal(
            platform="youtube",
            territory="voz_consumidor",
            source_url="https://youtube.com/watch?v=abc",
            source_title="Medo de operar menisco",
            query="lesao menisco",
            text="Tenho pavor de fazer cirurgia no menisco e ficar seis meses parado sem trabalhar.",
            engagement=55,
            evidence_type="dor",
        ),
        RawSignal(
            platform="reclame_aqui",
            territory="experiencias",
            source_url="https://reclameaqui.com.br/clinica/1",
            source_title="Atendimento apressado",
            query="ortopedista",
            text="A consulta durou cinco minutos, o médico nem olhou a ressonância direito e já pediu cirurgia cara.",
            engagement=44,
            evidence_type="objecao",
        ),
    ]

    idx_res = vs.index_study_signals(
        study_id=9001,
        niche_name="Captação de Clientes para Negócios Locais e Advocacia",
        signals=signals,
        also_index_niche=True,
    )
    assert idx_res["backend"] == "chromadb"
    assert idx_res["indexed_study"] == 2
    assert idx_res["indexed_niche"] == 2

    hits_study = vs.semantic_search_study(9001, "medo de cirurgia e ficar parado", n_results=2)
    assert len(hits_study) >= 1
    assert "cirurgia" in hits_study[0]["text"].lower()

    hits_niche = vs.semantic_search_niche("Captação de Clientes para Negócios Locais e Advocacia", "consulta rápida sem olhar exame", n_results=2)
    assert len(hits_niche) >= 1

    ncache = NicheIntelligenceCache(cache_dir=str(tmp_path / "niche_json"))
    sync_info = ncache.sync_signals_to_lake("Nicho Fisio S2 Unico", signals)
    assert sync_info["silver_merged"] == 2
    lake_back = ncache.get_lake_signals("Nicho Fisio S2 Unico", limit=10)
    assert len(lake_back) >= 2
    assert all(item["author_hash"] == "anon" for item in lake_back)

    # Limpa partição de nicho criada no lake global pelo `sync_signals_to_lake`
    npath = Path(sync_info["niche_parquet"])
    if npath.parent.exists():
        shutil.rmtree(npath.parent, ignore_errors=True)


class _StaticPublicCollector(Collector):
    def __init__(
        self,
        source_name: str,
        territory_name: str,
        sample_texts: List[str],
        degradation: Optional[str] = None,
        **kwargs: Any,
    ):
        self.source = source_name
        self.territory = territory_name
        super().__init__(**kwargs)
        self._texts = sample_texts
        self._deg = degradation

    def _collect_single_query(
        self, query: str, limit: int, context: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[RawSignal], Optional[str]]:
        sigs = [
            RawSignal(
                platform=self.source,
                territory=self.territory,
                source_url=f"https://{self.source}.example.com/item/{i}",
                source_title=f"Fonte pública {self.source} #{i}",
                query=query,
                text=txt,
                engagement=35 + i * 5,
                evidence_type="objecao" if "cirurgia" in txt.lower() else "dor",
                context=f"Coleta unificada S2 ({self.source})",
            )
            for i, txt in enumerate(self._texts)
        ]
        return sigs[:limit], self._deg


def test_full_9_collectors_pipeline_and_lake_endpoint(db_session: Session, s2_workspace):
    """
    Critério de aceite S2 ponta a ponta:
    - Executa todas as 9 fontes no `PrismaPipeline` (>= 6 ativas, >= 90% sucesso).
    - Grava Parquet Bronze & Silver consultável via DuckDB (`GET /api/prisma/studies/{id}/lake`).
    - Popula `study.lake_path` e `PrismaEvidence` (`lang`, `licence_basis`, `lake_ref`).
    - Preserva 100% do contrato `v1` (`fase_p..fase_a`) e declara degradação em `confidence_report.limitations`.
    """
    user, tenant, tmp_path = s2_workspace

    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="Ortopedia Esportiva Sem Cirurgia",
        owner_name="Dr. Eduardo",
        owner_instagram=tenant.social_handle,
        business_type="saude",
        business_description="Clínica especializada em reabilitação biomecânica do joelho sem cirurgia.",
        price_range="R$ 2.800 a R$ 9.000",
        unique_mechanism="Protocolo Biomecânico Articular 4D",
        goals_short_term="Triplicar avaliações particulares qualificadas",
        main_objection_from_clients="Pacientes acham que toda dor grave no joelho exige cirurgia imediata",
        google_business_name="Instituto Ortopedia S2 São Paulo",
        audience_keywords=["tratamento dor no joelho sem cirurgia"],
        platforms_config={
            "method": "PRISMA",
            "depth": "profundo",
            "competitor_urls": "@clinica_rival_s2",
            "use_collector_cache": False,
        },
        status="queued",
    )
    db_session.add(study)
    db_session.commit()
    db_session.refresh(study)

    cdir = tmp_path / "pipe_cache"
    custom_9 = {
        "google_autocomplete": _StaticPublicCollector(
            "google_autocomplete",
            "demanda",
            [
                "Como tratar lesão no menisco e dor no joelho sem cirurgia imediata",
                "Fisioterapia biomecânica resolve dor grave no joelho sem operar?",
            ],
            cache_dir=cdir,
        ),
        "youtube": _StaticPublicCollector(
            "youtube",
            "voz_consumidor",
            [
                "Meu ortopedista falou que toda dor no joelho exige cirurgia, mas recuperei com reabilitação séria.",
                "Morria de medo da anestesia e do pós-operatório longo da cirurgia de joelho.",
            ],
            cache_dir=cdir,
        ),
        "reclame_aqui": _StaticPublicCollector(
            "reclame_aqui",
            "experiencias",
            [
                "Fui numa clínica popular de convênio, consulta de 4 minutos e empurraram cirurgia cara sem necessidade.",
                "Péssimo acompanhamento pós-consulta, ninguém explica o tratamento conservador da articulação.",
            ],
            cache_dir=cdir,
        ),
        "reddit": _StaticPublicCollector(
            "reddit",
            "voz_consumidor",
            [
                "Alguém aqui conseguiu voltar a correr com condromalácia grau 3 sem precisar de cirurgia no joelho?",
                "Gastei muito com palmilha genérica até encontrar fortalecimento biomecânico individualizado.",
            ],
            cache_dir=cdir,
        ),
        "amazon": _StaticPublicCollector(
            "amazon",
            "experiencias",
            [
                "Comprei joelheira articulada achando que evitaria cirurgia, mas só alivia por uma hora se não tratar a causa.",
            ],
            cache_dir=cdir,
        ),
        "google_business": _StaticPublicCollector(
            "google_business",
            "experiencias",
            [
                "Avaliação 5 estrelas: avaliação de 1 hora, explicaram minha ressonância e evitei a cirurgia no joelho.",
            ],
            cache_dir=cdir,
        ),
        "x": _StaticPublicCollector(
            "x",
            "voz_consumidor",
            [
                "Impressionante como qualquer dorzinha no joelho hoje já querem mandar direto pro centro cirúrgico.",
            ],
            cache_dir=cdir,
        ),
        "instagram": _StaticPublicCollector(
            "instagram",
            "concorrencia",
            [
                "Concorrente @clinica_rival_s2 prometendo alívio mágico em uma sessão sem avaliação funcional.",
            ],
            cache_dir=cdir,
        ),
        # 9ª fonte simula degradação controlada por cota do Apify esgotada (sem sinais, mas sem quebrar o estudo!)
        "tiktok": _StaticPublicCollector(
            "tiktok",
            "concorrencia",
            [],
            degradation="apify_study_budget_cap_reached",
            cache_dir=cdir,
        ),
    }

    pipe = PrismaPipeline(db_session)
    pipe.client = None
    pipe._custom_collectors = custom_9
    pipe.run(study.id)

    db_session.refresh(study)
    assert study.status == "complete"
    assert study.schema_version == 2
    assert study.lake_path and os.path.exists(study.lake_path)

    # 1. Painel de saúde das 9 fontes (>= 6 fontes com coleta real e >= 90% de execuções sem erro)
    panel = get_collector_health_panel(db_session, tenant_id=tenant.id, study_id=study.id)
    by_src = {s["source"]: s for s in panel["sources"]}
    expected_9 = {
        "google_autocomplete", "youtube", "reclame_aqui", "reddit",
        "amazon", "google_business", "x", "instagram", "tiktok",
    }
    assert expected_9.issubset(set(by_src.keys()))
    active_with_items = [s for s in expected_9 if by_src[s]["total_items"] > 0]
    assert len(active_with_items) >= 8  # Meta S2: >= 6 fontes ativas!
    non_error_runs = [s for s in expected_9 if by_src[s]["last_status"] in ("ok", "degraded")]
    assert (len(non_error_runs) / len(expected_9)) >= 0.90  # Meta S2: >= 90% de sucesso!
    assert by_src["tiktok"]["last_status"] == "degraded"

    # 2. Contrato v1 + v2 + transparência da degradação em `confidence_report.limitations`
    syn = study.synthesis_result
    for v1_key in ("fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a"):
        assert v1_key in syn
    limitations_joined = " | ".join(syn["confidence_report"]["limitations"])
    assert "tiktok" in limitations_joined and "apify_study_budget_cap_reached" in limitations_joined

    # 3. Evidências rastreáveis com colunas S2 (`lang`, `licence_basis`, `lake_ref`)
    ev_resp = get_evidence(
        study_id=study.id,
        territory=None,
        confidence=None,
        evidence_type=None,
        code=None,
        limit=50,
        offset=0,
        current_user=user,
        db=db_session,
    )
    assert ev_resp["total"] >= 12
    first_ev = ev_resp["items"][0]
    assert first_ev["lang"] in ("pt", "en", "es")
    assert first_ev["licence_basis"] == "public_osint_lgpd_anonymized"
    assert first_ev["lake_ref"] == study.lake_path

    # 4. Endpoint analítico DuckDB + busca semântica ChromaDB (`GET /api/prisma/studies/{id}/lake`)
    lake_resp = get_study_lake_analytics(
        study_id=study.id,
        q="medo de cirurgia no joelho",
        limit=5,
        current_user=user,
        db=db_session,
    )
    assert lake_resp["medallion"]["total"] >= 12
    assert len(lake_resp["medallion"]["by_platform"]) >= 8
    assert len(lake_resp["semantic_matches"]) >= 1
