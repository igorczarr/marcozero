"""
PRISMA 2.1 · Etapa 6: Gold Dataset Harness & Validação Ponta a Ponta (Etapas 1–5).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from sqlalchemy import BigInteger, create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker

from database.models import Base, PersonaStudy, Tenant, User  # noqa: F401
from database.marco_zero_models import PrismaEvidence
from modules.exports.prisma_book_pdf import build_strategic_book_markdown, render_strategic_book_pdf_bytes
from modules.prisma_engine.ai_synthesizer import (
    PRISMA_2_1_SYSTEM_PROMPT,
    build_study_bundle_v21,
    synthesize_domain2_from_bundle,
)
from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
from modules.prisma_engine.contracts_v21 import export_prisma_v21_schemas
from modules.prisma_engine.corpus_auditor import audit_and_stratify_silver_corpus, classify_app_relevance
from modules.prisma_engine.evidence_graph import build_study_evidence_graph
from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate
from modules.prisma_engine.specialists.orchestrator import run_all_five_domains_pipeline
from modules.prisma_engine.voc_classifier import (
    build_voc_matrix_and_claims,
    classify_objection_eligibility,
    classify_voc_plane,
    persist_voc_claims_to_db,
)

GOLD_PATH = Path(__file__).resolve().parent / "fixtures" / "prisma_gold" / "domain2_gold_cases.json"


def _load_gold() -> dict:
    return json.loads(GOLD_PATH.read_text(encoding="utf-8"))


def test_gold_dataset_reclassification_voc_and_objections():
    gold = _load_gold()

    for case in gold["app_reclassification_cases"]:
        res = classify_app_relevance(app_id=case["app_id"], title=case["title"], genre_id=case["genre_id"])
        assert res["relevance_tier"] == case["expected_tier"], (case, res)

    for case in gold["voc_plane_cases"]:
        res = classify_voc_plane(case["text"], platform=case["platform"], evidence_type=case["evidence_type"], rating=case["rating"])
        assert res["voc_plane"] in case["expected_planes"], (case, res)
        assert res["voc_plane"] != case["must_not_be"]

    for case in gold["objection_fact_vs_inference_cases"]:
        res = classify_objection_eligibility({"relevance_tier": case["relevance_tier"], "platform": case["platform"], "text": case["text"]})
        assert res["eligible"] is case["expected_eligible"]
        assert res["objection_basis"] == case["expected_basis"]
        assert res["epistemic_level"] == case["expected_epistemic"]


def test_contracts_prompt_and_end_to_end_offline_pipeline(tmp_path: Path):
    import pandas as pd

    assert "dossiê" not in PRISMA_2_1_SYSTEM_PROMPT.lower()
    schemas = export_prisma_v21_schemas()
    assert "study_bundle_schema" in schemas and "domain2_output_schema" in schemas

    rows = []
    plats = ["reclame_aqui", "youtube", "google_business", "amazon", "google_play"]
    for i in range(1, 31):
        plat = plats[(i - 1) % len(plats)]
        aid = "br.com.omie" if plat == "google_play" else ""
        url = f"https://play.google.com/store/apps/details?id={aid}" if plat == "google_play" else f"https://example.com/{plat}/{i}"
        rows.append({
            "platform": plat, "territory": "experiencias" if plat in ("reclame_aqui", "google_play") else "voz_consumidor",
            "source_url": url, "source_title": f"Google Play · Omie ({1 if i % 3 else 5}★)" if plat == "google_play" else "Gestão PME",
            "query": "ERP PME", "lang": "pt", "engagement": 100 + i, "evidence_type": "objecao" if i % 3 else "criterio",
            "text": f"Implantacao do CRM e suporte tecnico da empresa exige treinamento da equipe no fluxo {i}." if i % 3 else f"Centralizou contas a pagar e fluxo comercial muito bem no dia a dia {i}.",
        })
    pq = tmp_path / "gold.parquet"
    pd.DataFrame(rows).to_parquet(pq, index=False)

    audit_res = audit_and_stratify_silver_corpus(pq, strict_commercial=True, target_sample_size=24, max_platform_share=0.50)
    sample = audit_res["eligible_sample"]
    for i, item in enumerate(sample, 1):
        item["code"] = f"E{i:03d}"

    @compiles(JSONB, "sqlite")
    def _j(el, comp, **kw):
        return "JSON"

    @compiles(BigInteger, "sqlite")
    def _b(el, comp, **kw):
        return "INTEGER"

    eng = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(eng)
    db = sessionmaker(bind=eng)()
    try:
        u = User(email="g@v.test", name="G", hashed_password="x", role="client", is_active=True)
        db.add(u)
        db.flush()
        t = Tenant(owner_id=u.id, name="VRTICE", social_handle="@igorvrtice", niche="CRM PME")
        db.add(t)
        db.flush()
        st = PersonaStudy(tenant_id=t.id, parent_study_id=287, schema_version=2, study_name="Gold E2E", status="processing", platforms_config={"method": "PRISMA_2_1"})
        db.add(st)
        db.flush()

        ev_rows = []
        for item in sample:
            ev = PrismaEvidence(
                study_id=st.id, tenant_id=t.id, code=item["code"], territory=item["territory"], platform=item["platform"],
                source_url=item["source_url"], source_title=item["source_title"], query=item["query"],
                evidence_type=item["evidence_type"], context="Gold E2E", excerpt=item["text"],
                content_hash=hashlib.sha256(f"{item['code']}:{item['text']}".encode()).hexdigest()[:40],
                weight=int(item["engagement"]), lang="pt", licence_basis="public_url",
            )
            db.add(ev)
            ev_rows.append(ev)
        db.flush()

        voc_res = build_voc_matrix_and_claims(sample, max_claims=4)
        claims = persist_voc_claims_to_db(db, study=st, evidences=ev_rows, claim_candidates=voc_res["claim_candidates"])
        bundle = build_study_bundle_v21(
            study_id=st.id, client_name="VRTICE", vertical_slug="estruturacao_operacional_crm_pme", modality="market_scan",
            briefing={"oferta": "Estruturação operacional CRM/ERP para PMEs", "mecanismo": "Método 80/20"},
            corpus_manifest=audit_res["manifest"], voc_result=voc_res, evidences=ev_rows, adjacent_benchmarks=audit_res["adjacent_benchmark_sample"],
        )
        d2_out = synthesize_domain2_from_bundle(bundle, use_llm=False)
        all5 = run_all_five_domains_pipeline(
            briefing={"brand_name": "VRTICE", "oferta": "Estruturação operacional CRM/ERP para PMEs"},
            evidences=ev_rows, research_charter={"modality": "market_scan", "scope_divergence": {"divergent": False, "scope_alignment_score": 1.0}},
            domain2_deep_output=d2_out.model_dump(),
        )
        syn = {
            "briefing_summary": {"brand_name": "VRTICE", "oferta": "Estruturação operacional CRM/ERP para PMEs"},
            "research_charter": {"modality": "market_scan", "scope_divergence": {"divergent": False, "scope_alignment_score": 1.0}},
            "domains_i_iii": all5["domains_i_iii"], "domains_iv_v": all5["domains_iv_v"], "corpus_audit": audit_res["manifest"],
        }
        eg = build_study_evidence_graph(db, study=st, evidences=ev_rows, claims=claims, synthesis_result=syn)
        syn["evidence_graph"] = eg
        qgate = evaluate_multidimensional_quality_gate(
            briefing={"unique_mechanism": "Método 80/20"}, evidences=ev_rows, research_charter=syn["research_charter"],
            claims=claims, evidence_graph=eg, experiments=all5["domains_iv_v"]["domain_v_growth"]["dimensions"]["D15"]["causal_experiments_plan"],
            krippendorff_alpha=voc_res["coding_reliability"]["krippendorff_alpha"], corpus_audit=audit_res["manifest"], strict_commercial=True,
        )
        syn["audit"] = {"quality_gate": qgate}
        st.synthesis_result = syn

        assert eg["orphan_decisions_count"] == 0
        assert qgate["gate_level"] == "G1_EXPLORATORY"
        book = build_strategic_intelligence_book(st, t, ev_rows, lake_summary=audit_res["manifest"])
        md = build_strategic_book_markdown(book)
        pdf_bytes, _ = render_strategic_book_pdf_bytes(book)
        assert "dossiê" not in md.lower()
        assert "baixa familiaridade" not in md.lower()
        assert pdf_bytes.startswith(b"%PDF-")
    finally:
        db.close()
