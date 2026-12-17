"""
Testes unitários e de integração da Fase 4 do PRISMA 2.0:
- Especialistas Stage-Gated Domínios IV–V (D10–D15) + orquestrador completo (D01–D15)
- ADR-04 (zero "dossiê") & ADR-05 (mixes 60/40 e 50/50 como experimental_initial_parameter / E4_hypothesis)
- Radar Prospectivo em 3 níveis (L1/L2/L3)
- Decision Learning Loop Causal (`record_experiment_outcome`, propagação `needs_review`, promoção `E2_corroborated`)
- Paginação `continuation_token` no `GooglePlayReviewsCollector` e modo `scale_10k` no `corpus_harvester`
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, PersonaStudy, Tenant, User
from database.marco_zero_models import PrismaEvidenceEdge, PrismaEvidenceNode
from modules.prisma_engine.collectors.app_reviews import GooglePlayReviewsCollector
from modules.prisma_engine.collectors.base import RawSignal
from modules.prisma_engine.collectors.query_planner import HarvestQueryPlan
from modules.prisma_engine.corpus_harvester import harvest_vertical_corpus
from modules.prisma_engine.decision_loop import get_decision_learning_summary, record_experiment_outcome
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.prospective_radar import build_prospective_radar
from modules.prisma_engine.specialists.orchestrator import (
    run_all_five_domains_pipeline,
    run_domains_iv_to_v_pipeline,
)


def _sample_evidences() -> List[Dict[str, Any]]:
    return [
        {
            "code": "EV-001",
            "platform": "reclame_aqui",
            "territory": "experiencias",
            "evidence_type": "objecao",
            "source_url": "https://www.reclameaqui.com.br/omie/suporte-1/",
            "excerpt": "Não quero contratar outro sistema caro se minha equipe já usa WhatsApp e planilha.",
            "licence_basis": "public_url",
        },
        {
            "code": "EV-002",
            "platform": "google_play",
            "territory": "experiencias",
            "evidence_type": "dor",
            "source_url": "https://play.google.com/store/apps/details?id=com.crm.pme",
            "excerpt": "Suporte demora na implantação do CRM e integração com WhatsApp falha toda semana.",
            "licence_basis": "public_url",
        },
        {
            "code": "EV-003",
            "platform": "youtube",
            "territory": "voz_consumidor",
            "evidence_type": "dor",
            "source_url": "https://www.youtube.com/watch?v=test1",
            "excerpt": "Pequena empresa perde margem e horas todo mês refazendo controle financeiro manual.",
            "licence_basis": "public_url",
        },
        {
            "code": "EV-004",
            "platform": "google_autocomplete",
            "territory": "busca",
            "evidence_type": "duvida",
            "source_url": "https://google.com/search?q=organizar+empresa",
            "excerpt": "como organizar pequena empresa com crm e financeiro",
            "licence_basis": "public_url",
        },
        {
            "code": "EV-005",
            "platform": "openalex",
            "territory": "mercado",
            "evidence_type": "mecanismo",
            "source_url": "https://openalex.org/W999",
            "excerpt": "Padronização de processos e LGPD reduzem falhas operacionais em pequenas empresas.",
            "licence_basis": "open_academic_api",
        },
    ]


def test_domains_iv_v_d10_to_d15_and_adr04_adr05_compliance():
    bundle = run_all_five_domains_pipeline(
        briefing={
            "brand_name": "Vértice",
            "cidade": "Feira de Santana",
            "oferta": "Estruturação operacional white-label com CRM, projetos e financeiro para PMEs",
            "bio": "Marketing técnico para grandes profissionais.",
            "dor_principal": "Desorganização operacional e planilhas soltas",
            "desejo_principal": "Operação previsível",
        },
        evidences=_sample_evidences(),
        persona_v2={"subpersonas": [{"name": "PME sobrecarregada", "sample_size": 9}]},
        market_v2={"indirect_competitors": ["Omie", "ClickUp"]},
        brand_system={"voice_pillars": ["Clareza técnica"]},
        enrichment_v2={
            "seo": {
                "total_organic_results": 8,
                "top_pages_analyzed": [
                    {"domain": "omie.com.br", "url": "https://omie.com.br", "position": 1, "h1": "ERP PME", "pricing_mentions": ["R$ 199,00"], "scrape_status": "ok"}
                ],
            }
        },
        research_charter={
            "modality": "market_scan",
            "scope_divergence": {"divergent": False, "reasons": []},
            "evidence_classes": {"C_secondary": 1, "D_digital": 4},
        },
    )

    serialized = json.dumps(bundle, ensure_ascii=False)
    assert "dossiê" not in serialized.lower()

    d4 = bundle["domains_iv_v"]["domain_iv_strategy"]["dimensions"]
    d5 = bundle["domains_iv_v"]["domain_v_growth"]["dimensions"]

    # D10: 6 pilares + ERRC + rebaixamento sem A_primary/B_internal
    opp0 = d4["D10"]["opportunities"][0]
    assert set(opp0["six_pillars"].keys()) == {"demanda", "insatisfacao", "economia", "competicao", "capacidade", "potencial"}
    assert opp0["validation_status"] != "oportunidade_validada_comercialmente"
    assert set(d4["D10"]["errc_matrix"].keys()) >= {"eliminar", "reduzir", "elevar", "criar", "guardrail"}

    # D11: 2 alternativas x 8 campos + CEPs
    assert len(d4["D11"]["positioning_alternatives"]) == 2
    assert len(d4["D11"]["category_entry_points"]) >= 3

    # D12: 7 elementos + Muniz & O'Guinn
    assert set(d4["D12"]["seven_elements"]["comunidade"].keys()) == {
        "consciencia_compartilhada",
        "rituais_tradicoes",
        "responsabilidade_mutua",
    }

    # D13 & D14: multicanal + 6 blocos + ADR-05
    assert d5["D13"]["social_only_rejected"] is True
    assert len(d5["D13"]["recommended_channels"]) >= 6
    d14 = d5["D14"]
    for key in ("A_plataforma_mensagens", "B_arquitetura_editorial", "C_linhas_argumentativas", "D_calendario_integrado", "E_cronograma_execucao", "F_arquitetura_oferta"):
        assert key in d14
    assert set(d14["communication_governance"]["allowed_classes"].keys()) == {"fato", "resultado_observado", "estimativa", "hipotese_comunicacao"}
    assert d14["allocation_parameters"]["brand_vs_activation_split"]["status"] == "experimental_initial_parameter"
    assert d14["allocation_parameters"]["brand_vs_activation_split"]["epistemic_level"] == "E4_hypothesis"
    assert d14["allocation_parameters"]["olavo_mix"]["status"] == "experimental_initial_parameter"

    # D15: 3 horizontes + baseline E5_unknown + design causal
    assert set(d5["D15"]["three_horizons"].keys()) == {"H1_memoria_marca", "H2_demanda_comportamento", "H3_desempenho_economico"}
    assert d5["D15"]["causal_experiments_plan"][0]["baseline_status"] == "E5_unknown"
    assert d5["D15"]["causal_experiments_plan"][0]["causal_design"] == "randomized_holdout_or_ab"


def test_domains_iv_v_propagates_scope_divergence_block():
    d45 = run_domains_iv_to_v_pipeline(
        briefing={"brand_name": "Vértice"},
        evidences=_sample_evidences(),
        domains_i_iii={},
        research_charter={
            "modality": "market_scan",
            "scope_divergence": {"divergent": True, "reasons": ["Escopo divergente"]},
        },
    )
    assert d45["global_status"] == "blocked"
    assert d45["domain_iv_strategy"]["stage_gate"]["status"] == "blocked"
    assert d45["domain_v_growth"]["stage_gate"]["status"] == "blocked"
    assert d45["domain_v_growth"]["stage_gate"]["epistemic_cap"] == "E4_hypothesis"


def test_prospective_radar_has_three_populated_levels():
    bundle = run_all_five_domains_pipeline(
        briefing={"brand_name": "Vértice", "cidade": "Feira de Santana"},
        evidences=_sample_evidences(),
        enrichment_v2={"seo": {"top_pages_analyzed": [{"domain": "omie.com.br", "url": "https://omie.com.br", "position": 1, "h1": "ERP PME"}]}},
        research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False}},
    )
    radar = build_prospective_radar(
        briefing={"cidade": "Feira de Santana"},
        evidences=_sample_evidences(),
        domains_i_iii=bundle["domains_i_iii"],
        domains_iv_v=bundle["domains_iv_v"],
        lake_summary={"total": 10000},
    )
    levels = radar["levels"]
    assert levels["L1_mercado_competitivo"]["count"] >= 1
    assert levels["L2_tecnologico_regulatorio"]["count"] >= 1
    assert "horizons" in str(levels["L3_estrategico_sinais_fracos"]).lower() or levels["L3_estrategico_sinais_fracos"]["experiments_monitored"] >= 1


def _in_memory_db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    user = User(email="auditor@vertice.test", name="Auditor", hashed_password="x", role="client", is_active=True)
    db.add(user)
    db.flush()
    tenant = Tenant(owner_id=user.id, name="Vértice", social_handle="@vertice_test", niche="ops_crm_pme")
    db.add(tenant)
    db.flush()
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="Estudo #287",
        status="complete",
        platforms_config={"method": "PRISMA", "depth": "profundo"},
    )
    db.add(study)
    db.commit()
    return db, study


def test_decision_loop_refutation_propagates_needs_review_and_validation_promotes():
    db, study = _in_memory_db()
    try:
        dec = PrismaEvidenceNode(
            study_id=study.id,
            tenant_id=study.tenant_id,
            node_code="DEC:POS-01",
            node_type="decision",
            evidence_class="derived",
            epistemic_level="E4_hypothesis",
            dimension_code="D11",
            label="Posicionamento focado em CRM",
            status="active",
        )
        db.add(dec)
        db.commit()

        res_ref = record_experiment_outcome(
            db,
            study_id=study.id,
            experiment_code="EXP-01",
            outcome="refuted",
            metric_observed="Conversão 2% (< meta 12%)",
            sample_size=25,
            target_decision_code="DEC:POS-01",
            notes="Ticket sem validação em entrevista.",
        )
        assert res_ref["outcome"] == "refuted"
        assert "DEC:POS-01" in res_ref["affected_nodes"]
        assert "DEC:POS-01" in res_ref["summary"]["decisions_needs_review_codes"]

        res_val = record_experiment_outcome(
            db,
            study_id=study.id,
            experiment_code="EXP-02",
            outcome="validated",
            metric_observed="Conversão 18% (n=30)",
            sample_size=30,
            target_decision_code="DEC:POS-01",
            notes="Oferta modular validada.",
        )
        assert res_val["outcome"] == "validated"
        db.refresh(dec)
        assert dec.epistemic_level == "E2_corroborated"
        assert dec.status == "active"
        summary = get_decision_learning_summary(db, study_id=study.id)
        assert summary["experiments_total"] == 2
        assert summary["empirical_validation_rate"] == 0.5
    finally:
        db.close()


def test_app_reviews_pagination_with_continuation_token(tmp_path: Path):
    calls: List[Any] = []

    def fake_search(q, **kwargs):
        return [{"appId": "com.omie.app", "title": "Omie"}]

    def fake_reviews(app_id, **kwargs):
        tok = kwargs.get("continuation_token")
        calls.append(tok)
        if tok is None:
            return ([{"content": f"Avaliação página 1 número {i} do aplicativo", "score": 2} for i in range(10)], "page_2_tok")
        return ([{"content": f"Avaliação página 2 número {i} do aplicativo", "score": 2} for i in range(10)], None)

    col = GooglePlayReviewsCollector(search_fn=fake_search, reviews_fn=fake_reviews, cache_dir=tmp_path / "gp")
    res = col.collect(["Omie"], limit_per_query=1000, use_cache=False)
    assert "page_2_tok" in calls
    assert len(res.signals) >= 12


def test_corpus_harvester_scale_10k_expands_app_catalog(tmp_path: Path):
    captured_queries: List[str] = []

    class _RecordingAppCol:
        def collect(self, queries, **kwargs):
            captured_queries.extend(queries)

            class _R:
                status = "ok"
                signals = [
                    RawSignal(
                        platform="google_play",
                        territory="experiencias",
                        source_url="https://play.google.com/store/apps/details?id=com.omie",
                        source_title="Omie",
                        query="Omie",
                        text="Precisamos organizar a pequena empresa sem retrabalho nas planilhas financeiras.",
                        signal_class="buyer_review",
                    )
                ]
            return _R()

    plan = HarvestQueryPlan(
        vertical_id="ops_crm_pme",
        intent_detected="ops_crm_pme",
        pain_queries=["organizar pequena empresa", "sistema gestao"],
        competitor_queries=["Omie"],
        meta_ads_queries=[],
        seo_base_term="sistema gestao",
        seo_aliases=[],
        local_queries=[],
    )
    res = harvest_vertical_corpus(
        plan,
        lake=PrismaDataLake(lake_dir=tmp_path),
        include_secondary=False,
        include_commercial=False,
        scale_10k=True,
        gplay_collector=_RecordingAppCol(),  # type: ignore[arg-type]
        yt_fn=lambda *a, **k: [],
        reddit_fn=lambda *a, **k: ([], None),
    )
    assert len(captured_queries) >= 15
    assert res["lake_summary"]["total"] == 1
    assert isinstance(PrismaEvidenceEdge.__tablename__, str)
