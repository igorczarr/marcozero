"""
PRISMA 2.1 · Etapa 2: Testes determinísticos da Matriz VoC (8 Planos), Objeções, Claims e Krippendorff Alpha.
"""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, PersonaStudy, Tenant, User  # noqa: F401
from database.marco_zero_models import PrismaClaim, PrismaClaimEvidence, PrismaEvidence
from modules.prisma_engine.voc_classifier import (
    VOC_EIGHT_PLANES,
    build_voc_matrix_and_claims,
    classify_objection_eligibility,
    classify_voc_plane,
    compute_independence_group,
    compute_nominal_krippendorff_alpha,
    persist_voc_claims_to_db,
)


def test_voc_eight_planes_and_anti_post_purchase_bias():
    assert len(VOC_EIGHT_PLANES) == 8

    # Regra P0 da auditoria: 1★ no WhatsApp Business / app por cobrança NÃO é intenção de compra
    wpp_1star = classify_voc_plane(
        "[WhatsApp Business · 1/5] Agora estao cobrando por lista de transmissao que antes era gratuita, suporte nao responde.",
        platform="google_play",
        evidence_type="objecao",
        rating=1,
    )
    assert wpp_1star["voc_plane"] in ("insatisfacao", "pos_compra")
    assert wpp_1star["is_commercial_buying_signal"] is False

    samples = {
        "necessidade": classify_voc_plane("Precisamos centralizar os pedidos e automatizar o follow-up da equipe.", platform="youtube"),
        "problema": classify_voc_plane("Minha equipe comercial perde tempo com retrabalho e planilha nao aguenta mais.", platform="youtube"),
        "experiencia": classify_voc_plane("Uso no dia a dia no escritorio, muito bom e pratico para acompanhar metas.", platform="google_play", rating=5),
        "insatisfacao": classify_voc_plane("Sistema trava na emissao de nota e suporte nao responde meus chamados.", platform="reclame_aqui", rating=1),
        "avaliacao_alternativas": classify_voc_plane("Estou comparando Omie vs Conta Azul para substituir planilha na empresa.", platform="youtube"),
        "intencao_compra": classify_voc_plane("Quero contratar uma implantacao de CRM, quanto custa e qual melhor para PME?", platform="google_business"),
        "decisao_compra": classify_voc_plane("Desisti de assinar porque o contrato anual e o custo de implantacao ficaram altos.", platform="youtube"),
        "pos_compra": classify_voc_plane("Depois que atualizou mudou a versao anterior e a migracao da equipe travou.", platform="google_play", rating=3),
    }
    for expected_plane, res in samples.items():
        assert res["voc_plane"] == expected_plane, (expected_plane, res)


def test_objection_eligibility_distinguishes_fact_vs_inference():
    disq = classify_objection_eligibility({"relevance_tier": "excluded", "text": "PicPay travou"})
    assert disq["eligible"] is False
    assert disq["objection_basis"] == "disqualified_tier"

    adj = classify_objection_eligibility({"relevance_tier": "adjacent_benchmark", "platform": "google_play", "text": "WhatsApp Business cobra por lista"})
    assert adj["eligible"] is True
    assert adj["objection_basis"] == "adjacent_benchmark_hypothesis"
    assert adj["epistemic_level"] == "E3_inferred"

    usage = classify_objection_eligibility({"relevance_tier": "core_b2b", "platform": "google_play", "text": "[Bling · 1/5] Sistema trava ao emitir boleto e atendimento ruim."})
    assert usage["eligible"] is True
    assert usage["objection_basis"] == "inferred_from_usage_friction"
    assert usage["epistemic_level"] == "E3_inferred"

    direct = classify_objection_eligibility({"relevance_tier": "core_b2b", "platform": "youtube", "text": "Nao fechei porque a implantacao e o treinamento da equipe tomam muito tempo."})
    assert direct["eligible"] is True
    assert direct["objection_basis"] == "direct_buying_objection"
    assert direct["epistemic_level"] == "E1_observed"


def test_compute_nominal_krippendorff_alpha_bounds():
    assert compute_nominal_krippendorff_alpha(["a", "b", "c"], ["a", "b", "c"]) is None
    assert compute_nominal_krippendorff_alpha(["problema", "insatisfacao", "experiencia", "necessidade"], ["problema", "insatisfacao", "experiencia", "necessidade"]) == 1.0
    low = compute_nominal_krippendorff_alpha(
        ["problema", "problema", "insatisfacao", "experiencia", "necessidade", "pos_compra"],
        ["experiencia", "necessidade", "experiencia", "insatisfacao", "problema", "insatisfacao"],
    )
    assert low is not None and low < 0.5


def _synthetic_multifonte_corpus() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    # Tema 1: Implantação & Suporte ERP/CRM (com contra-evidências positivas no mesmo tema)
    for i in range(6):
        rows.append({"code": f"E{len(rows)+1:03d}", "platform": "google_play", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_title": "Google Play · Omie (1★)", "excerpt": f"[Omie · 1/5] Implantacao e suporte tecnico demoram muito e trava cadastro {i}."})
        rows.append({"code": f"E{len(rows)+1:03d}", "platform": "reclame_aqui", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_title": "Reclame Aqui Omie", "excerpt": f"Contratei implantacao e suporte tecnico nao responde chamado de migracao {i}."})
    for i in range(3):
        rows.append({"code": f"E{len(rows)+1:03d}", "platform": "google_play", "evidence_type": "criterio", "relevance_tier": "core_b2b", "source_title": "Google Play · Omie (5★)", "excerpt": f"[Omie · 5/5] Implantacao guiada e suporte tecnico funcionam bem na rotina {i}."})

    # Tema 2: Planilha / WhatsApp vs Centralização
    for i in range(6):
        rows.append({"code": f"E{len(rows)+1:03d}", "platform": "youtube", "evidence_type": "dor", "relevance_tier": "core_b2b", "source_title": "Gestão PME", "excerpt": f"Perdemos historico no WhatsApp e planilha nao aguenta mais controle comercial {i}."})
        rows.append({"code": f"E{len(rows)+1:03d}", "platform": "google_business", "evidence_type": "desejo", "relevance_tier": "core_b2b", "source_title": "Consultoria CRM", "excerpt": f"Precisamos centralizar vendas e automatizar processo fora da planilha e WhatsApp {i}."})

    # Amostras de outros planos para cobertura completa
    rows.extend([
        {"platform": "youtube", "evidence_type": "desejo", "relevance_tier": "core_b2b", "excerpt": "Estou comparando Bling vs Omie para substituir planilha financeira."},
        {"platform": "google_business", "evidence_type": "desejo", "relevance_tier": "core_b2b", "excerpt": "Quero contratar sistema CRM, quanto custa implantacao assistida?"},
        {"platform": "youtube", "evidence_type": "objecao", "relevance_tier": "core_b2b", "excerpt": "Desisti de fechar contrato anual pelo custo de implantacao elevado."},
        {"platform": "google_play", "evidence_type": "dor", "relevance_tier": "core_b2b", "excerpt": "[Agendor · 3/5] Depois que atualizou mudou a versao anterior e dificultou onboarding."},
    ])
    for idx, r in enumerate(rows, start=1):
        r["code"] = f"E{idx:03d}"
    return rows


def test_build_voc_matrix_and_claims_and_persist_db():
    corpus = _synthetic_multifonte_corpus()
    res = build_voc_matrix_and_claims(corpus, max_claims=6)

    planes = res["eight_planes"]
    assert set(planes.keys()) == set(VOC_EIGHT_PLANES)
    rel = res["coding_reliability"]
    assert isinstance(rel["krippendorff_alpha"], float)
    assert rel["n_items_coded"] == len(corpus)

    claims = res["claim_candidates"]
    assert len(claims) >= 2
    assert any(c["status"] == "accepted" and c["epistemic_level"] == "E2_corroborated" and c["n_sources"] >= 2 for c in claims)
    assert any(len(c["counter_evidence_codes"]) >= 1 for c in claims)

    # Persistência idempotente em SQLite in-memory
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        u = User(email="voc@vrtice.test", name="VoC", hashed_password="x", role="client", is_active=True)
        db.add(u)
        db.flush()
        t = Tenant(owner_id=u.id, name="Vrtice", social_handle="@vrtice", niche="ops")
        db.add(t)
        db.flush()
        st = PersonaStudy(tenant_id=t.id, study_name="Rebuild 290", status="processing", platforms_config={"method": "PRISMA_2_1"})
        db.add(st)
        db.flush()

        ev_objs: List[PrismaEvidence] = []
        for item in corpus:
            ev = PrismaEvidence(
                study_id=st.id,
                tenant_id=t.id,
                code=item["code"],
                territory="voz_consumidor",
                platform=item["platform"],
                source_url=f"https://example.com/{item['code']}",
                source_title=item.get("source_title", "Fonte"),
                query="crm pme",
                evidence_type=item["evidence_type"],
                context="Teste VoC",
                excerpt=item["excerpt"],
                content_hash=hashlib.sha256(item["code"].encode()).hexdigest()[:40],
                weight=10,
                lang="pt",
                licence_basis="public_url",
            )
            db.add(ev)
            ev_objs.append(ev)
        db.flush()

        saved = persist_voc_claims_to_db(db, study=st, evidences=ev_objs, claim_candidates=claims)
        assert len(saved) == len(claims)
        assert db.query(PrismaClaim).filter(PrismaClaim.study_id == st.id).count() == len(claims)
        links = db.query(PrismaClaimEvidence).all()
        roles = {lk.role for lk in links}
        assert "support" in roles
        assert "counter" in roles
    finally:
        db.close()


def test_google_play_only_claims_never_reach_e2_corroborated():
    gp_only = [
        {"code": f"E{i:03d}", "platform": "google_play", "evidence_type": "objecao", "relevance_tier": "core_b2b", "excerpt": f"[Omie · 1/5] Sistema trava na emissao de nota fiscal e suporte demora {i}."}
        for i in range(1, 7)
    ]
    res = build_voc_matrix_and_claims(gp_only, max_claims=3)
    claims = res["claim_candidates"]
    assert len(claims) >= 1
    assert all(c["epistemic_level"] != "E2_corroborated" for c in claims)
    assert all(c["status"] == "hypothesis" for c in claims)
    assert all(c["direct_sources"] == [] for c in claims)


def test_entity_independence_grouping_prevents_double_counting_same_listing():
    assert compute_independence_group("google_business", "https://maps.google.com/?cid=123", "", "[Total Soluções / Nota 1/5] Ruim") == "google_business:total_solucoes"
    assert compute_independence_group("reclame_aqui", "https://www.reclameaqui.com.br/contaazul/caso-1/") == "reclame_aqui:contaazul"

    same_entities = [
        {"code": "E001", "platform": "google_business", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_url": "https://maps.google.com/?cid=1", "excerpt": "[Total Soluções / Nota 1/5] Sistema trava e suporte ruim caso 1."},
        {"code": "E002", "platform": "google_business", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_url": "https://maps.google.com/?cid=1", "excerpt": "[Total Soluções / Nota 1/5] Sistema trava e suporte ruim caso 2."},
        {"code": "E003", "platform": "reclame_aqui", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_url": "https://reclameaqui.com.br/contaazul/a/", "excerpt": "Sistema trava e suporte nao responde caso 3."},
    ]
    res = build_voc_matrix_and_claims(same_entities, max_claims=1)
    # 2 grupos independentes reais (`google_business:total_solucoes` + `reclame_aqui:contaazul`), mas se reduzirmos a 1 só grupo não pode aprovar E2
    single_entity = [
        {"code": "E001", "platform": "google_business", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_url": "https://maps.google.com/?cid=1", "excerpt": "[Total Soluções / Nota 1/5] Sistema trava no modulo fiscal caso 1."},
        {"code": "E002", "platform": "google_business", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_url": "https://maps.google.com/?cid=1", "excerpt": "[Total Soluções / Nota 1/5] Sistema trava no modulo fiscal caso 2."},
        {"code": "E003", "platform": "google_business", "evidence_type": "objecao", "relevance_tier": "core_b2b", "source_url": "https://maps.google.com/?cid=1", "excerpt": "[Total Soluções / Nota 1/5] Sistema trava no modulo fiscal caso 3."},
    ]
    res_single = build_voc_matrix_and_claims(single_entity, max_claims=2)
    assert all(c["epistemic_level"] != "E2_corroborated" for c in res_single["claim_candidates"])
    assert len(res["claim_candidates"]) >= 1
