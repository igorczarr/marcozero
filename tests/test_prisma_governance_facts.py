"""Blindagem determinística de números de governança (GovernanceFactsRegistry) + tabela 0A."""
from __future__ import annotations

from modules.exports.prisma_complete_book_renderer import _corpus_platform_rows
from modules.prisma_engine.coherence_auditor import audit_cross_chapter_coherence
from modules.prisma_engine.full_book_synthesizer import normalize_sections_and_findings
from modules.prisma_engine.governance_facts import (
    build_governance_facts,
    enforce_governance_in_markdown,
    find_governance_violations,
)

QG = {
    "gate": "G1_EXPLORATORY",
    "dimensions": [{"dimension": "consistencia", "passed": False, "detail": "alpha=0.615 (limiar exploratório>=0.667)."}],
}
BUNDLE = {"evidence_records": [{"evidence_id": "E-001", "source_type": "app_review", "source_name": "g2"}]}
MANIFEST = {"by_platform_raw": {"g2": 10, "reclame_aqui": 5}, "selected_by_platform": {"g2": 4}, "quarantined_by_platform": {"reclame_aqui": 2}}


def test_facts_extract_alpha_and_no_primary():
    f = build_governance_facts(QG, BUNDLE)
    assert f.krippendorff_alpha == 0.615 and not f.alpha_passed and not f.has_primary_evidence


def test_invented_alpha_is_detected_and_corrected():
    f = build_governance_facts(QG, BUNDLE)
    md = "| Alpha de Krippendorff | 0.72 | **APROVADO** |\nStatus: Alpha < 0.667."
    codes = {c for c, _ in find_governance_violations(md, f)}
    assert {"GOVERNANCE_NUMBER_DIVERGENCE", "GOVERNANCE_STATUS_DIVERGENCE"} <= codes
    fixed, n = enforce_governance_in_markdown(md, f)
    assert "0.615" in fixed and "0.72" not in fixed and "REPROVADO" in fixed and n >= 1
    assert "0.667" in fixed  # limiar não é tratado como divergência
    assert find_governance_violations(fixed, f) == []


def test_validated_without_primary_is_downgraded():
    f = build_governance_facts(QG, BUNDLE)
    md = "| Migração | Importação | Validado |\nIsso não Validado ainda."
    assert ("VALIDATED_WITHOUT_PRIMARY_EVIDENCE" in {c for c, _ in find_governance_violations(md, f)})
    fixed, _ = enforce_governance_in_markdown(md, f)
    assert "| Validado |" not in fixed and "Hipótese (E5" in fixed


def test_validated_allowed_with_primary_evidence():
    bundle = {"evidence_records": [{"evidence_id": "E-009", "source_type": "paid_pilot"}]}
    f = build_governance_facts(QG, bundle)
    assert f.has_primary_evidence
    assert find_governance_violations("| Custo | Validado |", f) == []


def test_placeholders_resolved():
    f = build_governance_facts(QG, BUNDLE)
    fixed, _ = enforce_governance_in_markdown("Alpha {{gov:alpha}} ({{gov:alpha_status}}) gate {{gov:gate}}", f)
    assert fixed == "Alpha 0.615 (REPROVADO) gate G1_EXPLORATORY"
    assert ("UNRESOLVED_GOV_PLACEHOLDER", ) [0] in {c for c, _ in find_governance_violations("{{gov:alpha}}", f)}


def test_normalize_enforces_governance_in_sections():
    out = {"findings": [], "decisions": [], "sections": [{"section_id": "S02", "title": "M", "status": "READY", "content_markdown": "| Alpha | 0.72 | APROVADO |"}]}
    res = normalize_sections_and_findings(out, BUNDLE, quality_gate=QG)
    assert "0.615" in res["sections"][0]["content_markdown"]


def test_auditor_flags_divergence_and_empty_corpus_table():
    out = {"findings": [], "decisions": [], "sections": [{"section_id": "S02", "content_markdown": "| Alpha | 0.72 | APROVADO |"}]}
    rep = audit_cross_chapter_coherence(out, BUNDLE, quality_gate=QG, corpus_manifest={"total_raw_records": 10})
    codes = {e["code"] for e in rep["errors"]}
    assert {"GOVERNANCE_NUMBER_DIVERGENCE", "EMPTY_CORPUS_TABLE"} <= codes and not rep["passed"]


def test_corpus_platform_rows_from_real_manifest_keys():
    rows = _corpus_platform_rows(MANIFEST)
    assert rows == ["| g2 | 10 | 4 | 0 |", "| reclame_aqui | 5 | 0 | 2 |"]
