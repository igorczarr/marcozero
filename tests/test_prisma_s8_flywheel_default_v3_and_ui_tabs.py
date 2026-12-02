"""
Bateria Científica e de Integração Ponta a Ponta do Sprint S8 —
1. Flywheel Contínuo & Re-treino Periódico (`flywheel.py` + `scheduler.py`):
   - Recalibração bayesiana idempotente de `PrismaClaim` via `PrismaClaimFeedback` (promoção `hypothesis -> accepted`).
   - Consolidação empírica de `SwipePerformance` (`lift_score`) e re-treino do `HookLTRModel` com governança Champion/Challenger.
   - Aferição de todos os KPIs de fronteira da Seção 8 e uplift empírico medido (`measured_uplift_pct > 25%`).
2. Virada Oficial `PRISMA_V3_DEFAULT = True` por Tenant + Retenção `project_to_v1` por 2 Releases + Rollback Instantâneo.
3. Aposentadoria Segura do `persona_engine` Legado e `brand_lock/persona_engineer` como Fachadas PRISMA v3 (RFC 8594 `Deprecation`/`Sunset` + paridade `PersonaArchetype`).
4. UI Unificada em 4 Abas (`Persona` · `Mercado` · `Marca` · `Estratégia`) com Evidência Clicável (`[E001]`).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import uuid

from fastapi import Response
import pytest

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import (
    ContentAsset,
    LibraryItem,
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
    PersonaArchetype,
    PersonaStudy,
    StrategicMap,
    Tenant,
    TrackedProfile,
    User,
    WebTrafficIntel,
)
from database.studio_v3_models import StudioMetricSnapshot, StudioPlan, StudioPlanItem, ensure_studio_v3_schema
from modules.billing.access import invalidate as invalidate_access_cache
from modules.brand_lock.persona_engineer import PersonaEngineer
from modules.persona_engine.orchestrator import PersonaResearchOrchestrator
from modules.prisma_engine.collectors.base import Collector, RawSignal
from modules.prisma_engine.flags import DEFAULT_FLAGS, V1_COMPAT_RETENTION_RELEASES
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_engine.suggestions import decide_prisma_suggestion, list_prisma_suggestions
from modules.prisma_engine.vector_store import PrismaVectorStore
from modules.prisma_ml.flywheel import (
    retrain_ltr_and_promote_champion,
    run_flywheel_retraining_cycle,
)
from routers.persona_engine import _attach_sunset_headers, get_study_archetypes, router as legacy_persona_router
from routers.prisma_study import (
    PrismaFlagsUpdatePayload,
    get_evidence,
    get_flywheel_status_endpoint,
    get_prisma_flags_endpoint,
    get_study,
    trigger_flywheel_retrain_endpoint,
    update_prisma_flags_endpoint,
)
import scheduler

ROOT_DIR = Path(__file__).resolve().parents[1]


class _DeterministicS8Collector(Collector):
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
                source_url=f"https://{self.source}.example.org/s8/{idx + 1}",
                source_title=f"Sinal S8 {idx + 1}",
                query=query,
                text=txt,
                lang="pt",
                published_at="2026-12",
                engagement=55 + idx * 12,
                evidence_type="dor" if idx % 2 == 0 else "objecao",
            )
            for idx, txt in enumerate(self._samples)
        ]
        return out[:limit], None


def _build_s8_collectors() -> List[Collector]:
    samples_voc = [
        "Gestores B2B perdem receita por falta de previsibilidade comercial e funil desorganizado.",
        "Empresas reclamam de agências genéricas que postam sem estratégia e sem rastreio de vendas.",
        "Decisores procuram método auditável de aquisição com diagnóstico claro nas primeiras 2 semanas.",
        "Objeção recorrente sobre falta de tempo do sócio para gravar conteúdos longos toda semana.",
    ]
    samples_comp = [
        "Concorrente tradicional promete seguidores rápidos sem qualificação de perfil ideal.",
        "Reclamação pública sobre contratos fidelizados de 12 meses sem entrega de demanda qualificada.",
        "Clientes valorizam acompanhamento quinzenal com plano vivo ancorado em evidências reais.",
        "Busca crescente por posicionamento consultivo de alto ticket em serviços B2B.",
    ]
    return [
        _DeterministicS8Collector("youtube", "voz_consumidor", samples_voc),
        _DeterministicS8Collector("reddit", "voz_consumidor", samples_voc),
        _DeterministicS8Collector("reclame_aqui", "concorrencia", samples_comp),
        _DeterministicS8Collector("google_autocomplete", "intencao_busca", samples_comp),
    ]


def _cleanup_s8_tenant(db, *, tenant_id: Optional[int], user_id: Optional[int], lib_item_id: Optional[int] = None) -> None:
    db.rollback()
    if tenant_id:
        study_ids = [r[0] for r in db.query(PersonaStudy.id).filter(PersonaStudy.tenant_id == tenant_id).all()]
        for sid in study_ids:
            db.query(PrismaModelRegistry).filter(PrismaModelRegistry.version == f"s6.1.{sid}").delete(synchronize_session=False)
        if study_ids:
            db.query(PrismaClaimEvidence).filter(
                PrismaClaimEvidence.claim_id.in_(
                    db.query(PrismaClaim.id).filter(PrismaClaim.study_id.in_(study_ids))
                )
            ).delete(synchronize_session=False)
            db.query(PrismaAnnotation).filter(PrismaAnnotation.study_id.in_(study_ids)).delete(synchronize_session=False)
            db.query(PersonaArchetype).filter(PersonaArchetype.study_id.in_(study_ids)).delete(synchronize_session=False)
        db.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(PrismaClaim).filter(PrismaClaim.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(StudioMetricSnapshot).filter(StudioMetricSnapshot.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(ContentAsset).filter(ContentAsset.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(StudioPlanItem).filter(StudioPlanItem.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(StudioPlan).filter(StudioPlan.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(Opportunity).filter(Opportunity.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(BrandEquity).filter(BrandEquity.tenant_id == tenant_id).delete(synchronize_session=False)
        tp_ids = [r[0] for r in db.query(TrackedProfile.id).filter(TrackedProfile.tenant_id == tenant_id).all()]
        if tp_ids:
            db.query(CompetitorWarRoom).filter(CompetitorWarRoom.tracked_profile_id.in_(tp_ids)).delete(synchronize_session=False)
            db.query(CompetitorAd).filter(CompetitorAd.tracked_profile_id.in_(tp_ids)).delete(synchronize_session=False)
        db.query(WebTrafficIntel).filter(WebTrafficIntel.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(StrategicMap).filter(StrategicMap.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant_id).delete(synchronize_session=False)
        db.query(AccountEntitlement).filter(AccountEntitlement.tenant_id == tenant_id).delete(synchronize_session=False)
    if lib_item_id:
        db.query(SwipePerformance).filter(SwipePerformance.library_item_id == lib_item_id).delete(synchronize_session=False)
        db.query(LibraryItem).filter(LibraryItem.id == lib_item_id).delete(synchronize_session=False)
    if tenant_id:
        db.query(Tenant).filter(Tenant.id == tenant_id).delete(synchronize_session=False)
    if user_id:
        db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user_id).delete(synchronize_session=False)
        db.query(User).filter(User.id == user_id).delete(synchronize_session=False)
    db.commit()


def test_s8_flywheel_retraining_idempotency_champion_gate_and_measured_uplift(tmp_path: Path):
    """
    Valida o Flywheel Contínuo do Sprint S8:
    - Recalibração bayesiana idempotente via `PrismaClaimFeedback` promove `hypothesis -> accepted`.
    - `SwipePerformance` consolida `lift_score > 0` das peças publicadas no Estúdio.
    - `HookLTRModel` re-treina consumindo `PrismaClaimFeedback`, promove novo campeão em `PrismaModelRegistry`
      (`backtest_auc >= 0.70`) e bloqueia promoção caso o portão de regressão não seja batido.
    - `scheduler.run_prisma_flywheel_retrain` executa sem efeitos colaterais duplicados e reporta uplift positivo (`> 25%`).
    """
    ensure_studio_v3_schema(engine)
    ensure_prisma_v3_s1_schema(engine)
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    user = None
    tenant = None
    lib_item = None

    try:
        user = User(
            email=f"s8_flywheel_{uid}@test.com",
            hashed_password="x",
            name="Estrategista S8",
            role="client",
            is_active=True,
        )
        db.add(user)
        db.flush()

        tenant = Tenant(
            name=f"Consultoria Vértice B2B {uid}",
            social_handle=f"@vertice_s8_{uid}",
            niche="Consultoria Comercial B2B",
            macro_niche_slug="negocios_gestao_consultoria",
            subniche_slug=f"b2b_flywheel_{uid}",
            owner_id=user.id,
        )
        db.add(tenant)
        db.flush()

        db.add(AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="studio", billing_status="active"))
        db.add(
            ClientBriefing(
                tenant_id=tenant.id,
                project_name=tenant.name,
                niche=tenant.niche,
                raw_data={
                    "business_profile": {
                        "brand_name": tenant.name,
                        "niche": tenant.niche,
                        "unique_mechanism": "Arquitetura Comercial Auditável de 14 Dias",
                    },
                    "business_profile_meta": {
                        "brand_name": {"source": "declared", "status": "preenchido"},
                        "niche": {"source": "declared", "status": "preenchido"},
                        "unique_mechanism": {"source": "declared", "status": "preenchido"},
                    },
                },
            )
        )
        lib_item = LibraryItem(
            tenant_id=tenant.id,
            title=f"Molde Contraste Diagnóstico B2B {uid}",
            category="estruturas_copy",
            body_text="[GANCHO DE CONTRASTE] Por que 83% das consultorias travam na qualificação...",
            tags=["contraste", "b2b"],
        )
        db.add(lib_item)
        db.commit()
        invalidate_access_cache(user.id)

        study = PersonaStudy(
            tenant_id=tenant.id,
            study_name=tenant.niche,
            owner_name=user.name,
            unique_mechanism="Arquitetura Comercial Auditável de 14 Dias",
            main_objection_from_clients="Falta de tempo do sócio e medo de agência genérica",
            platforms_config={"method": "PRISMA", "depth": "avancado"},
            status="queued",
        )
        db.add(study)
        db.commit()

        pipe = PrismaPipeline(db)
        pipe.lake = PrismaDataLake(lake_dir=tmp_path / f"lake_{uid}")
        pipe.vector_store = PrismaVectorStore(chroma_dir=tmp_path / f"vec_{uid}")
        pipe._custom_collectors = _build_s8_collectors()
        pipe.openai_key = ""
        pipe.client = None
        pipe.run(study.id)
        db.refresh(study)
        assert study.status == "complete"

        # Aceita uma sugestão do PRISMA em Meu Negócio para validar KPI de aceite e proveniência
        pending_sugs = list_prisma_suggestions(db, tenant.id, status_filter="pending")
        if pending_sugs:
            decide_prisma_suggestion(db, tenant=tenant, suggestion_id=pending_sugs[0]["id"], action="accept")

        # Prepara um Claim em estado 'hypothesis' (conf=0.70) que receberá 2 feedbacks empíricos fortes
        hyp_claim = PrismaClaim(
            study_id=study.id,
            tenant_id=tenant.id,
            code="H-99",
            kind="dor",
            pillar="persona",
            text="Sócios B2B preferem diagnóstico quinzenal objetivo a relatórios extensos sem ação.",
            prior_confidence=0.65,
            confidence=0.70,
            status="hypothesis",
            n_evidences=2,
            n_sources=2,
            red_team_status="survived",
        )
        db.add(hyp_claim)
        db.flush()

        plan = StudioPlan(
            tenant_id=tenant.id,
            horizon="1m",
            title="Plano Mensal Flywheel S8",
            primary_objective="gerar_conversas",
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 31),
            status="active",
        )
        db.add(plan)
        db.flush()

        # 2 peças guiadas por Claim + Swipe PRISMA (alto desempenho) e 2 peças de controle sem ancoragem (baixo desempenho)
        guided_1 = StudioPlanItem(
            tenant_id=tenant.id,
            plan_id=plan.id,
            scheduled_date=date(2026, 12, 5),
            slot_order=1,
            format="reels",
            awareness_stage="problem_aware",
            title="Por que 78% dos escritórios B2B travam no diagnóstico comercial na primeira reunião",
            swipe_library_item_id=lib_item.id,
            claim_ids=[hyp_claim.code],
            status="published",
        )
        guided_2 = StudioPlanItem(
            tenant_id=tenant.id,
            plan_id=plan.id,
            scheduled_date=date(2026, 12, 8),
            slot_order=2,
            format="carrossel",
            awareness_stage="problem_aware",
            title="Os 3 sinais silenciosos de funil desorganizado que drenam margem líquida em 14 dias",
            swipe_library_item_id=lib_item.id,
            claim_ids=[hyp_claim.code],
            status="published",
        )
        ctrl_1 = StudioPlanItem(
            tenant_id=tenant.id,
            plan_id=plan.id,
            scheduled_date=date(2026, 12, 10),
            slot_order=3,
            format="post_estatico",
            awareness_stage="unaware",
            title="Bom dia segunda-feira com foco nas metas da equipe",
            status="published",
        )
        ctrl_2 = StudioPlanItem(
            tenant_id=tenant.id,
            plan_id=plan.id,
            scheduled_date=date(2026, 12, 12),
            slot_order=4,
            format="post_estatico",
            awareness_stage="unaware",
            title="Confira nossos serviços especializados de consultoria empresarial",
            status="published",
        )
        db.add_all([guided_1, guided_2, ctrl_1, ctrl_2])
        db.flush()

        db.add_all(
            [
                StudioMetricSnapshot(
                    tenant_id=tenant.id,
                    plan_id=plan.id,
                    plan_item_id=guided_1.id,
                    snapshot_date=date(2026, 12, 6),
                    source="apify_radar",
                    metrics_payload={"interactions": 180, "saves": 45, "reach": 1500},
                ),
                StudioMetricSnapshot(
                    tenant_id=tenant.id,
                    plan_id=plan.id,
                    plan_item_id=guided_2.id,
                    snapshot_date=date(2026, 12, 9),
                    source="apify_radar",
                    metrics_payload={"interactions": 210, "saves": 52, "reach": 1600},
                ),
                StudioMetricSnapshot(
                    tenant_id=tenant.id,
                    plan_id=plan.id,
                    plan_item_id=ctrl_1.id,
                    snapshot_date=date(2026, 12, 11),
                    source="apify_radar",
                    metrics_payload={"interactions": 40, "saves": 4, "reach": 1400},
                ),
                StudioMetricSnapshot(
                    tenant_id=tenant.id,
                    plan_id=plan.id,
                    plan_item_id=ctrl_2.id,
                    snapshot_date=date(2026, 12, 13),
                    source="apify_radar",
                    metrics_payload={"interactions": 48, "saves": 5, "reach": 1450},
                ),
                ContentAsset(
                    tenant_id=tenant.id,
                    plan_item_id=guided_1.id,
                    title=guided_1.title,
                    format="video_curto",
                    status="published",
                    hook=guided_1.title,
                    body="Diagnóstico técnico claro nas primeiras duas semanas com critérios auditáveis.",
                    cta="Envie DIAGNOSTICO para avaliar seu funil.",
                    claim_ids=[hyp_claim.code],
                ),
                PrismaClaimFeedback(
                    claim_id=hyp_claim.id,
                    tenant_id=tenant.id,
                    plan_item_id=guided_1.id,
                    metric="engagement_lift",
                    value=12.0,
                    baseline_value=3.1,
                    confidence_delta=0.14,
                ),
                PrismaClaimFeedback(
                    claim_id=hyp_claim.id,
                    tenant_id=tenant.id,
                    plan_item_id=guided_2.id,
                    metric="engagement_lift",
                    value=13.1,
                    baseline_value=3.1,
                    confidence_delta=0.15,
                ),
            ]
        )
        db.commit()

        # 1. Dispara o Flywheel via endpoint oficial S8
        fw_res = trigger_flywheel_retrain_endpoint(payload=None, current_user=user, db=db)
        assert fw_res["claims_recalibration"]["claims_updated"] == 1
        assert fw_res["claims_recalibration"]["promoted_to_accepted"] == 1
        assert fw_res["swipe_performance"]["swipes_updated"] == 1
        assert fw_res["ltr_retraining"]["challenger_auc"] >= 0.70
        assert fw_res["ltr_retraining"]["champion_promoted"] is True
        assert fw_res["ltr_retraining"]["tenant_telemetry_samples"] >= 2

        db.refresh(hyp_claim)
        promoted_conf = hyp_claim.confidence
        assert promoted_conf >= 0.78
        assert hyp_claim.status == "accepted"
        assert hyp_claim.metadata_json.get("promoted_by_flywheel") is True

        sw_perf = (
            db.query(SwipePerformance)
            .filter(SwipePerformance.library_item_id == lib_item.id)
            .first()
        )
        assert sw_perf is not None and sw_perf.lift_score > 0.0

        # 2. Idempotência estrita no scheduler periódico: rodar novamente não duplica delta de confiança
        sched_res = scheduler.run_prisma_flywheel_retrain(tenant_id=tenant.id)
        assert sched_res["claims_recalibration"]["new_feedback_applied"] == 0
        assert sched_res["claims_recalibration"]["claims_updated"] == 0
        db.refresh(hyp_claim)
        assert hyp_claim.confidence == promoted_conf

        # 3. Governança Champion/Challenger: meta artificialmente impossível (0.9999) bloqueia promoção sem derrubar o campeão
        blocked_gate = retrain_ltr_and_promote_champion(db, tenant_id=tenant.id, min_auc_gate=0.9999)
        assert blocked_gate["champion_promoted"] is False
        active_champs = (
            db.query(PrismaModelRegistry)
            .filter(
                PrismaModelRegistry.name == "ltr_hook_ranker_lgbm",
                PrismaModelRegistry.niche == tenant.subniche_slug,
                PrismaModelRegistry.is_active.is_(True),
            )
            .all()
        )
        assert len(active_champs) == 1

        # 4. Verifica KPIs de integração §8 e uplift empírico medido
        status_summary = get_flywheel_status_endpoint(current_user=user, db=db)
        kpis = status_summary["integration_kpis"]
        assert kpis["meu_negocio_provenance_rate"] == 1.0
        assert kpis["default_dna_leaks"] == 0
        assert kpis["suggestion_acceptance_rate"] == 1.0
        assert kpis["claim_anchored_piece_rate"] == 0.5
        assert kpis["brand_adherence_rate"] == 1.0
        assert kpis["measured_uplift_pct"] > 50.0
    finally:
        db.query(PrismaModelRegistry).filter(PrismaModelRegistry.niche == f"b2b_flywheel_{uid}").delete(
            synchronize_session=False
        )
        _cleanup_s8_tenant(
            db,
            tenant_id=tenant.id if tenant else None,
            user_id=user.id if user else None,
            lib_item_id=lib_item.id if lib_item else None,
        )
        db.close()


def test_s8_prisma_v3_default_rollout_v1_compat_and_instant_rollback(tmp_path: Path):
    """
    Valida a virada `PRISMA_V3_DEFAULT = True` por tenant, retenção `project_to_v1` por 2 releases
    e rollback instantâneo sem migração reversa ao desligar a flag.
    """
    assert DEFAULT_FLAGS["PRISMA_V3_DEFAULT"] is True
    assert V1_COMPAT_RETENTION_RELEASES == 2

    ensure_prisma_v3_s1_schema(engine)
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    user = None
    tenant = None

    try:
        user = User(email=f"s8_flags_{uid}@test.com", hashed_password="x", name="Cliente Flags S8", role="client", is_active=True)
        db.add(user)
        db.flush()
        tenant = Tenant(name=f"Workspace Flags {uid}", social_handle=f"@flags_{uid}", niche="Arquitetura Executiva", owner_id=user.id)
        db.add(tenant)
        db.flush()
        db.add(AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="studio", billing_status="active"))
        db.commit()
        invalidate_access_cache(user.id)

        flags_init = get_prisma_flags_endpoint(current_user=user, db=db)
        assert flags_init["active_contract"] == "v3"
        assert flags_init["v1_compat_retained_releases"] == 2
        assert flags_init["flags"]["PRISMA_V3_DEFAULT"] is True

        study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Arquitetura Residencial Executiva",
            owner_name="Cliente Flags S8",
            unique_mechanism="Orçamento Paramétrico Blindado",
            main_objection_from_clients="Medo de atraso e estouro de obra",
            platforms_config={"method": "PRISMA", "depth": "essencial"},
            status="queued",
        )
        db.add(study)
        db.commit()

        pipe = PrismaPipeline(db)
        pipe.lake = PrismaDataLake(lake_dir=tmp_path / f"lake_f_{uid}")
        pipe.vector_store = PrismaVectorStore(chroma_dir=tmp_path / f"vec_f_{uid}")
        pipe._custom_collectors = _build_s8_collectors()
        pipe.openai_key = ""
        pipe.client = None
        pipe.run(study.id)

        # Em v3 padrão: expõe `four_tabs` completo E preserva chaves v1 (`fase_p..fase_a`) por 2 releases
        v3_view = get_study(study.id, current_user=user, db=db)
        assert v3_view["active_contract"] == "v3"
        assert v3_view["v1_compat_retained_releases"] == 2
        assert "four_tabs" in v3_view["result"]
        assert set(v3_view["result"]["four_tabs"].keys()) == {"persona", "mercado", "marca", "estrategia"}
        for v1_key in ("fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a"):
            assert v1_key in v3_view["result"]

        # Desligar `PRISMA_V3_DEFAULT=False` faz rollback instantâneo ao contrato v1 estrito sem migração reversa
        rolled_back = update_prisma_flags_endpoint(
            PrismaFlagsUpdatePayload(flags={"PRISMA_V3_DEFAULT": False}),
            current_user=user,
            db=db,
        )
        assert rolled_back["active_contract"] == "v1"

        v1_view = get_study(study.id, current_user=user, db=db)
        assert v1_view["active_contract"] == "v1"
        assert v1_view["schema_version"] == 1
        assert v1_view["confidence_report"] is None
        assert "four_tabs" not in v1_view["result"]
        assert "claims" not in v1_view["result"]
        for v1_key in ("fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a"):
            assert v1_key in v1_view["result"]

        # Religar restaura imediatamente todos os dados aditivos v3 preservados no banco
        restored = update_prisma_flags_endpoint(
            PrismaFlagsUpdatePayload(flags={"PRISMA_V3_DEFAULT": True}),
            current_user=user,
            db=db,
        )
        assert restored["active_contract"] == "v3"
        v3_restored = get_study(study.id, current_user=user, db=db)
        assert v3_restored["active_contract"] == "v3"
        assert "four_tabs" in v3_restored["result"]
    finally:
        _cleanup_s8_tenant(db, tenant_id=tenant.id if tenant else None, user_id=user.id if user else None)
        db.close()


def test_s8_legacy_persona_engine_sunset_facade_and_ui_4_tabs_clickable_evidence(tmp_path: Path):
    """
    Valida:
    1. Aposentadoria segura do `persona_engine` legado (`PersonaResearchOrchestrator` + `/api/persona-engine/*` +
       `PersonaEngineer`) redirecionando para o PRISMA v3 com headers RFC 8594 e paridade `PersonaArchetype`.
    2. Contrato da UI 4 Abas (`Persona` · `Mercado` · `Marca` · `Estratégia`) com evidência clicável (`?code=E001`).
    """
    ensure_prisma_v3_s1_schema(engine)
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    user = None
    tenant = None

    try:
        # Verifica marcação formal de depreciação e cabeçalhos RFC 8594 no roteador legado
        assert legacy_persona_router.deprecated is True
        resp = Response()
        _attach_sunset_headers(resp)
        assert resp.headers["Deprecation"] == "true"
        assert "Sunset" in resp.headers
        assert resp.headers["X-Prisma-Replacement"] == "/api/prisma/studies"

        user = User(email=f"s8_facade_{uid}@test.com", hashed_password="x", name="Cliente Fachada S8", role="client", is_active=True)
        db.add(user)
        db.flush()
        tenant = Tenant(name=f"Clínica Fachada {uid}", social_handle=f"@facade_{uid}", niche="Fisioterapia Esportiva", owner_id=user.id)
        db.add(tenant)
        db.flush()
        db.add(AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="studio", billing_status="active"))
        db.commit()
        invalidate_access_cache(user.id)

        orch = PersonaResearchOrchestrator(db=db, custom_collectors=_build_s8_collectors())
        st = orch.create_study(
            tenant_id=tenant.id,
            study_name="Fisioterapia Esportiva de Alta Performance",
            owner_name=user.name,
            owner_instagram="@facade",
            business_type="servico",
            business_description="Reabilitação acelerada para corredores",
            price_range="R$ 1.800",
            unique_mechanism="Biomecânica 3D Sem Cirurgia",
            goals_short_term="15 avaliações/mês",
            goals_mid_term="30 avaliações/mês",
            goals_long_term="Referência regional",
            current_audience_size="3500",
            desired_audience_profile="Corredores amadores 30-50 anos",
            main_objection_from_clients="Medo de parar de correr por meses",
            google_business_name="Clínica Biomecânica",
            audience_description="Praticantes de corrida de rua",
            audience_keywords=["lesão joelho corrida", "fisioterapia corredor"],
            target_volume=40,
            platforms_config={},
            audience_language="pt",
            audience_geo="BR",
        )
        completed_st = orch.run_full_pipeline(st.id, mode="express", use_cache=True)
        assert completed_st.status == "complete"
        assert completed_st.platforms_config.get("legacy_persona_engine_redirected") is True
        assert completed_st.schema_version == 2

        # Paridade de arquétipos na rota legada `/archetypes`
        archs = get_study_archetypes(tenant_id=tenant.id, study_id=st.id, db=db, current_user=user)
        assert len(archs) >= 1
        assert archs[0].vocabulary_dna is not None

        # Projeção direta em `brand_lock/persona_engineer` sem exigir chamada OpenAI separada
        pe_proj = PersonaEngineer(db).engineer_persona(tenant.id)
        assert pe_proj.get("source") == "prisma_v3_projection"
        assert pe_proj.get("study_id") == st.id

        # Evidência clicável (`?code=E001`) retorna exatamente o registro auditável clicado na UI
        ev_click = get_evidence(
            study_id=st.id,
            territory=None,
            confidence=None,
            evidence_type=None,
            code="E001",
            limit=10,
            offset=0,
            current_user=user,
            db=db,
        )
        assert ev_click["total"] == 1
        assert ev_click["items"][0]["code"] == "E001"
        assert ev_click["items"][0]["excerpt"]

        # Guarda estática da UI 4 Abas (`Persona` · `Mercado` · `Marca` · `Estratégia`) + Evidência Clicável
        panel_src = (
            ROOT_DIR / "frontend" / "components" / "dashboard" / "marco-zero" / "PrismaStudyPanel.tsx"
        ).read_text(encoding="utf-8")
        for expected_token in (
            '"1. Persona"',
            '"2. Mercado"',
            '"3. Marca"',
            '"4. Estratégia"',
            "EvidencePill",
            "openEvidenceDrawer",
            "/api/prisma/flywheel/status",
        ):
            assert expected_token in panel_src
    finally:
        _cleanup_s8_tenant(db, tenant_id=tenant.id if tenant else None, user_id=user.id if user else None)
        db.close()
