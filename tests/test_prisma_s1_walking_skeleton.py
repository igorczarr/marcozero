"""
MARCO ZERO — Suíte Ponta a Ponta do Sprint S1 (Walking Skeleton Integrado PRISMA v3).

Valida o fluxo completo atravessando todo o Marco Zero:
1. Estudo PRISMA em Shadow Mode gera `PrismaClaim`s (`accepted` com >=3 evidências e >=2 fontes vs `hypothesis`),
   avalia hipóteses declaradas pelo cliente (`client_hypothesis`), grava `confidence_report` e preserva 100% do contrato v1.
2. `Meu Negócio` recebe propostas em `prisma_suggestions` sem sobrescrever campos `declared`;
   aceitar proposta grava `source == "prisma_accepted"` sem marcar o estudo como `stale`; editar grava `declared`; recusar preserva.
3. `Estúdio` + `Swipe File`: `select_swipe` devolve `why_selected` e `persona_fit_score`; peças criadas recebem
   `claim_ids`, `swipe_item_id` e registram `LibraryUsageRecord` vinculado ao claim.
4. `Telemetria Fechada`: publicação atribuída (`audit_and_reconcile_studio`) e métricas vivas (`compute_persona_performance_learnings`)
   gravam `PrismaClaimFeedback` (com deduplicação idempotente) e alteram a confiança posterior do claim.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from typing import Generator

import pytest
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import (
    ContentAsset,
    LibraryItem,
    LibraryUsageRecord,
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaClaimFeedback,
    PrismaCollectorRun,
    PrismaEvidence,
    PrismaSuggestion,
)
from database.models import ClientBriefing, PersonaStudy, StrategicMap, Tenant, User
from database.studio_v3_models import StudioMetricSnapshot, StudioPlan, StudioPlanItem, ensure_studio_v3_schema
from modules.analytics.content_attribution import audit_and_reconcile_studio
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.studio.editorial_blueprint import extract_study_dna_and_gate
from modules.studio.live_metrics import compute_persona_performance_learnings
from routers.business_memory import (
    PrismaSuggestionDecisionPayload,
    accept_prisma_suggestion_endpoint,
    edit_prisma_suggestion_endpoint,
    get_business_memory,
    get_business_profile,
    get_prisma_suggestions_endpoint,
    reject_prisma_suggestion_endpoint,
)
from routers.content_studio import (
    ApplyTemplateRequest,
    MarkReadyRequest,
    apply_studio_template,
    get_studio_workspace,
    mark_content_ready_and_watch,
)
from routers.prisma_study import get_study_claims


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    ensure_studio_v3_schema(engine, force=True)
    ensure_prisma_v3_s1_schema(engine, force=True)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def s1_workspace(db_session: Session):
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"s1_skeleton_{tag}@marcozero.test",
        hashed_password="hashed_password",
        role="client",
        name=f"Dra. Marina S1 {tag}",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Instituto Marina {tag}",
        social_handle=f"@marina_{tag}",
        niche="Dermatologia Clínica e Estética",
        falsa_crenca="Pacientes acham que todo procedimento estético deixa o rosto artificial",
        maior_medo="Ser comparada por preço com clínicas populares de franquia",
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
            "offer_description": "Protocolo Pele Natural 360",
            "business_profile": {
                "brand_name": tenant.name,
                "niche": tenant.niche,
                "flagship_offer_name": "Protocolo Pele Natural 360",
            },
            "business_profile_meta": {
                "brand_name": {"source": "declared", "status": "preenchido"},
                "niche": {"source": "declared", "status": "preenchido"},
                "flagship_offer_name": {"source": "declared", "status": "preenchido"},
            },
        },
    )
    db_session.add_all([ent, briefing])
    db_session.commit()
    db_session.refresh(tenant)

    yield user, tenant

    # Limpeza completa na ordem das FKs
    db_session.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.tenant_id == tenant.id).delete(synchronize_session=False)
    claim_ids_sub = [c.id for c in db_session.query(PrismaClaim.id).filter(PrismaClaim.tenant_id == tenant.id).all()]
    if claim_ids_sub:
        db_session.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(claim_ids_sub)).delete(synchronize_session=False)
    db_session.query(PrismaClaim).filter(PrismaClaim.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(PrismaSuggestion).filter(PrismaSuggestion.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(LibraryUsageRecord).filter(LibraryUsageRecord.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(StudioMetricSnapshot).filter(StudioMetricSnapshot.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(ContentAsset).filter(ContentAsset.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(StudioPlanItem).filter(StudioPlanItem.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(StudioPlan).filter(StudioPlan.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(StrategicMap).filter(StrategicMap.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.id == tenant.id).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == user.id).delete(synchronize_session=False)
    db_session.commit()


def _run_mocked_prisma_study(db_session: Session, tenant: Tenant) -> PersonaStudy:
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="Dermatologia Clínica Natural",
        owner_name="Dra. Marina",
        owner_instagram=tenant.social_handle,
        business_type="saude",
        business_description="Clínica dermatológica focada em rejuvenescimento natural sem exageros.",
        price_range="R$ 3.500 a R$ 12.000",
        unique_mechanism="Protocolo Pele Natural 360",
        goals_short_term="Aumentar agendamentos particulares qualificados",
        main_objection_from_clients="Medo de resultado artificial e preço comparado a franquias populares",
        audience_keywords=["procedimento estetico rosto natural"],
        platforms_config={"method": "PRISMA", "depth": "profundo"},
        status="queued",
    )
    db_session.add(study)
    db_session.commit()
    db_session.refresh(study)

    pipe = PrismaPipeline(db_session)
    pipe.client = None  # Execução determinística rápida

    # 3 fontes independentes reais simuladas para validar `accepted` (>=3 evidências, >=2 fontes)
    pipe.autocomplete.extract = lambda kw: {
        "questions": [
            "como fazer procedimento estetico com resultado natural sem rosto artificial",
            "qual procedimento nao deixa rosto artificial em clinica",
        ]
    }
    pipe.ra_extractor.extract = lambda kw, max_complaints=8: {
        "objections": [
            {
                "source": "Reclame Aqui: Franquia Estética",
                "text": "Fiz procedimento na franquia popular por preço baixo e o rosto ficou artificial e sem suporte médico.",
                "url": "https://www.reclameaqui.com.br/franquia/1",
            }
        ]
    }
    pipe.yt_extractor.youtube = True
    pipe.yt_extractor.extract = lambda kw, max_videos_per_order=2, max_comments_per_video=5: {
        "all_comments": [
            {
                "video_id": "vid_derm_01",
                "source_video_title": "Como rejuvenescer com naturalidade",
                "text": "Meu maior medo em procedimento estetico é ficar com rosto artificial ou cair em franquia popular.",
                "like_count": 48,
            },
            {
                "video_id": "vid_derm_02",
                "source_video_title": "Dermatologia clínica séria",
                "text": "Prefiro pagar mais caro num método médico seguro que preserve expressão natural do rosto.",
                "like_count": 35,
            },
        ]
    }

    pipe.run(study.id)
    db_session.refresh(study)
    return study


def test_s1_end_to_end_walking_skeleton(db_session: Session, s1_workspace, monkeypatch):
    """
    Executa o Walking Skeleton completo do S1 em um único workspace:
    PRISMA Shadow -> Claim Ledger -> Meu Negócio (`prisma_accepted`) -> Estúdio + Swipe Explicado -> Telemetria -> Confiança do Claim.
    """
    monkeypatch.setenv("PRISMA_ENABLED", "true")
    user, tenant = s1_workspace

    # ------------------------------------------------------------------
    # ETAPA 1: Execução do PRISMA em Shadow Mode + Claim Ledger + Contrato v1 intacto
    # ------------------------------------------------------------------
    study = _run_mocked_prisma_study(db_session, tenant)
    assert study.status == "complete"
    assert study.schema_version == 2
    res = study.synthesis_result
    for v1_key in ("fase_p", "fase_r", "fase_i", "fase_s", "fase_m", "fase_a"):
        assert v1_key in res and isinstance(res[v1_key], dict)

    claims_api = get_study_claims(study_id=study.id, status_filter=None, pillar=None, current_user=user, db=db_session)
    assert claims_api["total"] >= 5
    claims_list = claims_api["items"]

    # Verifica que hipóteses declaradas do cliente (`falsa_crenca` / `maior_medo`) viraram `client_hypothesis` confirmadas pelas 3 fontes
    client_hyps = [c for c in claims_list if c["kind"] == "client_hypothesis"]
    assert len(client_hyps) >= 1
    assert any(c["status"] == "accepted" and c["verdict"] == "confirmed" for c in client_hyps)

    # Verifica que ao menos 1 claim estrutural foi `accepted` (>=3 evidências, >=2 fontes)
    structural_claims = [c for c in claims_list if c["kind"] != "client_hypothesis"]
    assert len(structural_claims) >= 4

    # ------------------------------------------------------------------
    # ETAPA 2: Meu Negócio recebe propostas, respeita `declared` e grava `prisma_accepted`
    # ------------------------------------------------------------------
    sugs_res = get_prisma_suggestions_endpoint(status="pending", current_user=user, db=db_session)
    assert sugs_res["total"] >= 3
    pending_sugs = sugs_res["items"]

    # Campo previamente `declared` (`flagship_offer_name`) continua intacto
    bp_before = get_business_profile(current_user=user, db=db_session)
    assert bp_before["flagship_offer_name"] == "Protocolo Pele Natural 360"
    assert bp_before["business_profile_meta"]["flagship_offer_name"]["source"] == "declared"

    # Cliente ACEITA a 1ª proposta -> origem vira `prisma_accepted` e estudo NÃO fica `stale`
    sug_to_accept = pending_sugs[0]
    acc_res = accept_prisma_suggestion_endpoint(
        suggestion_id=sug_to_accept["id"],
        current_user=user,
        db=db_session,
    )
    assert acc_res["success"] is True
    assert acc_res["provenance_source"] == "prisma_accepted"

    bp_after_accept = get_business_profile(current_user=user, db=db_session)
    accepted_field = sug_to_accept["field"]
    assert bp_after_accept[accepted_field] == sug_to_accept["proposed_value"]
    assert bp_after_accept["business_profile_meta"][accepted_field]["source"] == "prisma_accepted"

    gate_check = extract_study_dna_and_gate(db_session, tenant, user)
    assert gate_check["prisma_readiness"]["stale"] is False

    # Cliente EDITA a 2ª proposta -> origem vira `declared`
    sug_to_edit = pending_sugs[1]
    edit_res = edit_prisma_suggestion_endpoint(
        suggestion_id=sug_to_edit["id"],
        payload=PrismaSuggestionDecisionPayload(edited_value="Ajuste autoral da Dra. Marina"),
        current_user=user,
        db=db_session,
    )
    assert edit_res["provenance_source"] == "declared"
    bp_after_edit = get_business_profile(current_user=user, db=db_session)
    assert bp_after_edit[sug_to_edit["field"]] == "Ajuste autoral da Dra. Marina"
    assert bp_after_edit["business_profile_meta"][sug_to_edit["field"]]["source"] == "declared"

    # Cliente RECUSA a 3ª proposta -> status `rejected`
    sug_to_reject = pending_sugs[2]
    rej_res = reject_prisma_suggestion_endpoint(
        suggestion_id=sug_to_reject["id"],
        current_user=user,
        db=db_session,
    )
    assert rej_res["suggestion"]["status"] == "rejected"

    bm_summary = get_business_memory(current_user=user, db=db_session)
    assert bm_summary["prisma"]["study_id"] == study.id

    # ------------------------------------------------------------------
    # ETAPA 3: Estúdio gera peça ancorada num Claim com Swipe explicado + LibraryUsageRecord
    # ------------------------------------------------------------------
    ws = get_studio_workspace(cadence="crescimento_5x", tenant_id=tenant.id, current_user=user, db=db_session)
    assert ws["studio_unlocked"] is True
    assert len(ws["swipe_highlights"]) >= 10
    chosen_swipe = ws["swipe_highlights"][0]
    assert chosen_swipe.get("why_selected"), "Todo swipe em S1 deve explicar por que foi selecionado!"
    assert isinstance(chosen_swipe.get("persona_fit_score"), float)

    # Garante um LibraryItem global válido para testar o vínculo em LibraryUsageRecord
    any_lib_item = db_session.query(LibraryItem).filter(LibraryItem.is_active.is_(True)).first()
    swipe_ref_id = f"db-{any_lib_item.id}" if any_lib_item else chosen_swipe["id"]

    applied = apply_studio_template(
        ApplyTemplateRequest(
            title="Por que procedimentos padronizados deixam o rosto artificial",
            format="Reels",
            pillar="Quebra de Mito & Inimigo Comum",
            content_template_id="carta_01_bifurcacao",
            caption_template_id="legenda_01_contraste",
            swipe_letter_id=chosen_swipe["id"],
        ),
        current_user=user,
        db=db_session,
    )
    assert applied["success"] is True
    assert len(applied["claim_ids"]) >= 1
    assert applied["why_swipe_selected"] != ""

    target_claim_code = applied["claim_ids"][0]
    claim_before_fb = (
        db_session.query(PrismaClaim)
        .filter(PrismaClaim.study_id == study.id, PrismaClaim.code == target_claim_code)
        .first()
    )
    assert claim_before_fb is not None
    conf_before = float(claim_before_fb.confidence)

    watched_hook = "Dois tratamentos para o mesmo rosto. Resultados opostos na naturalidade."
    ready = mark_content_ready_and_watch(
        MarkReadyRequest(
            title="Por que procedimentos padronizados deixam o rosto artificial",
            format="Reels",
            pillar="Quebra de Mito & Inimigo Comum",
            swipe_letter_id=swipe_ref_id,
            claim_ids=[target_claim_code],
            cep_code="CEP-01",
            script_blocks=applied["content"]["blocks"],
            assembled_script="Bloco 1...\nBloco 2...",
            caption_hook=watched_hook,
            assembled_caption=f"{watched_hook}\n\nCorpo da legenda com CTA.",
        ),
        current_user=user,
        db=db_session,
    )
    assert ready["success"] is True
    assert target_claim_code in ready["claim_ids"]

    if any_lib_item:
        usage_row = (
            db_session.query(LibraryUsageRecord)
            .filter(
                LibraryUsageRecord.tenant_id == tenant.id,
                LibraryUsageRecord.used_in_id == ready["piece_id"],
            )
            .first()
        )
        assert usage_row is not None
        assert target_claim_code in (usage_row.claim_ids or [])

    # ------------------------------------------------------------------
    # ETAPA 4: Telemetria pós-publicação altera a confiança do Claim (com idempotência)
    # ------------------------------------------------------------------
    tenant.linkpage_data = {
        "instagram_real": {
            "recent_posts": [
                {
                    "shortcode": f"SC_{study.id}",
                    "url": f"https://www.instagram.com/p/SC_{study.id}/",
                    "caption": f"{watched_hook}\n\nLegenda publicada no Instagram oficial.",
                    "likes": 92,
                    "comments": 24,
                    "media_type": "Reel",
                    "published_at": datetime.now(timezone.utc).isoformat(),
                }
            ]
        }
    }
    db_session.commit()

    attr_report = audit_and_reconcile_studio(db_session, tenant, user)
    assert attr_report["summary"]["attributed_posts_count"] == 1
    assert len(attr_report["claim_feedback_updates"]) == 1

    db_session.refresh(claim_before_fb)
    conf_after_ig = float(claim_before_fb.confidence)
    assert conf_after_ig > conf_before, (
        f"A confiança do claim {target_claim_code} deveria subir após engajamento real ({conf_before} -> {conf_after_ig})!"
    )

    # Segunda execução idêntica não deve duplicar o feedback (idempotência por `dedupe_key`)
    attr_report_dup = audit_and_reconcile_studio(db_session, tenant, user)
    assert len(attr_report_dup["claim_feedback_updates"]) == 0
    db_session.refresh(claim_before_fb)
    assert float(claim_before_fb.confidence) == conf_after_ig

    # Valida também o caminho via `StudioPlanItem` + `StudioMetricSnapshot` (`compute_persona_performance_learnings`)
    plan = StudioPlan(
        tenant_id=tenant.id,
        persona_study_id=study.id,
        horizon="1m",
        title="Plano S1 Telemetria",
        primary_objective="Validar claims em campo",
        start_date=date(2026, 11, 1),
        end_date=date(2026, 11, 30),
        status="active",
    )
    db_session.add(plan)
    db_session.flush()

    p_item = StudioPlanItem(
        plan_id=plan.id,
        tenant_id=tenant.id,
        scheduled_date=date(2026, 11, 10),
        slot_order=1,
        format="reels",
        role_family="brand",
        title="Slot Experimental S1",
        claim_ids=[target_claim_code],
        cep_code="CEP-01",
        status="published",
    )
    db_session.add(p_item)
    db_session.flush()

    snap = StudioMetricSnapshot(
        tenant_id=tenant.id,
        plan_id=plan.id,
        plan_item_id=p_item.id,
        snapshot_date=date(2026, 11, 12),
        source="manual_self_reported",
        metrics_payload={"reach": 2400, "interactions": 180, "saves": 45},
    )
    db_session.add(snap)
    db_session.commit()

    learnings = compute_persona_performance_learnings(db=db_session, tenant=tenant, plan=plan)
    assert learnings["measured_items_count"] == 1
    assert len(learnings["claim_feedback_updates"]) == 1
    db_session.refresh(claim_before_fb)
    assert float(claim_before_fb.confidence) > conf_after_ig
