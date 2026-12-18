"""
PRISMA 2.1 · Etapa 4: Testes determinísticos de Contratos v2.1, AI Synthesizer e Domínio II Profundo (12 Entregáveis).
"""
from __future__ import annotations

import json
from typing import Any, Dict, List

from modules.prisma_engine.ai_synthesizer import (
    audit_and_enforce_domain2_output,
    build_study_bundle_v21,
    synthesize_domain2_from_bundle,
)
from modules.prisma_engine.contracts_v21 import (
    DomainIIHumanIntelligenceOutputV21,
    export_prisma_v21_schemas,
)
from modules.prisma_engine.specialists.orchestrator import run_domains_i_to_iii_pipeline
from modules.prisma_engine.voc_classifier import build_voc_matrix_and_claims


def _sample_bundle():
    evs: List[Dict[str, Any]] = [
        {
            "code": "E001",
            "platform": "reclame_aqui",
            "territory": "experiencias",
            "evidence_type": "objecao",
            "relevance_tier": "core_b2b",
            "source_url": "https://reclameaqui.com.br/omie/1",
            "source_title": "Reclame Aqui Omie",
            "excerpt": "Nao fechei porque a implantacao e o treinamento da equipe tomam tempo demais.",
        },
        {
            "code": "E002",
            "platform": "google_play",
            "territory": "experiencias",
            "evidence_type": "objecao",
            "relevance_tier": "core_b2b",
            "source_url": "https://play.google.com/store/apps/details?id=br.com.omie",
            "source_title": "Google Play · Omie (1★)",
            "excerpt": "[Omie · 1/5] Sistema trava ao emitir boleto e o suporte nao responde.",
        },
        {
            "code": "E003",
            "platform": "youtube",
            "territory": "voz_consumidor",
            "evidence_type": "dor",
            "relevance_tier": "core_b2b",
            "source_url": "https://youtube.com/watch?v=1",
            "source_title": "Gestão PME",
            "excerpt": "Minha equipe comercial perde historico de vendas no WhatsApp e planilha nao aguenta.",
        },
        {
            "code": "E004",
            "platform": "google_business",
            "territory": "voz_consumidor",
            "evidence_type": "desejo",
            "relevance_tier": "core_b2b",
            "source_url": "https://maps.google.com/?cid=1",
            "source_title": "Consultoria CRM",
            "excerpt": "Precisamos centralizar pedidos e automatizar follow-up da equipe comercial.",
        },
    ]
    voc_res = build_voc_matrix_and_claims(evs, max_claims=2)
    return evs, build_study_bundle_v21(
        study_id=290,
        client_name="VRTICE",
        vertical_slug="estruturacao_operacional_crm_pme",
        modality="market_scan",
        briefing={"oferta": "Estruturação operacional CRM/ERP para PMEs", "mecanismo": "Método 80/20"},
        corpus_manifest={"total_raw_records": 10620, "selected_sample_count": len(evs)},
        voc_result=voc_res,
        evidences=evs,
        adjacent_benchmarks=[{"code": "ADJ-01", "platform": "google_play", "relevance_tier": "adjacent_benchmark", "excerpt": "[Trello · 3/5] Faltam relatórios."}],
        persona_v2={"subpersonas": [{"name": "Dono de PME com operação manual", "sample_size": 8, "pain": "Planilhas"}]},
        evidence_graph_summary={"nodes_count": 10, "edges_count": 12},
    )


def test_export_schemas_and_deterministic_fallback_twelve_deliverables():
    schemas = export_prisma_v21_schemas()
    d2_props = set(schemas["domain2_output_schema"]["properties"].keys())
    expected_12 = {
        "needs_map", "behavioral_segments", "jtbd_by_segment", "pains_triad",
        "buying_circumstances", "switching_barriers", "selection_criteria", "language_architecture",
        "traceable_objections", "current_alternatives", "commercial_hypotheses", "primary_validation_plan",
    }
    assert expected_12.issubset(d2_props)

    _evs, bundle = _sample_bundle()
    out = synthesize_domain2_from_bundle(bundle, use_llm=False)
    assert out.synthesis_mode == "deterministic_fallback"
    assert out.audit_report is not None
    assert out.audit_report.deliverables_present_count == 12
    assert out.audit_report.passed is True
    assert "dossiê" not in json.dumps(out.model_dump(), ensure_ascii=False).lower()


def test_post_ai_audit_blocks_hallucinated_codes_and_enforces_epistemic_caps():
    _evs, bundle = _sample_bundle()
    base = synthesize_domain2_from_bundle(bundle, use_llm=False)
    raw = base.model_dump()
    # Injeta código alucinado, segmento pequeno inflado, objeção de uso inflada e palavra proibida
    raw["needs_map"][0]["evidence_codes"] = ["E001", "E999"]
    raw["needs_map"][0]["need"] = "Melhorar o dossiê comercial da empresa"
    raw["behavioral_segments"][0]["sample_size"] = 8
    raw["behavioral_segments"][0]["epistemic_level"] = "E2_corroborated"
    raw["traceable_objections"] = [
        {
            "card_id": "OBJ-01",
            "objection": "Trava ao emitir boleto",
            "literal_quote": "[Omie · 1/5] Sistema trava ao emitir boleto e o suporte nao responde.",
            "evidence_code": "E002",
            "platform": "google_play",
            "voc_plane": "insatisfacao",
            "relevance_tier": "core_b2b",
            "fact_or_inference": "direct_buying_objection",
            "epistemic_level": "E1_observed",
            "response_hypothesis": "Suporte dedicado",
        }
    ]

    audited = audit_and_enforce_domain2_output(DomainIIHumanIntelligenceOutputV21.model_validate(raw), bundle)
    assert "E999" not in audited.needs_map[0].evidence_codes
    assert "E999" in audited.audit_report.invalid_evidence_codes_removed
    assert audited.audit_report.passed is False
    assert "dossiê" not in audited.needs_map[0].need.lower()
    assert audited.behavioral_segments[0].epistemic_level == "E4_hypothesis"
    assert audited.traceable_objections[0].epistemic_level == "E3_inferred"
    assert audited.traceable_objections[0].fact_or_inference == "inferred_from_usage_friction"


def test_openai_client_repair_retry_and_domain2_orchestrator_wiring():
    _evs, bundle = _sample_bundle()
    valid_payload = synthesize_domain2_from_bundle(bundle, use_llm=False).model_dump()
    valid_payload["needs_map"][0]["need"] = "Centralizar funil comercial com implantação assistida (via LLM)"

    calls: List[int] = []

    class _FakeCompletions:
        def create(self, **kwargs):
            calls.append(len(kwargs.get("messages") or []))
            content = "{invalid_json" if len(calls) == 1 else json.dumps(valid_payload, ensure_ascii=False)
            return type("Resp", (), {"choices": [type("Ch", (), {"message": type("Msg", (), {"content": content})()})()]})()

    fake_client = type("FakeOpenAI", (), {"chat": type("Chat", (), {"completions": _FakeCompletions()})()})()
    out = synthesize_domain2_from_bundle(bundle, client=fake_client, use_llm=True, allow_fallback=False)
    assert len(calls) == 2
    assert out.synthesis_mode == "openai_validated"
    assert out.audit_report is not None and out.audit_report.passed is True

    evs, _ = _sample_bundle()
    d13 = run_domains_i_to_iii_pipeline(
        briefing={"brand_name": "VRTICE", "oferta": "Estruturação operacional CRM/ERP para PMEs"},
        evidences=evs,
        research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False}},
        domain2_deep_output=out.model_dump(),
    )
    d2 = d13["domain_ii_human"]["dimensions"]
    assert len(d2["D04"]["voc_eight_planes"]) == 8
    assert "needs_map" in d2["D04"] and "pains_triad" in d2["D04"] and "current_alternatives" in d2["D04"]
    assert "behavioral_segments" in d2["D05"] and "jtbd_by_segment" in d2["D05"]
    assert "primary_validation_plan" in d2["D06"] and "commercial_hypotheses" in d2["D06"]
    assert d2["D06"]["synthesis_mode"] == "openai_validated"
