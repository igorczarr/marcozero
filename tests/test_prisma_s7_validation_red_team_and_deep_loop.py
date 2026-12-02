"""
Bateria Científica e de Integração Ponta a Ponta do Sprint S7 —
1. Validação Científica: Krippendorff's alpha (`>= 0.75`, nominal + ordinal) e Curva de Saturação Temática.
2. Agente Red Team Falsificacionista (`prisma_claim_evidence(role='counter')`) + Auditoria de 50 Claims (`>= 92%` suportados).
3. Anexo H automático renderizado no PDF binário (`content_forge/pdf_exporter.py`), no HTML A4 (`studio/exports.py`) e no Markdown.
4. Tier `Dossiê Profundo` (`consultoria_dossiers` entitlement + quota mensal) + Ferramenta de Curadoria Humana Especialista.
5. Loop Completo: Recalibração `update_claim_hook_swipe` (atualizando slots `planned`, `studio_dna_overrides` e `prisma_suggestions`),
   detecção de estudo `stale` + disparo de **Estudo Delta** em `Meu Negócio`, e etiqueta visível do Red Team.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import os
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
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.billing.access import invalidate as invalidate_access_cache
from modules.consultoria.dossier_engine import ConsultingDossierEngine
from modules.content_forge.pdf_exporter import export_prisma_dossier_pdf
from modules.prisma_engine.claims import generate_claims_for_study
from modules.prisma_engine.collectors.base import Collector, RawSignal
from modules.prisma_engine.deep_dossier import (
    DeepDossierEntitlementError,
    DeepDossierQuotaExceededError,
    enforce_deep_dossier_access_and_quota,
)
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.red_team import audit_claims_support, run_red_team_on_study_claims
from modules.prisma_engine.render import render_markdown
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_engine.suggestions import (
    decide_prisma_suggestion,
    get_tenant_prisma_memory_status,
    list_prisma_suggestions,
)
from modules.prisma_engine.vector_store import PrismaVectorStore
from modules.prisma_ml.annotation_tool import (
    export_classifier_dataset,
    review_annotation,
    seed_annotations_for_study,
)
from modules.prisma_ml.validation_annex import (
    compute_krippendorff_alpha,
    compute_saturation_curve,
    evaluate_annotation_agreement,
)
from modules.studio.exports import build_plan_report_html, build_prisma_dossier_html
from modules.studio.live_metrics import (
    apply_confirmed_recalibration,
    generate_recalibration_suggestions,
)
from routers.business_memory import BusinessProfileSchema, update_business_profile
from routers.prisma_study import (
    ClaimCuratePayload,
    DeltaStudyPayload,
    StudyCurationSignoffPayload,
    curate_study_claim_endpoint,
    launch_delta_study_endpoint,
    signoff_study_curation_endpoint,
)


class _DeterministicS7Collector(Collector):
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
                source_url=f"https://{self.source}.example.org/s7/{idx + 1}",
                source_title=f"Sinal S7 {idx + 1}",
                query=query,
                text=txt,
                lang="pt",
                published_at="2026-11",
                engagement=42 + idx * 10,
                evidence_type="dor" if idx % 2 == 0 else "objecao",
            )
            for idx, txt in enumerate(self._samples)
        ]
        return out[:limit], None


def test_s7_krippendorff_alpha_and_saturation_curve_scientific_gates(tmp_path: Path):
    """
    Gate Científico 1 (S7):
    - `compute_krippendorff_alpha` respeita propriedades formais (concordância perfeita = 1.0,
      discordância sistemática <= 0.0, distância ordinal progressiva).
    - Concordância LLM × Humano atinge `krippendorff_alpha >= 0.75` tanto no benchmark ouro
      quanto em lote real de `PrismaAnnotation` revisado por humano.
    - Curva de saturação detecta platô (`saturation_reached == True`, `marginal_novelty_tail <= 0.22`).
    """
    ensure_prisma_v3_s1_schema(engine)

    # 1. Propriedades matemáticas exatas de Krippendorff's alpha
    perfect = [("dor", "dor"), ("desejo", "desejo"), ("objecao", "objecao"), ("dor", "dor")]
    assert compute_krippendorff_alpha(perfect, level="nominal") == 1.0

    opposite = [("dor", "desejo"), ("desejo", "dor"), ("dor", "desejo"), ("desejo", "dor")]
    assert compute_krippendorff_alpha(opposite, level="nominal") < 0.0

    ord_map = {"unaware": 0, "problem_aware": 1, "solution_aware": 2, "product_aware": 3, "most_aware": 4}
    near_ord = [("unaware", "problem_aware"), ("solution_aware", "solution_aware"), ("most_aware", "most_aware"), ("problem_aware", "problem_aware")]
    far_ord = [("unaware", "most_aware"), ("solution_aware", "solution_aware"), ("most_aware", "most_aware"), ("problem_aware", "problem_aware")]
    assert compute_krippendorff_alpha(near_ord, level="ordinal", ordinal_map=ord_map) > compute_krippendorff_alpha(
        far_ord, level="ordinal", ordinal_map=ord_map
    )

    # 2. Benchmark ouro >= 0.75
    bench_rep = evaluate_annotation_agreement(None)
    assert bench_rep["krippendorff_alpha"] >= 0.75

    # 3. Revisão humana real em `PrismaAnnotation` + Curva de Saturação
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    user = None
    tenant = None
    study = None
    try:
        user = User(email=f"s7_alpha_{uid}@test.com", hashed_password="x", name="Revisor S7", role="admin", is_active=True)
        db.add(user)
        db.flush()
        tenant = Tenant(name=f"Tenant Alpha {uid}", social_handle=f"@alpha_{uid}", niche="Consultoria B2B", owner_id=user.id)
        db.add(tenant)
        db.flush()
        study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Consultoria Tributária B2B",
            owner_name="Revisor S7",
            platforms_config={"method": "PRISMA", "depth": "avancado"},
            status="complete",
        )
        db.add(study)
        db.flush()

        base_themes = [
            "Empresários do lucro real sentem medo de autuação fiscal e falta de previsibilidade tributária.",
            "Diretores financeiros reclamam que contadores tradicionais entregam apenas guias sem planejamento.",
            "Decisores buscam auditoria preventiva de créditos tributários com segurança jurídica comprovada.",
            "Objeção recorrente sobre tempo da equipe interna para organizar documentos contábeis mensais.",
        ]
        evidences: List[PrismaEvidence] = []
        for i in range(20):
            ev = PrismaEvidence(
                study_id=study.id,
                tenant_id=tenant.id,
                code=f"E{i + 1:03d}",
                territory="voz_consumidor",
                platform="youtube" if i % 2 == 0 else "reddit",
                excerpt=base_themes[i % len(base_themes)],
                evidence_type="dor" if i % 2 == 0 else "objecao",
                confidence="alta",
                content_hash=f"hash_{uid}_{i}",
                weight=35 + i,
            )
            db.add(ev)
            evidences.append(ev)
        db.commit()

        sat = compute_saturation_curve(evidences)
        assert sat["saturation_reached"] is True
        assert sat["marginal_novelty_tail"] <= 0.22

        seeded = seed_annotations_for_study(db, study_id=study.id, tenant_id=tenant.id, max_items=10)
        assert len(seeded) == 10
        for idx, ann in enumerate(seeded):
            if idx == 0:
                review_annotation(
                    db,
                    annotation_id=ann["id"],
                    reviewer_id=user.id,
                    decision="correct",
                    human_labels={"emotion": "desconfianca"},
                )
            else:
                review_annotation(db, annotation_id=ann["id"], reviewer_id=user.id, decision="approve")

        exported = export_classifier_dataset(
            db,
            tenant_id=tenant.id,
            study_id=study.id,
            output_path=tmp_path / "s7_gold_annotations.jsonl",
        )
        assert exported["total_verified"] == 10
        assert exported["alpha_source"] == "study_human_annotations"
        assert exported["krippendorff_alpha"] >= 0.75
    finally:
        db.rollback()
        if tenant and tenant.id:
            db.query(PrismaAnnotation).filter(PrismaAnnotation.tenant_id == tenant.id).delete(synchronize_session=False)
            db.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tenant.id).delete(synchronize_session=False)
            db.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant.id).delete(synchronize_session=False)
            db.query(Tenant).filter(Tenant.id == tenant.id).delete(synchronize_session=False)
        if user and user.id:
            db.query(User).filter(User.id == user.id).delete(synchronize_session=False)
        db.commit()
        db.close()


def test_s7_red_team_counter_evidence_and_50_claims_audit_92pct_gate():
    """
    Gate Científico 2 (S7):
    - O Agente Red Team grava `prisma_claim_evidence(role='counter')` ao detectar contra-evidência empírica,
      marca claims contraditos como `challenged` (`verdict='refuted'` em hipótese refutada) e preserva `survived`
      nos claims sustentados.
    - Auditoria formal de 50 claims no Golden Set atinge `>= 92%` (`supported_rate >= 0.92`).
    """
    ensure_prisma_v3_s1_schema(engine)
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    user = None
    tenants_created: List[int] = []
    studies_created: List[int] = []

    try:
        user = User(email=f"s7_rt_{uid}@test.com", hashed_password="x", name="Auditor Red Team", role="admin", is_active=True)
        db.add(user)
        db.flush()

        archetypes = [
            ("Growth Masters B2B", "Educação & Mentoria Comercial B2B", "Método Funil Enxuto 14 Dias", "Clientes querem curso longo gravado com 100 aulas teóricas"),
            ("Clínica Biomimética", "Odontologia Estética Conservadora", "Protocolo Aditivo Sem Desgaste", "Medo de desgaste dentário irreversível"),
            ("CFO Estratégico", "Contabilidade Consultiva Lucro Real", "Cockpit de Caixa de 13 Semanas", "Falta de clareza de margem líquida mensal"),
            ("Arquitetura Alto Padrão", "Projetos Residenciais Executivos", "Orçamento Paramétrico Sem Estouro", "Medo de obra atrasar e dobrar de custo"),
            ("SaaS Vertical Agro", "Gestão de Fazendas & Insumos", "Telemetria Offline no Talhão", "Equipe de campo não preenche planilhas complexas"),
        ]

        for a_idx, (b_name, niche, mech, client_hyp) in enumerate(archetypes):
            t = Tenant(
                name=f"{b_name} {uid}",
                social_handle=f"@rt_{a_idx}_{uid}",
                niche=niche,
                falsa_crenca=client_hyp,
                owner_id=user.id,
            )
            db.add(t)
            db.flush()
            tenants_created.append(t.id)

            st = PersonaStudy(
                tenant_id=t.id,
                study_name=niche,
                owner_name=b_name,
                unique_mechanism=mech,
                main_objection_from_clients="Falta de previsibilidade e receio de retrabalho",
                platforms_config={"method": "PRISMA", "depth": "avancado"},
                status="complete",
            )
            db.add(st)
            db.flush()
            studies_created.append(st.id)

            # Evidências sólidas multi-fonte + contra-evidência explícita contra "curso longo" no arquétipo 0
            platforms = ["youtube", "reddit", "reclame_aqui", "google_autocomplete"]
            evs_for_study: List[PrismaEvidence] = []
            for e_i in range(8):
                txt = (
                    f"Em {niche}, sofremos com falta de previsibilidade, receio de retrabalho e buscamos {mech} comprovado."
                )
                ev_type = "dor" if e_i % 2 == 0 else "criterio"
                sent = "negativo" if ev_type == "dor" else "positivo"
                if a_idx == 0 and e_i in (6, 7):
                    txt = "Odeio curso longo gravado com aulas teóricas! Curso longo ninguém assiste, perda de tempo total, desisti!"
                    ev_type = "reclamacao"
                    sent = "negativo"

                ev = PrismaEvidence(
                    study_id=st.id,
                    tenant_id=t.id,
                    code=f"E{e_i + 1:03d}",
                    territory="voz_consumidor",
                    platform=platforms[e_i % len(platforms)],
                    excerpt=txt,
                    evidence_type=ev_type,
                    classification={"sentiment": sent},
                    confidence="alta",
                    content_hash=f"rt_{uid}_{a_idx}_{e_i}",
                    weight=50,
                )
                db.add(ev)
                evs_for_study.append(ev)
            db.flush()

            codes = [e.code for e in evs_for_study[:4]]
            syn_mock = {
                "fase_p": {"commercial_bottleneck": f"Comoditização e falta de previsibilidade em {niche}."},
                "fase_i": {
                    "segments": [
                        {
                            "anxieties": f"Receio de retrabalho e falta de previsibilidade em {niche}.",
                            "habit_inertia": f"Continuar no improviso sem {mech} estruturado em {niche}.",
                            "cited_evidences": codes,
                        }
                    ],
                    "odi_outcomes": [
                        {"outcome": f"Alcançar previsibilidade com {mech} em {niche}.", "cited_evidences": codes},
                        {"outcome": f"Eliminar retrabalho operacional em {niche} com {mech}.", "cited_evidences": codes},
                    ],
                },
                "fase_s": {
                    "errc_matrix": {"eliminar": [f"Promessas genéricas sem {mech} em {niche}."]},
                    "positioning_options": [
                        {
                            "name": f"Líder em {mech}",
                            "thesis": f"Entregamos previsibilidade em {niche} via {mech}.",
                            "right_to_win": f"Domínio comprovado de {mech} sem retrabalho.",
                            "cited_evidences": codes,
                        }
                    ],
                },
                "fase_m": {"verbal_system": {"value_proposition": f"Transformamos {niche} com {mech} e previsibilidade."}},
                "persona": {"identity": {"limiting_belief": f"Achar que não existe previsibilidade sem retrabalho em {niche}."}},
                "market": {
                    "white_spaces": [
                        {
                            "code": "WS-01",
                            "title": f"Vácuo de {mech}",
                            "blue_ocean_angle": f"Aplicar {mech} com previsibilidade",
                            "gap_score": 0.85,
                            "bilateral_proof": {"demand_evidence_codes": codes[:2], "supply_evidence_codes": codes[2:4]},
                        }
                    ]
                },
            }

            claims_created, _rep = generate_claims_for_study(db, st, syn_mock, evidences=evs_for_study)
            rt_res = run_red_team_on_study_claims(db, study_id=st.id, claims=claims_created, evidences=evs_for_study)
            assert rt_res["total_evaluated"] >= 10
            if a_idx == 0:
                assert rt_res["counter_links_created"] >= 1
                assert rt_res["challenged_count"] >= 1

        db.commit()

        # Verifica registro físico de role='counter' e contestação da hipótese refutada no estudo 0
        st0_id = studies_created[0]
        counter_rows = (
            db.query(PrismaClaimEvidence)
            .join(PrismaClaim, PrismaClaim.id == PrismaClaimEvidence.claim_id)
            .filter(PrismaClaim.study_id == st0_id, PrismaClaimEvidence.role == "counter")
            .all()
        )
        assert len(counter_rows) >= 1

        hyp_claim = (
            db.query(PrismaClaim)
            .filter(PrismaClaim.study_id == st0_id, PrismaClaim.kind == "client_hypothesis")
            .first()
        )
        assert hyp_claim is not None
        assert hyp_claim.red_team_status == "challenged"
        assert hyp_claim.verdict == "refuted"
        assert hyp_claim.confidence < hyp_claim.prior_confidence

        # Auditoria formal de 50 claims através do lote Golden Set
        audit_50 = audit_claims_support(db, study_ids=studies_created, sample_limit=50)
        assert audit_50["audited_count"] == 50
        assert audit_50["supported_rate"] >= 0.92, f"Suporte ficou em {audit_50['supported_rate']} ({audit_50['violations']})"
        assert audit_50["passed_92pct_gate"] is True

    finally:
        db.rollback()
        if studies_created:
            c_ids = [r[0] for r in db.query(PrismaClaim.id).filter(PrismaClaim.study_id.in_(studies_created)).all()]
            if c_ids:
                db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(c_ids)).delete(synchronize_session=False)
                db.query(PrismaClaimFeedback).filter(PrismaClaimFeedback.claim_id.in_(c_ids)).delete(synchronize_session=False)
            db.query(PrismaClaim).filter(PrismaClaim.study_id.in_(studies_created)).delete(synchronize_session=False)
            db.query(PrismaEvidence).filter(PrismaEvidence.study_id.in_(studies_created)).delete(synchronize_session=False)
            db.query(PersonaStudy).filter(PersonaStudy.id.in_(studies_created)).delete(synchronize_session=False)
        if tenants_created:
            db.query(Tenant).filter(Tenant.id.in_(tenants_created)).delete(synchronize_session=False)
        if user and user.id:
            db.query(User).filter(User.id == user.id).delete(synchronize_session=False)
        db.commit()
        db.close()


def test_s7_deep_dossier_tier_quota_curation_pdf_annex_h_and_closed_loop(tmp_path: Path):
    """
    Integração Ponta a Ponta S7:
    1. Tier `Dossiê Profundo` bloqueia planos básicos (`pro` -> `DeepDossierEntitlementError`) e aplica quota mensal
       quando `consultoria_dossiers` está ativo (`studio`).
    2. Pipeline completo gera `annex_h`, `red_team_survival_rate` e `krippendorff_alpha`.
    3. Curadoria Humana Especialista (`curate` + `curate-signoff`) grava `curated_verified` e reflete em `consultoria_dossiers`
       e nos PDFs finais (binário `.pdf` FPDF, HTML A4 e Markdown).
    4. Loop Fechado: etiqueta `red_team_status` visível em `Meu Negócio`, alteração cadastral marcando `stale` + `Estudo Delta`
       reconciliando sinais, e recalibração `update_claim_hook_swipe` atualizando slots, `studio_dna_overrides` e `prisma_suggestions`.
    """
    ensure_prisma_v3_s1_schema(engine)
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    lake_dir = tmp_path / f"lake_s7_{uid}"
    vec_dir = tmp_path / f"vec_s7_{uid}"
    pdf_dir = tmp_path / f"pdf_s7_{uid}"

    user = None
    tenant = None
    created_study_ids: List[int] = []
    try:
        user = User(
            email=f"s7_deep_{uid}@test.com",
            hashed_password="x",
            name="Dra. Clara S7",
            role="client",
            is_active=True,
        )
        db.add(user)
        db.flush()

        tenant = Tenant(
            name=f"Clínica Clara {uid}",
            social_handle=f"@clara_s7_{uid}",
            niche="Dermatologia Clínica e Laser",
            macro_niche_slug="saude_medicina",
            subniche_slug="dermatologia_clinica_estetica_laser",
            owner_id=user.id,
        )
        db.add(tenant)
        db.flush()

        # 1. Plano 'pro' sem consultoria_dossiers é barrado ao tentar Dossiê Profundo
        ent = AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="pro", billing_status="active")
        db.add(ent)
        briefing = ClientBriefing(
            tenant_id=tenant.id,
            project_name=tenant.name,
            niche=tenant.niche,
            raw_data={
                "deep_dossier_monthly_quota": 1,
                "business_profile": {
                    "brand_name": tenant.name,
                    "niche": tenant.niche,
                    "unique_mechanism": "Protocolo Laser em Camadas Seguras",
                },
                "business_profile_meta": {
                    "unique_mechanism": {"source": "declared", "status": "preenchido"},
                },
            },
        )
        db.add(briefing)
        db.commit()
        invalidate_access_cache(user.id)

        with pytest.raises(DeepDossierEntitlementError):
            enforce_deep_dossier_access_and_quota(db, user=user, tenant=tenant, requested_depth="profundo")

        # Upgrade para 'studio' (que possui `consultoria_dossiers`) libera 1 Dossiê Profundo (quota = 1)
        ent.tier = "studio"
        db.commit()
        invalidate_access_cache(user.id)

        quota_ok = enforce_deep_dossier_access_and_quota(db, user=user, tenant=tenant, requested_depth="profundo")
        assert quota_ok["entitled"] is True
        assert quota_ok["remaining_last_30d"] == 1

        study = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Dermatologia & Melasma Refratário",
            owner_name="Dra. Clara S7",
            business_type="clinica_medica",
            business_description="Tratamento médico de melasma e rejuvenescimento a laser com dermatoscopia digital.",
            price_range="R$ 3.500 a R$ 12.000",
            unique_mechanism="Protocolo Laser em Camadas Seguras",
            main_objection_from_clients="Medo de efeito rebote no melasma após laser agressivo",
            macro_niche_slug="saude_medicina",
            subniche_slug="dermatologia_clinica_estetica_laser",
            depth_tier="profundo",
            audience_keywords=["melasma efeito rebote laser", "dermatologista laser seguro"],
            platforms_config={"method": "PRISMA", "depth": "profundo", "offline_test": True, "use_collector_cache": False},
            status="queued",
        )
        db.add(study)
        db.commit()
        db.refresh(study)
        created_study_ids.append(study.id)

        # Agora a quota mensal (=1) foi consumida; segundo disparo 'profundo' lança DeepDossierQuotaExceededError
        with pytest.raises(DeepDossierQuotaExceededError):
            enforce_deep_dossier_access_and_quota(db, user=user, tenant=tenant, requested_depth="profundo")

        samples = [
            "Tenho pavor de fazer laser no melasma e ter efeito rebote piorando as manchas do rosto.",
            "Procuro dermatologista que faça mapeamento digital da pele antes de escolher a energia do laser.",
            "Já gastei muito com peelings genéricos que descamaram demais e voltaram todas as manchas em 30 dias.",
            "Quero protocolo médico gradual e seguro com acompanhamento de barreira cutânea.",
            "Quando a médica explica o mecanismo de controle inflamatório, sinto confiança para iniciar o plano.",
        ]
        collectors = {
            "youtube": _DeterministicS7Collector("youtube", "voz_consumidor", samples, cache_dir=tmp_path / "yt"),
            "reddit": _DeterministicS7Collector("reddit", "experiencias", samples[::-1], cache_dir=tmp_path / "rd"),
            "reclame_aqui": _DeterministicS7Collector("reclame_aqui", "objecoes", samples, cache_dir=tmp_path / "ra"),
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
        assert "annex_h" in syn
        assert syn["confidence_report"]["krippendorff_alpha"] >= 0.75
        assert syn["confidence_report"]["claims_support_rate"] >= 0.92
        assert syn["confidence_report"]["red_team_survival_rate"] is not None

        # 2. Curadoria Humana Especialista + Sign-off
        first_claim_code = syn["claims"][0]["code"]
        curate_res = curate_study_claim_endpoint(
            study.id,
            first_claim_code,
            ClaimCuratePayload(
                action="edit",
                edited_text="Pacientes com melasma exigem protocolo anti-rebote validado por dermatoscopia digital.",
                notes="Refinado na curadoria clínica.",
            ),
            current_user=user,
            db=db,
        )
        assert curate_res["human_verdict"] == "edited"

        signoff_res = signoff_study_curation_endpoint(
            study.id,
            StudyCurationSignoffPayload(curator_notes="Dossiê Profundo auditado e aprovado pela direção."),
            current_user=user,
            db=db,
        )
        assert signoff_res["human_review_status"] == "curated_verified"

        # 3. PDF binário (.pdf), HTML A4, Markdown e Consultoria Dossiers com Anexo H
        pdf_file = export_prisma_dossier_pdf(study.id, db=db, output_dir=str(pdf_dir))
        assert os.path.exists(pdf_file)
        with open(pdf_file, "rb") as pf:
            raw_pdf = pf.read()
        assert raw_pdf.startswith(b"%PDF-") and len(raw_pdf) > 2500

        db.refresh(study)
        dossier_html = build_prisma_dossier_html(
            study_result=study.synthesis_result,
            client_name=tenant.name,
            study_id=study.id,
        )
        assert "Anexo H" in dossier_html
        assert "Curadoria Humana Verificada" in dossier_html
        assert "Krippendorff" in dossier_html

        md_text = render_markdown(study.synthesis_result)
        assert "Anexo H" in md_text

        cons_data = ConsultingDossierEngine(db).build_all_dossiers(tenant)
        assert cons_data["human_review_status"] == "curated_verified"
        assert cons_data["annex_h"]["gates_table"]

        # 4. Etiqueta Red Team visível em Meu Negócio + Estudo `stale` -> Estudo Delta
        sugs = list_prisma_suggestions(db, tenant.id, status_filter="pending")
        assert len(sugs) >= 3
        assert all("red_team_status" in s for s in sugs)

        acc = decide_prisma_suggestion(db, tenant=tenant, suggestion_id=sugs[0]["id"], action="accept")
        db.refresh(briefing)
        applied_field = acc["field"]
        assert "red_team_status" in briefing.raw_data["business_profile_meta"][applied_field]

        # Altera mecanismo único em Meu Negócio -> marca estudo como `stale` com `stale_changed_fields`
        update_business_profile(
            BusinessProfileSchema(
                brand_name=tenant.name,
                niche=tenant.niche,
                unique_mechanism="Protocolo Triplo Barreira + Laser Picosegundos",
                field_sources={"unique_mechanism": "declared"},
            ),
            current_user=user,
            db=db,
        )
        mem_status = get_tenant_prisma_memory_status(db, tenant)
        assert mem_status["stale"] is True
        assert "unique_mechanism" in mem_status["stale_changed_fields"]

        # Dispara Estudo Delta e executa reconciliação rápida reaproveitando base do estudo pai
        delta_launch = launch_delta_study_endpoint(
            DeltaStudyPayload(run_inline=False, enqueue_worker=False), current_user=user, db=db
        )
        delta_id = delta_launch["study_id"]
        created_study_ids.append(delta_id)
        assert delta_launch["parent_study_id"] == study.id
        assert "unique_mechanism" in delta_launch["delta_changed_fields"]

        pipe_delta = PrismaPipeline(db)
        pipe_delta.lake = PrismaDataLake(lake_dir=lake_dir)
        pipe_delta.vector_store = PrismaVectorStore(chroma_dir=vec_dir)
        pipe_delta._custom_collectors = collectors
        pipe_delta.openai_key = ""
        pipe_delta.client = None
        pipe_delta.run(delta_id)

        mem_after_delta = get_tenant_prisma_memory_status(db, tenant)
        assert mem_after_delta["study_id"] == delta_id
        assert mem_after_delta["stale"] is False

        # 5. Loop de Recalibração do Estúdio (`update_claim_hook_swipe` -> slots + DNA overrides + PrismaSuggestion)
        plan = StudioPlan(
            tenant_id=tenant.id,
            horizon="1m",
            title="Plano Mensal Dermatologia S7",
            primary_objective="gerar_conversas",
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 31),
            status="active",
        )
        db.add(plan)
        db.flush()
        slot1 = StudioPlanItem(
            tenant_id=tenant.id,
            plan_id=plan.id,
            scheduled_date=date(2026, 12, 10),
            slot_order=1,
            format="reels",
            role_family="brand",
            content_tier="hero",
            title="Pauta inicial antes da recalibração",
            status="planned",
        )
        db.add(slot1)
        db.commit()

        recal_sugs = generate_recalibration_suggestions(
            plan=plan,
            goals_evaluated=[],
            uncovered_ceps=[],
            learnings={},
            db=db,
        )
        claim_recal = next((r for r in recal_sugs if r["id"] == "recal-claim-hook-swipe"), None)
        assert claim_recal is not None
        act = claim_recal["apply_action"]

        applied_recal = apply_confirmed_recalibration(
            db,
            plan=plan,
            user=user,
            suggestion_id=claim_recal["id"],
            action_type=act["action_type"],
            target_claim_id=act["target_claim_id"],
            target_swipe_label=act["target_swipe_label"],
            recommended_hook=act["recommended_hook"],
            max_slots=2,
        )
        assert applied_recal["changes_made"] == 1
        db.refresh(slot1)
        db.refresh(briefing)
        assert slot1.claim_ids == [act["target_claim_id"]]
        assert act["target_claim_id"] in briefing.raw_data["studio_dna_overrides"]["preferred_claim_ids"]

        plan_html = build_plan_report_html(
            plan=plan,
            client_name=tenant.name,
            items=[slot1],
            annex_h=study.synthesis_result.get("annex_h"),
            claims=study.synthesis_result.get("claims"),
        )
        assert "Anexo H" in plan_html

    finally:
        db.rollback()
        shutil.rmtree(lake_dir, ignore_errors=True)
        shutil.rmtree(vec_dir, ignore_errors=True)
        shutil.rmtree(pdf_dir, ignore_errors=True)
        for sid in created_study_ids:
            db.query(PrismaModelRegistry).filter(PrismaModelRegistry.version == f"s6.1.{sid}").delete(synchronize_session=False)
        if tenant and tenant.id:
            tid = tenant.id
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
