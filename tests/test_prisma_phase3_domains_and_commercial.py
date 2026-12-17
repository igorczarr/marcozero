"""
Testes unitários e de integração da Fase 3 do PRISMA 2.0:
- Coletores Comerciais Tier 2/3 (`reclame_aqui_deep`, `ecommerce_reviews`, `gmaps_reviews`)
- Corpus Harvester com `include_commercial=True`
- Orquestrador de Especialistas Stage-Gated (Domínios I–III / D01–D09)
- Regra ADR-04 (zero "dossiê") e propagação de `scope_divergence` entre Stage Gates
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from modules.prisma_engine.collectors.base import RawSignal
from modules.prisma_engine.collectors.ecommerce_reviews import collect_ecommerce_buyer_signals
from modules.prisma_engine.collectors.gmaps_reviews import collect_gmaps_reviews
from modules.prisma_engine.collectors.query_planner import HarvestQueryPlan
from modules.prisma_engine.collectors.reclame_aqui_deep import collect_reclame_aqui_competitor
from modules.prisma_engine.corpus_harvester import harvest_vertical_corpus
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.specialists.orchestrator import run_domains_i_to_iii_pipeline


def test_reclame_aqui_deep_filters_noise_and_keeps_buyer_review():
    def fake_serper(q: str, num: int) -> List[Dict[str, Any]]:
        return [
            {
                "link": "https://www.reclameaqui.com.br/omie/cobranca-indevida-suporte-lento_abc123/",
                "title": "Omie - Cobrança indevida e suporte lento",
                "snippet": "Tentamos cancelar o plano de gestão financeira da empresa e o suporte demorou semanas.",
            },
            {
                "link": "https://pt.wikipedia.org/wiki/Omie",
                "title": "Wikipedia",
                "snippet": "Artigo enciclopédico sem valor comercial.",
            },
        ]

    sigs = collect_reclame_aqui_competitor("Omie", limit=5, vertical_id="ops_crm_pme", serper_fn=fake_serper)
    assert len(sigs) == 1
    assert sigs[0].platform == "reclame_aqui"
    assert sigs[0].signal_class == "buyer_review"
    assert sigs[0].epistemic_level == "E1_observed"
    assert sigs[0].vertical_id == "ops_crm_pme"


def test_ecommerce_reviews_combines_mlb_questions_and_amazon_br():
    def fake_http_get(url: str) -> Dict[str, Any]:
        if "sites/MLB/search" in url:
            return {
                "results": [
                    {"id": "MLB12345", "title": "Planilha CRM Gestão PME", "permalink": "https://produto.mercadolivre.com.br/MLB12345", "price": 197.0}
                ]
            }
        if "questions/search" in url:
            return {
                "questions": [
                    {
                        "text": "Esse sistema integra com WhatsApp e emite relatório financeiro mensal?",
                        "answer": {"text": "Sim, possui fluxo para equipe comercial e DRE."},
                    }
                ]
            }
        return {}

    def fake_serper(q: str, num: int) -> List[Dict[str, Any]]:
        return [
            {
                "link": "https://www.amazon.com.br/dp/B09TESTE",
                "title": "Gestão Operacional para Pequenas Empresas",
                "snippet": "Comprei buscando organizar processos da minha equipe e reduzir planilhas duplicadas.",
            }
        ]

    sigs = collect_ecommerce_buyer_signals(
        "sistema gestao pme",
        limit=6,
        vertical_id="ops_crm_pme",
        http_get=fake_http_get,
        serper_fn=fake_serper,
    )
    platforms = {s.platform for s in sigs}
    assert "mercado_livre" in platforms
    assert "amazon" in platforms
    assert all(s.signal_class == "buyer_review" for s in sigs)


def test_gmaps_reviews_maps_places_and_negative_ratings():
    def fake_post(endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        if endpoint == "places":
            return {
                "places": [
                    {
                        "title": "Consultoria Alfa Gestão",
                        "address": "Feira de Santana - BA",
                        "rating": 3.8,
                        "ratingCount": 42,
                        "cid": "99887766",
                    }
                ]
            }
        if endpoint == "reviews":
            return {
                "reviews": [
                    {
                        "rating": 2,
                        "snippet": "Implantação do CRM atrasou e ninguém respondeu nossas dúvidas no pós-venda.",
                    }
                ]
            }
        return {}

    sigs = collect_gmaps_reviews("consultoria gestao", location="Feira de Santana", serper_post=fake_post)
    assert len(sigs) == 1
    assert sigs[0].platform == "google_business"
    assert sigs[0].evidence_type == "objecao"
    assert sigs[0].signal_class == "buyer_review"


def test_corpus_harvester_includes_commercial_tier_when_enabled(tmp_path: Path):
    lake = PrismaDataLake(lake_dir=tmp_path)
    plan = HarvestQueryPlan(
        vertical_id="ops_crm_pme",
        intent_detected="ops_crm_pme",
        pain_queries=["organizar pequena empresa", "sair das planilhas"],
        competitor_queries=["Omie"],
        meta_ads_queries=["CRM PME"],
        seo_base_term="sistema gestao pequenas empresas",
        seo_aliases=["CRM PME"],
        local_queries=["consultoria gestao Feira de Santana"],
    )

    class _NoopAppCol:
        def collect_for_vertical(self, *args, **kwargs):
            return []

    class _NoopSecCol:
        def collect(self, *args, **kwargs):
            class _R:
                status = "empty"
                signals: List[RawSignal] = []
            return _R()

    res = harvest_vertical_corpus(
        plan,
        lake=lake,
        include_secondary=True,
        include_commercial=True,
        yt_fn=lambda *a, **k: [],
        gplay_collector=_NoopAppCol(),  # type: ignore[arg-type]
        reddit_fn=lambda *a, **k: ([], None),
        secondary_collector=_NoopSecCol(),  # type: ignore[arg-type]
        ra_fn=lambda comp, **k: [
            RawSignal(
                platform="reclame_aqui",
                territory="experiencias",
                source_url="https://www.reclameaqui.com.br/omie/suporte-teste/",
                source_title="Reclame Aqui Omie",
                query=comp,
                text="Cliente reclamou que o suporte demorou para configurar a integração financeira da empresa.",
                evidence_type="objecao",
                signal_class="buyer_review",
            )
        ],
        ecom_fn=lambda q, **k: [],
        gmaps_fn=lambda q, **k: [],
    )
    assert res["telemetry"]["commercial_tier_2_3"]["collected"] == 1
    assert res["cleaning"]["digital_silver_pt"] == 1


def _sample_evidences() -> List[Dict[str, Any]]:
    return [
        {
            "code": "EV-001",
            "platform": "reclame_aqui",
            "territory": "experiencias",
            "evidence_type": "objecao",
            "source_url": "https://www.reclameaqui.com.br/omie/teste/",
            "excerpt": "Não quero contratar outro sistema caro se minha equipe já se vira no WhatsApp e planilha.",
            "licence_basis": "public_url",
        },
        {
            "code": "EV-002",
            "platform": "youtube",
            "territory": "voz_consumidor",
            "evidence_type": "dor",
            "source_url": "https://www.youtube.com/watch?v=abc",
            "excerpt": "Nossa pequena empresa perde horas refazendo controle financeiro manual todo fechamento de mês.",
            "licence_basis": "public_url",
        },
        {
            "code": "EV-003",
            "platform": "google_autocomplete",
            "territory": "busca",
            "evidence_type": "duvida",
            "source_url": "https://google.com/search?q=organizar+empresa",
            "excerpt": "como organizar pequena empresa e equipe de vendas",
            "licence_basis": "public_url",
        },
        {
            "code": "EV-004",
            "platform": "openalex",
            "territory": "mercado",
            "evidence_type": "mecanismo",
            "source_url": "https://openalex.org/W123",
            "excerpt": "Padronização de processos em PMEs reduz retrabalho operacional conforme estudo empírico.",
            "licence_basis": "open_academic_api",
        },
    ]


def test_specialists_d01_to_d09_structure_and_adr04_compliance():
    bundle = run_domains_i_to_iii_pipeline(
        briefing={
            "brand_name": "Vértice",
            "cidade": "Feira de Santana",
            "oferta": "Estruturação operacional white-label com CRM, projetos e financeiro para PMEs",
            "bio": "Marketing técnico para grandes profissionais.",
            "dor_principal": "Desorganização operacional e planilhas soltas",
            "desejo_principal": "Operação previsível",
            "mecanismo": "Estruturação 80/20",
        },
        evidences=_sample_evidences(),
        persona_v2={
            "subpersonas": [{"name": "Dono de PME sobrecarregado", "sample_size": 9, "pain": "Planilhas"}],
            "emotions": ["sobrecarga", "frustração"],
            "unspoken": {"latent_pains": ["Falta de visibilidade financeira"]},
        },
        market_v2={"indirect_competitors": ["ClickUp", "Omie"]},
        brand_system={"voice_pillars": ["Clareza técnica"]},
        enrichment_v2={
            "seo": {
                "total_organic_results": 10,
                "top_pages_analyzed": [
                    {
                        "domain": "omie.com.br",
                        "url": "https://omie.com.br",
                        "position": 1,
                        "h1": "Sistema de Gestão ERP para PMEs",
                        "pricing_mentions": ["R$ 199,00"],
                        "has_guarantee_hint": True,
                        "scrape_status": "ok",
                    }
                ],
            }
        },
        research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False, "reasons": []}},
    )

    serialized = json.dumps(bundle, ensure_ascii=False)
    assert "dossiê" not in serialized.lower()

    d1 = bundle["domain_i_market"]["dimensions"]
    d2 = bundle["domain_ii_human"]["dimensions"]
    d3 = bundle["domain_iii_brand"]["dimensions"]

    assert len(d1["D01"]["pestel_matrix"]) == 7
    assert d1["D02"]["tam_sam_som"]["tam"]["status"] == "E5_unknown"
    assert len(d1["D03"]["five_groups"]["alternativas_nao_consumo"]) >= 1
    assert d2["D04"]["big_five_excluded"] is True
    assert d2["D04"]["language_planes"]["linguagem_busca_autocomplete"]["count"] == 1
    assert d2["D04"]["language_planes"]["linguagem_compra_avaliacoes"]["count"] == 1
    assert d2["D05"]["segments"][0]["epistemic_level"] == "E4_hypothesis"
    assert d2["D06"]["objection_cards"][0]["epistemic_level"] == "E1_observed"
    assert d3["D07"]["coherence_conflict_detected"] is True
    assert d3["D08"]["cbbe_metrics"]["conhecimento_espontaneo"]["epistemic_level"] == "E5_unknown"
    assert len(d3["D09"]["mechanism_ledger"]["scientific_literature_refs_class_c"]) == 1
    assert d3["D09"]["mechanism_ledger"]["proprietary_proof_available"] is False
    assert bundle["global_status"] == "exploratory_only"


def test_specialists_stage_gate_blocks_all_domains_on_scope_divergence():
    bundle = run_domains_i_to_iii_pipeline(
        briefing={"brand_name": "Vértice"},
        evidences=_sample_evidences(),
        research_charter={
            "modality": "market_scan",
            "scope_divergence": {
                "divergent": True,
                "reasons": ["Subnicho de branding diverge da oferta de CRM operacional."],
            },
        },
    )
    assert bundle["global_status"] == "blocked"
    assert bundle["research_director_gate"]["status"] == "blocked"
    assert bundle["domain_i_market"]["stage_gate"]["status"] == "blocked"
    assert bundle["domain_ii_human"]["stage_gate"]["status"] == "blocked"
    assert bundle["domain_iii_brand"]["stage_gate"]["status"] == "blocked"
    assert bundle["domain_iii_brand"]["stage_gate"]["epistemic_cap"] == "E4_hypothesis"
