"""Testes determinísticos PRISMA 2.3: 10 casos adversariais, coerência inter-capítulos e saneamento P0."""

from __future__ import annotations

from modules.prisma_engine.coherence_auditor import audit_cross_chapter_coherence
from modules.prisma_engine.collectors.competitor_intel import collect_competitor_public_intel
from modules.prisma_engine.corpus_auditor import classify_corpus_record, classify_evidence_nature
from modules.prisma_engine.full_book_synthesizer import normalize_sections_and_findings
from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate
from modules.prisma_engine.voc_classifier import compute_independence_group


def _clean_base():
    bundle = {
        "evidence_records": [
            {
                "evidence_id": "E-001",
                "source_name": "reclame_aqui",
                "source_url": "https://www.reclameaqui.com.br/omie/1",
                "independence_group": "reclame_aqui:omie",
                "relevance_to_study": "DIRECT",
                "source_rights_status": "approved",
                "text_excerpt": "Dificuldade na implantacao do ERP e suporte lento na migracao.",
                "codes": ["dor_implantacao"],
            },
            {
                "evidence_id": "E-002",
                "source_name": "google_business",
                "source_url": "https://maps.google.com/?cid=123",
                "independence_group": "google_business:total_solucoes_e_sistemas",
                "relevance_to_study": "DIRECT",
                "source_rights_status": "approved",
                "text_excerpt": "[Total Soluções e Sistemas | Nota 1/5] Suporte demorado.",
                "codes": ["suporte"],
            },
        ],
        "counterevidence": [],
    }
    output = {
        "findings": [
            {
                "finding_id": "C-01",
                "statement": "Empresas relatam dificuldade de implantacao e suporte.",
                "epistemic_class": "E2_CORROBORATED",
                "evidence_ids": ["E-001", "E-002"],
                "counterevidence_ids": [],
            }
        ],
        "decisions": [{"decision_id": "DEC-01", "statement": "Testar pacotes modulares em piloto.", "evidence_status": "E4_HYPOTHESIS", "linked_findings": ["C-01"]}],
        "sections": [
            {"section_id": "S04", "title": "Human", "status": "PARTIAL", "finding_ids": ["C-01"], "citation_ids": ["E-001"], "content_markdown": "Arquetipos exploratorios (E4_HYPOTHESIS) e unidade de decisao: comprador economico, usuario principal, influenciador, responsavel operacional e aprovador."},
            {"section_id": "S07", "title": "Offer", "status": "READY", "finding_ids": ["C-01"], "citation_ids": ["E-001"], "content_markdown": "Pacotes Essencial, Integrado e Estruturacao; Metodo de Implantacao Progressiva; Garantia de Escopo e Marcos; custos de diagnostico, configuracao, migracao, capacitacao e suporte; R$ 800 e hipotese nao validada sujeita a piloto."},
            {"section_id": "S11", "title": "Marketing", "status": "READY", "finding_ids": ["C-01"], "citation_ids": ["E-002"], "content_markdown": "Calendario editorial de 4 semanas separado entre PMEs estabelecidas e novos empreendedores (E-002)."},
        ],
        "audit": {},
    }
    qgate = {"dimensions": [{"dimension": "consistencia", "passed": False}], "quality_alerts": ["CONSISTENCIA_REPROVADA"]}
    return bundle, output, qgate


def test_p0_data_plane_filters_and_independence_fixes():
    # E-051 pessoal excluido por filtro de consumo pessoal (nao por falta de URL)
    r_pessoal = classify_corpus_record({"platform": "youtube", "source_url": "https://youtube.com/watch?v=x", "source_title": "Meu salario", "text": "Controlei meus gastos desde meu primeiro emprego para juntar dinheiro e comprar casa, carro e moto", "lang": "pt"})
    assert not r_pessoal["eligible_for_primary"] and r_pessoal["relevance_tier"] == "excluded" and r_pessoal["audit_reason"] == "consumer_noise_match"

    # E-029 IBGE Geodesia ignorando query e excluido por frase
    r_geo = classify_corpus_record({"platform": "ibge", "query": "pme gestao", "source_title": "Rede Maregrafica Permanente para Geodesia", "text": "Monitoramento do nivel do mar e estacao geodesica", "lang": "pt"})
    assert not r_geo["eligible_for_primary"] and r_geo["relevance_tier"] == "excluded"

    # Amazon vira adjacent_benchmark (nunca DIRECT primaria)
    r_amz = classify_corpus_record({"platform": "amazon", "source_url": "https://www.amazon.com.br/dp/B001", "source_title": "Gestao empresarial para pequena empresa", "text": "Livro sobre fluxo de caixa e processos de pequena empresa", "lang": "pt"})
    assert not r_amz["eligible_for_primary"] and r_amz["relevance_tier"] == "adjacent_benchmark"

    # Google Business strip Nota X/5 com | ou /
    g1 = compute_independence_group("google_business", text="[Total Soluções e Sistemas | Nota 1/5] Ruim")
    g5 = compute_independence_group("google_business", text="[Total Soluções e Sistemas / Nota 5/5] Bom")
    assert g1 == g5 == "google_business:total_solucoes_e_sistemas"

    # 9 naturezas de evidencia
    assert classify_evidence_nature({"platform": "amazon", "title": "Livro", "text": "Gestao"}) == "oferta_editorial_interesse_tematico"
    assert classify_evidence_nature({"platform": "ibge", "title": "SIDRA", "text": "Tabela"}) == "evidencia_estatistica_metodologica"


def test_competitor_intel_prioritizes_official_domains_and_blocks_noise():
    def fake_serper(query: str, num: int):
        return {
            "organic": [
                {"title": "Noise", "link": "https://github.com/omie/docs", "snippet": "repo"},
                {"title": "Planos Omie", "link": "https://www.omie.com.br/planos", "snippet": "Planos a partir de R$ 99 com implantacao assistida e suporte via chat"},
            ]
        }

    class FakeFetcher:
        def fetch(self, url: str):
            return type("FR", (), {"status": "ok", "text": "Omie ERP planos e suporte", "h1": "Planos Omie"})()

    dossiers, _, _ = collect_competitor_public_intel(serper_fn=fake_serper, fetcher=FakeFetcher())
    omie = next(d for d in dossiers if d["competitor_name"] == "Omie")
    assert omie["source_urls"] and all("github.com" not in u for u in omie["source_urls"])
    assert any("omie.com.br" in u for u in omie["source_urls"])


def test_adversarial_cases_1_to_10_caught_and_clean_passes():
    bundle, output, qgate = _clean_base()
    assert audit_cross_chapter_coherence(output, bundle, quality_gate=qgate)["passed"] is True

    # Case 1: E1_OBSERVED + E5_UNKNOWN
    b1, o1, q1 = _clean_base()
    o1["findings"][0]["epistemic_class"] = "E1_OBSERVED"
    o1["findings"][0]["statement"] += " Fundamentacao permanece E5_UNKNOWN."
    assert any(e["code"] == "CONTRADICTORY_EVIDENCE_TIER" for e in audit_cross_chapter_coherence(o1, b1, q1)["errors"])

    # Case 2: Amazon marcado como DIRECT
    b2, o2, q2 = _clean_base()
    b2["evidence_records"].append({"evidence_id": "E-099", "source_name": "amazon", "source_url": "https://amazon.com.br/dp/1", "relevance_to_study": "DIRECT"})
    assert any(e["code"] == "AMAZON_MISCLASSIFIED_AS_DIRECT" for e in audit_cross_chapter_coherence(o2, b2, q2)["errors"])

    # Case 3: Consistencia reprovada com S04 READY -> erro; normalize rebaixa para PARTIAL
    b3, o3, q3 = _clean_base()
    o3["sections"][0]["status"] = "READY"
    assert any(e["code"] == "CONSISTENCY_FAIL_SECTION_READY" for e in audit_cross_chapter_coherence(o3, b3, q3)["errors"])
    norm = normalize_sections_and_findings(o3, b3, quality_gate=q3)
    assert norm["sections"][0]["status"] == "PARTIAL"

    # Case 4: Findings vazios
    b4, o4, q4 = _clean_base()
    o4["findings"][0]["evidence_ids"] = []
    assert any(e["code"] == "EMPTY_FINDINGS_EVIDENCES" for e in audit_cross_chapter_coherence(o4, b4, q4)["errors"])

    # Case 5: Personas validadas sem Classe A
    b5, o5, q5 = _clean_base()
    o5["sections"][0]["content_markdown"] += " Temos 3 personas validadas."
    assert any(e["code"] == "PREMATURE_VALIDATED_PERSONAS" for e in audit_cross_chapter_coherence(o5, b5, q5)["errors"])

    # Case 6: Porto Seguro / amadorismo das planilhas / barreira de saida emocional
    b6, o6, q6 = _clean_base()
    o6["sections"][1]["content_markdown"] += " Opcao Porto Seguro contra amadorismo das planilhas."
    assert any(e["code"] == "FORBIDDEN_BRAND_NARRATIVE_PHRASE" for e in audit_cross_chapter_coherence(o6, b6, q6)["errors"])

    # Case 7: 5 fluxos em 10 horas + 48h + 30 dias zero risco + 20%->80%
    b7, o7, q7 = _clean_base()
    o7["sections"][1]["content_markdown"] += " Ate 5 fluxos em 10 horas com migracao gratuita em 48 horas e 30 dias zero risco onde 20% dos dados geram 80% do controle."
    codes7 = {e["code"] for e in audit_cross_chapter_coherence(o7, b7, q7)["errors"]}
    assert {"UNVIABLE_OFFER_SCOPE_5_FLOWS_10H", "UNVALIDATED_48H_MIGRATION_PROMISE", "ABSOLUTE_30D_REFUND_PROMISE", "UNPROVEN_QUANTITATIVE_80_20"} <= codes7

    # Case 8: R$ 800 sem alerta de nao validado
    b8, o8, q8 = _clean_base()
    o8["sections"][1]["content_markdown"] = "Oferta por R$ 800 com margem positiva."
    assert any(e["code"] == "R800_TREATED_AS_VALIDATED" for e in audit_cross_chapter_coherence(o8, b8, q8)["errors"])

    # Case 9: Prova de terceiro como propria da VRTICE
    b9, o9, q9 = _clean_base()
    o9["sections"][2]["content_markdown"] += " Depoimento proprio e prova social da VRTICE baseado em E-002."
    assert any(e["code"] in ("COMPETITOR_REVIEW_AS_OWN_PROOF", "COMPETITOR_GB_AS_OWN_PROOF") for e in audit_cross_chapter_coherence(o9, b9, q9)["errors"])

    # Case 10: Nota no independence_group & quality_gate gera quality_alerts quando alpha < 0.667
    b10, o10, q10 = _clean_base()
    b10["evidence_records"][1]["independence_group"] = "google_business:total_nota_1"
    assert any(e["code"] == "GOOGLE_BUSINESS_RATING_IN_GROUP" for e in audit_cross_chapter_coherence(o10, b10, q10)["errors"])

    qg = evaluate_multidimensional_quality_gate(
        briefing={"niche": "crm pme"}, evidences=b1["evidence_records"], research_charter={"modality": "exploratory"},
        lake_summary={"total": 20, "by_platform": {"reclame_aqui": 10, "google_business": 10}},
        claims=[{"n_sources": 2}], evidence_graph={"chain_integrity_ratio": 1.0, "orphan_decisions_count": 0},
        experiments=[{"hypothesis": "h", "metric": "m"}], krippendorff_alpha=0.648,
    )
    assert any("CONSISTENCIA_REPROVADA" in a for a in qg["quality_alerts"])
