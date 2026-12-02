"""
Bateria Científica e de Integração Ponta a Ponta do Sprint S5 —
Radar Internacional (EUA / Europa / Ásia), Pareamento Multilíngue (EN/ES <-> PT-BR),
Defasagem Temporal de Difusão, Sazonalidade Preditiva 12m + Mann-Kendall,
Opportunity(origin='intl') no Radar e Pauta Importada no Estúdio.
"""
from __future__ import annotations

from datetime import date
import json
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pytest
from sqlalchemy.orm import Session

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
    PrismaSubnicheDossier,
    PrismaSuggestion,
    ScoutItemHistory,
)
from database.models import (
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
from database.studio_v3_models import StudioCampaign, StudioMetricSnapshot, StudioPlan, StudioPlanGoal, StudioPlanItem
from modules.prisma_engine.collectors.base import Collector, RawSignal
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_engine.subniche_memory import load_subniche_pre_study
from modules.prisma_engine.vector_store import PrismaVectorStore
from modules.prisma_intel.international_arbitrage import (
    compute_cross_lingual_novelty_in_br,
    estimate_diffusion_lag_months,
    generate_international_opportunity_briefs,
)
from modules.prisma_intel.seasonality_trends import (
    compute_predictive_seasonality_and_bursts,
    mann_kendall_trend_test,
)
from modules.studio.calendar_engine import build_commercial_calendar_window
from routers.prisma_study import get_study_international_radar, import_study_intl_brief_to_studio


class _MultilingualCollector(Collector):
    def __init__(self, source_name: str, territory_name: str, items: List[Tuple[str, str]], **kwargs: Any):
        self.source = source_name
        self.territory = territory_name
        super().__init__(**kwargs)
        self._items = items

    def _collect_single_query(
        self, query: str, limit: int, context: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[RawSignal], Optional[str]]:
        sigs = [
            RawSignal(
                platform=self.source,
                territory=self.territory,
                source_url=f"https://{self.source}.global.org/{i+1}",
                source_title=f"Global Signal {i+1}",
                query=query,
                text=txt,
                lang=lg,
                published_at=f"2026-{(i % 10) + 1:02d}",
                engagement=45 + i * 15,
                evidence_type="criterio" if lg in ("en", "es") else "dor",
            )
            for i, (txt, lg) in enumerate(self._items)
        ]
        return sigs[:limit], None


def _cleanup_tenant(db: Session, tid: int, uid: int, study_ids: List[int]) -> None:
    db.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.tenant_id == tid).delete(synchronize_session=False)
    c_ids = [c.id for c in db.query(PrismaClaim.id).filter(PrismaClaim.tenant_id == tid).all()]
    if c_ids:
        db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(c_ids)).delete(synchronize_session=False)
    db.query(PrismaClaim).filter(PrismaClaim.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaAnnotation).filter(PrismaAnnotation.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tid).delete(synchronize_session=False)
    db.query(ContentAsset).filter(ContentAsset.tenant_id == tid).delete(synchronize_session=False)
    db.query(LibraryUsageRecord).filter(LibraryUsageRecord.tenant_id == tid).delete(synchronize_session=False)
    db.query(LibraryItem).filter(LibraryItem.tenant_id == tid).delete(synchronize_session=False)
    db.query(ScoutItemHistory).filter(ScoutItemHistory.tenant_id == tid).delete(synchronize_session=False)
    db.query(Opportunity).filter(Opportunity.tenant_id == tid).delete(synchronize_session=False)
    tp_ids = [t.id for t in db.query(TrackedProfile.id).filter(TrackedProfile.tenant_id == tid).all()]
    if tp_ids:
        db.query(CompetitorAd).filter(CompetitorAd.tracked_profile_id.in_(tp_ids)).delete(synchronize_session=False)
        db.query(CompetitorWarRoom).filter(CompetitorWarRoom.tracked_profile_id.in_(tp_ids)).delete(synchronize_session=False)
    db.query(TrackedProfile).filter(TrackedProfile.tenant_id == tid).delete(synchronize_session=False)
    db.query(WebTrafficIntel).filter(WebTrafficIntel.tenant_id == tid).delete(synchronize_session=False)
    db.query(StudioMetricSnapshot).filter(StudioMetricSnapshot.tenant_id == tid).delete(synchronize_session=False)
    db.query(StudioPlanItem).filter(StudioPlanItem.tenant_id == tid).delete(synchronize_session=False)
    db.query(StudioCampaign).filter(StudioCampaign.tenant_id == tid).delete(synchronize_session=False)
    db.query(StudioPlanGoal).filter(
        StudioPlanGoal.plan_id.in_(db.query(StudioPlan.id).filter(StudioPlan.tenant_id == tid))
    ).delete(synchronize_session=False)
    db.query(StudioPlan).filter(StudioPlan.tenant_id == tid).delete(synchronize_session=False)
    db.query(StrategicMap).filter(StrategicMap.tenant_id == tid).delete(synchronize_session=False)
    db.query(PersonaStudy).filter(PersonaStudy.tenant_id == tid).delete(synchronize_session=False)
    db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tid).delete(synchronize_session=False)
    db.query(AccountEntitlement).filter(AccountEntitlement.user_id == uid).delete(synchronize_session=False)
    db.query(Tenant).filter(Tenant.id == tid).delete(synchronize_session=False)
    db.query(User).filter(User.id == uid).delete(synchronize_session=False)
    db.commit()

    lake = PrismaDataLake()
    for layer in ("bronze", "silver"):
        t_dir = lake.lake_dir / layer / f"tenant={tid}"
        if t_dir.exists():
            shutil.rmtree(t_dir, ignore_errors=True)
    vs = PrismaVectorStore()
    try:
        client, _ = vs._ensure_chroma()
        for sid in study_ids:
            try:
                client.delete_collection(f"prisma_study_{sid}")
            except Exception:
                pass
    except Exception:
        pass


@pytest.fixture()
def db_session():
    ensure_prisma_v3_s1_schema(engine, force=True)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_diffusion_lag_cross_lingual_novelty_and_mann_kendall_math():
    """Valida a matemática de correlação cruzada defasada, pareamento EN/ES->PT e Mann-Kendall."""
    # 1. Onda logística sintética nos EUA seguida exatamente 7 meses depois no Brasil
    t = np.arange(24, dtype=float)
    us_wave = 1.0 / (1.0 + np.exp(-0.6 * (t - 5.0)))
    br_wave = 1.0 / (1.0 + np.exp(-0.6 * (t - 12.0)))  # lag exato = 7 meses!
    diff = estimate_diffusion_lag_months(us_wave.tolist(), br_wave.tolist(), prior_lag_months=10)
    assert diff["diffusion_lag_months"] == 7
    assert diff["peak_cross_correlation"] >= 0.95

    # 2. Pareamento semântico cross-lingual: modelo já copiado no Brasil vs. modelo realmente inédito
    models = [
        {
            "title": "No-Prep Biomimetic Veneers",
            "foreign_mechanism": "Zero-prep veneers preserving natural enamel",
            "en_query": "no prep biomimetic veneers",
            "concept_keywords_pt": "lente de contato dental sem desgaste facetas porcelana preservacao natural",
        },
        {
            "title": "Productized Fractional CFO Cockpit",
            "foreign_mechanism": "13-week live cash flow advisory",
            "en_query": "productized fractional cfo cockpit",
            "concept_keywords_pt": "cfo fracionado fluxo de caixa 13 semanas painel preditivo",
        },
    ]
    br_competitors = [
        "Lente de contato dental sem desgaste e facetas porcelana com preservação natural do dente",
        "Clareamento dental rápido promocional",
    ]
    novelties = compute_cross_lingual_novelty_in_br(models, br_competitors)
    nov_copied, _ = novelties[0]
    nov_absent, _ = novelties[1]
    assert nov_absent > nov_copied + 0.25, f"Modelo inédito ({nov_absent}) deve ter novidade muito superior ao já copiado ({nov_copied})!"

    # 3. Teste de Mann-Kendall + Inclinação de Sen
    rising = [12, 15, 19, 24, 29, 35, 42, 51, 60, 72]
    mk_up = mann_kendall_trend_test(rising)
    assert mk_up["direction"] == "rising_fast"
    assert mk_up["significant_95"] is True
    assert mk_up["sens_slope"] > 5.0

    declining = [80, 72, 65, 58, 50, 41, 33, 25]
    mk_down = mann_kendall_trend_test(declining)
    assert mk_down["direction"] == "declining"
    assert mk_down["significant_95"] is True


def test_golden_set_3_archetypes_produce_validated_international_briefs(db_session: Session):
    """
    Critério de aceite S5 no Golden Set:
    Audita os >= 3 Opportunity Briefs nos 3 arquétipos contrastantes (Educação B2B, Odontologia Estética e Contabilidade B2B),
    verificando mercados distintos (`US`, `EU`, `ASIA`), defasagem estimada e guardrails regulatórios (`CRO`, `CFC`).
    """
    golden_specs = [
        (
            "educacao_mentoria",
            "mentoria_negocios_escala_especialistas",
            "Growth Masters Mentoria B2B",
            "Sprint de Aquisição Previsível",
            "CONAR",
        ),
        (
            "odontologia",
            "odontologia_estetica_lentes_biomimetica",
            "Clínica Biomimética Dra. Clara",
            "Protocolo Cerâmico Reverso 3D",
            "CFO",
        ),
        (
            "financas_patrimonio",
            "contabilidade_consultiva_bpo_financeiro",
            "Vértice Tributária Lucro Real",
            "Auditoria Preventiva de Margem Líquida",
            "CFC",
        ),
    ]

    for macro_slug, sub_slug, brand, mech, expected_reg in golden_specs:
        pre = load_subniche_pre_study(db_session, macro_slug=macro_slug, subniche_slug=sub_slug)["pre_study"]
        res = generate_international_opportunity_briefs(
            macro_slug=macro_slug,
            subniche_name=pre["subniche_name"],
            pre_study=pre,
            briefing={
                "study_name": brand,
                "owner_name": brand,
                "unique_mechanism": mech,
                "price_range": "R$ 8.500",
                "geo_scope": "São Paulo SP",
            },
            market_v2={"competitors": [{"core_promise": "Atendimento tradicional com preço baixo"}]},
            evidences=[{"code": "E001", "lang": "en", "platform": "reddit", "excerpt": "Clients want structured 14-day outcomes instead of passive courses."}],
        )
        briefs = res["briefs"]
        assert len(briefs) >= 3
        origins = {b["origin_market"] for b in briefs}
        assert len(origins) >= 2  # Cobertura multi-continente (EUA / Europa / Ásia)
        for b in briefs[:3]:
            assert b["diffusion_lag_months"] >= 1
            assert 0.10 <= b["novelty_in_br"] <= 0.99
            assert len(b["brazil_cultural_adaptations"]) >= 3
            assert expected_reg in b["regulatory_guardrail"]
            assert b["imported_studio_blueprint"]["is_imported_brief"] is True


def test_full_s5_pipeline_radar_intl_opportunity_studio_import_and_calendar(db_session: Session, tmp_path: Path):
    """
    Teste ponta a ponta S5:
    Pipeline PRISMA com sinais PT/EN/ES -> `international.briefs` -> `PrismaClaim(arbitragem_internacional)`
    -> `Opportunity(origin='intl')` no Radar -> `ContentAsset` Pauta Importada no Estúdio -> Sazonalidade no Calendário.
    """
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"s5_intl_{tag}@marcozero.test",
        hashed_password="x",
        role="client",
        name="Dr. Rafael S5",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f" CFO Estratégico S5 {tag}",
        social_handle=f"@cfo_s5_{tag}",
        niche="Contabilidade Consultiva e BPO Financeiro",
    )
    db_session.add(tenant)
    db_session.flush()

    ent = AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="studio", billing_status="active")
    brief = ClientBriefing(
        tenant_id=tenant.id,
        project_name=tenant.name,
        niche=tenant.niche,
        raw_data={"project_name": tenant.name, "niche": tenant.niche},
    )
    db_session.add_all([ent, brief])
    db_session.commit()

    study_id: Optional[int] = None
    try:
        study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Contabilidade Consultiva & Cockpit de Caixa B2B",
            owner_name="Dr. Rafael",
            owner_instagram=tenant.social_handle,
            business_type="b2b",
            business_description="BPO financeiro estratégico e planejamento tributário para empresas de serviços.",
            price_range="R$ 4.500 / mês",
            unique_mechanism="Arquitetura de Margem e Caixa de 90 Dias",
            goals_short_term="Conquistar 15 contratos recorrentes B2B",
            main_objection_from_clients="Empresários acham que contador só serve para gerar guia de imposto",
            macro_niche_slug="financas_patrimonio",
            subniche_slug="contabilidade_consultiva_bpo_financeiro",
            audience_keywords=["contabilidade consultiva bpo financeiro"],
            platforms_config={
                "method": "PRISMA",
                "depth": "avancado",
                "geo_scope": "Curitiba PR",
                "use_collector_cache": False,
                "offline_test": True,
            },
            status="queued",
        )
        db_session.add(study)
        db_session.commit()
        db_session.refresh(study)
        study_id = study.id

        cdir = tmp_path / "intl_cache"
        pipe = PrismaPipeline(db_session)
        pipe.client = None
        pipe._custom_collectors = {
            "google_autocomplete": _MultilingualCollector(
                "google_autocomplete",
                "demanda",
                [
                    ("como funciona bpo financeiro e contabilidade consultiva para empresas", "pt"),
                    ("productized fractional cfo 13 week cash flow cockpit for agencies", "en"),
                ],
                cache_dir=cdir / "ga",
            ),
            "reddit": _MultilingualCollector(
                "reddit",
                "voz_consumidor",
                [
                    ("Meu contador atual só manda guia atrasada no dia do vencimento e nunca analisa minha margem.", "pt"),
                    ("Switching from a traditional CPA to a fractional CFO with weekly cash visibility saved our margin.", "en"),
                    ("El diagnóstico fiscal pagado antes del contrato anual eliminó clientes curiosos sin presupuesto.", "es"),
                ],
                cache_dir=cdir / "rd",
            ),
            "reclame_aqui": _MultilingualCollector(
                "reclame_aqui",
                "experiencias",
                [
                    ("Escritório contábil online barato errou meu enquadramento tributário e paguei multa pesada sem suporte.", "pt"),
                ],
                cache_dir=cdir / "ra",
            ),
            "youtube": _MultilingualCollector(
                "youtube",
                "voz_consumidor",
                [
                    ("Quero sair do escuro financeiro e enxergar meu fluxo de caixa das próximas semanas com clareza.", "pt"),
                ],
                cache_dir=cdir / "yt",
            ),
        }
        pipe.run(study.id)
        db_session.refresh(study)

        assert study.status == "complete"
        syn = study.synthesis_result
        intl = syn["international"]
        assert intl["briefs_count"] >= 3
        assert intl["multilingual_signals_count"] >= 2
        assert len(intl["seasonality"]["monthly_index"]) == 12

        # Verifica Claim de arbitragem internacional gerado no Ledger
        intl_claims = (
            db_session.query(PrismaClaim)
            .filter_by(study_id=study.id, kind="arbitragem_internacional")
            .all()
        )
        assert len(intl_claims) >= 2

        # Verifica enriquecimento anônimo de `PrismaSubnicheDossier` (sem vazar marca/handle do tenant!)
        sub_dossier = (
            db_session.query(PrismaSubnicheDossier)
            .filter_by(subniche_slug="contabilidade_consultiva_bpo_financeiro")
            .first()
        )
        assert len(sub_dossier.international_benchmarks or []) >= 3
        assert "monthly_index" in (sub_dossier.seasonality_curve or {})
        dumped_mem = json.dumps(sub_dossier.international_benchmarks)
        assert "cfo_s5" not in dumped_mem.lower()
        assert "Arquitetura de Margem e Caixa de 90 Dias" not in dumped_mem

        # Endpoint GET `/api/prisma/studies/{id}/international?sync_radar=true` -> cria Opportunities `intl_arbitrage`
        intl_resp = get_study_international_radar(
            study_id=study.id,
            sync_radar=True,
            current_user=user,
            db=db_session,
        )
        assert intl_resp["synced_opportunities_count"] >= 3
        intl_opps = (
            db_session.query(Opportunity)
            .filter_by(tenant_id=tenant.id, opportunity_type="intl_arbitrage")
            .all()
        )
        assert len(intl_opps) >= 3
        assert intl_opps[0].origin_market in ("US", "EU", "ASIA")
        assert (intl_opps[0].diffusion_lag_months or 0) >= 1
        assert intl_opps[0].recommended_action.get("origin") == "intl"

        # Endpoint POST `/import-to-studio` -> gera `ContentAsset` ("Pauta Importada") vinculado à Opportunity e ao Claim
        imp_resp = import_study_intl_brief_to_studio(
            study_id=study.id,
            brief_code="INTL-01",
            current_user=user,
            db=db_session,
        )
        assert imp_resp["success"] is True
        assert imp_resp["is_imported_brief"] is True
        asset = db_session.query(ContentAsset).filter_by(id=imp_resp["content_asset_id"]).first()
        assert asset is not None
        assert "[Pauta Importada" in asset.title
        assert asset.linked_opportunity_id is not None

        # Verifica Sazonalidade Preditiva conectada ao `calendar_engine.py`
        cal_win = build_commercial_calendar_window(
            db_session,
            niche=tenant.niche,
            start_date=date(2026, 1, 1),
            months=12,
            tenant_id=tenant.id,
        )
        assert len(cal_win["seasonal_demand_by_month"]) == 12
        assert cal_win["seasonal_demand_by_month"][4] >= 120.0  # Abril = pico contábil/IRPF!

    finally:
        _cleanup_tenant(db_session, tenant.id, user.id, [study_id] if study_id else [])
