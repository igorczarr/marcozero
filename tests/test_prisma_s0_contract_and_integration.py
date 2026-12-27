"""
MARCO ZERO — Suíte de Testes de Contrato, Proveniência e Integração do Sprint S0 (PRISMA v3).

Valida todos os critérios de aceite do S0:
1. B1: `plan_engine.build_continuity_panel` enxerga estudos `status == "complete"` via `synthesis_result`.
2. B2: Ponto único de leitura (`dossier_store`) + guarda estática impedindo queries diretas de "último estudo" nos consumidores.
3. Snapshot de Contrato v1 <-> v2 (`project_to_v1`, `editorial_blueprint` e `map_engine`).
4. B7: Proveniência em `Meu Negócio` (`declared` vs `default`); placeholders nunca vazam como fatos para DNA ou PRISMA.
5. B10: `prisma_readiness` (`none` | `light` | `deep`, `stale`, `missing`) e marcação explícita `[sem evidência: ...]` sem frases inventadas.
6. Telemetria por fonte (`prisma_collector_runs` + `get_collector_health_panel`).
7. Guarda da Landing Page & Swipe File (`SWIPE_VERIFIED_FLOOR <= indexed_vector_sources` e zero menções a `520+`).
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Generator

import pytest
from sqlalchemy.orm import Session

from database.connection import SessionLocal, engine
from database.marco_zero_models import PrismaCollectorRun, PrismaEvidence
from database.models import Base, ClientBriefing, PersonaStudy, StrategicMap, Tenant, TrackedProfile, User
from modules.central.map_engine import get_or_create_strategic_map
from modules.central.plan_engine import build_continuity_panel
from modules.library.manifest import get_verified_swipe_counts
from modules.prisma_engine.dossier_store import (
    project_to_v1,
)
from modules.prisma_engine.pipeline import PrismaPipeline
from modules.prisma_engine.queue_manager import get_collector_health_panel
from modules.studio.editorial_blueprint import extract_study_dna_and_gate
from routers.business_memory import (
    BusinessProfileSchema,
    _merge_study_values,
    get_business_profile,
    update_business_profile,
)

ROOT_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _enable_prisma_for_s0_legacy_suite(monkeypatch):
    monkeypatch.setenv("PRISMA_ENABLED", "true")


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    Base.metadata.create_all(bind=engine, tables=[PrismaEvidence.__table__, PrismaCollectorRun.__table__])
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def ephemeral_tenant(db_session: Session):
    tag = uuid.uuid4().hex[:8]
    user = User(
        email=f"s0_test_{tag}@marcozero.test",
        hashed_password="hashed_password",
        role="client",
        name=f"Cliente S0 {tag}",
        is_active=True,
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Clínica Horizonte {tag}",
        social_handle=f"@horizonte_{tag}",
        niche="Odontologia Estética",
    )
    db_session.add(tenant)
    db_session.commit()
    db_session.refresh(tenant)

    yield user, tenant

    # Limpeza determinística
    db_session.query(PrismaCollectorRun).filter(PrismaCollectorRun.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(PrismaEvidence).filter(PrismaEvidence.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(StrategicMap).filter(StrategicMap.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(TrackedProfile).filter(TrackedProfile.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(PersonaStudy).filter(PersonaStudy.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).delete(synchronize_session=False)
    db_session.query(Tenant).filter(Tenant.id == tenant.id).delete(synchronize_session=False)
    db_session.query(User).filter(User.id == user.id).delete(synchronize_session=False)
    db_session.commit()


def _sample_v1_synthesis() -> dict:
    return {
        "version": "PRISMA-1.0",
        "briefing_summary": {
            "study_name": "Clínica Horizonte",
            "owner_name": "Dra. Helena",
            "business_type": "Odontologia Estética",
            "price_range": "R$ 8.000 a R$ 25.000",
            "depth": "profundo",
        },
        "stats": {
            "total_evidences": 22,
            "territories_covered": 3,
            "platforms_analyzed": ["google_autocomplete", "reclame_aqui", "youtube"],
            "high_confidence_count": 14,
        },
        "fase_p": {
            "commercial_bottleneck": "Pacientes comparam lentes de resina baratas com reabilitação em porcelana artesanal.",
        },
        "fase_r": {
            "evidence_codes": [f"E{i:03d}" for i in range(1, 23)],
            "sample_highlights": [
                {
                    "code": "E001",
                    "platform": "youtube",
                    "territory": "voz_consumidor",
                    "excerpt": "Tenho pavor daquele sorriso artificial branco demais que parece chiclete.",
                    "confidence": "alta",
                }
            ],
        },
        "fase_i": {
            "segments": [
                {
                    "segment_name": "Executivo Discreto",
                    "job_functional": "Rejuvenescer o sorriso mantendo naturalidade",
                    "job_emotional": "Sorrir em reuniões sem vergonha e sem parecer artificial",
                    "anxieties": "Medo de desgaste dentário irreversível e resultado artificial",
                    "habit_inertia": "Adiar o tratamento achando que toda lente estraga o dente natural",
                }
            ],
            "odi_outcomes": [
                {"outcome": "Prever exatamente como o sorriso ficará antes de tocar no dente natural"}
            ],
        },
        "fase_s": {
            "positioning_options": [
                {
                    "name": "Odontologia Biomimética de Mínima Intervenção",
                    "thesis": "Naturalidade anatômica testada em mock-up 3D reversível antes de qualquer desgaste.",
                    "right_to_win": "Protocolo Mock-Up Reversível 3D",
                }
            ],
            "errc_matrix": {
                "eliminar": ["Sorriso padronizado branco artificial de linha de montagem"],
                "reduzir": ["Jargão técnico clínico intimidador"],
                "elevar": ["Previsibilidade visual antes do procedimento"],
                "criar": ["Simulação presencial reversível em 40 minutos"],
            },
            "category_entry_points": [
                {"cep": "Quando vê foto recente e esconde o sorriso", "trigger": "Vergonha em eventos", "mental_availability": "Naturalidade 3D"}
            ],
        },
        "fase_m": {
            "verbal_system": {
                "value_proposition": "Reabilitação estética biomimética com teste reversível antes de iniciar.",
                "elevator_pitch_30s": "Devolvemos a harmonia natural do seu sorriso sem desgastes desnecessários.",
                "voice_tone": "Clínico sereno, preciso, acolhedor e anti-sensacionalista",
            },
            "editorial_territories": [
                {"name": "Naturalidade vs Artificialidade", "hook": "Por que dentes iguais parecem falsos", "angle": "Biomimética"},
                {"name": "Segurança & Preservação", "hook": "O mito do desgaste obrigatório", "angle": "Educação"},
                {"name": "Bastidores do Mock-Up 3D", "hook": "Testando o sorriso antes de começar", "angle": "Prova"},
                {"name": "Critério de Escolha Clínica", "hook": "O que perguntar na primeira avaliação", "angle": "Conversão"},
            ],
            "schwartz_arguments": {
                "problem_aware": {
                    "stage": "Consciente do Problema",
                    "headline": "Sorriso desgastado não precisa virar sorriso artificial.",
                    "core_argument": "A biomimética preserva estrutura dental real.",
                }
            },
        },
        "fase_a": {"ninety_day_plan": []},
    }


def test_b1_plan_engine_reads_completed_prisma_study(db_session: Session, ephemeral_tenant):
    """Corrige B1: estudos `status='complete'` e `synthesis_result` aparecem em `build_continuity_panel`."""
    _user, tenant = ephemeral_tenant
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="PRISMA · Clínica Horizonte",
        platforms_config={"method": "PRISMA", "depth": "profundo"},
        status="complete",
        synthesis_result=_sample_v1_synthesis(),
        completed_at=datetime.now(timezone.utc),
    )
    db_session.add(study)
    db_session.commit()

    panel = build_continuity_panel(db_session, tenant)
    ps = panel["prisma_study"]
    assert ps is not None
    assert ps["id"] == study.id
    assert ps["has_persona"] is True
    assert ps["has_competitors"] is True
    assert ps["has_positioning"] is True
    assert ps["has_editorial"] is True
    assert "Biomimética" in ps["active_positioning"]


def test_b2_no_direct_persona_study_queries_in_migrated_consumers():
    """Garante que os consumidores migrados em S0 usam `dossier_store` em vez de `db.query(PersonaStudy)`."""
    migrated_files = [
        ROOT_DIR / "modules" / "central" / "map_engine.py",
        ROOT_DIR / "modules" / "central" / "plan_engine.py",
        ROOT_DIR / "modules" / "studio" / "editorial_blueprint.py",
        ROOT_DIR / "modules" / "consultoria" / "dossier_engine.py",
        ROOT_DIR / "modules" / "scale" / "partner_hub.py",
        ROOT_DIR / "modules" / "triangulation" / "engine.py",
    ]
    for path in migrated_files:
        text = path.read_text(encoding="utf-8")
        assert "query(PersonaStudy" not in text, f"{path.name} ainda faz query direta em PersonaStudy!"


def test_contract_v1_snapshot_and_v2_projection(db_session: Session, ephemeral_tenant):
    """Valida contrato v1 em `editorial_blueprint` e `map_engine`, além da projeção `v2 -> v1`."""
    user, tenant = ephemeral_tenant
    briefing = ClientBriefing(
        tenant_id=tenant.id,
        project_name=tenant.name,
        niche=tenant.niche,
        raw_data={"project_name": tenant.name, "niche": tenant.niche, "study_form_submitted": True},
    )
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="Clínica Horizonte",
        platforms_config={"method": "PRISMA", "depth": "profundo"},
        status="complete",
        synthesis_result=_sample_v1_synthesis(),
        completed_at=datetime.now(timezone.utc),
    )
    db_session.add_all([briefing, study])
    db_session.commit()

    gate_dna = extract_study_dna_and_gate(db_session, tenant, user)
    assert gate_dna["prisma_ready"] is True
    assert gate_dna["prisma_readiness"]["level"] == "deep"
    assert gate_dna["prisma_readiness"]["stale"] is False
    dna = gate_dna["dna"]
    assert "pavor daquele sorriso artificial" in dna["persona_quote"]
    assert "desgaste dentário" in dna["persona_pain"]
    assert "Mock-Up Reversível 3D" in dna["unique_mechanism"]

    smap = get_or_create_strategic_map(db_session, tenant, force_refresh=True)
    assert smap is not None
    assert len(smap.pillars_data or {}) == 5

    # Testa projeção pura v2 -> v1
    v2_only = {
        "schema_version": 2,
        "persona": {
            "subpersonas": [{"segment_name": "Sub-A", "anxieties": "Dor real v2"}],
            "odi_outcomes": [{"outcome": "Resultado v2"}],
            "voice_bank": ["Frase literal do cliente v2"],
        },
        "market": {
            "commercial_bottleneck": "Gargalo v2",
            "errc": {"eliminar": ["Prática obsoleta v2"]},
            "category_entry_points": [{"cep": "Gatilho v2"}],
        },
        "brand_system": {
            "positioning_options": [{"name": "Tese v2", "thesis": "Explicação v2", "right_to_win": "Mecanismo v2"}],
            "verbal_system": {"value_proposition": "Oferta v2"},
        },
        "copy_profile": {
            "editorial_territories": [{"name": "Pilar v2", "hook": "Gancho v2", "angle": "Ângulo v2"}]
        },
    }
    projected = project_to_v1(v2_only)
    assert projected["fase_i"]["segments"][0]["anxieties"] == "Dor real v2"
    assert projected["fase_p"]["commercial_bottleneck"] == "Gargalo v2"
    assert projected["fase_s"]["positioning_options"][0]["right_to_win"] == "Mecanismo v2"
    assert projected["fase_r"]["sample_highlights"][0]["excerpt"] == "Frase literal do cliente v2"


def test_b7_meu_negocio_provenance_blocks_default_leakage(db_session: Session, ephemeral_tenant):
    """Garante que campos não preenchidos ou iguais ao template padrão ficam `default` e não vazam para o DNA."""
    user, tenant = ephemeral_tenant

    # 1. Perfil inicial sem declarações do cliente
    prof = get_business_profile(current_user=user, db=db_session)
    meta = prof["business_profile_meta"]
    assert prof["monthly_revenue_tier"] == ""
    assert meta["monthly_revenue_tier"]["source"] == "default"
    assert prof["brand_archetype"] == ""
    assert meta["brand_archetype"]["source"] == "default"
    assert prof["core_pain"] == ""
    assert meta["core_pain"]["source"] == "default"

    # 2. Submete valores idênticos ao INITIAL_PROFILE do frontend + 1 campo autoral real
    update_business_profile(
        payload=BusinessProfileSchema(
            brand_name=tenant.name,
            niche=tenant.niche,
            monthly_revenue_tier="R$ 50.000 a R$ 100.000",  # stock default conhecido!
            brand_archetype="Especialista e Consultivo",    # stock default conhecido!
            core_pain="Dependência excessiva de indicações boca-a-boca e perda de tempo com reuniões desqualificadas.",  # stock!
            unique_mechanism="Protocolo Autoral Auditado S0",  # REAL declarado!
        ),
        current_user=user,
        db=db_session,
    )

    prof_after = get_business_profile(current_user=user, db=db_session)
    meta_after = prof_after["business_profile_meta"]
    assert meta_after["monthly_revenue_tier"]["source"] == "default"
    assert prof_after["monthly_revenue_tier"] == ""
    assert meta_after["core_pain"]["source"] == "default"
    assert prof_after["core_pain"] == ""
    assert meta_after["unique_mechanism"]["source"] == "declared"
    assert prof_after["unique_mechanism"] == "Protocolo Autoral Auditado S0"

    # 3. Confirma que `core_pain` default NÃO vazou para `tenant.maior_medo`, Briefing PRISMA ou DNA do Estúdio
    db_session.refresh(tenant)
    assert tenant.maior_medo is None

    briefing = db_session.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    merged_values = _merge_study_values(tenant, briefing.raw_data or {})
    assert "Dependência excessiva de indicações" not in (merged_values.get("core_pains") or "")

    gate_dna = extract_study_dna_and_gate(db_session, tenant, user)
    assert gate_dna["dna"]["unique_mechanism"] == "Protocolo Autoral Auditado S0"
    assert gate_dna["dna_provenance"]["unique_mechanism"]["source"] == "declared"
    assert gate_dna["dna"]["persona_pain"].startswith("[sem evidência:")
    assert gate_dna["dna_provenance"]["persona_pain"]["source"] == "unverified"


def test_b10_dna_marks_missing_evidence_and_detects_stale_study(db_session: Session, ephemeral_tenant):
    """Valida que campos sem evidência recebem `[sem evidência: ...]` (nunca frase inventada) e detecta estudo `stale`."""
    user, tenant = ephemeral_tenant
    past_time = datetime.now(timezone.utc) - timedelta(hours=2)

    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name=tenant.name,
        platforms_config={"method": "PRISMA", "depth": "essencial"},
        status="complete",
        completed_at=past_time,
        synthesis_result={
            "briefing_summary": {"study_name": tenant.name, "business_type": tenant.niche},
            "stats": {"total_evidences": 4},
            "fase_p": {"commercial_bottleneck": "Gargalo específico comprovado"},
            "fase_r": {"sample_highlights": []},  # Sem citação!
            "fase_i": {"segments": [], "odi_outcomes": []},  # Sem dor/desejo!
            "fase_s": {"positioning_options": []},
            "fase_m": {},
        },
    )
    briefing = ClientBriefing(
        tenant_id=tenant.id,
        project_name=tenant.name,
        niche=tenant.niche,
        raw_data={
            "project_name": tenant.name,
            "niche": tenant.niche,
            "offer_description": "Reabilitação Oral Guiada",
            "business_profile_updated_at": datetime.now(timezone.utc).isoformat(),  # Mais recente que completed_at!
        },
    )
    db_session.add_all([study, briefing])
    db_session.commit()

    gate_dna = extract_study_dna_and_gate(db_session, tenant, user)
    readiness = gate_dna["prisma_readiness"]
    dna = gate_dna["dna"]

    assert gate_dna["prisma_ready"] is True
    assert readiness["level"] == "light"
    assert readiness["stale"] is True
    assert "persona_quote" in readiness["missing"]
    assert "persona_pain" in readiness["missing"]
    assert dna["persona_quote"].startswith("[sem evidência:")
    assert "Já tentei de tudo" not in dna["persona_quote"]
    assert dna["market_bottleneck"] == "Gargalo específico comprovado"


def test_collector_runs_telemetry_persisted_and_aggregated(db_session: Session, ephemeral_tenant):
    """Valida que `PrismaPipeline._run_phase_r` grava `PrismaCollectorRun` por fonte e agrega no painel."""
    _user, tenant = ephemeral_tenant
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="Contabilidade Consultiva",
        audience_keywords=["contabilidade consultiva"],
        platforms_config={"method": "PRISMA", "depth": "essencial"},
        status="queued",
    )
    db_session.add(study)
    db_session.commit()
    db_session.refresh(study)

    pipe = PrismaPipeline(db_session)
    pipe.client = None
    # Mock determinístico dos extratores para testar ok + error + skipped sem rede externa
    pipe.autocomplete.extract = lambda kw: {
        "questions": [f"como contratar {kw}", f"quanto custa {kw}"],
    }

    def _fail_ra(*_args, **_kwargs):
        raise RuntimeError("Timeout simulado no Reclame Aqui")

    pipe.ra_extractor.extract = _fail_ra
    pipe.yt_extractor.youtube = None  # Força status='skipped'

    pipe.run(study.id)
    db_session.refresh(study)
    assert study.status == "complete"

    panel = get_collector_health_panel(db_session, tenant_id=tenant.id, study_id=study.id)
    by_src = {s["source"]: s for s in panel["sources"]}
    assert by_src["google_autocomplete"]["last_status"] == "ok"
    assert by_src["google_autocomplete"]["total_items"] >= 2
    assert by_src["reclame_aqui"]["last_status"] == "error"
    assert "Timeout simulado" in (by_src["reclame_aqui"]["last_error"] or "")
    assert by_src["youtube"]["last_status"] == "skipped"


def test_landing_swipe_count_never_exceeds_indexed_sources():
    """Guarda permanente: impede que a Landing Page prometa mais modelos do que o índice vetorial possui."""
    counts = get_verified_swipe_counts(db=None)
    indexed = counts["indexed_vector_sources"]
    assert indexed >= 200, f"Índice vetorial inesperado: {indexed}"

    manifest_ts = (ROOT_DIR / "frontend" / "lib" / "swipe-manifest.ts").read_text(encoding="utf-8")
    m = re.search(r"SWIPE_VERIFIED_FLOOR\s*=\s*(\d+)", manifest_ts)
    assert m is not None, "SWIPE_VERIFIED_FLOOR não encontrado em swipe-manifest.ts"
    advertised_floor = int(m.group(1))
    assert advertised_floor <= indexed, (
        f"Promessa na Landing ({advertised_floor}+) excede fontes indexadas no ChromaDB ({indexed})!"
    )

    ui_files = [
        ROOT_DIR / "frontend" / "app" / "page.tsx",
        ROOT_DIR / "frontend" / "components" / "landing" / "XRayDemoCard.tsx",
        ROOT_DIR / "frontend" / "components" / "dashboard" / "TopBar.tsx",
    ]
    for path in ui_files:
        content = path.read_text(encoding="utf-8")
        assert "520" not in content, f"{path.name} ainda contém referência inflada '520'!"
        assert "SWIPE_VERIFIED_FLOOR" in content, f"{path.name} deve importar SWIPE_VERIFIED_FLOOR!"
