"""
Bateria Científica e de Integração Ponta a Ponta do Sprint S4 —
Taxonomia Canônica (16 Macro × 148 Subnichos), Opção 'Outro' Auto-Evolutiva,
Memória Setorial com Economia GPT >= 65%, Inteligência de Mercado (Hormozi, ABSA,
Kaplan-Meier, >= 8 Concorrentes, >= 3 White-Spaces Bilaterais), Swipe Vivo,
CEPs Ponderados no Estúdio e Re-Ranking Semântico do Radar.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import json
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
    PrismaTaxonomyNode,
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
from modules.prisma_engine.subniche_memory import build_cached_system_prompt_prefix, load_subniche_pre_study
from modules.prisma_engine.swipe_selector import select_swipe
from modules.prisma_engine.taxonomy import get_public_taxonomy_tree, resolve_or_register_subniche
from modules.prisma_engine.vector_store import PrismaVectorStore
from modules.radar.engine import sync_real_opportunities_for_tenant
from modules.studio.planning_engine import audit_plan_quality, extract_ceps_from_prisma
from modules.studio.sales_cycles import instantiate_sales_cycle_schedule
from routers.prisma_study import get_prisma_subniche_pre_study, get_prisma_taxonomy


class _CountingCollector(Collector):
    def __init__(self, source_name: str, territory_name: str, texts: List[str], **kwargs: Any):
        self.source = source_name
        self.territory = territory_name
        super().__init__(**kwargs)
        self._texts = texts
        self.total_queries_executed = 0

    def _collect_single_query(
        self, query: str, limit: int, context: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[RawSignal], Optional[str]]:
        self.total_queries_executed += 1
        out: List[RawSignal] = []
        for idx, txt in enumerate(self._texts):
            ev_type = (
                "anuncio"
                if self.territory == "concorrencia"
                else ("objecao" if "medo" in txt.lower() or "caro" in txt.lower() else "dor")
            )
            out.append(
                RawSignal(
                    platform=self.source,
                    territory=self.territory,
                    source_url=f"https://{self.source}.public.org/{idx + 1}",
                    source_title=f"Clínica Rival {idx + 1}" if self.territory == "concorrencia" else f"Relato Público {idx + 1}",
                    query=query,
                    text=txt,
                    engagement=40 + idx * 18,
                    evidence_type=ev_type,
                    context=f"Sinal S4 ({self.source})",
                )
            )
        return out[:limit], None


def _build_rich_odonto_collectors(cache_dir: Path) -> Dict[str, _CountingCollector]:
    corpus_by_src = {
        "google_autocomplete": (
            "demanda",
            [
                "lente de contato dental sem desgaste funciona mesmo ou estraga o dente natural",
                "implante dentário com sedação consciente para quem tem pavor de dentista",
                "quanto custa protocolo cerâmico sobre implantes sem dor pós-operatória",
            ],
        ),
        "youtube": (
            "voz_consumidor",
            [
                "Morro de medo de desgastar meus dentes saudáveis e ficar com sorriso artificial de chiclete.",
                "Tenho fobia severa de anestesia e motorzinho no dentista, adiei meu implante dentário por cinco anos.",
                "Queria previsibilidade digital do sorriso antes de mexer no esmalte dental.",
            ],
        ),
        "reclame_aqui": (
            "experiencias",
            [
                "Fiz facetas numa franquia barata, atendimento apressado sem suporte pós-operatório e infiltrou em seis meses.",
                "Prometeram implante rápido em 24 horas mas cobraram taxas ocultas de enxerto e demorou oito meses de prazo.",
                "Zero acompanhamento do dentista depois que paguei o pacote, suporte sumiu no WhatsApp.",
            ],
        ),
        "reddit": (
            "voz_consumidor",
            [
                "Alguém fez lente cerâmica ultrafina sem desgaste? Tenho pavor daqueles dentes brancos artificiais.",
                "Procuro clínica odontológica séria com sedação guiada por médico anestesista porque tenho trauma infantil.",
            ],
        ),
        "google_business": (
            "experiencias",
            [
                "Avaliação 5 estrelas: simulação digital 3D antes de tocar no dente, zero dor com sedação e garantia escrita.",
                "Atendimento pontual no prazo combinado, explicaram cada etapa da reabilitação oral.",
            ],
        ),
        "instagram": (
            "concorrencia",
            [
                "Clínica Rival Sorriso Fácil anuncia 10 lentes em resina por preço promocional em sessão única sem planejamento 3D.",
                "Franquia Implantes Express promete dentes fixos milagrosos sem avaliar tomografia óssea com desconto relâmpago.",
            ],
        ),
        "x": (
            "voz_consumidor",
            [
                "Todo anúncio de dentista hoje parece igual prometendo sorriso perfeito da noite pro dia sem falar da manutenção.",
                "Difícil confiar em orçamento odontológico quando cada clínica inventa um valor sem mostrar exame.",
            ],
        ),
        "amazon": (
            "experiencias",
            [
                "Comprei clareador caseiro tentando fugir do consultório odontológico mas deu sensibilidade aguda na gengiva.",
            ],
        ),
        "tiktok": (
            "concorrencia",
            [
                "Vídeo viral com 420 engajamentos mostrando teste de mordida e planejamento reverso digital sem desgaste dental.",
            ],
        ),
    }
    return {
        src: _CountingCollector(src, terr, texts, cache_dir=cache_dir / src)
        for src, (terr, texts) in corpus_by_src.items()
    }


def _cleanup_tenant_full(db: Session, tid: int, uid: int, study_ids: List[int]) -> None:
    db.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.tenant_id == tid).delete(synchronize_session=False)
    c_ids = [c.id for c in db.query(PrismaClaim.id).filter(PrismaClaim.tenant_id == tid).all()]
    if c_ids:
        db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(c_ids)).delete(synchronize_session=False)
    db.query(PrismaClaim).filter(PrismaClaim.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaAnnotation).filter(PrismaAnnotation.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tid).delete(synchronize_session=False)
    db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tid).delete(synchronize_session=False)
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
    db.query(ContentAsset).filter(ContentAsset.tenant_id == tid).delete(synchronize_session=False)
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


def _create_test_tenant(db: Session, name: str, niche: str) -> Tuple[User, Tenant]:
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"s4_{tag}@marcozero.test",
        hashed_password="x",
        role="client",
        name=f"Owner {name}",
        is_active=True,
    )
    db.add(user)
    db.flush()
    tenant = Tenant(
        owner_id=user.id,
        name=f"{name} {tag}",
        social_handle=f"@s4_{tag}",
        niche=niche,
        competitors=["@sorriso_facil_rival", "@implantes_express_rival"],
    )
    db.add(tenant)
    db.flush()
    ent = AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="studio", billing_status="active")
    brief = ClientBriefing(
        tenant_id=tenant.id,
        project_name=tenant.name,
        niche=niche,
        raw_data={"project_name": tenant.name, "niche": niche},
    )
    db.add_all([ent, brief])
    db.commit()
    db.refresh(tenant)
    return user, tenant


def test_master_taxonomy_16_macros_148_subniches_and_pre_study(db_session: Session):
    """Valida a Árvore Canônica (16 Macro-Nichos × >= 148 Subnichos + 'Outro') e o Pré-Estudo rico."""
    tree = get_prisma_taxonomy(db=db_session)
    assert tree["macro_count"] == 16
    assert tree["canonical_subniche_count"] >= 148
    macro_slugs = [m["slug"] for m in tree["macros"]]
    assert "outro" in macro_slugs
    assert len(tree["macros"]) == 17  # 16 canônicos + opção universal 'outro'

    user, tenant = _create_test_tenant(db_session, "Clínica Pré-Estudo", "Odontologia Estética")
    try:
        pre_resp = get_prisma_subniche_pre_study(
            macro_slug="odontologia",
            subniche_slug="odontologia_estetica_lentes_biomimetica",
            custom_label=None,
            fallback_niche=None,
            current_user=user,
            db=db_session,
        )
        pre = pre_resp["pre_study"]
        assert pre["subniche_slug"] == "odontologia_estetica_lentes_biomimetica"
        assert len(pre["red_ocean_promises"]) >= 3
        assert len(pre["typical_price_bands"]) >= 1
        assert len(pre["canonical_ceps"]) >= 4
        assert set(pre["absa_pain_matrix"].keys()) == {
            "preco", "suporte", "resultado", "prazo", "bonus_entregaveis", "confianca"
        }
        prefix = build_cached_system_prompt_prefix(pre)
        assert "MEMÓRIA SETORIAL PRÉ-ESTUDADA MARCO ZERO" in prefix
        assert "CRO" in prefix
    finally:
        _cleanup_tenant_full(db_session, tenant.id, user.id, [])


def test_outro_semantic_dedup_and_auto_promotion_to_canonical(db_session: Session, tmp_path: Path):
    """
    Valida a Opção 'Outro' Auto-Evolutiva:
    1. Sinônimo próximo (`cos_sim >= 0.86`) reaproveita o subnicho canônico existente sem duplicar.
    2. Subnicho genuinamente inédito (`cos_sim < 0.86`) nasce como `learned_custom` no 1º cliente e
       é promovido automaticamente a `canonical` após o 2º cliente distinto concluir estudo validado (`split_half >= 0.85`).
    """
    # Remove eventual nó custom deixado por execução anterior
    stray_slug = "custom_odontologia_estetica_facetas_em_resina_porcelana_reabilitacao_com_implantes"
    db_session.query(PrismaSubnicheDossier).filter_by(subniche_slug=stray_slug).delete(synchronize_session=False)
    db_session.query(PrismaTaxonomyNode).filter_by(slug=stray_slug).delete(synchronize_session=False)
    db_session.commit()

    # 1. Deduplicação semântica de sinônimo digitado em "Outro" (`cos_sim >= 0.86`)
    dup_res = resolve_or_register_subniche(
        db_session,
        macro_slug="odontologia",
        subniche_slug="outro",
        custom_label="Odontologia Estética, Lentes Dental e Reabilitação Biomimética",
    )
    assert dup_res["subniche_slug"] == "odontologia_estetica_lentes_biomimetica"
    assert dup_res["resolution_mode"] in ("exact_alias_reused", "semantic_alias_reused")

    # 2. Subnicho verdadeiramente inédito -> `learned_custom` -> auto-promoção no 2º tenant!
    unique_tag = uuid.uuid4().hex[:6]
    novel_label = f"Bioacústica Submarina de Recifes Corais {unique_tag}"

    u1, t1 = _create_test_tenant(db_session, "Oceano Lab 1", novel_label)
    u2, t2 = _create_test_tenant(db_session, "Oceano Lab 2", novel_label)
    created_studies: List[Tuple[int, int, List[int]]] = []
    created_custom_slug: Optional[str] = None

    try:
        s1 = PersonaStudy(
            tenant_id=t1.id,
            study_name=novel_label,
            owner_name="Dra. Marina",
            business_type="b2b",
            business_description="Monitoramento bioacústico submarino para licenciamento portuário offshore.",
            price_range="R$ 45.000",
            unique_mechanism="Hidrofone Neural Autônomo 360",
            main_objection_from_clients="Diretores ambientais temem atraso no laudo do IBAMA",
            macro_niche_slug="outro",
            subniche_slug="outro",
            custom_niche_label=novel_label,
            audience_keywords=["hidrofone submarino ambiental"],
            platforms_config={"method": "PRISMA", "depth": "essencial", "offline_test": True},
            status="queued",
        )
        db_session.add(s1)
        db_session.commit()
        db_session.refresh(s1)

        pipe1 = PrismaPipeline(db_session)
        pipe1.client = None
        pipe1._custom_collectors = _build_rich_odonto_collectors(tmp_path / "c1")
        pipe1.run(s1.id)
        db_session.refresh(s1)

        created_custom_slug = s1.subniche_slug
        assert created_custom_slug and "bioacustica_submarina" in created_custom_slug

        node_after_1 = db_session.query(PrismaTaxonomyNode).filter_by(slug=created_custom_slug).first()
        assert node_after_1 is not None
        assert node_after_1.status == "learned_custom"
        assert node_after_1.studies_count == 1

        # Ainda NÃO aparece no dropdown público global após apenas 1 cliente
        public_after_1 = get_public_taxonomy_tree(db_session)
        all_public_slugs_1 = {
            sub["slug"] for m in public_after_1["macros"] for sub in m["subniches"]
        }
        assert created_custom_slug not in all_public_slugs_1

        # 2º cliente distinto estuda o mesmo subnicho -> promove automaticamente para `canonical`!
        s2 = PersonaStudy(
            tenant_id=t2.id,
            study_name=novel_label,
            owner_name="Dr. Henrique",
            business_type="b2b",
            business_description="Consultoria acústica oceânica para parques eólicos offshore.",
            price_range="R$ 60.000",
            unique_mechanism="Matriz Acústica Preditiva Offshore",
            main_objection_from_clients=" Ceticismo quanto ao prazo de homologação regulatória",
            macro_niche_slug="outro",
            subniche_slug="outro",
            custom_niche_label=novel_label,
            audience_keywords=["bioacustica submarina offshore"],
            platforms_config={"method": "PRISMA", "depth": "essencial", "offline_test": True},
            status="queued",
        )
        db_session.add(s2)
        db_session.commit()
        db_session.refresh(s2)

        pipe2 = PrismaPipeline(db_session)
        pipe2.client = None
        pipe2._custom_collectors = _build_rich_odonto_collectors(tmp_path / "c2")
        pipe2.run(s2.id)
        db_session.refresh(s2)

        assert s2.subniche_slug == created_custom_slug
        db_session.expire_all()
        node_after_2 = db_session.query(PrismaTaxonomyNode).filter_by(slug=created_custom_slug).first()
        assert node_after_2 is not None
        assert node_after_2.status == "canonical", "Deve auto-promover para 'canonical' após >= 2 tenants validados!"
        assert node_after_2.studies_count >= 2

        public_after_2 = get_public_taxonomy_tree(db_session)
        all_public_slugs_2 = {
            sub["slug"] for m in public_after_2["macros"] for sub in m["subniches"]
        }
        assert created_custom_slug in all_public_slugs_2
        created_studies = [(t1.id, u1.id, [s1.id]), (t2.id, u2.id, [s2.id])]
    finally:
        for tid, uid, sids in created_studies or [(t1.id, u1.id, []), (t2.id, u2.id, [])]:
            _cleanup_tenant_full(db_session, tid, uid, sids)
        if created_custom_slug:
            db_session.query(PrismaSubnicheDossier).filter_by(subniche_slug=created_custom_slug).delete(synchronize_session=False)
            db_session.query(PrismaTaxonomyNode).filter_by(slug=created_custom_slug).delete(synchronize_session=False)
            db_session.commit()
            gold_dir = Path("storage/lake/gold") / "macro=automotivo_agro_servicos" / f"sub={created_custom_slug}"
            shutil.rmtree(gold_dir, ignore_errors=True)
            lake_niche = PrismaDataLake().silver_niche_path(created_custom_slug)
            if lake_niche.parent.exists():
                shutil.rmtree(lake_niche.parent, ignore_errors=True)


def test_s4_market_intel_delta_economy_studio_swipe_and_radar(db_session: Session, tmp_path: Path):
    """
    Valida ponta a ponta todos os gates científicos do Sprint S4:
    - >= 8 concorrentes com Equação de Valor de Hormozi + persistência em War Room / CompetitorAd / WebTrafficIntel.
    - ABSA em 6 aspectos, curva Kaplan-Meier, >= 3 White-Spaces bilaterais e Claims `oportunidade_oceano_azul`.
    - Economia Delta >= 65% no 2º cliente do mesmo subnicho + isolamento LGPD + Oceanos Azuis personalizados por cliente.
    - Swipe Vivo (`competitor_outlier` estrutural sem cópia literal) integrado ao `select_swipe`.
    - CEPs ponderados (`planning_engine`), Bônus/Garantia (`sales_cycles`) e Re-Ranking do Radar (`gap_score`).
    """
    u_a, t_a = _create_test_tenant(db_session, "Clínica Dra Helena Floripa", "Odontologia Estética")
    u_b, t_b = _create_test_tenant(db_session, "Instituto Dr Marcos BH", "Odontologia Estética")
    s_a_id: Optional[int] = None
    s_b_id: Optional[int] = None

    # Limpa eventual partição Silver prévia deste subnicho para medir a transição Frio -> Quente (Delta) com exatidão
    lake = PrismaDataLake()
    sub_slug = "odontologia_estetica_lentes_biomimetica"
    niche_silver_file = lake.silver_niche_path(sub_slug)
    if niche_silver_file.exists():
        niche_silver_file.unlink()

    try:
        # --- CLIENTE A (1º estudo alimenta o Lake Silver do subnicho) ---
        study_a = PersonaStudy(
            tenant_id=t_a.id,
            study_name="Reabilitação Estética Sem Desgaste Dental",
            owner_name="Dra. Helena",
            owner_instagram="@drahelena.odonto",
            business_type="saude",
            business_description="Lentes cerâmicas ultrafinas com planejamento digital 3D reverso.",
            price_range="R$ 12.000 a R$ 28.000",
            unique_mechanism="Protocolo Ultrafino Reverso 3D Sem Desgaste do Esmalte",
            goals_short_term="Fechar 12 reabilitações estéticas particulares por mês",
            main_objection_from_clients="Medo de desgastar dentes saudáveis e ficar com aparência artificial",
            google_business_name="Clínica Dra Helena Florianópolis",
            macro_niche_slug="odontologia",
            subniche_slug=sub_slug,
            audience_keywords=[
                "lente dental sem desgaste",
                "facetas porcelana natural",
                "reabilitacao oral 3d",
            ],
            platforms_config={
                "method": "PRISMA",
                "depth": "avancado",
                "geo_scope": "Florianópolis SC",
                "competitor_urls": "@sorriso_facil_rival, @implantes_express_rival",
                "use_collector_cache": False,
                "offline_test": True,
            },
            status="queued",
        )
        db_session.add(study_a)
        db_session.commit()
        db_session.refresh(study_a)
        s_a_id = study_a.id

        cols_a = _build_rich_odonto_collectors(tmp_path / "cols_a")
        pipe_a = PrismaPipeline(db_session)
        pipe_a.client = None
        pipe_a._custom_collectors = cols_a
        pipe_a.run(study_a.id)
        db_session.refresh(study_a)

        assert study_a.status == "complete"
        syn_a = study_a.synthesis_result
        market_a = syn_a["market"]

        # Gate 1: >= 8 concorrentes completos + persistência relacional
        assert market_a["competitors_count"] >= 8
        assert len(market_a["competitors"]) >= 8
        first_comp = market_a["competitors"][0]
        assert "hormozi_value_score" in first_comp and "dream_outcome" in first_comp and "perceived_likelihood" in first_comp
        assert db_session.query(TrackedProfile).filter_by(tenant_id=t_a.id, is_client_account=False).count() >= 8
        assert (
            db_session.query(CompetitorWarRoom)
            .join(TrackedProfile, CompetitorWarRoom.tracked_profile_id == TrackedProfile.id)
            .filter(TrackedProfile.tenant_id == t_a.id)
            .count()
            >= 8
        )
        assert db_session.query(WebTrafficIntel).filter_by(tenant_id=t_a.id).count() >= 4

        # Gate 2: ABSA 6 aspectos + Kaplan-Meier + >= 3 White-Spaces bilaterais + Claims Oceano Azul
        assert set(market_a["absa"].keys()) == {
            "preco", "suporte", "resultado", "prazo", "bonus_entregaveis", "confianca"
        }
        assert market_a["ad_survival"]["median_survival_days"] > 0
        assert len(market_a["ad_survival"]["curve"]) >= 4
        ws_a = market_a["white_spaces"]
        assert len(ws_a) >= 3
        for ws in ws_a[:3]:
            bp = ws["bilateral_proof"]
            assert bp["demand_side"] and bp["supply_side"]
            assert len(bp["demand_evidence_codes"]) >= 1
            assert len(bp["supply_evidence_codes"]) >= 1

        blue_claims = (
            db_session.query(PrismaClaim)
            .filter_by(study_id=study_a.id, kind="oportunidade_oceano_azul")
            .all()
        )
        assert len(blue_claims) >= 3

        # Gate 3: Isolamento multi-tenant estrito na Memória Setorial (`PrismaSubnicheDossier`)
        dossier_shared = db_session.query(PrismaSubnicheDossier).filter_by(subniche_slug=sub_slug).first()
        shared_dump = json.dumps(dossier_shared.absa_pain_matrix) + json.dumps(dossier_shared.reference_competitors)
        assert "drahelena" not in shared_dump.lower()
        assert "Protocolo Ultrafino Reverso 3D" not in shared_dump

        # Gate 4: Swipe Vivo (`competitor_outlier` estrutural sem cópia literal)
        live_swipes = (
            db_session.query(LibraryItem)
            .filter_by(tenant_id=t_a.id, item_type="competitor_outlier", rights_status="public_reference")
            .all()
        )
        assert len(live_swipes) >= 1
        for ls in live_swipes:
            # Garante que armazena análise estrutural e NÃO copia texto literal do concorrente
            assert "Clínica Rival Sorriso Fácil anuncia 10 lentes" not in ls.body_text
            assert "estrutural" in ls.body_text.lower() or "padrão persuasivo" in ls.body_text.lower()

        ranked_swipes = select_swipe(
            {
                "tenant_id": t_a.id,
                "niche": "Odontologia Estética",
                "persona_pain": "medo de desgaste dental",
                "unique_mechanism": study_a.unique_mechanism,
            },
            limit=40,
        )
        assert any(s.get("item_type") == "competitor_outlier" for s in ranked_swipes)

        # --- CLIENTE B (mesmo subnicho, diferencial e praça diferentes -> Coleta Delta + Economia >= 65%) ---
        total_queries_a = sum(c.total_queries_executed for c in cols_a.values())
        assert total_queries_a >= 14

        study_b = PersonaStudy(
            tenant_id=t_b.id,
            study_name="Implantes Guiados com Sedação Médica para Fóbicos",
            owner_name="Dr. Marcos",
            owner_instagram="@drmarcos.implantesbh",
            business_type="saude",
            business_description="Implantes guiados por computador com sedação consciente acompanhada por médico anestesista.",
            price_range="R$ 15.000 a R$ 38.000",
            unique_mechanism="Cirurgia Sem Corte Guiada + Sedação Consciente Assistida por Anestesista",
            goals_short_term="Realizar 10 protocolos totais sobre implantes por mês em BH",
            main_objection_from_clients="Pavor extremo de dor, agulha e trauma cirúrgico na cadeira do dentista",
            macro_niche_slug="odontologia",
            subniche_slug=sub_slug,
            audience_keywords=[
                "implante dentario sedacao consciente",
                "dentista para quem tem fobia",
                "protocolo dentario sem dor",
            ],
            platforms_config={
                "method": "PRISMA",
                "depth": "avancado",
                "geo_scope": "Belo Horizonte MG",
                "delta_only": True,
                "use_subniche_memory": True,
                "use_collector_cache": False,
                "offline_test": True,
            },
            status="queued",
        )
        db_session.add(study_b)
        db_session.commit()
        db_session.refresh(study_b)
        s_b_id = study_b.id

        cols_b = _build_rich_odonto_collectors(tmp_path / "cols_b")
        pipe_b = PrismaPipeline(db_session)
        pipe_b.client = None
        pipe_b._custom_collectors = cols_b
        pipe_b.run(study_b.id)
        db_session.refresh(study_b)

        assert study_b.status == "complete"
        syn_b = study_b.synthesis_result
        total_queries_b = sum(c.total_queries_executed for c in cols_b.values())

        # Redução drástica de queries externas + economia de tokens GPT >= 65%
        query_reduction_pct = (1.0 - (total_queries_b / total_queries_a)) * 100.0
        assert query_reduction_pct >= 65.0, f"Esperado >= 65% de economia de queries Delta, obtido {query_reduction_pct:.1f}%"
        tok_econ = syn_b["stats"]["token_economy"]
        assert tok_econ["pre_study_memory_hit"] is True
        assert tok_econ["lake_reused_signals"] >= 12
        assert tok_econ["token_reduction_pct"] >= 65.0

        # Oceanos Azuis personalizados por cliente (Cliente A != Cliente B)
        angles_a = " | ".join(w["blue_ocean_angle"] for w in syn_a["market"]["white_spaces"])
        angles_b = " | ".join(w["blue_ocean_angle"] for w in syn_b["market"]["white_spaces"])
        assert angles_a != angles_b
        assert "Florianópolis" in angles_a or "Ultrafino Reverso 3D" in angles_a
        assert "Belo Horizonte" in angles_b or "Sedação Consciente" in angles_b

        # Gate 5: Estúdio (CEPs Ponderados + Sales Cycles enriquecido com Bônus & Garantia)
        ceps_extracted = extract_ceps_from_prisma(syn_a, {"niche": "Odontologia", "brand_name": t_a.name})
        assert len(ceps_extracted) >= 6
        assert ceps_extracted[0]["weight"] >= ceps_extracted[-1]["weight"]
        assert "gap_score" in ceps_extracted[0]

        dummy_plan = StudioPlan(
            tenant_id=t_a.id,
            horizon="1m",
            title="Plano S4",
            business_model="high_ticket_authority",
            primary_objective="Leads",
            cadence_per_week=3,
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 30),
            brand_mix_pct=60,
            activation_mix_pct=40,
            cep_targets=ceps_extracted[:3],
        )
        dummy_items = [
            StudioPlanItem(
                tenant_id=t_a.id,
                scheduled_date=date(2026, 12, 2),
                slot_order=1,
                channel="instagram",
                format="carrossel",
                role_family="brand",
                content_tier="hub",
                awareness_stage="problem_aware",
                title="Pauta CEP 1",
                cep_trigger=ceps_extracted[0]["cep"],
            )
        ]
        qa = audit_plan_quality(dummy_plan, dummy_items)
        assert "weighted_cep_coverage_pct" in qa
        assert qa["weighted_cep_coverage_pct"] >= qa["cep_coverage_pct"]

        sched = instantiate_sales_cycle_schedule(
            "consultivo",
            anchor_date=date(2026, 12, 1),
            market_intel=market_a,
        )
        assert len(sched["market_offer_stack"]["recommended_bonuses"]) >= 2
        assert sched["market_offer_stack"]["recommended_guarantee"]
        open_phase = [p for p in sched["phases_schedule"] if p["phase"] == "open_cart"][0]
        assert "recommended_guarantee" in open_phase

        # Gate 6: Radar Re-Ranking por `gap_score` e vínculo `prisma_claim_id`
        db_session.add_all(
            [
                ScoutItemHistory(
                    tenant_id=t_a.id,
                    external_id=f"generic_{t_a.id}",
                    pillar="seguidores",
                    title="Tendências gerais de decoração minimalista para recepção comercial",
                    summary="Cores neutras em salas de espera corporativas.",
                    source="Portal Arquitetura",
                    source_url="https://example.org/decoracao",
                    format="Carrossel",
                    analytics={"fit": 82},
                    captured_date=date.today(),
                    captured_at=datetime.now(timezone.utc),
                    cycle_number=1,
                    cycle_day=1,
                ),
                ScoutItemHistory(
                    tenant_id=t_a.id,
                    external_id=f"hot_gap_{t_a.id}",
                    pillar="autoridade",
                    title="Cresce busca por lente cerâmica sem desgaste dental e suporte pós-operatório transparente",
                    summary=(
                        f"Pacientes rejeitam atendimento apressado sem suporte e buscam {ws_a[0]['title']} "
                        "com planejamento reverso 3D sem desgastar dentes naturais."
                    ),
                    source="Jornal Odontológico Público",
                    source_url="https://example.org/odonto-sem-desgaste",
                    format="Carrossel Analítico",
                    analytics={"fit": 80},
                    captured_date=date.today(),
                    captured_at=datetime.now(timezone.utc),
                    cycle_number=1,
                    cycle_day=1,
                ),
            ]
        )
        db_session.commit()

        ranked_opps = sync_real_opportunities_for_tenant(db_session, t_a.id, allow_live_fetch=False)
        assert len(ranked_opps) == 2
        top_opp = ranked_opps[0]
        assert "sem desgaste" in top_opp.title.lower()
        assert top_opp.prisma_claim_id is not None
        assert (top_opp.gap_score or 0.0) > 0.25
        assert top_opp.recommended_action.get("is_hot_prisma_topic") is True
        assert top_opp.relevance_score > ranked_opps[1].relevance_score

    finally:
        _cleanup_tenant_full(db_session, t_a.id, u_a.id, [s_a_id] if s_a_id else [])
        _cleanup_tenant_full(db_session, t_b.id, u_b.id, [s_b_id] if s_b_id else [])
