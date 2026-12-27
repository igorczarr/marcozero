"""Suite real em PostgreSQL/Neon (Etapas 1-2): 8 testes de RLS + 7 invariantes fisicos da fase19."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import uuid

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError, ProgrammingError
from sqlalchemy.pool import QueuePool

import database.models  # noqa: F401 - garante ordem canonica antes de database.marco_zero_models

pytestmark = pytest.mark.skipif(
    os.getenv("PRISMA_RUN_PG_INTEGRATION") != "1",
    reason="Requires real PostgreSQL/Neon with PRISMA_RUN_PG_INTEGRATION=1",
)

_FASE19_PATH = Path(__file__).resolve().parents[1] / "alembic" / "versions" / "fase19_research_core_evidence_layer.py"


def _load_fase19_module():
    spec = importlib.util.spec_from_file_location("fase19_mod", _FASE19_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _get_pg_url() -> str:
    load_dotenv()
    url = os.getenv("DATABASE_URL", "").strip()
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


@pytest.fixture(scope="module")
def pg_ctx():
    """Provisiona 2 tenants/3 projetos sinteticos no Neon e remove tudo ao final."""
    url = _get_pg_url()
    assert url.startswith("postgresql+psycopg2://"), "DATABASE_URL PostgreSQL obrigatoria"
    engine = create_engine(url, pool_pre_ping=True)
    tag = uuid.uuid4().hex[:8]
    created: dict[str, int] = {}

    with engine.begin() as conn:
        ua = conn.execute(text("INSERT INTO users (email, hashed_password, role, name) VALUES (:e, 'x', 'admin', 'UA') RETURNING id"), {"e": f"__rc_rls_ua_{tag}@test.local"}).scalar_one()
        ub = conn.execute(text("INSERT INTO users (email, hashed_password, role, name) VALUES (:e, 'x', 'admin', 'UB') RETURNING id"), {"e": f"__rc_rls_ub_{tag}@test.local"}).scalar_one()
        ta = conn.execute(text("INSERT INTO tenants (owner_id, name, social_handle) VALUES (:o, :n, :h) RETURNING id"), {"o": ua, "n": f"__rc_rls_test_A_{tag}", "h": f"@rc_a_{tag}"}).scalar_one()
        tb = conn.execute(text("INSERT INTO tenants (owner_id, name, social_handle) VALUES (:o, :n, :h) RETURNING id"), {"o": ub, "n": f"__rc_rls_test_B_{tag}", "h": f"@rc_b_{tag}"}).scalar_one()

        conn.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(ta)})
        pa1 = conn.execute(text("INSERT INTO rc_projects (tenant_id, slug, name) VALUES (:t, :s, 'Proj A1') RETURNING id"), {"t": ta, "s": f"pa1-{tag}"}).scalar_one()
        pa2 = conn.execute(text("INSERT INTO rc_projects (tenant_id, slug, name) VALUES (:t, :s, 'Proj A2') RETURNING id"), {"t": ta, "s": f"pa2-{tag}"}).scalar_one()
        conn.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(tb)})
        pb1 = conn.execute(text("INSERT INTO rc_projects (tenant_id, slug, name) VALUES (:t, :s, 'Proj B1') RETURNING id"), {"t": tb, "s": f"pb1-{tag}"}).scalar_one()

        sa1 = conn.execute(text("INSERT INTO persona_studies (tenant_id, project_id, study_name, platforms_config) VALUES (:t, :p, 'SA1', '{}'::json) RETURNING id"), {"t": ta, "p": pa1}).scalar_one()
        sa2 = conn.execute(text("INSERT INTO persona_studies (tenant_id, project_id, study_name, platforms_config) VALUES (:t, :p, 'SA2', '{}'::json) RETURNING id"), {"t": ta, "p": pa2}).scalar_one()
        sb1 = conn.execute(text("INSERT INTO persona_studies (tenant_id, project_id, study_name, platforms_config) VALUES (:t, :p, 'SB1', '{}'::json) RETURNING id"), {"t": tb, "p": pb1}).scalar_one()

        for key, tid, pid in (("iga1", ta, pa1), ("iga2", ta, pa2), ("igb1", tb, pb1)):
            conn.execute(text("SELECT set_config('app.tenant_id', :t, true), set_config('app.project_id', :p, true)"), {"t": str(tid), "p": str(pid)})
            created[key] = conn.execute(
                text("INSERT INTO rc_independence_groups (tenant_id, project_id, group_key, entity_label, platform) VALUES (:t, :p, :k, :k, 'interview') RETURNING id"),
                {"t": tid, "p": pid, "k": f"{key}-{tag}"},
            ).scalar_one()

        created.update({"ua": ua, "ub": ub, "ta": ta, "tb": tb, "pa1": pa1, "pa2": pa2, "pb1": pb1, "sa1": sa1, "sa2": sa2, "sb1": sb1, "tag": tag})

    try:
        yield {"engine": engine, "url": url, **created}
    finally:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM persona_studies WHERE id IN (:sa1, :sa2, :sb1)"), {"sa1": created["sa1"], "sa2": created["sa2"], "sb1": created["sb1"]})
            conn.execute(text("DELETE FROM tenants WHERE id IN (:ta, :tb)"), {"ta": created["ta"], "tb": created["tb"]})
            conn.execute(text("DELETE FROM users WHERE id IN (:ua, :ub)"), {"ua": created["ua"], "ub": created["ub"]})
        engine.dispose()


def _set_app_ctx(conn, tenant_id: int | None, project_id: int | None) -> None:
    conn.execute(text("SET LOCAL ROLE prisma_app_rw"))
    conn.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": "" if tenant_id is None else str(tenant_id)})
    conn.execute(text("SELECT set_config('app.project_id', :p, true)"), {"p": "" if project_id is None else str(project_id)})


def _seed_source_snapshot_unit(conn, *, tid: int, pid: int, sid: int, igid: int, code: str, origin: str = "primary_research", perm: str = "approved_internal") -> tuple[int, int, int]:
    _set_app_ctx(conn, tid, pid)
    src_id = conn.execute(
        text("INSERT INTO rc_sources (tenant_id, project_id, study_id, independence_group_id, origin_class, medium, platform, source_title, legal_basis, permission_status, license_terms) VALUES (:t, :p, :s, :ig, :orig, 'interview_transcript', 'interview', :title, 'legitimate_interest', :perm, 'internal') RETURNING id"),
        {"t": tid, "p": pid, "s": sid, "ig": igid, "orig": origin, "title": f"Src {code}", "perm": perm},
    ).scalar_one()
    snap_id = conn.execute(
        text("INSERT INTO rc_source_snapshots (tenant_id, project_id, source_id, content_sha256, mime_type, extractor_engine, raw_char_count) VALUES (:t, :p, :src, :sha, 'text/markdown', 'markdown_direct', 200) RETURNING id"),
        {"t": tid, "p": pid, "src": src_id, "sha": (code * 16).ljust(64, "0")[:64]},
    ).scalar_one()
    eu_id = conn.execute(
        text("INSERT INTO rc_evidence_units (tenant_id, project_id, study_id, source_id, snapshot_id, independence_group_id, unit_code, excerpt_anonymized, content_hash) VALUES (:t, :p, :s, :src, :snap, :ig, :code, 'Trecho anonimizado valido de entrevista B2B.', :ch) RETURNING id"),
        {"t": tid, "p": pid, "s": sid, "src": src_id, "snap": snap_id, "ig": igid, "code": code, "ch": f"h-{code}"},
    ).scalar_one()
    conn.execute(text("RESET ROLE"))
    return src_id, snap_id, eu_id


def test_rls_01_tenant_a_cannot_read_tenant_b(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            with conn.begin_nested():
                _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
                rows = conn.execute(text("SELECT id FROM rc_independence_groups WHERE id = :id"), {"id": pg_ctx["igb1"]}).fetchall()
                assert rows == []
            conn.rollback()


def test_rls_02_project_a1_cannot_read_project_a2_same_tenant(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            rows = conn.execute(text("SELECT id FROM rc_independence_groups WHERE id = :id"), {"id": pg_ctx["iga2"]}).fetchall()
            assert rows == []
            conn.rollback()


def test_rls_03_insert_mismatched_tenant_raises_42501(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            with pytest.raises(ProgrammingError) as exc:
                with conn.begin_nested():
                    conn.execute(
                        text("INSERT INTO rc_independence_groups (tenant_id, project_id, group_key, entity_label, platform) VALUES (:t, :p, 'bad_t', 'Bad', 'web')"),
                        {"t": pg_ctx["tb"], "p": pg_ctx["pa1"]},
                    )
            assert getattr(exc.value.orig, "pgcode", None) == "42501"
            conn.rollback()


def test_rls_04_insert_mismatched_project_raises_42501(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            with pytest.raises(ProgrammingError) as exc:
                with conn.begin_nested():
                    conn.execute(
                        text("INSERT INTO rc_independence_groups (tenant_id, project_id, group_key, entity_label, platform) VALUES (:t, :p, 'bad_p', 'Bad', 'web')"),
                        {"t": pg_ctx["ta"], "p": pg_ctx["pa2"]},
                    )
            assert getattr(exc.value.orig, "pgcode", None) == "42501"
            conn.rollback()


def test_rls_05_missing_guc_is_default_deny(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _set_app_ctx(conn, pg_ctx["ta"], None)
            assert conn.execute(text("SELECT id FROM rc_independence_groups")).fetchall() == []
            _set_app_ctx(conn, None, pg_ctx["pa1"])
            assert conn.execute(text("SELECT id FROM rc_independence_groups")).fetchall() == []
            conn.rollback()


def test_rls_06_commit_and_rollback_clear_transaction_local_guc(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            assert len(conn.execute(text("SELECT id FROM rc_independence_groups")).fetchall()) == 1
        # Apos COMMIT, nova transacao sem set_config deve negar tudo
        with conn.begin():
            conn.execute(text("SET LOCAL ROLE prisma_app_rw"))
            assert conn.execute(text("SELECT id FROM rc_independence_groups")).fetchall() == []
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            assert len(conn.execute(text("SELECT id FROM rc_independence_groups")).fetchall()) == 1
            conn.rollback()
        # Apos ROLLBACK, nova transacao tambem inicia limpa (default deny)
        with conn.begin():
            conn.execute(text("SET LOCAL ROLE prisma_app_rw"))
            assert conn.execute(text("SELECT id FROM rc_independence_groups")).fetchall() == []
            conn.rollback()


def test_rls_07_queue_pool_reuse_zero_guc_leak(pg_ctx):
    pooled = create_engine(pg_ctx["url"], poolclass=QueuePool, pool_size=1, max_overflow=0)
    try:
        with pooled.connect() as c1:
            with c1.begin():
                _set_app_ctx(c1, pg_ctx["ta"], pg_ctx["pa1"])
                assert [r[0] for r in c1.execute(text("SELECT id FROM rc_independence_groups")).fetchall()] == [pg_ctx["iga1"]]
        with pooled.connect() as c2:
            with c2.begin():
                c2.execute(text("SET LOCAL ROLE prisma_app_rw"))
                assert c2.execute(text("SELECT id FROM rc_independence_groups")).fetchall() == []
                _set_app_ctx(c2, pg_ctx["tb"], pg_ctx["pb1"])
                assert [r[0] for r in c2.execute(text("SELECT id FROM rc_independence_groups")).fetchall()] == [pg_ctx["igb1"]]
    finally:
        pooled.dispose()


def test_rls_08_security_invoker_view_respects_tenant_and_project(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _, _, eu_a = _seed_source_snapshot_unit(conn, tid=pg_ctx["ta"], pid=pg_ctx["pa1"], sid=pg_ctx["sa1"], igid=pg_ctx["iga1"], code="EUV1")
            _, _, eu_b = _seed_source_snapshot_unit(conn, tid=pg_ctx["tb"], pid=pg_ctx["pb1"], sid=pg_ctx["sb1"], igid=pg_ctx["igb1"], code="EUV2")

            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            ca = conn.execute(text("INSERT INTO rc_claims (tenant_id, project_id, study_id, claim_code, kind, statement, epistemic_level) VALUES (:t, :p, :s, 'C-V1', 'pain', 'Dor A', 'E1_observed') RETURNING id"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"]}).scalar_one()
            conn.execute(text("INSERT INTO rc_claim_evidence_units (tenant_id, project_id, study_id, claim_id, evidence_unit_id, role, is_primary) VALUES (:t, :p, :s, :c, :e, 'support', true)"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"], "c": ca, "e": eu_a})

            _set_app_ctx(conn, pg_ctx["tb"], pg_ctx["pb1"])
            cb = conn.execute(text("INSERT INTO rc_claims (tenant_id, project_id, study_id, claim_code, kind, statement, epistemic_level) VALUES (:t, :p, :s, 'C-V2', 'pain', 'Dor B', 'E1_observed') RETURNING id"), {"t": pg_ctx["tb"], "p": pg_ctx["pb1"], "s": pg_ctx["sb1"]}).scalar_one()
            conn.execute(text("INSERT INTO rc_claim_evidence_units (tenant_id, project_id, study_id, claim_id, evidence_unit_id, role, is_primary) VALUES (:t, :p, :s, :c, :e, 'support', true)"), {"t": pg_ctx["tb"], "p": pg_ctx["pb1"], "s": pg_ctx["sb1"], "c": cb, "e": eu_b})

            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            rows = conn.execute(text("SELECT claim_id, n_support_units, n_direct_sources FROM vw_rc_claim_metrics")).fetchall()
            assert [(r[0], r[1], r[2]) for r in rows] == [(ca, 1, 1)]
            conn.rollback()


def test_phys_09_composite_fk_blocks_cross_project_evidence_link(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            with pytest.raises(IntegrityError):
                with conn.begin_nested():
                    conn.execute(
                        text("INSERT INTO rc_sources (tenant_id, project_id, study_id, independence_group_id, origin_class, medium, platform, source_title, legal_basis, license_terms) VALUES (:t, :p, :s, :ig_other, 'primary_research', 'interview_transcript', 'interview', 'Cross', 'legitimate_interest', 'internal')"),
                        {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"], "ig_other": pg_ctx["iga2"]},
                    )
            conn.rollback()


def test_phys_10_deferrable_trigger_blocks_claim_without_support(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            with pytest.raises(Exception) as exc:
                with conn.begin_nested():
                    conn.execute(text("INSERT INTO rc_claims (tenant_id, project_id, study_id, claim_code, kind, statement, epistemic_level) VALUES (:t, :p, :s, 'C-NO-SUP', 'pain', 'Sem suporte', 'E1_observed')"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"]})
                    conn.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
            assert "PRISMA_INVARIANT_VIOLATION" in str(exc.value)
            conn.rollback()


def test_phys_11_deferrable_trigger_blocks_removing_last_support(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _, _, eu_a = _seed_source_snapshot_unit(conn, tid=pg_ctx["ta"], pid=pg_ctx["pa1"], sid=pg_ctx["sa1"], igid=pg_ctx["iga1"], code="EUG1")
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            c_id = conn.execute(text("INSERT INTO rc_claims (tenant_id, project_id, study_id, claim_code, kind, statement, epistemic_level) VALUES (:t, :p, :s, 'C-GD', 'pain', 'Guard', 'E1_observed') RETURNING id"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"]}).scalar_one()
            ceu_id = conn.execute(text("INSERT INTO rc_claim_evidence_units (tenant_id, project_id, study_id, claim_id, evidence_unit_id, role, is_primary) VALUES (:t, :p, :s, :c, :e, 'support', true) RETURNING id"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"], "c": c_id, "e": eu_a}).scalar_one()
            conn.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
            with pytest.raises(Exception) as exc:
                with conn.begin_nested():
                    conn.execute(text("UPDATE rc_claim_evidence_units SET role = 'counter', is_primary = false WHERE id = :id"), {"id": ceu_id})
                    conn.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
            assert "PRISMA_INVARIANT_VIOLATION" in str(exc.value)
            conn.rollback()


def test_phys_12_snapshot_append_only_and_coded_signals_immutable(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _, snap_id, eu_id = _seed_source_snapshot_unit(conn, tid=pg_ctx["ta"], pid=pg_ctx["pa1"], sid=pg_ctx["sa1"], igid=pg_ctx["iga1"], code="EUIM1")
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            run_id = conn.execute(text("INSERT INTO rc_coding_runs (tenant_id, project_id, study_id, coder_id, coder_kind, reliability_tier, taxonomy_version, input_hash) VALUES (:t, :p, :s, 'lex_1', 'lexical', 'machine_machine', 'v1', 'ih1') RETURNING id"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"]}).scalar_one()
            sig_id = conn.execute(text("INSERT INTO rc_coded_signals (tenant_id, project_id, study_id, coding_run_id, evidence_unit_id, voc_plane) VALUES (:t, :p, :s, :r, :e, 'dor') RETURNING id"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"], "r": run_id, "e": eu_id}).scalar_one()

            with pytest.raises(Exception) as exc_s:
                with conn.begin_nested():
                    conn.execute(text("UPDATE rc_source_snapshots SET content_sha256 = 'tampered' WHERE id = :id"), {"id": snap_id})
            assert "PRISMA_SNAPSHOT_APPEND_ONLY" in str(exc_s.value)

            conn.execute(text("UPDATE rc_source_snapshots SET erasure_status = 'erased', erased_at = now() WHERE id = :id"), {"id": snap_id})

            with pytest.raises(Exception) as exc_c:
                with conn.begin_nested():
                    conn.execute(text("UPDATE rc_coded_signals SET voc_plane = 'ganho' WHERE id = :id"), {"id": sig_id})
            assert "PRISMA_CODED_SIGNAL_IMMUTABLE" in str(exc_c.value)
            conn.rollback()


def test_phys_13_experiment_validated_requires_approved_primary_proof(pg_ctx):
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _, _, eu_pend = _seed_source_snapshot_unit(conn, tid=pg_ctx["ta"], pid=pg_ctx["pa1"], sid=pg_ctx["sa1"], igid=pg_ctx["iga1"], code="EUP1", origin="primary_research", perm="pending_review")
            _, _, eu_ok = _seed_source_snapshot_unit(conn, tid=pg_ctx["ta"], pid=pg_ctx["pa1"], sid=pg_ctx["sa1"], igid=pg_ctx["iga1"], code="EUP2", origin="primary_research", perm="approved_internal")
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            exp_id = conn.execute(text("INSERT INTO rc_experiments (tenant_id, project_id, study_id, experiment_code, design_type, analysis_unit, population_criteria, target_sample_n, sample_rationale, primary_metric_name, metric_unit, metric_denominator, observation_window_days, success_threshold_operator, success_threshold_value) VALUES (:t, :p, :s, 'EXP-1', 'pilot_test', 'empresa', 'PME 5-20', 5, 'piloto', 'margem', 'BRL', 'piloto', 30, '>=', 100.0) RETURNING id"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"]}).scalar_one()

            with pytest.raises(Exception) as exc:
                with conn.begin_nested():
                    conn.execute(text("INSERT INTO rc_experiment_results (tenant_id, project_id, study_id, experiment_id, observed_sample_n, metric_value, metric_unit, metric_denominator, outcome, proof_evidence_unit_id) VALUES (:t, :p, :s, :e, 5, 120.0, 'BRL', 'piloto', 'validated', :eu)"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"], "e": exp_id, "eu": eu_pend})
            assert "PRISMA_EXPERIMENT_PROOF_INVALID" in str(exc.value)

            conn.execute(text("INSERT INTO rc_experiment_results (tenant_id, project_id, study_id, experiment_id, observed_sample_n, metric_value, metric_unit, metric_denominator, outcome, proof_evidence_unit_id) VALUES (:t, :p, :s, :e, 5, 120.0, 'BRL', 'piloto', 'validated', :eu)"), {"t": pg_ctx["ta"], "p": pg_ctx["pa1"], "s": pg_ctx["sa1"], "e": exp_id, "eu": eu_ok})
            conn.rollback()


def test_phys_14_pgvector_1536_hnsw_and_model_check(pg_ctx):
    vec_literal = "[" + ",".join(["0.01"] * 1536) + "]"
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _, _, eu_id = _seed_source_snapshot_unit(conn, tid=pg_ctx["ta"], pid=pg_ctx["pa1"], sid=pg_ctx["sa1"], igid=pg_ctx["iga1"], code="EUVEC1")
            _set_app_ctx(conn, pg_ctx["ta"], pg_ctx["pa1"])
            with pytest.raises(IntegrityError):
                with conn.begin_nested():
                    conn.execute(text("UPDATE rc_evidence_units SET embedding = CAST(:v AS vector) WHERE id = :id"), {"v": vec_literal, "id": eu_id})
            conn.execute(text("UPDATE rc_evidence_units SET embedding = CAST(:v AS vector), embedding_model = 'text-embedding-3-small', embedding_generated_at = now() WHERE id = :id"), {"v": vec_literal, "id": eu_id})
            dist = conn.execute(text("SELECT embedding <=> CAST(:v AS vector) FROM rc_evidence_units WHERE id = :id"), {"v": vec_literal, "id": eu_id}).scalar_one()
            assert dist == pytest.approx(0.0, abs=1e-6)
            conn.rollback()


def test_phys_15_downgrade_guard_blocks_when_rc_data_exists(pg_ctx, monkeypatch):
    fase19 = _load_fase19_module()
    monkeypatch.delenv("PRISMA_ALLOW_EXPORTED_DOWNGRADE_SHA256", raising=False)
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            _seed_source_snapshot_unit(conn, tid=pg_ctx["ta"], pid=pg_ctx["pa1"], sid=pg_ctx["sa1"], igid=pg_ctx["iga1"], code="EUDG1")
            with pytest.raises(RuntimeError, match="PRISMA_DOWNGRADE_BLOCKED"):
                fase19.check_downgrade_allowed(conn)
            conn.rollback()


def test_stage3_pg_ingestion_vault_and_lgpd_revocation_under_rls(pg_ctx, tmp_path, monkeypatch):
    from sqlalchemy.orm import Session
    from modules.prisma_engine.rc_ingestion import (
        create_consent_record,
        ingest_primary_source,
        revoke_consent_and_erase,
        update_source_permission,
    )

    monkeypatch.setenv("PRISMA_VAULT_KEY", "pg-stage3-vault-key")
    transcript = (
        "Entrevistador: Como voce organiza os controles operacionais e financeiros hoje na empresa?\n"
        "Participante: Sou Joao Mendes, CPF 123.456.789-01, email joao@empresa.com.br, telefone (75) 99999-1111. "
        "Hoje controlamos tudo em planilhas e WhatsApp e ja tivemos problemas de suporte lento em ERP anterior."
    )
    with pg_ctx["engine"].connect() as conn:
        with conn.begin():
            db = Session(bind=conn)
            consent = create_consent_record(
                db,
                tenant_id=pg_ctx["ta"],
                project_id=pg_ctx["pa1"],
                consent_code=f"PG-TERM-{pg_ctx['tag']}",
                consent_version="v1.0",
                controller_name="VRTICE",
                processor_name="VRTICE",
                purpose_scope="Entrevista B2B Classe A",
                switch_role=True,
            )
            res = ingest_primary_source(
                db,
                tenant_id=pg_ctx["ta"],
                project_id=pg_ctx["pa1"],
                study_id=pg_ctx["sa1"],
                payload={
                    "medium": "interview_transcript",
                    "legal_basis": "consent",
                    "consent_record_id": consent.id,
                    "participant_pseudonym": "P-PG-01",
                    "extra_pii_identifiers": ["Joao Mendes"],
                    "raw_text": transcript,
                },
                idempotency_key=f"pg-idem-{pg_ctx['tag']}",
                actor_id="pg-tester",
                vault_root=tmp_path,
                switch_role=True,
            )
            assert res["permission_status"] == "pending_review"
            assert "123.456.789-01" not in res["anonymized_text"] and "Joao Mendes" not in res["anonymized_text"]

            upd = update_source_permission(
                db, tenant_id=pg_ctx["ta"], project_id=pg_ctx["pa1"], source_id=res["source_id"], new_status="approved_internal", actor_id="pg-tester", switch_role=True
            )
            assert upd["permission_status"] == "approved_internal"

            rev = revoke_consent_and_erase(
                db, tenant_id=pg_ctx["ta"], project_id=pg_ctx["pa1"], consent_record_id=consent.id, actor_id="pg-tester", vault_root=tmp_path, switch_role=True
            )
            assert rev["status"] == "revoked" and rev["sources_revoked"] == 1 and rev["snapshots_erased"] == 1
            conn.rollback()
