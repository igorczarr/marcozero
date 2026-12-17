"""
Testes unitários e de integração da Fase 5 do PRISMA 2.0:
- Compilador do Strategic Intelligence Book (4 Peças · 11 Partes Editoriais)
- Exportadores Markdown, HTML (paleta VRTICE #090909 / #C7A86F) e PDF
- ADR-04 (zero "dossiê" em todo payload/Markdown/HTML)
- Endpoints `/strategic-book*` registrados no router `prisma_study`
"""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any, List

from modules.exports.prisma_book_pdf import (
    build_strategic_book_html,
    build_strategic_book_markdown,
    render_strategic_book_pdf_bytes,
)
from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
from routers.prisma_study import router as prisma_router


def _mock_study_and_evidences():
    tenant = SimpleNamespace(id=7, name="VRTICE", social_handle="@igorvrtice", niche="Estruturação Operacional & CRM PME")
    evidences: List[Any] = [
        SimpleNamespace(
            code="E001",
            platform="reclame_aqui",
            territory="experiencias",
            evidence_type="objecao",
            source_url="https://www.reclameaqui.com.br/omie/teste/",
            source_title="Reclame Aqui Omie",
            excerpt="Sistema caro e implantação demorada; minha equipe continua dependendo do WhatsApp.",
            licence_basis="public_url",
        ),
        SimpleNamespace(
            code="E002",
            platform="youtube",
            territory="voz_consumidor",
            evidence_type="dor",
            source_url="https://www.youtube.com/watch?v=abc",
            source_title="Gestão PME",
            excerpt="Pequena empresa perde margem e horas todo mês consolidando planilhas financeiras.",
            licence_basis="public_url",
        ),
        SimpleNamespace(
            code="E003",
            platform="openalex",
            territory="mercado",
            evidence_type="mecanismo",
            source_url="https://openalex.org/W1",
            source_title="SME Process Standardization",
            excerpt="Padronização operacional reduz falhas em PMEs.",
            licence_basis="open_academic_api",
        ),
    ]
    study = SimpleNamespace(
        id=999,
        parent_study_id=287,
        schema_version=2,
        study_name="PRISMA 2.0 Rebuild #287",
        business_description="Estruturação operacional white-label com CRM, projetos e financeiro para PMEs.",
        unique_mechanism="Método 80/20",
        subniche_slug="estruturacao_operacional_crm_pme",
        custom_niche_label="Estruturação Operacional & CRM PME",
        synthesis_result={
            "briefing_summary": {
                "brand_name": "VRTICE",
                "cidade": "Feira de Santana",
                "oferta": "Estruturação operacional white-label com CRM, projetos e financeiro para PMEs",
                "dor_principal": "Desorganização operacional e planilhas soltas",
            },
            "research_charter": {
                "modality": "market_scan",
                "scope_divergence": {"divergent": False, "scope_alignment_score": 1.0, "reasons": []},
                "what_was_not_researched": ["Entrevistas primárias Classe A"],
                "aapor_disclosure": {"standard": "AAPOR-2026-Adapted-Market-Intelligence"},
            },
            "audit": {
                "quality_gate": {
                    "gate_level": "G1_EXPLORATORY",
                    "dimensions": [
                        {"dimension": "escopo", "label": "Escopo", "score": 90, "passed": True, "rationale": "Alinhado"}
                    ],
                }
            },
            "evidence_graph": {"nodes_count": 12, "edges_count": 18},
        },
    )
    return study, tenant, evidences


def test_strategic_intelligence_book_four_pieces_eleven_parts_and_adr04():
    study, tenant, evidences = _mock_study_and_evidences()
    book = build_strategic_intelligence_book(
        study,
        tenant,
        evidences,
        lake_summary={"total": 10620, "by_platform": {"google_play": 9408, "youtube": 978}, "by_lang": {"pt": 10618, "en": 2}},
        decision_summary={"decisions_total": 3, "experiments_total": 2, "empirical_validation_rate": 0.0},
    )

    serialized = json.dumps(book, ensure_ascii=False)
    assert "dossiê" not in serialized.lower()

    assert set(book.keys()) >= {
        "metadata",
        "piece_01_executive_brief",
        "piece_02_strategic_book",
        "piece_03_evidence_annex",
        "piece_04_cockpit_state",
    }
    assert book["metadata"]["parent_study_id"] == 287
    assert book["metadata"]["corpus_total_records"] == 10620

    parts = book["piece_02_strategic_book"]["parts"]
    assert len(parts) == 11
    assert [p["part_number"] for p in parts] == list(range(1, 12))
    assert book["piece_03_evidence_annex"]["evidence_sample_index"][0]["code"] == "E001"


def test_strategic_book_exporters_markdown_html_and_pdf():
    study, tenant, evidences = _mock_study_and_evidences()
    book = build_strategic_intelligence_book(
        study,
        tenant,
        evidences,
        lake_summary={"total": 10620, "by_platform": {"google_play": 9408}, "by_lang": {"pt": 10618}},
    )

    md = build_strategic_book_markdown(book)
    assert "dossiê" not in md.lower()
    assert "Peça 01 · Executive Intelligence Brief" in md
    assert "Parte XI — Measurement, Causal Experimentation & Prospective Foresight" in md

    html_doc = build_strategic_book_html(book)
    assert "dossiê" not in html_doc.lower()
    assert "#090909" in html_doc
    assert "#C7A86F" in html_doc

    pdf_bytes, filename = render_strategic_book_pdf_bytes(book)
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 1000
    assert filename.endswith(".pdf")


def test_strategic_book_routes_are_registered():
    paths = {getattr(r, "path", "") for r in prisma_router.routes}
    assert "/api/prisma/studies/{study_id}/strategic-book" in paths
    assert "/api/prisma/studies/{study_id}/strategic-book/markdown" in paths
    assert "/api/prisma/studies/{study_id}/strategic-book/html" in paths
    assert "/api/prisma/studies/{study_id}/strategic-book/pdf" in paths
