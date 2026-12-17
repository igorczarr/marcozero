"""
Testes automatizados da Fase 1 — PRISMA Harvest 2.0 (Integridade, Isolamento PT-BR,
Query Planner Atômico, Higiene de Fontes e Fim do Short-Circuit Cego em `profundo`).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from database.connection import SessionLocal, engine
from database.marco_zero_models import PrismaCollectorRun, PrismaEvidence
from database.models import PersonaStudy, Tenant, User
from modules.persona_engine.niche_cache import NicheIntelligenceCache
from modules.prisma_engine.collectors.base import Collector, RawSignal
from modules.prisma_engine.collectors.query_planner import build_harvest_plan
from modules.prisma_engine.collectors.sources import (
    GoogleBusinessCollector,
    ReclameAquiCollector,
)
from modules.prisma_engine.lake import (
    PrismaDataLake,
    clean_bronze_to_silver,
    detect_language_fast,
)
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_engine.vector_store import PrismaVectorStore

SPANISH_CAEH6_COMMENTS = [
    'Me encantó la frase final: "Necesitas crear un negocio dependiente de los sistemas, no un negocio dependiente de las personas". Como siempre, gracias por tu contenido.',
    "Comencé el sabado 15/11/24 a montar una panaderia y estoy viendo muchos videos para tratar que tenga más posibilidades de éxito",
    "Yo solo quería dejar mi trabajo ahora tendré que competir con McDonalds.",
    "LO BUENO DE TODO ESTO ES QUE ME DI CUENTA QUE TENGO 58 AÑOS PERO SIGO SIENDO UN ADOLECENTE JAJAJA, COMO NO LEI ESTO HACE 30 AÑOS! GRACIAS AMIGO.",
    "Jaja la intro me identificó mucho, yo salí de mi trabajo porque no me valoraban y conocía el trabajo más que el gerente. Así que decidí crear mi propia empresa, a penas tengo 3 meses.",
    "Les doy un consejo , busquen una pequeña empresa donde trabajar , y no en un lugar donde tenga que hacer una sola cosa, gracias a hacer varias cosas dentro de un trabajo normal van",
]


def test_detect_language_blocks_all_spanish_caeh6_comments():
    title_es = "Cómo iniciar un PEQUEÑO negocio que no FRACASE y te haga financieramente libre"
    for comment in SPANISH_CAEH6_COMMENTS:
        assert detect_language_fast(comment, context_title=title_es) == "es", f"Falhou em detectar ES: {comment[:60]}"
        assert detect_language_fast(comment) == "es", f"Falhou sem título em detectar ES: {comment[:60]}"

    pt_samples = [
        "Já uso planilhas e WhatsApp, mas não consigo acompanhar todos os clientes e cobranças da empresa.",
        'Como as pessoas buscam ativamente: "organizar pequena empresa de serviços"',
        "Preciso de um sistema de gestão simples para controlar projetos e recebimentos.",
    ]
    for s in pt_samples:
        assert detect_language_fast(s) == "pt"

    assert (
        detect_language_fast(
            "This knee support really helped with recovery, though the straps would slip during heavy squats."
        )
        == "en"
    )


def test_clean_bronze_to_silver_filters_foreign_langs_and_tracks_signal_class():
    raw: List[RawSignal] = [
        RawSignal(
            platform="youtube",
            territory="voz_consumidor",
            source_url="https://www.youtube.com/watch?v=CaeH6BUROqU",
            source_title="Cómo iniciar un PEQUEÑO negocio que no FRACASE y te haga financieramente libre",
            query="organizar pequena empresa",
            text=txt,
            lang="pt",  # simula rótulo errado legado
            engagement=15,
        )
        for txt in SPANISH_CAEH6_COMMENTS
    ]
    raw.append(
        RawSignal(
            platform="reclame_aqui",
            territory="experiencias",
            source_url="https://www.reclameaqui.com.br/omie/reclamacao-1/",
            source_title="Suporte Omie",
            query="Omie",
            text="Não consigo cancelar a assinatura e o suporte da empresa demora muito para responder.",
            engagement=40,
            vertical_id="estruturacao_operacional_crm_pme",
        )
    )

    silver_pt, stats_pt = clean_bronze_to_silver(raw, allowed_langs=("pt",))
    assert stats_pt["foreign_lang_removed"] == 6
    assert stats_pt["silver_count"] == 1
    assert len(silver_pt) == 1
    assert silver_pt[0].platform == "reclame_aqui"
    assert silver_pt[0].signal_class == "buyer_review"
    assert silver_pt[0].vertical_id == "estruturacao_operacional_crm_pme"

    # Sem filtro explícito (compatibilidade S2), os sinais ES permanecem marcados como `es`
    silver_all, stats_all = clean_bronze_to_silver(raw)
    assert stats_all["foreign_lang_removed"] == 0
    assert stats_all["languages"].get("es") == 6


def test_query_planner_decouples_vrtice_offer_from_wrong_subniche():
    briefing = {
        "study_name": "Consultoria de Branding, Posicionamento Alto Ticket & Copywriting",
        "subniche_slug": "consultoria_branding_posicionamento_copy",
        "business_description": (
            "A Estrutura Empresarial organiza a operação de pequenas empresas de serviços em um ambiente "
            "digital integrado, conectando CRM, clientes, projetos, tarefas, equipe e financeiro."
        ),
        "unique_mechanism": "Método de Estruturação Operacional 80/20 em plataforma white label.",
        "main_objection_from_clients": "Já controlo minha empresa pelo WhatsApp e planilhas.",
        "keywords": ["como organizar uma pequena empresa", "CRM para pequenas empresas"],
        "geo_scope": "Feira de Santana",
    }
    plan = build_harvest_plan(briefing, tenant_niche="Marketing & Gestão", city="Feira de Santana")

    assert plan.vertical_id == "estruturacao_operacional_crm_pme"
    assert plan.intent_detected == "ops_crm_pme"
    assert "Consultoria de Branding" not in plan.seo_base_term
    assert all("," not in q and len(q.split()) <= 4 for q in plan.meta_ads_queries)
    assert any(comp in plan.competitor_queries for comp in ("Omie", "Conta Azul", "ClickUp", "Bling"))
    assert any("Feira de Santana" in q for q in plan.local_queries)


def test_reclame_aqui_and_google_business_reject_noise_domains(monkeypatch, tmp_path: Path):
    def fake_serper(query: str, *, num: int = 8, endpoint: str = "search", timeout: int = 10):
        if endpoint == "places":
            return [
                {
                    "title": "Vértice Consultoria Empresarial",
                    "rating": 4.9,
                    "ratingCount": 18,
                    "category": "Consultoria",
                    "address": "Feira de Santana - BA",
                    "website": "https://verticegestao.com.br",
                }
            ]
        if "reclameaqui.com.br" in query:
            return [
                {
                    "link": "https://blog.reclameaqui.com.br/diferencial-competitivo/",
                    "title": "Blog Reclame Aqui",
                    "snippet": "Dicas genéricas de blog para sua empresa se destacar no mercado.",
                },
                {
                    "link": "https://manual.reclameaqui.com.br/area-da-empresa",
                    "title": "Manual da empresa",
                    "snippet": "Como acessar a área da empresa no Reclame Aqui passo a passo.",
                },
                {
                    "link": "https://www.reclameaqui.com.br/unicesumar-centro-universitario-cesumar/doc-1/",
                    "title": "Unicesumar",
                    "snippet": "Reclamação sobre matrícula em curso universitário sem relação com CRM.",
                },
                {
                    "link": "https://www.reclameaqui.com.br/omie/dificuldade-implantacao-123/",
                    "title": "Omie ERP - Demora na implantação",
                    "snippet": "Contratei o sistema financeiro mas não consigo configurar o fluxo de cobranças.",
                },
            ]
        return [
            {
                "link": "https://www.google.com/goto?url=abc123",
                "title": "Redirect Google",
                "snippet": "Avaliação redirecionada sem utilidade para o estudo de concorrentes.",
            },
            {
                "link": "https://www.youtube.com/watch?v=M512StbO2FA",
                "title": "Video aleatorio",
                "snippet": "Vídeo do YouTube que não deveria entrar como ficha Google Meu Negócio.",
            },
            {
                "link": "https://consultoriaexemplo.com.br/depoimentos",
                "title": "Avaliação de cliente local",
                "snippet": "Excelente atendimento na implantação do CRM da nossa equipe em Feira de Santana.",
            },
        ]

    monkeypatch.setattr("modules.prisma_engine.collectors.sources._serper_search", fake_serper)

    ra = ReclameAquiCollector(cache_dir=tmp_path / "ra")
    ra_res = ra.collect(["Omie"], use_cache=False)
    assert len(ra_res.signals) == 1
    assert "omie/dificuldade-implantacao" in ra_res.signals[0].source_url
    assert ra_res.signals[0].signal_class == "buyer_review"

    gb = GoogleBusinessCollector(cache_dir=tmp_path / "gb")
    gb_res = gb.collect(["consultoria Feira de Santana"], use_cache=False)
    urls = [s.source_url for s in gb_res.signals]
    assert not any("google.com/goto" in u or "youtube.com" in u for u in urls)
    assert len(gb_res.signals) == 2


class _StubCollector(Collector):
    territory = "voz_consumidor"

    def __init__(self, source_name: str, **kwargs: Any):
        self.source = source_name
        super().__init__(**kwargs)
        self.called = 0

    def _collect_single_query(
        self, query: str, limit: int, context: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[RawSignal], Optional[str]]:
        self.called += 1
        return [
            RawSignal(
                platform=self.source,
                territory=self.territory,
                source_url=f"https://example.org/{self.source}/1",
                source_title=f"Relato {self.source}",
                query=query,
                text=f"Não consigo organizar clientes da empresa na planilha e preciso de sistema ({self.source}).",
                engagement=25,
            )
        ], None


def test_profundo_mode_does_not_skip_collectors_when_niche_lake_warm(monkeypatch, tmp_path: Path):
    lake = PrismaDataLake(lake_dir=tmp_path / "lake")
    # Pré-aquece >= 12 sinais na partição para testar que `profundo` NÃO corta os coletores
    warm_batch = [
        RawSignal(
            platform="youtube",
            territory="voz_consumidor",
            source_url=f"https://youtube.com/watch?v=warm{i}",
            source_title="Organizar empresa",
            query="organizar empresa",
            text=f"Não consigo controlar pagamentos e clientes sem planilha na minha pequena empresa #{i}.",
            lang="pt",
            engagement=30 + i,
            vertical_id="estruturacao_operacional_crm_pme",
        )
        for i in range(15)
    ]
    lake._merge_into_niche_silver("estruturacao_operacional_crm_pme", warm_batch)

    ensure_prisma_v3_s1_schema(engine, force=True)
    db = SessionLocal()
    t_id = None
    u_id = None
    try:
        import uuid
        tag = uuid.uuid4().hex[:8]
        u = User(
            email=f"phase1_{tag}@marcozero.test",
            hashed_password="x",
            role="client",
            name="Phase 1 Tester",
            is_active=True,
        )
        db.add(u)
        db.flush()
        u_id = u.id
        t = Tenant(
            owner_id=u.id,
            name=f"Teste Phase 1 Tenant {tag}",
            social_handle=f"@phase1_{tag}",
            niche="Gestão",
        )
        db.add(t)
        db.flush()
        t_id = t.id
        study = PersonaStudy(
            tenant_id=t.id,
            study_name="Estruturação Operacional",
            business_type="servico",
            business_description="Sistema CRM, projetos e financeiro para pequenas empresas de serviços.",
            unique_mechanism="Método 80/20 white label",
            main_objection_from_clients="Já uso WhatsApp e planilhas",
            audience_keywords=["organizar pequena empresa", "CRM pequenas empresas"],
            platforms_config={"depth": "profundo", "use_collector_cache": False},
        )
        db.add(study)
        db.flush()

        sources = [
            "google_autocomplete",
            "youtube",
            "reclame_aqui",
            "reddit",
            "amazon",
            "google_business",
            "instagram",
            "tiktok",
        ]
        stubs = {s: _StubCollector(s, cache_dir=tmp_path / f"c_{s}") for s in sources}
        monkeypatch.setattr("modules.prisma_engine.pipeline.build_default_collectors", lambda **kw: stubs)
        pipe = PrismaPipeline(db)
        pipe.lake = lake
        pipe.vector_store = PrismaVectorStore(chroma_dir=tmp_path / "chroma")
        pipe.niche_cache = NicheIntelligenceCache(cache_dir=str(tmp_path / "ncache"))
        briefing = pipe._extract_briefing_dict(study)
        evidences = pipe._run_phase_r(study, briefing, "profundo")

        assert len(evidences) >= 8
        assert pipe._lake_reused_signals >= 12
        for s_name, stub in stubs.items():
            assert stub.called >= 1, f"Coletor {s_name} foi pulado indevidamente em profundo!"
    finally:
        db.rollback()
        if t_id is not None:
            db.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == t_id).delete(synchronize_session=False)
            db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == t_id).delete(synchronize_session=False)
            db.query(PersonaStudy).filter(PersonaStudy.tenant_id == t_id).delete(synchronize_session=False)
            db.query(Tenant).filter(Tenant.id == t_id).delete(synchronize_session=False)
        if u_id is not None:
            db.query(User).filter(User.id == u_id).delete(synchronize_session=False)
        if t_id is not None or u_id is not None:
            db.commit()
        db.close()
