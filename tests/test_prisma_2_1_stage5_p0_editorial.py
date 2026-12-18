"""
PRISMA 2.1 · Etapa 5: Testes determinísticos de correções P0 (D07, D15, D10/D11, Book & PDF sem truncamentos).
"""
from __future__ import annotations

import json
from types import SimpleNamespace

from modules.exports.prisma_book_pdf import (
    build_strategic_book_html,
    build_strategic_book_markdown,
    render_strategic_book_pdf_bytes,
)
from modules.prisma_engine.ai_synthesizer import build_study_bundle_v21, synthesize_domain2_from_bundle
from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
from modules.prisma_engine.specialists.domain3_brand import run_domain3_brand_specialist
from modules.prisma_engine.specialists.domain5_growth import (
    compute_two_proportion_sample_size,
    run_domain5_growth_specialist,
)
from modules.prisma_engine.specialists.orchestrator import run_all_five_domains_pipeline
from modules.prisma_engine.voc_classifier import build_voc_matrix_and_claims


def test_d07_brand_reality_gap_has_no_familiarity_contradiction_and_has_11_constructs():
    out = run_domain3_brand_specialist(
        briefing={"brand_name": "VRTICE", "oferta": "Estruturação operacional CRM/ERP para PMEs"},
        evidences=[],
        brand_system={},
        research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False}},
    )
    d07 = out.dimensions["D07"]
    serialized = json.dumps(d07, ensure_ascii=False).lower()
    assert "baixa familiaridade" not in serialized
    assert "desconhecido" in serialized
    assert len(d07["brand_diagnostic_11_constructs"]) == 11


def test_d15_statistical_power_and_three_measurement_tracks():
    n_arm = compute_two_proportion_sample_size(0.15, 0.08, alpha=0.05, power=0.80)
    assert 350 <= n_arm <= 400
    assert compute_two_proportion_sample_size(0.15, 0.15, alpha=0.05, power=0.80) < n_arm

    out = run_domain5_growth_specialist(
        briefing={"brand_name": "VRTICE"},
        evidences=[],
        domains_i_iii={},
        domain4_strategy={},
        research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False}},
    )
    d15 = out.dimensions["D15"]
    plan = d15["causal_experiments_plan"]
    by_type = {p["study_type"]: p for p in plan}
    assert set(by_type.keys()) == {"controlled_experiment", "pilot_test", "observational_monitoring"}
    assert by_type["controlled_experiment"]["sample_size_per_arm"] == n_arm
    assert by_type["controlled_experiment"]["total_sample_size"] == n_arm * 2
    assert by_type["pilot_test"]["minimum_sample_size"] == 20
    assert by_type["pilot_test"]["causal_design"] == "exploratory_pilot_not_causal"
    assert set(d15["measurement_tracks"].keys()) == {"pilot_tests", "controlled_experiments", "observational_monitoring"}


def test_book_and_pdf_render_full_domain2_audit_graph_without_truncations():
    long_dor = "Desorganização operacional severa com retrabalho diário em planilhas desconectadas e perda recorrente de histórico comercial no atendimento"
    evs = [
        SimpleNamespace(
            code="E001", platform="reclame_aqui", territory="experiencias", evidence_type="objecao",
            source_url="https://reclameaqui.com.br/omie/1", source_title="Reclame Aqui Omie",
            excerpt="Nao fechei porque a implantacao e o treinamento da equipe tomam muito tempo.", licence_basis="public_url",
        ),
        SimpleNamespace(
            code="E002", platform="google_play", territory="experiencias", evidence_type="objecao",
            source_url="https://play.google.com/store/apps/details?id=br.com.omie", source_title="Google Play · Omie (1★)",
            excerpt="[Omie · 1/5] Sistema trava ao emitir boleto e o suporte tecnico nao responde chamado.", licence_basis="public_url",
        ),
        SimpleNamespace(
            code="E003", platform="youtube", territory="voz_consumidor", evidence_type="dor",
            source_url="https://youtube.com/watch?v=1", source_title="Gestão PME",
            excerpt="Perdemos historico de vendas no WhatsApp e planilha nao aguenta controle operacional.", licence_basis="public_url",
        ),
    ]
    voc_res = build_voc_matrix_and_claims(evs, max_claims=2)
    bundle = build_study_bundle_v21(
        study_id=290, client_name="VRTICE", vertical_slug="estruturacao_operacional_crm_pme", modality="market_scan",
        briefing={"oferta": "Estruturação operacional white-label CRM/ERP para PMEs", "dor_principal": long_dor},
        corpus_manifest={"total_raw_records": 10620, "selected_sample_count": 3},
        voc_result=voc_res, evidences=evs,
    )
    deep_d2 = synthesize_domain2_from_bundle(bundle, use_llm=False).model_dump()
    all5 = run_all_five_domains_pipeline(
        briefing={"brand_name": "VRTICE", "oferta": "Estruturação operacional white-label CRM/ERP para PMEs", "dor_principal": long_dor},
        evidences=evs,
        research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False}},
        domain2_deep_output=deep_d2,
    )

    study = SimpleNamespace(
        id=290, parent_study_id=287, schema_version=2, study_name="Rebuild #290",
        business_description="Estruturação operacional CRM/ERP para PMEs", unique_mechanism="Método 80/20",
        subniche_slug="estruturacao_operacional_crm_pme", custom_niche_label="Estruturação Operacional & CRM PME",
        synthesis_result={
            "briefing_summary": {"brand_name": "VRTICE", "oferta": "Estruturação operacional white-label CRM/ERP para PMEs", "dor_principal": long_dor},
            "research_charter": {"modality": "market_scan", "scope_divergence": {"divergent": False, "scope_alignment_score": 1.0, "reasons": []}},
            "domains_i_iii": all5["domains_i_iii"],
            "domains_iv_v": all5["domains_iv_v"],
            "corpus_audit": {"by_relevance_tier": {"core_b2b": 4251, "adjacent_benchmark": 3010, "excluded": 2792, "quarantine": 567}, "duplicates_removed": 12, "quarantined_by_platform": {"reddit": 170}, "selected_max_platform_share": 0.5, "max_platform_share_limit": 0.5},
            "evidence_graph": {"nodes_count": 12, "edges_count": 16, "by_node_type": {"decision": 2}, "by_edge_type": {"informs": 2}, "isolated_nodes_count": 0, "orphan_decisions_count": 0, "contradicted_claims_count": 1, "chain_integrity_ratio": 1.0, "decision_lineage": {"DEC:POS-01": {"dimension": "D11", "claims": ["CLM:C-01"], "evidence_codes": ["E001"], "sources": ["reclame_aqui"], "has_contradictions": False}}},
            "audit": {"quality_gate": {"gate_level": "G1_EXPLORATORY", "dimensions": [{"dimension": "escopo", "label": "Escopo", "score": 100, "passed": True, "detail": "Escopo integralmente alinhado."}]}},
        },
    )
    tenant = SimpleNamespace(id=1, name="VRTICE", social_handle="@igorvrtice", niche="CRM PME")
    book = build_strategic_intelligence_book(study, tenant, evs, lake_summary={"total": 10620, "by_platform": {"google_play": 80}})
    assert book["version"] == "prisma_2.1_strategic_book"

    md = build_strategic_book_markdown(book)
    assert "dossiê" not in md.lower()
    assert "Escopo integralmente alinhado." in md
    assert "perda recorrente de histórico comercial no atendimento" in md
    assert "1. Matriz VoC de 8 Planos de Linguagem" in md
    assert "13. Plano de Validação Primária com Compradores Reais" in md
    assert "Saneamento Físico do Corpus" in md
    assert "Linhagem Rastreável das Decisões" in md
    assert "controlled_experiment" in md and "pilot_test" in md and "observational_monitoring" in md

    html_doc = build_strategic_book_html(book)
    assert "#090909" in html_doc and "#C7A86F" in html_doc and "dossiê" not in html_doc.lower()
    pdf_bytes, _ = render_strategic_book_pdf_bytes(book)
    assert pdf_bytes.startswith(b"%PDF-")


def test_regression_dec03_not_observed_brand_e5_unknown_and_unique_hypotheses():
    out_d3 = run_domain3_brand_specialist(
        briefing={"brand_name": "VRTICE", "oferta": "Estruturação operacional CRM/ERP para PMEs"},
        evidences=[SimpleNamespace(code="E001", platform="google_business", evidence_type="experiencia", licence_basis="public_url", source_url="https://x", excerpt="Bom atendimento")],
        brand_system={},
        research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False}},
    )
    rows_d07 = out_d3.dimensions["D07"]["brand_reality_gap_table"]
    trust_row = next(r for r in rows_d07 if "Confiança" in r["dimension"])
    assert trust_row["epistemic_level"] == "E5_unknown"

    evs = [SimpleNamespace(code=f"E{i:03d}", platform="reclame_aqui" if i % 2 else "youtube", evidence_type="objecao", licence_basis="public_url", source_url=f"https://ex.com/{i}", excerpt=f"Sistema trava no módulo fiscal e suporte demora {i}.") for i in range(1, 9)]
    voc_res = build_voc_matrix_and_claims(evs, max_claims=4)
    bundle = build_study_bundle_v21(study_id=292, client_name="VRTICE", vertical_slug="ops", modality="market_scan", briefing={"oferta": "CRM PME"}, corpus_manifest={"total_raw_records": 100}, voc_result=voc_res, evidences=evs)
    fb = synthesize_domain2_from_bundle(bundle, use_llm=False)
    hyp_ids = [h.hypothesis_id for h in fb.commercial_hypotheses]
    assert len(hyp_ids) == len(set(hyp_ids))

    study = SimpleNamespace(
        id=292, parent_study_id=287, schema_version=2, study_name="S292", business_description="CRM", unique_mechanism="80/20", subniche_slug="ops", custom_niche_label="CRM PME",
        synthesis_result={"briefing_summary": {"brand_name": "VRTICE", "oferta": "CRM"}, "research_charter": {"modality": "market_scan"}},
    )
    book = build_strategic_intelligence_book(study, SimpleNamespace(id=1, name="VRTICE", social_handle="@v", niche="CRM"), evs)
    dec03 = next(d for d in book["piece_01_executive_brief"]["priority_decisions"] if d["decision_code"] == "DEC-03")
    assert dec03["epistemic_level"] != "E1_observed"


def test_prisma22_decision_cap_sanitization_and_governance_matrix_len():
    from modules.prisma_engine.collectors.sources import DATA_GOVERNANCE_MATRIX, SOURCE_PERMISSION_REGISTRY
    from modules.prisma_engine.full_book_synthesizer import normalize_sections_and_findings

    assert len(DATA_GOVERNANCE_MATRIX) == 9
    assert "competitor_web" in SOURCE_PERMISSION_REGISTRY

    bundle = {
        "evidence_records": [
            {"evidence_id": "E-001", "source_name": "google_business", "independence_group": "google_business:total", "relevance_to_study": "DIRECT", "source_rights_status": "approved", "text_excerpt": "[Total / Nota 1/5] Ruim."},
            {"evidence_id": "E-002", "source_name": "google_business", "independence_group": "google_business:total", "relevance_to_study": "DIRECT", "source_rights_status": "approved", "text_excerpt": "[Total / Nota 1/5] Lento."},
        ],
        "counterevidence": [],
    }
    raw_out = {
        "findings": [
            {"finding_id": "F-01", "statement": "Atrito observado com barreira de saída emocional no dossiê.", "epistemic_class": "E2_CORROBORATED", "evidence_ids": ["E-001", "E-002"], "counterevidence_ids": [], "source_mix": ["google_business"]}
        ],
        "decisions": [
            {"recommendation_id": "REC-01", "recommendation": "Testar", "linked_findings": ["F-01"], "evidence_status": "E2_CORROBORATED"}
        ],
        "sections": [
            {"section_id": "S01", "title": "Brief", "status": "READY", "content_markdown": "Usar barreira de saída emocional sobre E-001.", "finding_ids": ["F-01"], "citation_ids": []}
        ],
    }
    norm = normalize_sections_and_findings(raw_out, bundle)
    assert norm["findings"][0]["epistemic_class"] == "E3_INFERRED"
    assert norm["decisions"][0]["evidence_status"] == "E3_INFERRED"
    assert "barreira de saída emocional" not in norm["sections"][0]["content_markdown"].lower()
    assert "dossiê" not in norm["findings"][0]["statement"].lower()
    assert "E-001" in norm["sections"][0]["citation_ids"]
