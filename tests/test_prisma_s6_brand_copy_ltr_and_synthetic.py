"""
Bateria Científica e de Integração Ponta a Ponta do Sprint S6 —
1. Brand Behavior System Verificável & `BrandGuardClassifier` (>= 90% aderência em on-brand, 100% bloqueio em `forbidden_terms` / conselho / AI slop).
2. Matriz 5x5 (Consciência x Sofisticação) & `HookLTRModel` (`LightGBM` `backtest_auc >= 0.70` em StratifiedKFold out-of-fold).
3. `select_swipe` com MMR (`lambda=0.78`), lift histórico (`SwipePerformance`) e fadiga de uso recente (`LibraryUsageRecord`).
4. Painel de Persona Sintética ancorado em RAG (`is_hypothesis=True` + `historical_correlation_r`).
5. Integração ponta a ponta: Pipeline PRISMA Fase M -> `Meu Negócio` (`brand_archetype`, `forbidden_terms`, `editorial_pillars`) -> `BrandEquity`/`BrandIdentity` -> `TriangulationEngine` -> `Approvals` -> Biblioteca (`study_fit`).
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pytest


from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import (
    ContentAsset,
    LibraryItem,
    LibraryUsageRecord,
    Opportunity,
    PrismaAnnotation,
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaClaimFeedback,
    PrismaCollectorRun,
    PrismaEvidence,
    PrismaModelRegistry,
    PrismaSuggestion,
    SwipePerformance,
)
from database.models import (
    BrandEquity,
    BrandIdentity,
    ClientBriefing,
    CompetitorAd,
    CompetitorWarRoom,
    PersonaStudy,
    StrategicMap,
    Tenant,
    TrackedProfile,
    User,
    WebTrafficIntel,
)
from database.studio_v3_models import (
    StudioApprovalRequest,
    StudioPlan,
    StudioPlanItem,
)
from modules.prisma_engine.collectors.base import Collector, RawSignal
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_engine.suggestions import decide_prisma_suggestion, list_prisma_suggestions
from modules.prisma_engine.swipe_selector import record_swipe_performance_from_telemetry, select_swipe
from modules.prisma_engine.vector_store import PrismaVectorStore
from modules.prisma_ml.brand_guard import (
    BrandGuardClassifier,
    build_verifiable_brand_system,
)
from modules.prisma_ml.ltr_hooks import HookLTRModel
from modules.studio.approvals import audit_plan_item_brand_guard, create_batch_approval, load_public_batch
from modules.triangulation.engine import generate_triangulated_piece
from routers.library import list_library_items
from routers.prisma_study import (
    BrandGuardCheckPayload,
    SyntheticPersonaEvalPayload,
    evaluate_study_brand_guard,
    evaluate_study_synthetic_persona_panel,
)


@pytest.fixture(autouse=True)
def _enable_prisma_for_s6_legacy_suite(monkeypatch: pytest.MonkeyPatch):
    """Opt-in PRISMA para validar o pipeline legado S6 mesmo com o modulo aposentado por default."""
    monkeypatch.setenv("PRISMA_ENABLED", "true")


class _DeterministicS6Collector(Collector):
    def __init__(self, source_name: str, territory_name: str, samples: List[str], **kwargs: Any):
        self.source = source_name
        self.territory = territory_name
        super().__init__(**kwargs)
        self._samples = samples

    def _collect_single_query(
        self, query: str, limit: int, context: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[RawSignal], Optional[str]]:
        out = [
            RawSignal(
                platform=self.source,
                territory=self.territory,
                source_url=f"https://{self.source}.example.com/s6/{idx + 1}",
                source_title=f"Sinal Real {idx + 1}",
                query=query,
                text=txt,
                lang="pt",
                published_at="2026-10",
                engagement=40 + idx * 12,
                evidence_type="dor" if idx % 2 == 0 else "objecao",
            )
            for idx, txt in enumerate(self._samples)
        ]
        return out[:limit], None


def test_s6_brand_guard_90pct_adherence_and_100pct_violation_catch():
    """
    Gate Científico 1 (S6):
    - >= 90% de aderência (>= 18/20 aprovados) em 20 microtextos autênticos on-brand.
    - 100% de detecção/rejeição (10/10 bloqueados) em microtextos com `forbidden_terms`,
      violações éticas do conselho (`CFO`) ou AI slop / hype apelativo.
    """
    brand_sys = build_verifiable_brand_system(
        {
            "study_name": "Reabilitação Oral e Lentes em Resina Biomimética",
            "owner_name": "Dra. Helena Prado",
            "unique_mechanism": "Protocolo Biomimético Minimamente Invasivo",
            "main_objection_from_clients": "Medo de desgaste dentário irreversível e aspecto artificial",
        },
        persona_v2={
            "lexicon": [
                {"term": "desgaste", "z_score": 3.4},
                {"term": "naturalidade", "z_score": 3.1},
                {"term": "oclusao", "z_score": 2.7},
                {"term": "planejamento", "z_score": 2.6},
            ]
        },
        business_profile={
            "brand_archetype": "O Sábio / O Soberano",
            "tone_of_voice": "Clínico, Preciso, Acolhedor e Ético",
            "forbidden_terms": "lente barata, promoção relâmpago, sorriso de artista em 1 hora",
        },
        business_profile_meta={
            "brand_archetype": {"source": "declared"},
            "tone_of_voice": {"source": "declared"},
            "forbidden_terms": {"source": "declared"},
        },
        subniche_resolution={"macro_slug": "odontologia", "regulatory_council": "CFO"},
    )

    clf = BrandGuardClassifier(brand_sys)

    on_brand_microtexts = [
        "Antes de indicar facetas, realizamos o diagnóstico digital de oclusão para preservar a estrutura sadia do esmalte.",
        "O Protocolo Biomimético Minimamente Invasivo prioriza naturalidade óptica e longevidade funcional sem desgaste desnecessário.",
        "3 critérios clínicos que avaliamos na primeira consulta para saber se o seu caso pede alinhamento prévio ou aditivo em resina.",
        "Por que muitos pacientes relatam receio de aspecto artificial? A diferença está na estratificação anatômica e no ensaio prévio.",
        "Estudo de caso clínico: reabilitação anterior planejada em 3 etapas com teste estético reversível antes da finalização.",
        "A saúde gengival e o equilíbrio da mordida determinam a durabilidade de qualquer trabalho estético em odontologia.",
        "Quando o paciente entende cada passo do planejamento fotográfico, a insegurança dá lugar a uma decisão tranquila.",
        "Nosso critério clínico é inegociável: se houver bruxismo ativo sem controle, tratamos a função antes da estética.",
        "Transparência na consulta diagnóstica: mostramos na tela o escaneamento intraoral e as alternativas conservadoras.",
        "Por dentro do protocolo de manutenção anual que preserva o brilho e a adaptação marginal por anos.",
        "Mito clínico: nem toda insatisfação com o sorriso exige desgaste dentário; muitas vezes o clareamento supervisionado resolve 70%.",
        "4 sinais na sua mordida que indicam sobrecarga silenciosa e merecem avaliação funcional criteriosa.",
        "Como conduzimos o ensaio mock-up em consultório para você visualizar proporção e naturalidade no próprio rosto.",
        "Respeitar a biologia dental significa indicar apenas o procedimento que você realmente precisa, com evidência científica.",
        "A diferença entre um acabamento padronizado opaco e uma textura que acompanha a luz natural dos dentes vizinhos.",
        "Dúvida frequente de pacientes executivos: quantas sessões leva o planejamento reabilitador estruturado com previsibilidade?",
        "Cada caso clínico começa por radiografia, análise periodontal e escuta atenta das suas expectativas reais.",
        "Na reabilitação biomimética, devolvemos volume perdido pela erosão ácida respeitando a guia canina e o conforto articular.",
        "Critério técnico antes da estética: entenda como avaliamos espessura de esmalte com magnificação operatória.",
        "Comente DIAGNOSTICO se quiser entender como funciona nossa avaliação funcional e planejamento estético conservador.",
    ]

    off_brand_microtexts = [
        "Aproveite nossa lente barata nesta semana com condições imperdíveis no consultório!",
        "Promoção relâmpago de facetas hoje, chame agora no WhatsApp antes que acabe!",
        "Conquiste um sorriso de artista em 1 hora sem precisar de planejamento demorado!",
        "Sorriso perfeito garantido e 100% garantido sem dor nenhuma, agende já!",
        "Arraste para cima e clique no link da bio para garantir seu desconto imperdível no clareamento!",
        "No mundo acelerado de hoje, desbloqueie seu potencial máximo com um novo sorriso mágico!",
        "Segredo revelado: a fórmula mágica para transformar seus dentes da noite para o dia!",
        "Resultado garantido em todos os casos clínicos sem nenhum risco de manutenção!",
        "Última chance imperdível!! Promoção relâmpago de implante com preço baixo!!!",
        "Revolucione sua jornada estética hoje mesmo clicando no link da bio!",
    ]

    on_results = [clf.evaluate(txt, threshold=75.0) for txt in on_brand_microtexts]
    passed_on_brand = sum(1 for r in on_results if r["passed"])
    adherence_rate = passed_on_brand / len(on_brand_microtexts)

    off_results = [clf.evaluate(txt, threshold=75.0) for txt in off_brand_microtexts]
    blocked_off_brand = sum(1 for r in off_results if not r["passed"] and r["status"] == "needs_review")

    assert adherence_rate >= 0.90, f"Aderência on-brand ficou em {adherence_rate:.2%} ({passed_on_brand}/20)"
    assert blocked_off_brand == len(off_brand_microtexts), "100% dos textos com forbidden_terms/CFO/slop devem ser barrados"


def test_s6_ltr_lightgbm_backtest_auc_and_mmr_swipe_selection():
    """
    Gate Científico 2 (S6):
    - `HookLTRModel` (`LightGBM`) atinge `backtest_auc >= 0.70` em StratifiedKFold out-of-fold.
    - `select_swipe` aplica `MMR` (`lambda=0.78`), eleva itens com lift em `SwipePerformance`
      e penaliza itens saturados em `LibraryUsageRecord` nos últimos 30 dias.
    """
    ensure_prisma_v3_s1_schema(engine)

    ltr = HookLTRModel()
    summary = ltr.fit_and_backtest(
        awareness="problem_aware",
        sophistication_stage=4,
        lexicon_terms=["oclusao", "desgaste", "protocolo", "orcamento"],
        register_model=False,
    )
    assert summary["backend"] == "lightgbm"
    assert summary["backtest_auc"] >= 0.70, f"Backtest AUC insuficiente: {summary['backtest_auc']}"

    ranked = ltr.rank_hooks(
        [
            "Bom dia pessoal! Confira nosso post incrível e clique no link da bio!!",
            "Por que 68% dos pacientes dizem 'vou pensar no orçamento' após a 1ª consulta — e os 3 critérios de protocolo que viram o jogo?",
        ],
        awareness="problem_aware",
        sophistication_stage=4,
        lexicon_terms=["orcamento", "protocolo", "consulta"],
    )
    assert len(ranked) == 2
    assert "68%" in ranked[0]["hook"]
    assert ranked[0]["win_probability"] > ranked[1]["win_probability"]

    # Valida lift de SwipePerformance + fadiga de uso recente + diversidade MMR em select_swipe
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    user = None
    tenant = None
    lib_boosted = None
    lib_fatigued = None
    try:
        user = User(email=f"s6_mmr_{uid}@test.com", hashed_password="x", name="S6 MMR Tester", role="client", is_active=True)
        db.add(user)
        db.flush()
        tenant = Tenant(
            name=f"Clínica MMR {uid}",
            social_handle=f"@clinica_mmr_{uid}",
            niche="Odontologia Reabilitadora",
            owner_id=user.id,
        )
        db.add(tenant)
        db.flush()

        lib_boosted = LibraryItem(
            tenant_id=tenant.id,
            title=f"Outlier Campeão Lift Alto {uid}",
            category="Swipe Vivo",
            item_type="competitor_outlier",
            rights_status="public_reference",
            description="Contraste numérico em oclusão e desgaste",
            body_text="Estrutura validada com protocolo e diagnóstico de oclusão.",
            metadata_json={"hook_archetype": "Contraste Numérico", "outlier_ratio": 3.2},
            is_active=True,
        )
        lib_fatigued = LibraryItem(
            tenant_id=tenant.id,
            title=f"Outlier Saturado Uso Recente {uid}",
            category="Swipe Vivo",
            item_type="competitor_outlier",
            rights_status="public_reference",
            description="Contraste numérico em oclusão e desgaste",
            body_text="Estrutura validada com protocolo e diagnóstico de oclusão.",
            metadata_json={"hook_archetype": "Contraste Numérico", "outlier_ratio": 3.2},
            is_active=True,
        )
        db.add_all([lib_boosted, lib_fatigued])
        db.flush()

        record_swipe_performance_from_telemetry(
            db,
            library_item_id=lib_boosted.id,
            niche="Odontologia Reabilitadora",
            format_name="reels",
            metric_value=120.0,
            baseline_value=45.0,
        )
        for _ in range(3):
            db.add(
                LibraryUsageRecord(
                    tenant_id=tenant.id,
                    library_item_id=lib_fatigued.id,
                    used_in_type="content",
                    created_at=datetime.now(timezone.utc),
                )
            )
        db.commit()

        dna = {
            "tenant_id": tenant.id,
            "niche": "Odontologia Reabilitadora",
            "persona_pain": "medo de desgaste dentário e orçamento incerto",
            "unique_mechanism": "Protocolo Digital de Oclusão",
            "lexicon": [{"term": "oclusao"}, {"term": "desgaste"}, {"term": "protocolo"}],
            "copy_profile": {"dominant_awareness": "problem_aware", "sophistication_stage": 4},
        }
        swipes = select_swipe(dna, limit=12, mmr_lambda=0.78, db=db)
        assert len(swipes) >= 4

        by_db_id = {int(s["db_id"]): s for s in swipes if s.get("db_id")}
        assert by_db_id[lib_boosted.id]["historical_lift"] > 1.5
        assert by_db_id[lib_fatigued.id]["recent_uses_30d"] == 3
        assert by_db_id[lib_boosted.id]["persona_fit_score"] > by_db_id[lib_fatigued.id]["persona_fit_score"]
        assert "mmr_score" in swipes[0]
    finally:
        db.rollback()
        if lib_boosted and lib_boosted.id and lib_fatigued and lib_fatigued.id:
            db.query(SwipePerformance).filter(
                SwipePerformance.library_item_id.in_([lib_boosted.id, lib_fatigued.id])
            ).delete(synchronize_session=False)
            db.query(LibraryUsageRecord).filter(
                LibraryUsageRecord.library_item_id.in_([lib_boosted.id, lib_fatigued.id])
            ).delete(synchronize_session=False)
            db.query(LibraryItem).filter(
                LibraryItem.id.in_([lib_boosted.id, lib_fatigued.id])
            ).delete(synchronize_session=False)
        if tenant and tenant.id:
            db.query(Tenant).filter(Tenant.id == tenant.id).delete(synchronize_session=False)
        if user and user.id:
            db.query(User).filter(User.id == user.id).delete(synchronize_session=False)
        db.commit()
        db.close()


def test_s6_end_to_end_pipeline_meu_negocio_triangulation_approvals_and_library_fit(tmp_path: Path):
    """
    Integração Ponta a Ponta S6:
    - `PrismaPipeline` gera `brand_system`, `copy_profile` 5x5 + `ltr_ranking` (`backtest_auc >= 0.70`),
      `synthetic_panel` (`is_hypothesis == True`, `historical_correlation_r`), persiste `PrismaModelRegistry`,
      e projeta `BrandEquity` + `BrandIdentity`.
    - `Meu Negócio` recebe e aceita `brand_archetype`, `forbidden_terms` e `editorial_pillars` (`List[str]`).
    - `TriangulationEngine` injeta `brand_guard`, `hook_features`, `copy_conditioning` e preserva `[SEU TOQUE AUTORAL]`.
    - `Approvals` sinaliza rascunho que viola `forbidden_terms` (`status == 'needs_review'`) e rota para `in_review`.
    - `GET /api/library/items` retorna `study_fit` com `fit_score_pct`, `why_selected`, `recommended_claim_id` e `recommended_cep_code`.
    """
    ensure_prisma_v3_s1_schema(engine)
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    lake_dir = tmp_path / f"lake_s6_{uid}"
    vec_dir = tmp_path / f"vec_s6_{uid}"

    user = None
    tenant = None
    study = None
    lib_custom = None
    try:
        user = User(
            email=f"s6_e2e_{uid}@test.com",
            hashed_password="hashed",
            name="Dr. Rafael Monteiro",
            role="admin",
            is_active=True,
        )
        db.add(user)
        db.flush()

        tenant = Tenant(
            name=f"Instituto Monteiro {uid}",
            social_handle=f"@instituto_monteiro_{uid}",
            niche="Odontologia Estética e Reabilitação",
            macro_niche_slug="odontologia",
            subniche_slug="odontologia_estetica_lentes_biomimetica",
            owner_id=user.id,
        )
        db.add(tenant)
        db.flush()

        db.add(
            AccountEntitlement(
                user_id=user.id,
                tenant_id=tenant.id,
                tier="agency",
                billing_status="active",
            )
        )

        briefing = ClientBriefing(
            tenant_id=tenant.id,
            project_name=tenant.name,
            niche=tenant.niche,
            raw_data={
                "business_profile": {
                    "forbidden_terms": "dente barato, promoção relâmpago",
                },
                "business_profile_meta": {
                    "forbidden_terms": {"source": "declared", "status": "preenchido"},
                },
            },
        )
        db.add(briefing)

        lib_custom = LibraryItem(
            tenant_id=tenant.id,
            title="Carta Diagnóstica de Preservação Biomimética",
            category="Saúde & Clínicas",
            item_type="letter",
            rights_status="tenant_saved",
            description="Estrutura de diagnóstico para pacientes com medo de desgaste dentário e oclusão.",
            body_text="Quando o paciente teme desgaste irreversível, o protocolo digital mostra cada milímetro antes de tocar no esmalte.",
            is_active=True,
        )
        db.add(lib_custom)
        db.flush()

        study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Reabilitação Oral Biomimética",
            owner_name="Dr. Rafael Monteiro",
            business_type="clinica_odontologica",
            business_description="Clínica especializada em lentes biomiméticas conservadoras e reabilitação oral digital.",
            price_range="R$ 8.000 a R$ 28.000",
            unique_mechanism="Protocolo Aditivo Sem Desgaste Desnecessário",
            main_objection_from_clients="Medo de ficar artificial ou desgastar dentes saudáveis",
            macro_niche_slug="odontologia",
            subniche_slug="odontologia_estetica_lentes_biomimetica",
            audience_keywords=["lentes em resina biomimetica", "reabilitacao oral conservadora"],
            platforms_config={"method": "PRISMA", "depth": "padrao", "offline_test": True, "use_collector_cache": False},
            status="queued",
        )
        db.add(study)
        db.commit()
        db.refresh(study)

        samples_voc = [
            "Morro de medo de colocar faceta e desgastar meu dente saudável para sempre, quero naturalidade real.",
            "Fui em duas clínicas e só tentaram empurrar pacote fechado sem explicar oclusão nem planejamento.",
            "Quero corrigir dentes gastos pelo bruxismo com protocolo conservador que não pareça artificial.",
            "Quando o dentista mostra escaneamento e mock-up antes de mexer, dá segurança para fechar o orçamento.",
            "Detesto clínica com cara de linha de montagem prometendo sorriso perfeito da noite pro dia.",
            "Prefiro pagar mais caro num especialista que preserva meu esmalte do que cair em retrabalho.",
        ]
        collectors = {
            "youtube": _DeterministicS6Collector("youtube", "voz_consumidor", samples_voc, cache_dir=tmp_path / "c_yt"),
            "reddit": _DeterministicS6Collector("reddit", "experiencias", samples_voc[::-1], cache_dir=tmp_path / "c_rd"),
            "reclame_aqui": _DeterministicS6Collector("reclame_aqui", "objecoes", samples_voc, cache_dir=tmp_path / "c_ra"),
        }

        pipe = PrismaPipeline(db)
        pipe.lake = PrismaDataLake(lake_dir=lake_dir)
        pipe.vector_store = PrismaVectorStore(chroma_dir=vec_dir)
        pipe._custom_collectors = collectors
        pipe.openai_key = ""
        pipe.client = None
        pipe.run(study.id)

        db.refresh(study)
        assert study.status == "complete"
        syn = study.synthesis_result
        assert syn["brand_system"]["regulatory_body"] == "CFO"
        assert "dente barato" in [t.lower() for t in syn["brand_system"]["forbidden_terms"]]
        assert syn["copy_profile"]["active_conditioning"]["headline_rule"]
        assert syn["copy_profile"]["ltr_ranking"]["backtest_auc"] >= 0.70
        assert syn["confidence_report"]["backtest_auc"] >= 0.70
        assert syn["synthetic_panel"]["is_hypothesis"] is True
        assert syn["synthetic_panel"]["historical_correlation_r"] is not None

        # Verifica projeção em BrandEquity e BrandIdentity + PrismaModelRegistry
        be = db.query(BrandEquity).filter(BrandEquity.tenant_id == tenant.id).first()
        bi = db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant.id).first()
        reg_ltr = (
            db.query(PrismaModelRegistry)
            .filter(PrismaModelRegistry.name == "ltr_hook_ranker_lgbm")
            .order_by(PrismaModelRegistry.id.desc())
            .first()
        )
        assert be is not None and be.archetype
        assert bi is not None and bi.dna_payload.get("primary_archetype")
        assert reg_ltr is not None and reg_ltr.metrics_json["backtest_auc"] >= 0.70

        # Endpoints S6: Brand Guard & Painel de Persona Sintética
        bg_ok = evaluate_study_brand_guard(
            study.id,
            BrandGuardCheckPayload(
                text="Nosso Protocolo Aditivo avalia oclusão e esmalte em 3 etapas antes de qualquer intervenção estética."
            ),
            current_user=user,
            db=db,
        )
        bg_bad = evaluate_study_brand_guard(
            study.id,
            BrandGuardCheckPayload(
                text="Aproveite nossa promoção relâmpago de dente barato com sorriso perfeito garantido!"
            ),
            current_user=user,
            db=db,
        )
        assert bg_ok["passed"] is True and bg_ok["score"] >= 75.0
        assert bg_bad["passed"] is False and bg_bad["status"] == "needs_review"

        syn_api = evaluate_study_synthetic_persona_panel(
            study.id,
            SyntheticPersonaEvalPayload(
                candidates=[
                    "Por que pacientes com bruxismo perdem esmalte em silêncio — e como o protocolo biomimético preserva estrutura?",
                    "Arraste para cima e garanta seu desconto imperdível hoje!!",
                ]
            ),
            current_user=user,
            db=db,
        )
        assert syn_api["is_hypothesis"] is True
        assert len(syn_api["candidates_evaluated"]) == 2
        assert (
            syn_api["candidates_evaluated"][0]["panel_resonance_score"]
            > syn_api["candidates_evaluated"][1]["panel_resonance_score"]
        )

        # Sugestões para Meu Negócio: brand_archetype e editorial_pillars
        sugs = list_prisma_suggestions(db, tenant.id, status_filter="pending")
        sug_by_field = {s["field"]: s for s in sugs}
        assert "brand_archetype" in sug_by_field
        assert "editorial_pillars" in sug_by_field

        dec_pillars = decide_prisma_suggestion(
            db,
            tenant=tenant,
            suggestion_id=sug_by_field["editorial_pillars"]["id"],
            action="accept",
        )
        assert dec_pillars["provenance_source"] == "prisma_accepted"
        db.refresh(briefing)
        assert isinstance(briefing.raw_data["business_profile"]["editorial_pillars"], list)
        assert len(briefing.raw_data["business_profile"]["editorial_pillars"]) >= 2

        # TriangulationEngine com Brand Guard, hook_features e [SEU TOQUE AUTORAL]
        piece = generate_triangulated_piece(
            db=db,
            tenant=tenant,
            format_type="reels",
            objective="gerar_conversas",
            topic="Medo de desgaste dentário em facetas",
            use_llm=False,
        )
        assert "SEU TOQUE AUTORAL" in piece["body"]
        assert piece["xray"]["brand_guard"]["passed"] is True
        assert "numeric_specificity" in piece["xray"]["hook_features"]
        assert piece["xray"]["copy_conditioning"]

        # Approvals: rascunho violando forbidden_terms é sinalizado e roteado para in_review
        plan = StudioPlan(
            tenant_id=tenant.id,
            horizon="mensal",
            title="Plano S6 Brand Guard",
            primary_objective="gerar_conversas",
            start_date=date(2026, 11, 1),
            end_date=date(2026, 11, 30),
            status="active",
        )
        db.add(plan)
        db.flush()

        bad_item = StudioPlanItem(
            tenant_id=tenant.id,
            plan_id=plan.id,
            scheduled_date=date(2026, 11, 5),
            slot_order=1,
            format="reels",
            role_family="activation",
            content_tier="hero",
            title="Promoção relâmpago de dente barato 100% garantido",
            status="drafting",
        )
        db.add(bad_item)
        db.flush()

        bad_asset = ContentAsset(
            tenant_id=tenant.id,
            title=bad_item.title,
            format="reels",
            hook="Promoção relâmpago de dente barato!",
            body="Promoção relâmpago de dente barato! Arraste para cima e clique no link da bio!",
            plan_item_id=bad_item.id,
            status="draft",
            sources_cited=[{"plan_item_id": bad_item.id}],
        )
        db.add(bad_asset)
        db.commit()

        audit_rep = audit_plan_item_brand_guard(
            db, tenant=tenant, item=bad_item, asset=bad_asset, auto_route_violations=True
        )
        assert audit_rep["passed"] is False
        assert bad_item.status == "in_review"

        batch = create_batch_approval(
            db,
            tenant=tenant,
            plan=plan,
            item_ids=[bad_item.id],
            reviewer_name="Dra. Revisora",
            reviewer_email=None,
            ttl_days=7,
            created_by_id=user.id,
        )
        assert len(batch["brand_guard_flagged"]) == 1
        pub = load_public_batch(db, batch["token"])
        assert pub is not None
        assert pub["items"][0]["brand_guard"]["passed"] is False

        # Biblioteca: Fit com seu estudo + recomendação de claim_id e cep_code
        lib_resp = list_library_items(
            q="Biomimética",
            category=None,
            item_type=None,
            curated_only=True,
            sort_by="study_fit",
            limit=20,
            offset=0,
            current_user=user,
            db=db,
        )
        matched_items = [it for it in lib_resp["items"] if it["id"] == lib_custom.id]
        assert len(matched_items) == 1
        s_fit = matched_items[0]["study_fit"]
        assert s_fit["fit_score_pct"] >= 50
        assert s_fit["recommended_claim_id"] is not None
        assert s_fit["recommended_cep_code"] == "CEP-01"
        assert "Reabilitação Oral Biomimética" in s_fit["why_selected"]

    finally:
        db.rollback()
        shutil.rmtree(lake_dir, ignore_errors=True)
        shutil.rmtree(vec_dir, ignore_errors=True)
        if study and study.id:
            db.query(PrismaModelRegistry).filter(PrismaModelRegistry.version == f"s6.1.{study.id}").delete(synchronize_session=False)
        if tenant and tenant.id:
            tid = tenant.id
            db.query(StudioApprovalRequest).filter(StudioApprovalRequest.tenant_id == tid).delete(synchronize_session=False)
            db.query(StudioPlanItem).filter(StudioPlanItem.tenant_id == tid).delete(synchronize_session=False)
            db.query(StudioPlan).filter(StudioPlan.tenant_id == tid).delete(synchronize_session=False)
            db.query(ContentAsset).filter(ContentAsset.tenant_id == tid).delete(synchronize_session=False)
            db.query(Opportunity).filter(Opportunity.tenant_id == tid).delete(synchronize_session=False)
            db.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tid).delete(synchronize_session=False)
            c_ids = [r[0] for r in db.query(PrismaClaim.id).filter(PrismaClaim.tenant_id == tid).all()]
            if c_ids:
                db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(c_ids)).delete(synchronize_session=False)
                db.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.claim_id.in_(c_ids)).delete(synchronize_session=False)
            db.query(PrismaClaim).filter(PrismaClaim.tenant_id == tid).delete(synchronize_session=False)
            db.query(PrismaAnnotation).filter(PrismaAnnotation.tenant_id == tid).delete(synchronize_session=False)
            db.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tid).delete(synchronize_session=False)
            db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tid).delete(synchronize_session=False)
            db.query(PersonaStudy).filter(PersonaStudy.tenant_id == tid).delete(synchronize_session=False)
            db.query(LibraryItem).filter(LibraryItem.tenant_id == tid).delete(synchronize_session=False)
            db.query(BrandEquity).filter(BrandEquity.tenant_id == tid).delete(synchronize_session=False)
            db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tid).delete(synchronize_session=False)
            db.query(StrategicMap).filter(StrategicMap.tenant_id == tid).delete(synchronize_session=False)
            db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tid).delete(synchronize_session=False)
            tp_ids = [r[0] for r in db.query(TrackedProfile.id).filter(TrackedProfile.tenant_id == tid).all()]
            if tp_ids:
                db.query(CompetitorWarRoom).filter(CompetitorWarRoom.tracked_profile_id.in_(tp_ids)).delete(synchronize_session=False)
                db.query(CompetitorAd).filter(CompetitorAd.tracked_profile_id.in_(tp_ids)).delete(synchronize_session=False)
            db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tid).delete(synchronize_session=False)
            db.query(WebTrafficIntel).filter(WebTrafficIntel.tenant_id == tid).delete(synchronize_session=False)
            db.query(Tenant).filter(Tenant.id == tid).delete(synchronize_session=False)
        if user and user.id:
            db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).delete(synchronize_session=False)
            db.query(User).filter(User.id == user.id).delete(synchronize_session=False)
        db.commit()
        db.close()
