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


def test_extended_facts_and_placeholders():
    bundle = {
        "evidence_records": (
            [{"evidence_id": f"E-{i:03d}", "source_name": "google_play", "relevance_to_study": "ADJACENT", "source_type": "app_review"} for i in range(1, 74)]
            + [{"evidence_id": f"E-{i:03d}", "source_name": "youtube", "relevance_to_study": "DIRECT", "source_type": "public_signal"} for i in range(74, 121)]
            + [{"evidence_id": f"E-{i:03d}", "source_name": "reclame_aqui", "relevance_to_study": "DIRECT", "source_type": "public_signal"} for i in range(121, 161)]
        )
    }
    manifest = {"total_raw_records": 10620, "by_platform_raw": {"google_play": 9408, "youtube": 978, "reclame_aqui": 234}}
    f = build_governance_facts(QG, bundle, corpus_manifest=manifest)
    ph = f.placeholders()
    assert f.raw_total == 10620 and f.sample_size == 160 and f.direct_count == 87 and f.adjacent_count == 73
    assert f.sources_count == 3 and f.dominant_platform == "google_play" and f.max_platform_share_pct == 45.6
    assert ph["sample_size"] == "160" and ph["max_platform_share"] == "45.6%" and "google_play=45.6%" in ph["platform_shares_summary"]


def test_gate_claim_divergence_caught_and_conditionals_allowed():
    f = build_governance_facts(QG, BUNDLE)
    bad = "O estudo já alcançou G2 atingido e foi promovido a G2_CORROBORATED."
    codes = {c for c, _ in find_governance_violations(bad, f)}
    assert "GOVERNANCE_GATE_CLAIM_DIVERGENCE" in codes
    fixed, n = enforce_governance_in_markdown(bad, f)
    assert n >= 1 and find_governance_violations(fixed, f) == [] and "G1_EXPLORATORY" in fixed

    ok = "O estudo não pode ser promovido a G2; exige Classe A para atingir G2 e segue bloqueado para G3."
    assert find_governance_violations(ok, f) == []


def test_sample_size_divergence_caught_and_protocol_numbers_allowed():
    bundle = {"evidence_records": [{"evidence_id": f"E-{i:03d}", "source_name": "youtube"} for i in range(160)]}
    f = build_governance_facts(QG, bundle, corpus_manifest={"total_raw_records": 10620})
    bad = "A amostra ativa de 250 sinais e n=240 foi sintetizada."
    assert "GOVERNANCE_SAMPLE_SIZE_DIVERGENCE" in {c for c, _ in find_governance_violations(bad, f)}
    fixed, n = enforce_governance_in_markdown(bad, f)
    assert n >= 1 and "160" in fixed and "250" not in fixed and "240" not in fixed
    assert find_governance_violations(fixed, f) == []

    ok = "Amostra ativa de 160 sinais (de 10620 brutos). Protocolo prevê 12 entrevistas, 5 pilotos e experimento n=377 por braço."
    assert find_governance_violations(ok, f) == []


def test_platform_share_divergence_caught_and_ceiling_raw_allowed():
    bundle = {
        "evidence_records": (
            [{"evidence_id": f"E-{i:03d}", "source_name": "google_play"} for i in range(73)]
            + [{"evidence_id": f"E-{i:03d}", "source_name": "youtube"} for i in range(87)]
        )
    }
    manifest = {"total_raw_records": 10620, "by_platform_raw": {"google_play": 9408, "youtube": 1212}}
    f = build_governance_facts(QG, bundle, corpus_manifest=manifest)
    bad = "google_play representa 72% da amostra ativa."
    assert "GOVERNANCE_PLATFORM_SHARE_DIVERGENCE" in {c for c, _ in find_governance_violations(bad, f)}
    fixed, n = enforce_governance_in_markdown(bad, f)
    assert n >= 1 and "45.6%" in fixed and "72%" not in fixed and find_governance_violations(fixed, f) == []

    ok = "google_play corresponde a 45.6% da amostra (respeitando teto <= 50%) e 88.6% do corpus bruto."
    assert find_governance_violations(ok, f) == []


def test_lexical_validated_and_s07_suffix_cleanup():
    f = build_governance_facts(QG, BUNDLE)
    md = "| Config | Validado (Técnico) |\nCusto já validado e comprovado em campo.\nAinda não validado em campo."
    assert "VALIDATED_WITHOUT_PRIMARY_EVIDENCE" in {c for c, _ in find_governance_violations(md, f)}
    fixed, _ = enforce_governance_in_markdown(md, f)
    assert "(Técnico)" not in fixed
    assert "Ainda não validado em campo." in fixed
    assert find_governance_violations(fixed, f) == []


def test_auditor_16_checks_in_summary_and_decisions():
    out = {
        "executive_summary": "Estudo promovido a G2 com amostra ativa de 999.",
        "findings": [],
        "decisions": [{"decision_id": "DEC-01", "statement": "Custo validado comercialmente."}],
        "sections": [],
    }
    rep = audit_cross_chapter_coherence(out, BUNDLE, quality_gate=QG, corpus_manifest={"selected_by_platform": {"g2": 1}})
    codes = {e["code"] for e in rep["errors"]}
    assert rep["checks_run"] == 23 and not rep["passed"]
    assert {"GOVERNANCE_GATE_CLAIM_DIVERGENCE", "GOVERNANCE_SAMPLE_SIZE_DIVERGENCE", "VALIDATED_WITHOUT_PRIMARY_EVIDENCE"} <= codes


def test_renderer_0a_share_and_0b_heading_without_primary(monkeypatch):
    from modules.exports import prisma_complete_book_renderer as rend

    rows = rend._corpus_platform_rows(MANIFEST, include_share=True)
    assert rows == ["| g2 | 10 | 4 | 100.0% | 0 | 0 | 0 |", "| reclame_aqui | 5 | 0 | 0.0% | 0 | 0 | 2 |"]
    monkeypatch.setattr(rend, "_render_playwright_pdf_bytes", lambda html: b"%PDF-fake")
    md, _pdf = rend.render_complete_audit_book_md_and_pdf(
        study_id=298,
        output_json={"quality_gate": "G1_EXPLORATORY", "findings": [], "sections": []},
        bundle_json=BUNDLE,
        domain2_dict={"synthesis_mode": "gemini_validated"},
        quality_gate=QG,
        corpus_manifest=MANIFEST,
        evidence_graph_snap={"nodes": [], "edges": []},
        eval_report={"passed": True, "metrics": {}},
        semantic_review={"reviews": []},
    )
    assert "## 0B. Resumo dos Achados Estruturados (Exploratórios)" in md
    assert "Findings Validados" not in md


def test_s04_negated_validated_personas_allowed_and_positive_blocked():
    neg_out = {
        "findings": [],
        "decisions": [],
        "sections": [{"section_id": "S04", "status": "PARTIAL", "content_markdown": "As análises a seguir não representam 'personas validadas'; comprador economico e aprovador."}],
    }
    rep_ok = audit_cross_chapter_coherence(neg_out, BUNDLE, quality_gate=QG, corpus_manifest={"selected_by_platform": {"g2": 1}})
    assert "PREMATURE_VALIDATED_PERSONAS" not in {e["code"] for e in rep_ok["errors"]}

    pos_out = {
        "findings": [],
        "decisions": [],
        "sections": [{"section_id": "S04", "status": "PARTIAL", "content_markdown": "Temos 3 personas validadas para o comprador economico."}],
    }
    rep_bad = audit_cross_chapter_coherence(pos_out, BUNDLE, quality_gate=QG, corpus_manifest={"selected_by_platform": {"g2": 1}})
    assert "PREMATURE_VALIDATED_PERSONAS" in {e["code"] for e in rep_bad["errors"]}


def test_p0_corpus_filters_block_personal_finance_ibge_ipcc_and_edu_yt():
    from modules.prisma_engine.corpus_auditor import classify_corpus_record

    r1 = classify_corpus_record({"platform": "youtube", "source_url": "https://youtube.com/watch?v=1", "text": "Controlar minha finança por planilha com as formulazinhas", "lang": "pt"})
    assert r1["relevance_tier"] == "excluded" and not r1["eligible_for_primary"]
    r2 = classify_corpus_record({"platform": "youtube", "source_url": "https://youtube.com/watch?v=2", "text": "Os profesores de ERP levam 50 minutos explicando o que significa a sigla", "lang": "pt"})
    assert r2["relevance_tier"] == "adjacent_benchmark" and not r2["eligible_for_primary"]
    r3 = classify_corpus_record({"platform": "ibge", "source_title": "Desigualdade racial e saneamento", "text": "Dados de cor ou raca e saneamento", "lang": "pt"})
    assert r3["relevance_tier"] == "excluded"
    r4 = classify_corpus_record({"platform": "openalex", "source_title": "IPCC climate change report", "text": "Global warming and greenhouse management", "lang": "en"})
    assert r4["relevance_tier"] == "excluded"


def test_coherence_checks_17_to_20_and_three_progressions():
    from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate

    bad = {
        "findings": [],
        "decisions": [],
        "sections": [
            {"section_id": "S02", "status": "READY", "content_markdown": "| youtube | E2_CORROBORATED |"},
            {"section_id": "S07", "status": "READY", "content_markdown": "Metodo em 5 etapas com migracao sem riscos."},
            {"section_id": "S11", "status": "READY", "citation_ids": ["E-002"], "content_markdown": "Estudo de caso proprio baseado em E-002 do Google Business."},
        ],
    }
    b = {"evidence_records": [{"evidence_id": "E-002", "source_name": "google_business"}]}
    rep = audit_cross_chapter_coherence(bad, b, quality_gate=QG, corpus_manifest={"selected_by_platform": {"google_business": 1}})
    codes = {e["code"] for e in rep["errors"]}
    assert {"PLATFORM_LEVEL_EPISTEMIC_LABEL", "INCONSISTENT_METHOD_STAGE_COUNT", "COMPETITOR_CASE_STUDY_IN_S11", "ABSOLUTE_ZERO_RISK_MIGRATION"} <= codes

    qg = evaluate_multidimensional_quality_gate(
        briefing={"niche": "crm pme"}, evidences=[{"platform": "reclame_aqui", "source_url": "https://r.com/1"}],
        research_charter={"modality": "market_scan"}, krippendorff_alpha=0.577,
    )
    assert set(qg["three_progressions"].keys()) == {"methodological_maturity", "market_validation", "commercial_validation"}
    assert qg["three_progressions"]["market_validation"]["level"] == "NOT_STARTED"


def test_swipe_selector_and_executive_renderer_svgs(monkeypatch):
    from modules.exports import prisma_executive_playbook_renderer as er
    from modules.prisma_engine.executive_playbook_builder import select_best_swipe_letter_for_study

    letter = select_best_swipe_letter_for_study({"oferta": "Arquitetura Operacional Assistida para PME", "dor_principal": "processos e risco"}, [{"statement": "controle operacional"}])
    assert letter.get("title") and letter.get("framework")
    title_l = letter["title"].lower()
    assert "dutch auction" not in title_l and "jay abraham" not in title_l and "empiricus" not in title_l
    assert any(k in title_l for k in ("wall street journal", "rolls-royce", "economist", "bob bly", "american express"))
    monkeypatch.setattr(er, "_render_playwright_pdf_bytes", lambda html_doc: b"%PDF-exec")
    pb_payload = {
        "swipe_letter": letter,
        "executive_summary": "Resumo executivo.",
        "modules": [{"module_id": "M4", "title": "Concorrentes", "markdown": "Texto."}, {"module_id": "M5", "title": "Oferta", "markdown": "4 fases."}],
        "module_7": {"hooks": [], "editorial_themes": [], "editorial_calendar_4_weeks": [], "argumentative_line": ["Passo 1"], "vsl_script": {"title": "V", "sections": []}, "lsl_blueprint": {}, "ads_pack": []},
    }
    md, pdf = er.render_executive_playbook_md_and_pdf(
        study_id=299,
        playbook=pb_payload,
        quality_gate={"gate_level": "G1_EXPLORATORY", "three_progressions": {"commercial_validation": {"has_class_b": False}}},
        corpus_manifest={"selected_by_platform": {"reclame_aqui": 12}},
    )
    assert md.count("<svg") == 3 and "dossiê" not in md.lower() and "dossie" not in md.lower() and pdf.startswith(b"%PDF")
    assert "[BLOQUEIO COMERCIAL — G1_EXPLORATORY]" in md
    md_g3, _ = er.render_executive_playbook_md_and_pdf(
        study_id=299,
        playbook=pb_payload,
        quality_gate={"gate_level": "G3_VALIDATED", "three_progressions": {"commercial_validation": {"has_class_b": True}}},
        corpus_manifest={"selected_by_platform": {"reclame_aqui": 12}},
    )
    assert "[BLOQUEIO COMERCIAL" not in md_g3


def test_coherence_checks_21_to_23_language_spreadsheets_and_coverage():
    big_bundle = {
        "evidence_records": [
            {"evidence_id": f"E-{i:03d}", "source_name": "reclame_aqui", "relevance_to_study": "DIRECT"}
            for i in range(1, 106)
        ]
    }
    shallow_out = {
        "findings": [
            {"finding_id": f"C-0{i}", "statement": "Achado.", "epistemic_class": "E1_OBSERVED", "evidence_ids": [f"E-00{i}"]}
            for i in range(1, 5)
        ],
        "decisions": [],
        "sections": [
            {
                "section_id": "S11",
                "status": "READY",
                "content_markdown": "This blueprint addresses the transition from informal management with their team and between these stages must focus on growth.",
            },
            {
                "section_id": "S09",
                "status": "READY",
                "content_markdown": "Pare de usar planilhas soltas na sua operacao diaria.",
            },
        ],
    }
    rep = audit_cross_chapter_coherence(shallow_out, big_bundle, quality_gate=QG, corpus_manifest={"selected_by_platform": {"reclame_aqui": 105}})
    codes = {e["code"] for e in rep["errors"]}
    assert {"NON_PORTUGUESE_SECTION", "ANTI_SPREADSHEET_ATTACK", "SHALLOW_FINDINGS_COVERAGE"} <= codes

    small_bundle = {"evidence_records": big_bundle["evidence_records"][:10]}
    rep_small = audit_cross_chapter_coherence(
        {"findings": shallow_out["findings"], "decisions": [], "sections": [{"section_id": "S09", "status": "READY", "content_markdown": "Texto em portugues sobre limites de escala."}]},
        small_bundle,
        quality_gate=QG,
        corpus_manifest={"selected_by_platform": {"reclame_aqui": 10}},
    )
    assert "SHALLOW_FINDINGS_COVERAGE" not in {e["code"] for e in rep_small["errors"]}
