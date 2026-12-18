"""
PRISMA 2.1 · Etapa 3: Testes determinísticos do Quality Gate Não-Compensatório e Evidence Graph Completo.
"""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, PersonaStudy, Tenant, User  # noqa: F401
from database.marco_zero_models import PrismaClaim, PrismaClaimEvidence, PrismaEvidence
from modules.prisma_engine.evidence_graph import build_study_evidence_graph, export_evidence_graph_snapshot
from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate


def _clean_b2b_evidences(n: int = 20, *, include_primary: bool = False) -> List[Dict[str, Any]]:
    plats = ["reclame_aqui", "google_play", "youtube", "google_business", "openalex"]
    evs: List[Dict[str, Any]] = []
    for i in range(1, n + 1):
        plat = "interview" if (include_primary and i <= 4) else plats[(i - 1) % len(plats)]
        evs.append(
            {
                "code": f"E{i:03d}",
                "platform": plat,
                "territory": "voz_consumidor" if plat != "reclame_aqui" else "experiencias",
                "source_url": "" if plat == "interview" else f"https://example.com/{plat}/{i}",
                "lang": "pt",
                "relevance_tier": "core_b2b",
                "licence_basis": "primary_interview" if plat == "interview" else "public_url",
            }
        )
    return evs


def _clean_charter(modality: str = "market_scan") -> Dict[str, Any]:
    return {
        "modality": modality,
        "scope_divergence": {"divergent": False, "scope_alignment_score": 1.0, "reasons": []},
    }


def _dim_map(gate: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {d["dimension"]: d for d in gate["dimensions"]}


def test_quality_gate_g0_blocks_all_critical_violations():
    base_evs = _clean_b2b_evidences(20)
    base_claims = [{"code": "C-01", "n_sources": 3}, {"code": "C-02", "n_sources": 2}]
    base_eg = {"chain_integrity_ratio": 1.0, "orphan_decisions_count": 0, "contradicted_claims_count": 1}
    base_exps = [{"experiment_code": "EXP-02", "hypothesis": "H1", "primary_metric": "CPL-Q"}]

    # (a) Contaminação excluded > 0
    evs_excl = list(base_evs)
    evs_excl[0] = {**evs_excl[0], "relevance_tier": "excluded"}
    g_excl = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"}, evidences=evs_excl, research_charter=_clean_charter(),
        claims=base_claims, evidence_graph=base_eg, experiments=base_exps, krippendorff_alpha=0.72,
    )
    assert g_excl["gate_level"] == "G0_BLOCKED"
    assert _dim_map(g_excl)["pertinencia"]["score"] <= 45

    # (b) Reddit em strict_commercial=True
    evs_red = list(base_evs)
    evs_red[1] = {**evs_red[1], "platform": "reddit"}
    g_red = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"}, evidences=evs_red, research_charter=_clean_charter(),
        claims=base_claims, evidence_graph=base_eg, experiments=base_exps, krippendorff_alpha=0.72, strict_commercial=True,
    )
    assert g_red["gate_level"] == "G0_BLOCKED"
    assert any("quarentena_legal_ativa" in r for r in g_red["blocking_conditions"])

    # (c) Falta de source_url
    evs_nourl = list(base_evs)
    evs_nourl[2] = {**evs_nourl[2], "source_url": ""}
    g_url = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"}, evidences=evs_nourl, research_charter=_clean_charter(),
        claims=base_claims, evidence_graph=base_eg, experiments=base_exps, krippendorff_alpha=0.72,
    )
    assert g_url["gate_level"] == "G0_BLOCKED"
    assert any("sem_proveniencia" in r for r in g_url["blocking_conditions"])

    # (d) Dominância > 50% (n >= 20)
    evs_dom = [{**e, "platform": "google_play" if idx < 14 else e["platform"]} for idx, e in enumerate(base_evs)]
    g_dom = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"}, evidences=evs_dom, research_charter=_clean_charter(),
        claims=base_claims, evidence_graph=base_eg, experiments=base_exps, krippendorff_alpha=0.72,
    )
    assert g_dom["gate_level"] == "G0_BLOCKED"
    assert any("dominancia_plataforma" in r for r in g_dom["blocking_conditions"])

    # (e) Decisões órfãs no grafo
    g_orp = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"}, evidences=base_evs, research_charter=_clean_charter(),
        claims=base_claims, evidence_graph={"chain_integrity_ratio": 0.5, "orphan_decisions_count": 2},
        experiments=base_exps, krippendorff_alpha=0.72,
    )
    assert g_orp["gate_level"] == "G0_BLOCKED"
    assert any("decisoes_orfas" in r for r in g_orp["blocking_conditions"])


def test_quality_gate_never_fabricates_scores_when_unmeasured():
    g = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"},
        evidences=_clean_b2b_evidences(20),
        research_charter=_clean_charter(),
        claims=[],
        evidence_graph=None,
        experiments=[],
        krippendorff_alpha=None,
    )
    dims = _dim_map(g)
    assert dims["consistencia"]["score"] == 0 and dims["consistencia"]["passed"] is False
    assert dims["corroboracao"]["score"] == 0 and dims["corroboracao"]["passed"] is False
    assert dims["validade"]["score"] == 0 and dims["validade"]["passed"] is False


def test_quality_gate_g1_exploratory_and_g3_promotion():
    claims = [{"code": "C-01", "n_sources": 4}, {"code": "C-02", "n_sources": 3}]
    eg = {"chain_integrity_ratio": 1.0, "orphan_decisions_count": 0, "contradicted_claims_count": 2}
    exps = [{"experiment_code": "EXP-02", "hypothesis": "H1", "primary_metric": "CPL-Q"}]

    g1 = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"},
        evidences=_clean_b2b_evidences(20, include_primary=False),
        research_charter=_clean_charter("market_scan"),
        claims=claims,
        evidence_graph=eg,
        experiments=exps,
        krippendorff_alpha=0.70,
    )
    assert g1["gate_version"] == "PRISMA-2.1-G0G3"
    assert g1["gate_level"] == "G1_EXPLORATORY"
    assert g1["score"] <= 79
    assert g1["blocking_conditions"] == []

    g3 = evaluate_multidimensional_quality_gate(
        briefing={"unique_mechanism": "80/20"},
        evidences=_clean_b2b_evidences(20, include_primary=True),
        research_charter=_clean_charter("validated_intelligence"),
        claims=claims,
        evidence_graph=eg,
        experiments=exps,
        krippendorff_alpha=0.84,
        has_red_team=True,
        red_team_survival_rate=0.90,
    )
    assert g3["gate_level"] == "G3_DECISION_VALIDATED"
    assert g3["status"] == "APROVADO_G3"
    assert "promotion_rules" in g3


def test_evidence_graph_full_chain_lineage_and_zero_insights_ratio():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        u = User(email="eg21@vrtice.test", name="EG", hashed_password="x", role="client", is_active=True)
        db.add(u)
        db.flush()
        t = Tenant(owner_id=u.id, name="Vrtice", social_handle="@vrtice", niche="ops")
        db.add(t)
        db.flush()
        st = PersonaStudy(tenant_id=t.id, study_name="Rebuild 290", status="processing", platforms_config={"method": "PRISMA_2_1"})
        db.add(st)
        db.flush()

        ev1 = PrismaEvidence(study_id=st.id, tenant_id=t.id, code="E001", territory="experiencias", platform="reclame_aqui", source_url="https://ra.com/1", source_title="RA", query="erp", evidence_type="objecao", context="ctx", excerpt="Suporte lento na implantacao", content_hash=hashlib.sha256(b"e1").hexdigest()[:40], weight=20, lang="pt", licence_basis="public_url")
        ev2 = PrismaEvidence(study_id=st.id, tenant_id=t.id, code="E002", territory="experiencias", platform="google_play", source_url="https://play.google.com/1", source_title="Omie", query="erp", evidence_type="criterio", context="ctx", excerpt="Implantacao funcionou bem na rotina", content_hash=hashlib.sha256(b"e2").hexdigest()[:40], weight=15, lang="pt", licence_basis="public_url")
        db.add_all([ev1, ev2])
        db.flush()

        syn_domains = {
            "domains_iv_v": {
                "domain_iv_strategy": {
                    "dimensions": {
                        "D10": {"opportunities": [{"title": "Implantação guiada de CRM", "evidence_refs": ["E001"]}]},
                        "D11": {"positioning_alternatives": [{"title": "Arquitetura Operacional Guiada", "evidence_refs": ["E001"]}]},
                    }
                },
                "domain_v_growth": {
                    "dimensions": {
                        "D15": {"causal_experiments_plan": [{"experiment_code": "EXP-02", "hypothesis": "H1", "primary_metric": "CPL-Q"}]}
                    }
                },
            }
        }

        # Sem claims -> chain_integrity_ratio DEVE ser 0.0 e decisões órfãs > 0
        eg_no_claims = build_study_evidence_graph(db, study=st, evidences=[ev1, ev2], claims=[], synthesis_result=syn_domains)
        assert eg_no_claims["chain_integrity_ratio"] == 0.0
        assert eg_no_claims["orphan_decisions_count"] >= 2

        cl = PrismaClaim(study_id=st.id, tenant_id=t.id, code="C-01", kind="objecao", pillar="persona", text="Friccao de suporte na implantacao", confidence=0.75, status="accepted", n_evidences=2, n_sources=2, metadata_json={"epistemic_level": "E2_corroborated"})
        db.add(cl)
        db.flush()
        db.add(PrismaClaimEvidence(claim_id=cl.id, evidence_id=ev1.id, role="support", weight=1.0))
        db.add(PrismaClaimEvidence(claim_id=cl.id, evidence_id=ev2.id, role="counter", weight=1.0))
        db.flush()

        eg_full = build_study_evidence_graph(db, study=st, evidences=[ev1, ev2], claims=[cl], synthesis_result=syn_domains)
        assert eg_full["orphan_decisions_count"] == 0
        assert eg_full["contradicted_claims_count"] == 1
        assert eg_full["chain_integrity_ratio"] == 1.0
        assert "DEC:POS-01" in eg_full["decision_lineage"]
        lin = eg_full["decision_lineage"]["DEC:POS-01"]
        assert "CLM:C-01" in lin["claims"]
        assert "EV:E001" in lin["evidence_codes"]
        assert "SRC:reclame_aqui" in lin["sources"]
        assert lin["has_contradictions"] is True

        snap = export_evidence_graph_snapshot(db, study_id=st.id)
        assert snap["study_id"] == st.id
        assert len(snap["nodes"]) == eg_full["nodes_count"]
        assert len(snap["edges"]) == eg_full["edges_count"]
    finally:
        db.close()
