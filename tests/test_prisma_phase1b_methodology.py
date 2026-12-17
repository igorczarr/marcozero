"""
Testes automatizados da Fase 1B — PRISMA 2.0 (Research Charter, Classes A-D, E1-E5,
Evidence Graph com propagação de invalidação, Quality Gate Multidimensional G0-G3
e rebaixamento de práticas condenadas).
"""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Dict, List

import pyarrow.parquet as pq

from database.connection import SessionLocal, engine
from database.marco_zero_models import (
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaEvidence,
    PrismaEvidenceEdge,
    PrismaEvidenceNode,
)
from database.models import PersonaStudy, Tenant, User
from modules.prisma_engine.collectors.base import RawSignal, infer_evidence_class
from modules.prisma_engine.evidence_graph import (
    build_study_evidence_graph,
    propagate_node_invalidation,
)
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate
from modules.prisma_engine.research_charter import (
    build_research_charter,
    detect_scope_divergence,
    determine_study_modality,
)
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_ml.engine import PersonaMLEngine


def test_raw_signal_and_lake_preserve_evidence_class_and_epistemic_level(tmp_path: Path):
    assert infer_evidence_class("interview") == "A_primary"
    assert infer_evidence_class("crm") == "B_internal"
    assert infer_evidence_class("openalex") == "C_secondary"
    assert infer_evidence_class("youtube") == "D_digital"

    lake = PrismaDataLake(lake_dir=tmp_path / "lake")
    signals = [
        RawSignal(
            platform="interview",
            territory="voz_consumidor",
            source_url="internal://entrevista-01",
            source_title="Entrevista Empresário Feira de Santana",
            query="gestao operacional",
            text="Eu já perdi orçamento no WhatsApp porque ninguém sabia quem tinha respondido o cliente.",
            engagement=50,
            vertical_id="estruturacao_operacional_crm_pme",
        ),
        RawSignal(
            platform="youtube",
            territory="voz_consumidor",
            source_url="https://youtube.com/watch?v=pt123",
            source_title="Gestão PME",
            query="organizar pequena empresa",
            text="Não consigo controlar financeiro e projetos da empresa só com planilha.",
            engagement=25,
            vertical_id="estruturacao_operacional_crm_pme",
        ),
    ]
    silver, summary = lake.write_study_medallion(
        tenant_id=10,
        study_id=901,
        niche_name="estruturacao_operacional_crm_pme",
        raw_signals=signals,
        allowed_langs=("pt",),
    )
    assert summary["silver_count"] == 2
    assert {s.evidence_class for s in silver} == {"A_primary", "D_digital"}
    assert all(s.epistemic_level == "E1_observed" for s in silver)

    tbl = pq.read_table(lake.silver_study_path(10, 901))
    assert "evidence_class" in tbl.column_names
    assert "epistemic_level" in tbl.column_names


def test_scope_divergence_and_multimodal_research_charter():
    briefing = {
        "study_name": "Consultoria de Branding, Posicionamento Alto Ticket & Copywriting",
        "business_description": (
            "Estruturação operacional com plataforma white-label integrando CRM, projetos, "
            "tarefas, clientes e financeiro para pequenas empresas."
        ),
        "unique_mechanism": "Método 80/20 de implantação operacional",
        "keywords": ["CRM pequenas empresas", "organizar pequena empresa"],
        "geo_scope": "Feira de Santana",
    }
    wrong_tax = {
        "macro_slug": "b2b_gestao_marketing",
        "subniche_slug": "consultoria_branding_posicionamento_copy",
        "subniche_name": "Consultoria de Branding, Posicionamento Alto Ticket & Copywriting",
    }

    div = detect_scope_divergence(briefing, wrong_tax, {"intent_detected": "ops_crm_pme", "seo_base_term": "sistema gestao pequenas empresas"})
    assert div["divergent"] is True
    assert div["scope_alignment_score"] < 0.50
    assert div["reasons"]

    # Só sinais digitais -> obrigatoriamente `market_scan`
    assert determine_study_modality(["D_digital", "C_secondary"]) == "market_scan"
    # Com Classe A -> `full_intelligence` (e `validated_intelligence` com experimento quantitativo)
    assert determine_study_modality(["D_digital", "A_primary"]) == "full_intelligence"
    assert determine_study_modality(["D_digital", "A_primary"], has_quant_experiment=True) == "validated_intelligence"


def test_quality_gate_g0_blocks_287_pattern_even_with_55_evidences():
    briefing = {
        "study_name": "Consultoria de Branding, Posicionamento Alto Ticket & Copywriting",
        "business_description": "CRM, projetos, financeiro e gestão operacional white-label para pequenas empresas.",
        "unique_mechanism": "Método 80/20",
    }
    wrong_tax = {
        "subniche_slug": "consultoria_branding_posicionamento_copy",
        "subniche_name": "Consultoria de Branding",
    }
    evidences = [
        {
            "code": f"E{i:03d}",
            "platform": "youtube" if i % 2 == 0 else "google_autocomplete",
            "territory": "voz_consumidor" if i % 2 == 0 else "demanda",
            "lang": "pt",
            "licence_basis": "public_osint_lgpd_anonymized",
        }
        for i in range(1, 56)
    ]
    charter = build_research_charter(
        briefing=briefing,
        resolved_taxonomy=wrong_tax,
        evidences=evidences,
        collector_runs=[{"source": "youtube", "status": "ok", "items_collected": 28, "cache_hit": False}],
        lake_summary={"bronze_count": 60, "foreign_lang_removed": 6},
        harvest_plan_dict={"intent_detected": "ops_crm_pme", "seo_base_term": "sistema gestao pequenas empresas"},
    )
    assert charter["modality"] == "market_scan"
    assert charter["aapor_disclosure"]["standard"] == "AAPOR-2026-Adapted-Market-Intelligence"
    assert charter["what_was_not_researched"]

    gate = evaluate_multidimensional_quality_gate(
        briefing=briefing,
        evidences=evidences,
        research_charter=charter,
        lake_summary={"bronze_count": 60, "foreign_lang_removed": 6},
        experiments=[{"experiment": "Teste", "hypothesis": "H1", "metric": "CTR"}],
    )
    assert gate["gate_level"] == "G0_BLOCKED"
    assert gate["status"] == "BLOQUEADO_G0"
    assert gate["score"] <= 49
    assert len(gate["dimensions"]) == 8
    assert any(d["dimension"] == "escopo" and not d["passed"] for d in gate["dimensions"])


def test_evidence_graph_build_and_invalidation_propagation():
    ensure_prisma_v3_s1_schema(engine, force=True)
    db = SessionLocal()
    t_id = None
    u_id = None
    try:
        tag = uuid.uuid4().hex[:8]
        u = User(
            email=f"eg_{tag}@marcozero.test",
            hashed_password="x",
            role="client",
            name="Tester 1B",
            is_active=True,
        )
        db.add(u)
        db.flush()
        u_id = u.id
        t = Tenant(owner_id=u.id, name=f"Vrtice Test {tag}", social_handle=f"@vrtice_{tag}", niche="Gestão")
        db.add(t)
        db.flush()
        t_id = t.id
        study = PersonaStudy(
            tenant_id=t.id,
            study_name="Estruturação Operacional",
            business_type="servico",
            platforms_config={"method": "PRISMA", "depth": "profundo"},
        )
        db.add(study)
        db.flush()

        ev1 = PrismaEvidence(
            study_id=study.id,
            tenant_id=t.id,
            code="E001",
            territory="voz_consumidor",
            platform="reclame_aqui",
            source_url="https://www.reclameaqui.com.br/omie/1",
            source_title="Reclamação Omie",
            query="Omie",
            excerpt="Suporte demora para responder durante a implantação.",
            content_hash=f"h1_{tag}",
            weight=40,
        )
        db.add(ev1)
        db.flush()

        cl1 = PrismaClaim(
            study_id=study.id,
            tenant_id=t.id,
            code="C-01",
            kind="objecao",
            pillar="persona",
            text="Empresários temem suporte lento na migração de sistema.",
            confidence=0.72,
            status="accepted",
            n_evidences=3,
            n_sources=2,
            metadata_json={"epistemic_level": "E2_corroborated"},
        )
        db.add(cl1)
        db.flush()
        db.add(PrismaClaimEvidence(claim_id=cl1.id, evidence_id=ev1.id, role="support", weight=1.0))
        db.flush()

        syn: Dict[str, Any] = {
            "fase_s": {
                "positioning_options": [{"name": "Implantação Guiada 80/20", "core_promise": "Migração acompanhada"}],
                "opportunity_cards": [{"title": "Lacuna de suporte assistido para PME"}],
            },
            "fase_a": {
                "experiments": [{"experiment": "Teste Oferta Implantação Assistida", "hypothesis": "H1", "metric": "CTR"}]
            },
        }
        summary = build_study_evidence_graph(
            db,
            study=study,
            evidences=[ev1],
            claims=[cl1],
            synthesis_result=syn,
        )
        assert summary["nodes_count"] >= 5
        assert summary["edges_count"] >= 4
        assert summary["by_node_type"].get("decision", 0) >= 1

        affected = propagate_node_invalidation(
            db,
            study_id=study.id,
            node_code="EV:E001",
            reason="Evidência removida em auditoria",
        )
        assert "CLM:C-01" in affected
        assert "DEC:POS-01" in affected
        dec_node = (
            db.query(PrismaEvidenceNode)
            .filter(PrismaEvidenceNode.study_id == study.id, PrismaEvidenceNode.node_code == "DEC:POS-01")
            .first()
        )
        assert dec_node is not None and dec_node.status == "needs_review"
    finally:
        db.rollback()
        if t_id is not None:
            db.query(PrismaEvidenceEdge).filter(PrismaEvidenceEdge.study_id.in_(
                db.query(PersonaStudy.id).filter(PersonaStudy.tenant_id == t_id)
            )).delete(synchronize_session=False)
            db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.tenant_id == t_id).delete(synchronize_session=False)
            db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(
                db.query(PrismaClaim.id).filter(PrismaClaim.tenant_id == t_id)
            )).delete(synchronize_session=False)
            db.query(PrismaClaim).filter(PrismaClaim.tenant_id == t_id).delete(synchronize_session=False)
            db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == t_id).delete(synchronize_session=False)
            db.query(PersonaStudy).filter(PersonaStudy.tenant_id == t_id).delete(synchronize_session=False)
            db.query(Tenant).filter(Tenant.id == t_id).delete(synchronize_session=False)
        if u_id is not None:
            db.query(User).filter(User.id == u_id).delete(synchronize_session=False)
        if t_id is not None or u_id is not None:
            db.commit()
        db.close()


def test_persona_ml_marks_big_five_deprecated_for_commercial_diagnosis(tmp_path: Path):
    engine_ml = PersonaMLEngine(db=None, lake=PrismaDataLake(lake_dir=tmp_path / "ml_lake"))
    evs: List[Dict[str, Any]] = [
        {
            "code": f"E{i:03d}",
            "platform": "youtube" if i % 2 == 0 else "reddit",
            "excerpt": f"Não consigo organizar clientes e cobranças no WhatsApp e planilhas da empresa #{i}.",
            "evidence_type": "dor",
            "weight": 20 + i,
        }
        for i in range(1, 15)
    ]
    res = engine_ml.analyze(
        evidences=evs,
        briefing={"study_name": "Estruturação Operacional", "business_type": "servico"},
        persist_evidence_emotions=False,
        register_model_run=False,
    )
    psy = res["persona"]["psychometrics"]
    assert psy["deprecated_for_commercial_diagnosis"] is True
    assert psy["epistemic_level"] == "E4_hypothesis"
    assert psy["inferred"] is True
