"""Testes deterministicos da Etapa 1 do PEMEE — Constituicao, KB-01, Fontes, Gates e Schemas."""
from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from modules.pemee import (
    BLUEPRINT_DELIVERABLES,
    EPISTEMIC_DISCLAIMER,
    KNOWLEDGE_BASES,
    METHOD_LIBRARY,
    SOURCE_CATALOG,
    SPECIALIST_ROLES,
    Claim,
    DecisionRecord,
    ExecutionGateInput,
    KnowledgeState,
    ModelingGateInput,
    OfferPerformanceClass,
    OfferRecord,
    ResearchGateInput,
    SourceAccessPolicy,
    SpecialistRoleId,
    StrategicOption,
    StudyGateInput,
    assert_source_allowed,
    evaluate_execution_gate,
    evaluate_modeling_gate,
    evaluate_research_gate,
    evaluate_study_gate,
    list_funnel_audit_sources,
    select_methods_for_question,
)

_ROOT = Path(__file__).resolve().parents[1]


def test_four_stage_gates_are_strictly_non_compensatory():
    r_ok = ResearchGateInput(
        scope_defined=True,
        source_origins_registered=True,
        inventory_reconciled=True,
        all_sources_permitted=True,
        essential_sources_located=True,
        limitations_recorded=True,
    )
    assert evaluate_research_gate(r_ok).passed is True
    r_bad = r_ok.model_copy(update={"all_sources_permitted": False})
    r_eval = evaluate_research_gate(r_bad)
    assert r_eval.passed is False
    assert any("permissao" in f.lower() for f in r_eval.blocking_failures)

    s_ok = StudyGateInput(
        pertinent_evidences=True,
        context_and_population_bounded=True,
        fact_vs_inference_separated=True,
        contradictions_analyzed=True,
        independence_verified_for_corroboration=True,
        critical_claims_human_reviewed=True,
    )
    assert evaluate_study_gate(s_ok).passed is True
    s_bad = s_ok.model_copy(update={"critical_claims_human_reviewed": False})
    assert evaluate_study_gate(s_bad).passed is False

    m_ok = ModelingGateInput(
        promise_matches_delivery_capacity=True,
        mechanism_exists_and_demonstrable=True,
        price_covers_known_costs=True,
        guarantees_operationally_viable=True,
        differentiators_tied_to_alternatives=True,
        advertising_claims_have_proof=True,
    )
    assert evaluate_modeling_gate(m_ok).passed is True
    m_bad = m_ok.model_copy(update={"mechanism_exists_and_demonstrable": False})
    assert evaluate_modeling_gate(m_bad).passed is False

    e_ok = ExecutionGateInput(
        assets_produced=True,
        client_approved=True,
        tracking_configured=True,
        owners_assigned=True,
        kpis_defined=True,
        results_recorded=True,
        learning_analyzed=True,
    )
    assert evaluate_execution_gate(e_ok).passed is True
    e_bad = e_ok.model_copy(update={"tracking_configured": False})
    assert evaluate_execution_gate(e_bad).passed is False


def test_constitution_metadata_completeness_and_red_team_independence():
    assert len(KNOWLEDGE_BASES) == 8
    assert len(SPECIALIST_ROLES) == 11
    assert len(BLUEPRINT_DELIVERABLES) == 8
    assert SPECIALIST_ROLES[SpecialistRoleId.RED_TEAM_AUDITOR].independent_from_generation is True
    assert "cientificamente validada" in EPISTEMIC_DISCLAIMER.lower()


def test_schema_epistemic_invariants():
    with pytest.raises(ValidationError):
        Claim(
            id="c1",
            tenant_id=1,
            project_id="vrtice",
            statement="Compradores abandonam por falta de prova clara.",
            knowledge_state=KnowledgeState.OBSERVED,
            supporting_observation_ids=[],
        )

    with pytest.raises(ValidationError):
        Claim(
            id="c2",
            tenant_id=1,
            project_id="vrtice",
            statement="Objecao de preco aparece em multiplas fontes.",
            knowledge_state=KnowledgeState.CORROBORATED,
            supporting_observation_ids=["obs1"],
            independent_source_ids=["src1"],
        )

    valid_claim = Claim(
        id="c3",
        tenant_id=1,
        project_id="vrtice",
        statement="Objecao de preco aparece em duas fontes independentes.",
        knowledge_state=KnowledgeState.CORROBORATED,
        supporting_observation_ids=["obs1", "obs2"],
        independent_source_ids=["src1", "src2"],
    )
    assert valid_claim.knowledge_state == KnowledgeState.CORROBORATED

    with pytest.raises(ValidationError):
        OfferRecord(
            id="o1",
            tenant_id=1,
            project_id="vrtice",
            offer_name="Programa XYZ",
            performance_class=OfferPerformanceClass.VERIFIED_COMMERCIAL_RESULT,
            verified_evidence_ref=None,
        )

    ok_offer = OfferRecord(
        id="o2",
        tenant_id=1,
        project_id="vrtice",
        offer_name="Programa XYZ",
        performance_class=OfferPerformanceClass.CREATIVE_PERSISTENCE_SIGNAL,
    )
    assert ok_offer.performance_class == OfferPerformanceClass.CREATIVE_PERSISTENCE_SIGNAL

    opt = StrategicOption(
        id="so1",
        tenant_id=1,
        project_id="vrtice",
        title="Diagnostico focado em gargalo comercial",
        description="Substitui relatorio generico por plano executavel.",
        opportunity_attractiveness="high",
        evidence_strength=KnowledgeState.HYPOTHESIS,
    )
    assert opt.opportunity_attractiveness == "high"
    assert opt.evidence_strength == KnowledgeState.HYPOTHESIS

    with pytest.raises(ValidationError):
        DecisionRecord(
            id="d1",
            tenant_id=1,
            project_id="vrtice",
            title="Reposicionar oferta",
            objective="Elevar conversao",
            success_criteria="Taxa de fechamento > 20%",
        )


def test_method_library_conditional_selection_and_epistemic_guards():
    assert len(METHOD_LIBRARY) >= 17
    why_methods = select_methods_for_question("why_bought", business_type="b2b", available_data=["interviews"])
    assert len(why_methods) == 1
    assert why_methods[0].id == "jtbd_switch_interview"

    binet = METHOD_LIBRARY["binet_field_long_short"]
    assert "60/40" in binet.limits
    odi = METHOD_LIBRARY["odi_adapted"]
    assert "nao e uma implementacao formal certificada" in odi.limits.lower()


def test_source_catalog_compliance_and_reddit_block():
    required_ids = {
        "ibge_cempre", "receita_cnpj", "rais", "consumidor_gov_br", "sebrae",
        "google_trends", "google_search_console", "meta_ad_library",
        "tiktok_creative_center", "google_ads_transparency", "clickbank", "hotmart",
        "similarweb", "semrush", "ahrefs", "sparktoro",
        "openalex", "crossref", "semantic_scholar", "scielo", "capes_periodicos", "google_scholar",
    }
    assert required_ids.issubset(SOURCE_CATALOG.keys())
    for entry in SOURCE_CATALOG.values():
        assert entry.methodological_limits.strip()

    with pytest.raises(PermissionError):
        assert_source_allowed("reddit_data_api", commercial_use=True)

    allowed = assert_source_allowed("reddit_data_api", commercial_use=True, has_explicit_permission=True)
    assert allowed.access_policy == SourceAccessPolicy.BLOCKED_COMMERCIAL

    with pytest.raises(PermissionError):
        assert_source_allowed("google_search_console", commercial_use=True, has_explicit_permission=False)

    funnel_sources = list_funnel_audit_sources()
    funnel_ids = {s.id for s in funnel_sources}
    assert "meta_ad_library" in funnel_ids
    assert "clickbank" in funnel_ids
    assert "reddit_data_api" not in funnel_ids


def test_pemee_decoupling_naming_and_module_size_limits():
    pemee_files = list((_ROOT / "modules" / "pemee").glob("*.py")) + list((_ROOT / "docs" / "pemee").glob("*.md"))
    assert pemee_files

    for path in pemee_files:
        text = path.read_text(encoding="utf-8")
        assert "NEXO" not in text.upper(), f"Nome legado encontrado em {path}"
        assert "modules.prisma_engine" not in text, f"Acoplamento PRISMA encontrado em {path}"
        assert "PersonaStudy" not in text, f"Acoplamento PersonaStudy encontrado em {path}"
        if path.suffix == ".py":
            line_count = len(text.splitlines())
            assert line_count <= 300, f"{path.name} excedeu teto de 300 linhas ({line_count})"
