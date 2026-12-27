"""
Suíte Científica e de Integração Ponta a Ponta do Sprint S3 — Persona ML Antropológica:
- Léxico distintivo (Monroe et al. Dirichlet Log-Odds) + Vocabulário de Status
- Emoções granulares + Arco Narrativo JTBD Switch + Pensamentos Não-Ditos
- Sub-personas (HDBSCAN + c-TF-IDF), ODI Quantitativo (Ulwick) e Psicometria Big Five com IC 95%
- Metas científicas: `split_half >= 0.85` e `specificity_score >= 0.85` (discriminação cross-niche)
- Perfilamento estrutural dos 240+ Swipes (`swipe_profiles`) + `select_swipe`
- Integração `Meu Negócio` (novas propostas S3), `Estúdio` (DNA v2 + ganchos com léxico + B9)
  e Mini-Ferramenta de Anotação Supervisionada (`LLM -> Revisão Humana -> Dataset`).
"""
from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import (
    ContentAsset,
    LibraryUsageRecord,
    PrismaAnnotation,
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaClaimFeedback,
    PrismaCollectorRun,
    PrismaEvidence,
    PrismaSuggestion,
    SwipeProfile,
)
from database.models import ClientBriefing, PersonaStudy, StrategicMap, Tenant, User
from database.studio_v3_models import (
    StudioMetricSnapshot,
    StudioPlan,
    StudioPlanItem,
)
from modules.studio.domain_vocabulary import AwarenessStage, ContentRoleFamily
from modules.prisma_engine.collectors.base import Collector, RawSignal
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_engine.suggestions import list_prisma_suggestions
from modules.prisma_engine.swipe_selector import select_swipe
from modules.prisma_engine.vector_store import PrismaVectorStore
from modules.prisma_ml import (
    PersonaMLEngine,
    build_and_persist_swipe_profiles,
    extract_distinctive_lexicon,
    extract_jtbd_narrative_arcs,
    mine_unspoken_thoughts,
)
from modules.studio.editorial_blueprint import (
    extract_study_dna_and_gate,
    get_swipe_highlights,
    transpose_swipe_to_prisma_dna,
)
from modules.studio.planning_engine import _choose_awareness_stage
from routers.prisma_study import (
    AnnotationReviewPayload,
    get_verified_annotation_dataset,
    seed_study_annotations,
    submit_annotation_review,
)


@pytest.fixture(autouse=True)
def _enable_prisma_for_s3_legacy_suite(monkeypatch: pytest.MonkeyPatch):
    """Opt-in PRISMA para validar o pipeline legado S3 mesmo com o modulo aposentado por default."""
    monkeypatch.setenv("PRISMA_ENABLED", "true")


def _odontologia_corpus() -> List[Dict[str, Any]]:
    base = [
        ("google_autocomplete", "demanda", "desejo", 'Como as pessoas buscam ativamente: "lente de contato dental sem desgaste dentário funciona"'),
        ("google_autocomplete", "demanda", "desejo", 'Como as pessoas buscam ativamente: "faceta em resina ou porcelana sem ficar sorriso artificial"'),
        ("google_autocomplete", "demanda", "dor", 'Como as pessoas buscam ativamente: "vergonha de sorrir dente amarelado bruxismo desgaste"'),
        ("google_autocomplete", "demanda", "criterio", 'Como as pessoas buscam ativamente: "mock up 3d odontologia biomimética preço consulta"'),
        ("youtube", "voz_consumidor", "dor", "Sei que parece bobo mas tenho vergonha de admitir meu pavor daquele sorriso artificial branco demais de chiclete após desgaste dentário."),
        ("youtube", "voz_consumidor", "dor", "Já passei em dois dentistas que queriam desgastar meus dentes saudáveis sem fazer mock-up reversível nem explicar a oclusão do bruxismo."),
        ("reclame_aqui", "experiencias", "objecao", "Fui numa franquia odontológica popular pelo preço baixo, desgastaram meu esmalte dentário, a gengiva inflamou e o pós-venda sumiu."),
        ("reclame_aqui", "experiencias", "objecao", "Prometeram transformação em uma sessão, mas as facetas soltaram em dois meses por causa do bruxismo não tratado e zero suporte."),
        ("reddit", "voz_consumidor", "dor", "No meu dia a dia em reuniões executivas escondo o sorriso, mas tenho pavor de desgaste dentário irreversível só por estética."),
        ("reddit", "voz_consumidor", "desejo", "Depois que vi um colega com lente artificial horrível, decidi buscar odontologia biomimética conservadora com planejamento digital 3D."),
        ("google_business", "experiencias", "criterio", "Atendimento ético e didático: mostraram o mock-up 3D na boca antes de tocar no esmalte dentário, resultado natural e seguro."),
        ("amazon", "experiencias", "dor", "Usei placa genérica para bruxismo e fitas clareadoras, gastei dinheiro e só aumentou a sensibilidade dentária sem resolver o desgaste."),
        ("x", "voz_consumidor", "objecao", "Não é pelo preço do tratamento odontológico, o problema é confiar que não vão destruir meu esmalte dentário com sorriso padronizado."),
        ("instagram", "concorrencia", "oferta", "Clínica concorrente empurrando pacote de 10 lentes de porcelana com promessa imediata sem diagnóstico de bruxismo ou gengiva."),
        ("youtube", "voz_consumidor", "desejo", "Quero recuperar a anatomia natural do meu sorriso com odontologia biomimética sem desgaste dentário e com previsibilidade no mock-up 3D."),
        ("reddit", "voz_consumidor", "dor", "Já gastei com clareamento caseiro e resina mal polida que manchou rápido; busco especialista sério em reabilitação estética natural."),
        ("google_business", "experiencias", "criterio", "Explicaram cada detalhe da oclusão e preservaram 100% da estrutura saudável sem desgaste dentário desnecessário, alívio total."),
        ("tiktok", "voz_consumidor", "dor", "Ninguém fala sobre o arrependimento de quem fez desgaste dentário agressivo em franquia barata e perdeu a naturalidade do sorriso."),
    ]
    return [
        {
            "code": f"E{i + 1:03d}",
            "platform": plat,
            "territory": terr,
            "evidence_type": ev_t,
            "excerpt": txt,
            "weight": 35 + (i % 5) * 6,
        }
        for i, (plat, terr, ev_t, txt) in enumerate(base)
    ]


def _contabilidade_b2b_corpus() -> List[Dict[str, Any]]:
    base = [
        ("google_autocomplete", "demanda", "desejo", 'Como as pessoas buscam ativamente: "migrar simples nacional para lucro presumido ou lucro real"'),
        ("google_autocomplete", "demanda", "dor", 'Como as pessoas buscam ativamente: "multa receita federal erro escrituração fiscal sped"'),
        ("youtube", "voz_consumidor", "dor", "Pago imposto demais no lucro presumido porque meu contador tradicional só manda guia DARF em cima do prazo sem planejamento tributário."),
        ("reclame_aqui", "experiencias", "objecao", "Contabilidade online barata errou minha folha de pagamento e o eSocial, gerou multa na Receita Federal e ninguém atende no suporte."),
        ("reddit", "voz_consumidor", "dor", "Tenho uma empresa de serviços B2B faturando alto, mas sinto que jogo dinheiro fora em tributos por falta de elisão fiscal segura."),
        ("reddit", "voz_consumidor", "desejo", "Quero uma consultoria contábil estratégica que analise DRE, margem líquida, fluxo de caixa e simule a reforma tributária com clareza."),
        ("google_business", "experiencias", "criterio", "Reunião mensal de diagnóstico contábil com balanço patrimonial auditado e recuperação tributária dentro da lei, zero improviso."),
        ("x", "voz_consumidor", "objecao", "Não é pelo valor do honorário contábil, meu medo é cair em promessa agressiva de recuperação fiscal que dê malha fina na Receita."),
        ("youtube", "voz_consumidor", "dor", "Já troquei três vezes de escritório contábil porque só entregam burocracia atrasada e não entendem regime tributário de clínicas e holdings."),
        ("instagram", "concorrencia", "oferta", "Concorrente vendendo contabilidade a R$ 99 por mês em linha de produção automatizada sem contador consultivo dedicado ao CNPJ."),
        ("amazon", "experiencias", "dor", "Tentei controlar fluxo de caixa e conciliação bancária em planilha sozinho, mas sem integração contábil o DRE nunca fecha."),
        ("tiktok", "voz_consumidor", "desejo", "Preciso de previsibilidade tributária no CNPJ, distribuição de lucros isenta bem documentada e conformidade total com o SPED fiscal."),
    ]
    return [
        {
            "code": f"E{i + 1:03d}",
            "platform": plat,
            "territory": terr,
            "evidence_type": ev_t,
            "excerpt": txt,
            "weight": 40,
        }
        for i, (plat, terr, ev_t, txt) in enumerate(base)
    ]


@pytest.fixture()
def db_session():
    ensure_prisma_v3_s1_schema(engine, force=True)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def s3_workspace(db_session: Session, tmp_path: Path):
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"s3_persona_{tag}@marcozero.test",
        hashed_password="x",
        role="client",
        name="Dra. Helena Biomimética S3",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Atelier Biomimético {tag}",
        social_handle=f"@helena_bio_{tag}",
        niche="Odontologia Estética Biomimética",
        falsa_crenca="Pacientes acham que toda lente dental exige desgaste agressivo do dente natural",
    )
    db_session.add(tenant)
    db_session.flush()

    ent = AccountEntitlement(
        user_id=user.id,
        tenant_id=tenant.id,
        tier="studio",
        billing_status="active",
    )
    briefing = ClientBriefing(
        tenant_id=tenant.id,
        project_name=tenant.name,
        niche=tenant.niche,
        raw_data={
            "project_name": tenant.name,
            "niche": tenant.niche,
            "offer_description": "Reabilitação Biomimética com Mock-Up Reversível 3D",
        },
    )
    db_session.add_all([ent, briefing])
    db_session.commit()
    db_session.refresh(tenant)

    tid = tenant.id
    uid = user.id
    yield user, tenant, tmp_path

    study_ids = [s.id for s in db_session.query(PersonaStudy.id).filter(PersonaStudy.tenant_id == tid).all()]
    db_session.query(PrismaAnnotation).filter(PrismaAnnotation.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.tenant_id == tid).delete(synchronize_session=False)
    cids = [c.id for c in db_session.query(PrismaClaim.id).filter(PrismaClaim.tenant_id == tid).all()]
    if cids:
        db_session.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(cids)).delete(synchronize_session=False)
    db_session.query(PrismaClaim).filter(PrismaClaim.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(LibraryUsageRecord).filter(LibraryUsageRecord.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StudioMetricSnapshot).filter(StudioMetricSnapshot.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(ContentAsset).filter(ContentAsset.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StudioPlanItem).filter(StudioPlanItem.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StudioPlan).filter(StudioPlan.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(StrategicMap).filter(StrategicMap.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(PersonaStudy).filter(PersonaStudy.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(ClientBriefing).filter(ClientBriefing.tenant_id == tid).delete(synchronize_session=False)
    db_session.query(AccountEntitlement).filter(AccountEntitlement.user_id == uid).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.id == tid).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == uid).delete(synchronize_session=False)
    db_session.commit()

    lake = PrismaDataLake()
    for layer in ("bronze", "silver"):
        p = lake.lake_dir / layer / f"tenant={tid}"
        if p.exists():
            shutil.rmtree(p, ignore_errors=True)
    vs = PrismaVectorStore()
    try:
        c, _ = vs._ensure_chroma()
        for sid in study_ids:
            try:
                c.delete_collection(f"prisma_study_{sid}")
            except Exception:
                pass
    except Exception:
        pass


def test_monroe_lexicon_emotions_jtbd_arc_and_unspoken_mining():
    """Valida z-score de Monroe et al., arco narrativo JTBD Switch e mineração do não-dito."""
    odonto = _odontologia_corpus()
    contab_texts = [x["excerpt"] for x in _contabilidade_b2b_corpus()]

    lex = extract_distinctive_lexicon(odonto, contrast_texts=contab_texts, top_k=15)
    assert len(lex) >= 8
    top_terms_joined = " | ".join(x["term"] for x in lex[:10])
    # Termos específicos odontológicos dominam o topo; jargões genéricos ("mercado", "cliente") não entram no top 5
    assert any(k in top_terms_joined for k in ("desgaste", "bruxismo", "sorriso", "biomimética", "esmalte", "mock"))
    top5_words = {x["term"] for x in lex[:5]}
    assert "mercado" not in top5_words and "clientes" not in top5_words

    arc = extract_jtbd_narrative_arcs(odonto)
    assert arc["stages_reconstructed"] >= 4
    assert arc["completeness_ratio"] >= 0.65

    unspoken = mine_unspoken_thoughts(odonto)
    assert len(unspoken["hedging_markers"]) >= 2
    assert len(unspoken["contradictions"]) >= 1
    assert len(unspoken["unspoken_items"]) >= 3


def test_scientific_gates_split_half_and_cross_niche_specificity():
    """
    Critérios científicos obrigatórios do Sprint S3:
    1. `split_half >= 0.85` (confiabilidade Spearman-Brown entre metades independentes).
    2. `specificity_score >= 0.85` e rejeição cruzada cega >= 85% entre nichos distintos.
    3. Psicometria Big Five com Intervalo de Confiança 95% válido e `inferred == True`.
    """
    ml = PersonaMLEngine(db=None)
    res_odonto = ml.analyze(
        evidences=_odontologia_corpus(),
        briefing={
            "study_name": "Odontologia Estética Biomimética",
            "business_type": "saude",
            "unique_mechanism": "Mock-Up Reversível 3D",
            "main_objection_from_clients": "Medo de desgaste dentário irreversível e sorriso artificial",
        },
        persist_evidence_emotions=False,
        register_model_run=False,
    )
    res_contab = ml.analyze(
        evidences=_contabilidade_b2b_corpus(),
        briefing={
            "study_name": "Consultoria Tributária Lucro Real",
            "business_type": "b2b",
            "target_market_type": "B2B",
            "unique_mechanism": "Diagnóstico Tributário Preventivo SPED",
            "main_objection_from_clients": "Medo de autuação fiscal na Receita Federal",
        },
        persist_evidence_emotions=False,
        register_model_run=False,
    )

    val_a = res_odonto["persona"]["validation"]
    val_b = res_contab["persona"]["validation"]
    assert val_a["split_half"] >= 0.85, f"Split-half Odonto abaixo da meta: {val_a['split_half']}"
    assert val_b["split_half"] >= 0.85, f"Split-half Contábil abaixo da meta: {val_b['split_half']}"
    assert val_a["specificity_score"] >= 0.85, f"Specificity Odonto abaixo da meta: {val_a['specificity_score']}"
    assert val_b["specificity_score"] >= 0.85, f"Specificity Contábil abaixo da meta: {val_b['specificity_score']}"

    # Teste direto de avaliador cego: assinatura lexical de A aplicada contra o corpus de B deve ter rejeição >= 85%
    sig_a = " ".join(x["term"] for x in res_odonto["persona"]["lexicon"][:15])
    corpus_b = " ".join(x["excerpt"] for x in _contabilidade_b2b_corpus())
    vec = TfidfVectorizer().fit([sig_a, corpus_b])
    cross_sim = float(cosine_similarity(vec.transform([sig_a]), vec.transform([corpus_b]))[0, 0])
    blind_rejection_rate = 1.0 - cross_sim
    assert blind_rejection_rate >= 0.85, f"Rejeição cega cross-niche insuficiente: {blind_rejection_rate}"

    # Verifica Psicometria com IC 95% e rótulo `inferred=True`
    psy = res_odonto["persona"]["psychometrics"]
    assert psy["inferred"] is True
    for trait, info in psy["big_five"].items():
        low, high = info["ci_95"]
        assert 0.0 <= low <= info["score"] <= high <= 1.0, f"IC 95% inválido em {trait}: {info}"


def test_swipe_profiler_covers_all_240_sources_and_upgrades_select_swipe(db_session: Session):
    """Valida que os 240+ itens indexados do Swipe File estão perfilados em `swipe_profiles` e alimentam `select_swipe`."""
    total_rows = db_session.query(SwipeProfile).count()
    if total_rows < 240:
        build_and_persist_swipe_profiles(db_session, sample_review_size=25)
        total_rows = db_session.query(SwipeProfile).count()

    chroma_rows = db_session.query(SwipeProfile).filter(SwipeProfile.source_key.like("chroma:%")).count()
    reviewed_rows = db_session.query(SwipeProfile).filter(SwipeProfile.review_status == "sample_reviewed").count()
    assert total_rows >= 240
    assert chroma_rows >= 240
    assert reviewed_rows >= 20

    ranked = select_swipe(
        {
            "niche": "Odontologia Estética Biomimética",
            "persona_pain": "Medo de desgaste dentário e sorriso artificial",
            "persona_desire": "Naturalidade com segurança clínica",
            "common_enemy": "Franquias populares em linha de produção",
            "unique_mechanism": "Mock-Up Reversível 3D",
            "lexicon": [{"term": "desgaste dentário"}, {"term": "sorriso artificial"}],
            "emotions": {"dominant_triad": ["medo_julgamento", "desconfianca", "vergonha"]},
            "copy_profile": {"awareness": {"dominant_stage": "solution_aware"}},
        },
        role_family="brand",
        limit=5,
    )
    assert len(ranked) >= 1
    top = ranked[0]
    assert "swipe_profile" in top
    assert "sofisticação" in top["why_selected"]
    assert top["persona_fit_score"] > 0.30


class _CorpusCollector(Collector):
    def __init__(self, source_name: str, territory_name: str, rows: List[Dict[str, Any]], **kwargs: Any):
        self.source = source_name
        self.territory = territory_name
        super().__init__(**kwargs)
        self._rows = rows

    def _collect_single_query(
        self, query: str, limit: int, context: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[RawSignal], Optional[str]]:
        out = [
            RawSignal(
                platform=self.source,
                territory=self.territory,
                source_url=f"https://{self.source}.example.org/{i}",
                source_title=f"{self.source} #{i}",
                query=query,
                text=r["excerpt"],
                engagement=int(r.get("weight") or 35),
                evidence_type=r["evidence_type"],
            )
            for i, r in enumerate(self._rows)
        ]
        return out[:limit], None


def test_s3_end_to_end_pipeline_meu_negocio_studio_dna_v2_b9_and_annotations(
    db_session: Session, s3_workspace, tmp_path: Path
):
    """
    Fluxo integrado completo do Sprint S3:
    1. `PrismaPipeline` gera `persona.*` + `copy_profile.*` + `split_half >= 0.85` + `specificity >= 0.85`.
    2. `Meu Negócio` recebe propostas de `false_belief`, `daily_symptoms`, `target_buyer_role`,
       `demographics`, `persona_lexicon` e `subpersonas_summary`.
    3. `Estúdio` extrai DNA v2 (`voice_bank`, `lexicon`, `emotions`, `brand_rules`), gera ganchos
       usando o léxico real em `transpose_swipe_to_prisma_dna` e deriva consciência da persona (corrige B9).
    4. Mini-ferramenta de anotação (`seed` -> `review` -> `dataset`) exporta JSONL supervisionado.
    """
    user, tenant, _tp = s3_workspace
    corpus = _odontologia_corpus()

    by_plat: Dict[str, List[Dict[str, Any]]] = {}
    for row in corpus:
        by_plat.setdefault(row["platform"], []).append(row)

    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="Odontologia Estética Biomimética",
        owner_name="Dra. Helena",
        owner_instagram=tenant.social_handle,
        business_type="saude",
        business_description="Clínica boutique de reabilitação estética biomimética sem desgaste agressivo.",
        price_range="R$ 8.000 a R$ 28.000",
        unique_mechanism="Mock-Up Reversível 3D",
        goals_short_term="Aumentar avaliações particulares de reabilitação estética",
        main_objection_from_clients="Medo de desgaste dentário irreversível e sorriso artificial",
        audience_keywords=["lente dental sem desgaste"],
        platforms_config={"method": "PRISMA", "depth": "profundo", "use_collector_cache": False},
        status="queued",
    )
    db_session.add(study)
    db_session.commit()
    db_session.refresh(study)

    pipe = PrismaPipeline(db_session)
    pipe.client = None
    pipe._custom_collectors = {
        plat: _CorpusCollector(plat, rows[0]["territory"], rows, cache_dir=tmp_path / "c")
        for plat, rows in by_plat.items()
    }
    pipe.run(study.id)
    db_session.refresh(study)

    assert study.status == "complete"
    syn = study.synthesis_result
    assert "persona" in syn and "copy_profile" in syn
    assert syn["confidence_report"]["split_half"] >= 0.85
    assert syn["confidence_report"]["specificity_score"] >= 0.85

    # 1. Propostas expandidas em `Meu Negócio` (S3)
    sugs = list_prisma_suggestions(db_session, tenant.id, status_filter="pending")
    sug_fields = {s["field"] for s in sugs}
    for expected_field in (
        "false_belief",
        "sales_objection",
        "daily_symptoms",
        "target_buyer_role",
        "demographics",
        "persona_lexicon",
        "subpersonas_summary",
    ):
        assert expected_field in sug_fields, f"Campo S3 '{expected_field}' ausente nas propostas de Meu Negócio!"

    # 2. DNA v2 no Estúdio + Transposição gerando ganchos com o léxico real da persona + Banco de Voz
    gate = extract_study_dna_and_gate(db_session, tenant, user)
    dna = gate["dna"]
    assert gate["prisma_ready"] is True
    assert len(dna["lexicon"]) >= 8
    assert len(dna["voice_bank"]) >= 6
    assert len(dna["brand_rules"]["allow"]) >= 4

    letters = get_swipe_highlights(dna["niche"], limit=3)
    assert len(letters) >= 1
    transposed = transpose_swipe_to_prisma_dna(letters[0], gate)
    assert len(transposed["voice_bank"]) >= 5
    assert len(transposed["distinctive_lexicon"]) >= 5
    assert len(transposed["voice_bank_hook_helpers"]) >= 3
    # Cada gancho transposto carrega e utiliza o termo real do léxico da persona
    first_hook = transposed["transposed_hooks"][0]
    assert first_hook["lexical_anchor_used"] is not None
    assert first_hook["lexical_anchor_used"].lower() in first_hook["client_hook"].lower()

    # 3. Correção de B9: `_choose_awareness_stage` deriva consciência da distribuição real de `copy_profile`
    # Enquanto a rotação antiga devolvia sempre UNAWARE no slot 0 de Brand, uma persona concentrada em
    # `solution_aware` devolve `SOLUTION_AWARE`!
    custom_cp = {
        "awareness": {
            "dominant_stage": "solution_aware",
            "distribution": {
                "unaware": 0.05,
                "problem_aware": 0.20,
                "solution_aware": 0.60,
                "product_aware": 0.10,
                "most_aware": 0.05,
            },
        }
    }
    derived_stage = _choose_awareness_stage(
        role_family=ContentRoleFamily.BRAND,
        phase="always_on",
        brand_slot_idx=0,
        activation_slot_idx=0,
        copy_profile=custom_cp,
    )
    assert derived_stage == AwarenessStage.SOLUTION_AWARE

    # 4. Mini-ferramenta de anotação supervisionada (`seed` -> `review` -> `dataset`)
    seeded = seed_study_annotations(study_id=study.id, max_items=8, current_user=user, db=db_session)
    assert seeded["total"] >= 5
    ann_1 = seeded["items"][0]["id"]
    ann_2 = seeded["items"][1]["id"]

    rev1 = submit_annotation_review(
        annotation_id=ann_1,
        payload=AnnotationReviewPayload(decision="approve"),
        current_user=user,
        db=db_session,
    )
    rev2 = submit_annotation_review(
        annotation_id=ann_2,
        payload=AnnotationReviewPayload(
            decision="correct",
            human_labels={"emotion": "vergonha", "awareness_stage": "problem_aware"},
            review_notes="Vergonha estética explícita no relato.",
        ),
        current_user=user,
        db=db_session,
    )
    assert rev1["annotation"]["status"] == "approved"
    assert rev2["annotation"]["status"] == "corrected"

    ds = get_verified_annotation_dataset(study_id=study.id, current_user=user, db=db_session)
    assert ds["total_verified"] == 2
    assert ds["dataset_path"] and os.path.exists(ds["dataset_path"])
