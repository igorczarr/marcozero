"""Fase 19: PRISMA Research Core Evidence Layer (rc_*, pgvector, FKs compostas, triggers e RLS estrito).

Revision ID: fase19_research_core_evidence_layer
Revises: fase18_prisma_evidence_graph
Create Date: 2026-12-18 15:12:00.000000
"""
from __future__ import annotations

import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "fase19_research_core_evidence_layer"
down_revision: Union[str, Sequence[str], None] = "fase18_prisma_evidence_graph"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_RC_TABLES_REVERSE = (
    "rc_projection_outbox", "rc_legacy_unbacked_claims", "rc_experiment_results",
    "rc_experiments", "rc_decision_claims", "rc_decisions", "rc_hypotheses",
    "rc_citation_reviews", "rc_counter_evidence", "rc_claim_evidence_units",
    "rc_claims", "rc_signal_adjudications", "rc_coded_signals",
    "rc_evidence_units", "rc_source_snapshots", "rc_sources",
    "rc_coding_runs", "rc_consent_records", "rc_independence_groups", "rc_projects",
)

_GUARDED_DATA_TABLES = (
    "rc_sources", "rc_evidence_units", "rc_signal_adjudications",
    "rc_claims", "rc_experiment_results",
)


def check_downgrade_allowed(connection) -> None:
    """Bloqueia downgrade destrutivo se houver dados exclusivos em rc_* sem SHA-256 exportado."""
    insp = sa.inspect(connection)
    existing = set(insp.get_table_names())
    total = 0
    for tbl in _GUARDED_DATA_TABLES:
        if tbl in existing:
            total += int(connection.execute(sa.text(f"SELECT COUNT(*) FROM {tbl}")).scalar() or 0)
    if total > 0 and not os.getenv("PRISMA_ALLOW_EXPORTED_DOWNGRADE_SHA256", "").strip():
        raise RuntimeError(
            f"PRISMA_DOWNGRADE_BLOCKED: {total} registro(s) em rc_*; "
            "exporte e informe PRISMA_ALLOW_EXPORTED_DOWNGRADE_SHA256 antes do downgrade."
        )


def _exec(sql: str) -> None:
    op.execute(sa.text(sql))


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    _exec("CREATE EXTENSION IF NOT EXISTS vector")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_projects (
      id         SERIAL PRIMARY KEY,
      tenant_id  INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
      slug       VARCHAR(120) NOT NULL,
      name       VARCHAR(220) NOT NULL,
      niche_slug VARCHAR(120) NULL,
      status     VARCHAR(24) NOT NULL DEFAULT 'active' CHECK (status IN ('active','paused','archived')),
      created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
      updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (tenant_id, slug),
      UNIQUE (id, tenant_id)
    )""")

    _exec("ALTER TABLE persona_studies ADD COLUMN IF NOT EXISTS project_id INTEGER NULL")
    _exec("""
    DO $$ BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_persona_studies_id_tenant_project') THEN
        ALTER TABLE persona_studies ADD CONSTRAINT uq_persona_studies_id_tenant_project UNIQUE (id, tenant_id, project_id);
      END IF;
      IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'fk_persona_studies_project_tenant') THEN
        ALTER TABLE persona_studies ADD CONSTRAINT fk_persona_studies_project_tenant
          FOREIGN KEY (project_id, tenant_id) REFERENCES rc_projects(id, tenant_id) ON DELETE RESTRICT;
      END IF;
    END $$""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_independence_groups (
      id           SERIAL PRIMARY KEY,
      tenant_id    INTEGER NOT NULL,
      project_id   INTEGER NOT NULL,
      group_key    VARCHAR(160) NOT NULL,
      entity_label VARCHAR(220) NOT NULL,
      platform     VARCHAR(40) NOT NULL,
      created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (project_id, group_key),
      UNIQUE (id, tenant_id, project_id),
      FOREIGN KEY (project_id, tenant_id) REFERENCES rc_projects(id, tenant_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_consent_records (
      id              SERIAL PRIMARY KEY,
      tenant_id       INTEGER NOT NULL,
      project_id      INTEGER NOT NULL,
      consent_code    VARCHAR(64) NOT NULL,
      consent_version VARCHAR(32) NOT NULL,
      controller_name VARCHAR(180) NOT NULL,
      processor_name  VARCHAR(180) NOT NULL,
      purpose_scope   TEXT NOT NULL,
      granted_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
      expires_at      TIMESTAMPTZ NULL,
      revoked_at      TIMESTAMPTZ NULL,
      status          VARCHAR(24) NOT NULL DEFAULT 'active' CHECK (status IN ('active','revoked','expired')),
      UNIQUE (id, tenant_id, project_id),
      UNIQUE (project_id, consent_code),
      FOREIGN KEY (project_id, tenant_id) REFERENCES rc_projects(id, tenant_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_coding_runs (
      id               SERIAL PRIMARY KEY,
      tenant_id        INTEGER NOT NULL,
      project_id       INTEGER NOT NULL,
      study_id         INTEGER NOT NULL,
      coder_id         VARCHAR(80) NOT NULL,
      coder_kind       VARCHAR(24) NOT NULL CHECK (coder_kind IN ('lexical','tfidf_loo','llm_a','llm_b','human')),
      reliability_tier VARCHAR(24) NOT NULL CHECK (reliability_tier IN ('machine_machine','human_machine','human_human')),
      model_version    VARCHAR(80) NULL,
      prompt_hash      VARCHAR(64) NULL,
      taxonomy_version VARCHAR(30) NOT NULL,
      config_json      JSONB NOT NULL DEFAULT '{}'::jsonb,
      input_hash       VARCHAR(64) NOT NULL,
      created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (id, tenant_id, project_id, study_id),
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_sources (
      id                    SERIAL PRIMARY KEY,
      tenant_id             INTEGER NOT NULL,
      project_id            INTEGER NOT NULL,
      study_id              INTEGER NOT NULL,
      independence_group_id INTEGER NOT NULL,
      origin_class          VARCHAR(32) NOT NULL CHECK (origin_class IN ('primary_research','internal_operational','secondary_institutional','public_web')),
      medium                VARCHAR(40) NOT NULL CHECK (medium IN ('interview_transcript','survey','crm_export','pdf_report','app_review','forum_post','web_page','experiment_log')),
      platform              VARCHAR(40) NOT NULL,
      source_url            TEXT NULL,
      source_title          VARCHAR(300) NOT NULL,
      legal_basis           VARCHAR(40) NOT NULL CHECK (legal_basis IN ('consent','legitimate_interest','contract_execution','legal_obligation','public_manifest_data','anonymized_statistical')),
      consent_record_id     INTEGER NULL,
      permission_status     VARCHAR(24) NOT NULL DEFAULT 'pending_review' CHECK (permission_status IN ('pending_review','approved_internal','approved_commercial','restricted','quarantined','revoked')),
      license_terms         VARCHAR(120) NOT NULL,
      retention_days        INTEGER NOT NULL DEFAULT 365 CHECK (retention_days > 0),
      retention_expires_at  TIMESTAMPTZ NULL,
      privacy_tier          VARCHAR(20) NOT NULL DEFAULT 'pseudonymized' CHECK (privacy_tier IN ('raw_pii','pseudonymized','anonymized')),
      participant_pseudonym VARCHAR(80) NULL,
      segment_tag           VARCHAR(60) NULL,
      pii_redacted_at       TIMESTAMPTZ NULL,
      created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
      CHECK (legal_basis <> 'consent' OR consent_record_id IS NOT NULL),
      UNIQUE (id, tenant_id, project_id),
      UNIQUE (id, tenant_id, project_id, study_id),
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE,
      FOREIGN KEY (independence_group_id, tenant_id, project_id) REFERENCES rc_independence_groups(id, tenant_id, project_id) ON DELETE RESTRICT,
      FOREIGN KEY (consent_record_id, tenant_id, project_id) REFERENCES rc_consent_records(id, tenant_id, project_id) ON DELETE RESTRICT
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_source_snapshots (
      id                SERIAL PRIMARY KEY,
      tenant_id         INTEGER NOT NULL,
      project_id        INTEGER NOT NULL,
      source_id         INTEGER NOT NULL,
      content_sha256    CHAR(64) NOT NULL,
      artifact_uri      VARCHAR(500) NULL,
      mime_type         VARCHAR(80) NOT NULL,
      extractor_engine  VARCHAR(30) NOT NULL CHECK (extractor_engine IN ('docling','json_direct','markdown_direct','collector')),
      extractor_version VARCHAR(40) NULL,
      raw_char_count    INTEGER NOT NULL DEFAULT 0,
      erasure_status    VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (erasure_status IN ('active','erased')),
      erased_at         TIMESTAMPTZ NULL,
      captured_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (source_id, content_sha256),
      UNIQUE (id, tenant_id, project_id),
      FOREIGN KEY (source_id, tenant_id, project_id) REFERENCES rc_sources(id, tenant_id, project_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_evidence_units (
      id                     SERIAL PRIMARY KEY,
      tenant_id              INTEGER NOT NULL,
      project_id             INTEGER NOT NULL,
      study_id               INTEGER NOT NULL,
      source_id              INTEGER NOT NULL,
      snapshot_id            INTEGER NOT NULL,
      independence_group_id  INTEGER NOT NULL,
      unit_code              VARCHAR(24) NOT NULL,
      excerpt_anonymized     TEXT NOT NULL,
      speaker_role           VARCHAR(40) NULL,
      segment_tag            VARCHAR(60) NULL,
      span_locator_json      JSONB NOT NULL DEFAULT '{}'::jsonb,
      directness             VARCHAR(24) NOT NULL DEFAULT 'direct_evidence' CHECK (directness IN ('direct_evidence','indirect_proxy','adjacent_benchmark')),
      relevance_tier         VARCHAR(24) NOT NULL DEFAULT 'core_b2b' CHECK (relevance_tier IN ('core_b2b','adjacent_benchmark','excluded','quarantine')),
      exclusion_reason       VARCHAR(80) NULL,
      epistemic_level        VARCHAR(20) NOT NULL DEFAULT 'E1_observed',
      duplicate_cluster_id   VARCHAR(64) NULL,
      embedding              vector(1536) NULL,
      embedding_model        VARCHAR(64) NULL,
      embedding_generated_at TIMESTAMPTZ NULL,
      content_hash           VARCHAR(64) NOT NULL,
      created_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
      CHECK (embedding IS NULL OR (embedding_model = 'text-embedding-3-small' AND embedding_generated_at IS NOT NULL)),
      UNIQUE (study_id, unit_code),
      UNIQUE (snapshot_id, content_hash),
      UNIQUE (id, tenant_id, project_id, study_id),
      FOREIGN KEY (source_id, tenant_id, project_id, study_id) REFERENCES rc_sources(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
      FOREIGN KEY (snapshot_id, tenant_id, project_id) REFERENCES rc_source_snapshots(id, tenant_id, project_id) ON DELETE CASCADE,
      FOREIGN KEY (independence_group_id, tenant_id, project_id) REFERENCES rc_independence_groups(id, tenant_id, project_id) ON DELETE RESTRICT
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_coded_signals (
      id               SERIAL PRIMARY KEY,
      tenant_id        INTEGER NOT NULL,
      project_id       INTEGER NOT NULL,
      study_id         INTEGER NOT NULL,
      coding_run_id    INTEGER NOT NULL,
      evidence_unit_id INTEGER NOT NULL,
      voc_plane        VARCHAR(32) NOT NULL,
      jtbd_dimension   VARCHAR(40) NULL,
      score_auxiliary  DOUBLE PRECISION NOT NULL DEFAULT 0.0,
      created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (coding_run_id, evidence_unit_id),
      FOREIGN KEY (coding_run_id, tenant_id, project_id, study_id) REFERENCES rc_coding_runs(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
      FOREIGN KEY (evidence_unit_id, tenant_id, project_id, study_id) REFERENCES rc_evidence_units(id, tenant_id, project_id, study_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_signal_adjudications (
      id                     SERIAL PRIMARY KEY,
      tenant_id              INTEGER NOT NULL,
      project_id             INTEGER NOT NULL,
      study_id               INTEGER NOT NULL,
      evidence_unit_id       INTEGER NOT NULL,
      taxonomy_version       VARCHAR(30) NOT NULL,
      resolved_voc_plane     VARCHAR(32) NOT NULL,
      adjudicated_by_user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
      rationale              TEXT NOT NULL CHECK (char_length(rationale) >= 10),
      adjudicated_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (evidence_unit_id, taxonomy_version),
      FOREIGN KEY (evidence_unit_id, tenant_id, project_id, study_id) REFERENCES rc_evidence_units(id, tenant_id, project_id, study_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_claims (
      id              SERIAL PRIMARY KEY,
      tenant_id       INTEGER NOT NULL,
      project_id      INTEGER NOT NULL,
      study_id        INTEGER NOT NULL,
      claim_code      VARCHAR(20) NOT NULL,
      kind            VARCHAR(40) NOT NULL,
      pillar          VARCHAR(30) NOT NULL DEFAULT 'persona',
      statement       TEXT NOT NULL,
      epistemic_level VARCHAR(20) NOT NULL,
      status          VARCHAR(20) NOT NULL DEFAULT 'hypothesis' CHECK (status IN ('accepted','hypothesis','rejected','needs_review')),
      confidence_aux  DOUBLE PRECISION NOT NULL DEFAULT 0.5,
      created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
      updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (study_id, claim_code),
      UNIQUE (id, tenant_id, project_id, study_id),
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_claim_evidence_units (
      id               SERIAL PRIMARY KEY,
      tenant_id        INTEGER NOT NULL,
      project_id       INTEGER NOT NULL,
      study_id         INTEGER NOT NULL,
      claim_id         INTEGER NOT NULL,
      evidence_unit_id INTEGER NOT NULL,
      role             VARCHAR(16) NOT NULL CHECK (role IN ('support','counter')),
      is_primary       BOOLEAN NOT NULL DEFAULT false,
      weight           DOUBLE PRECISION NOT NULL DEFAULT 1.0,
      UNIQUE (claim_id, evidence_unit_id),
      UNIQUE (id, tenant_id, project_id, study_id, role),
      FOREIGN KEY (claim_id, tenant_id, project_id, study_id) REFERENCES rc_claims(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
      FOREIGN KEY (evidence_unit_id, tenant_id, project_id, study_id) REFERENCES rc_evidence_units(id, tenant_id, project_id, study_id) ON DELETE RESTRICT
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_counter_evidence (
      id                     SERIAL PRIMARY KEY,
      tenant_id              INTEGER NOT NULL,
      project_id             INTEGER NOT NULL,
      study_id               INTEGER NOT NULL,
      claim_evidence_unit_id INTEGER NOT NULL UNIQUE,
      expected_role          VARCHAR(16) NOT NULL DEFAULT 'counter' CHECK (expected_role = 'counter'),
      contradiction_type     VARCHAR(40) NOT NULL CHECK (contradiction_type IN ('segment_exception','negative_case','price_resistance','method_limit')),
      severity               VARCHAR(16) NOT NULL DEFAULT 'medium' CHECK (severity IN ('low','medium','high','blocking')),
      resolution_status      VARCHAR(24) NOT NULL DEFAULT 'unresolved' CHECK (resolution_status IN ('unresolved','reconciled','refutes_claim')),
      resolution_notes       TEXT NULL,
      resolved_by_user_id    INTEGER NULL REFERENCES users(id) ON DELETE SET NULL,
      resolved_at            TIMESTAMPTZ NULL,
      created_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
      FOREIGN KEY (claim_evidence_unit_id, tenant_id, project_id, study_id, expected_role)
        REFERENCES rc_claim_evidence_units(id, tenant_id, project_id, study_id, role) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_citation_reviews (
      id               SERIAL PRIMARY KEY,
      tenant_id        INTEGER NOT NULL,
      project_id       INTEGER NOT NULL,
      study_id         INTEGER NOT NULL,
      claim_id         INTEGER NOT NULL,
      evidence_unit_id INTEGER NOT NULL,
      reviewer_kind    VARCHAR(24) NOT NULL,
      reviewer_id      VARCHAR(80) NOT NULL,
      verdict          VARCHAR(24) NOT NULL CHECK (verdict IN ('supported','partially_supported','not_supported','contradicted')),
      rationale        TEXT NOT NULL,
      reviewed_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
      FOREIGN KEY (claim_id, tenant_id, project_id, study_id) REFERENCES rc_claims(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
      FOREIGN KEY (evidence_unit_id, tenant_id, project_id, study_id) REFERENCES rc_evidence_units(id, tenant_id, project_id, study_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_hypotheses (
      id                     SERIAL PRIMARY KEY,
      tenant_id              INTEGER NOT NULL,
      project_id             INTEGER NOT NULL,
      study_id               INTEGER NOT NULL,
      hypothesis_code        VARCHAR(24) NOT NULL,
      claim_id               INTEGER NULL,
      statement              TEXT NOT NULL,
      falsification_criteria TEXT NOT NULL,
      epistemic_level        VARCHAR(20) NOT NULL,
      status                 VARCHAR(20) NOT NULL DEFAULT 'open' CHECK (status IN ('open','testing','supported','refuted')),
      created_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (study_id, hypothesis_code),
      UNIQUE (id, tenant_id, project_id, study_id),
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE,
      FOREIGN KEY (claim_id, tenant_id, project_id, study_id) REFERENCES rc_claims(id, tenant_id, project_id, study_id) ON DELETE SET NULL
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_decisions (
      id                SERIAL PRIMARY KEY,
      tenant_id         INTEGER NOT NULL,
      project_id        INTEGER NOT NULL,
      study_id          INTEGER NOT NULL,
      decision_code     VARCHAR(24) NOT NULL,
      title             VARCHAR(240) NOT NULL,
      statement         TEXT NOT NULL,
      owner_role        VARCHAR(80) NOT NULL,
      impact_level      VARCHAR(16) NOT NULL CHECK (impact_level IN ('low','medium','high')),
      reversibility     VARCHAR(16) NOT NULL CHECK (reversibility IN ('reversible','costly','irreversible')),
      epistemic_ceiling VARCHAR(20) NOT NULL,
      status            VARCHAR(20) NOT NULL DEFAULT 'proposed' CHECK (status IN ('proposed','approved','needs_review','superseded')),
      created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (study_id, decision_code),
      UNIQUE (id, tenant_id, project_id, study_id),
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_decision_claims (
      id          SERIAL PRIMARY KEY,
      tenant_id   INTEGER NOT NULL,
      project_id  INTEGER NOT NULL,
      study_id    INTEGER NOT NULL,
      decision_id INTEGER NOT NULL,
      claim_id    INTEGER NOT NULL,
      UNIQUE (decision_id, claim_id),
      FOREIGN KEY (decision_id, tenant_id, project_id, study_id) REFERENCES rc_decisions(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
      FOREIGN KEY (claim_id, tenant_id, project_id, study_id) REFERENCES rc_claims(id, tenant_id, project_id, study_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_experiments (
      id                         SERIAL PRIMARY KEY,
      tenant_id                  INTEGER NOT NULL,
      project_id                 INTEGER NOT NULL,
      study_id                   INTEGER NOT NULL,
      experiment_code            VARCHAR(24) NOT NULL,
      hypothesis_id              INTEGER NULL,
      decision_id                INTEGER NULL,
      design_type                VARCHAR(32) NOT NULL CHECK (design_type IN ('pilot_test','controlled_experiment','observational')),
      analysis_unit              VARCHAR(80) NOT NULL,
      control_group_desc         TEXT NULL,
      randomization_method       VARCHAR(80) NULL,
      population_criteria        TEXT NOT NULL,
      target_sample_n            INTEGER NOT NULL,
      sample_rationale           TEXT NOT NULL,
      baseline_value             DOUBLE PRECISION NULL,
      mde_value                  DOUBLE PRECISION NULL,
      statistical_power          DOUBLE PRECISION NULL,
      alpha_level                DOUBLE PRECISION NULL,
      primary_metric_name        VARCHAR(120) NOT NULL,
      metric_unit                VARCHAR(40) NOT NULL,
      metric_denominator         VARCHAR(80) NOT NULL,
      observation_window_days    INTEGER NOT NULL,
      success_threshold_operator VARCHAR(4) NOT NULL CHECK (success_threshold_operator IN ('>=','<=','>','<')),
      success_threshold_value    DOUBLE PRECISION NOT NULL,
      pre_analysis_plan_uri      VARCHAR(400) NULL,
      started_at                 TIMESTAMPTZ NULL,
      ended_at                   TIMESTAMPTZ NULL,
      deviations_log             TEXT NULL,
      status                     VARCHAR(24) NOT NULL DEFAULT 'planned',
      UNIQUE (study_id, experiment_code),
      UNIQUE (id, tenant_id, project_id, study_id),
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE,
      FOREIGN KEY (hypothesis_id, tenant_id, project_id, study_id) REFERENCES rc_hypotheses(id, tenant_id, project_id, study_id) ON DELETE SET NULL,
      FOREIGN KEY (decision_id, tenant_id, project_id, study_id) REFERENCES rc_decisions(id, tenant_id, project_id, study_id) ON DELETE SET NULL
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_experiment_results (
      id                     SERIAL PRIMARY KEY,
      tenant_id              INTEGER NOT NULL,
      project_id             INTEGER NOT NULL,
      study_id               INTEGER NOT NULL,
      experiment_id          INTEGER NOT NULL,
      observed_sample_n      INTEGER NOT NULL CHECK (observed_sample_n >= 0),
      metric_value           DOUBLE PRECISION NOT NULL,
      metric_unit            VARCHAR(40) NOT NULL,
      metric_denominator     VARCHAR(80) NOT NULL,
      baseline_value         DOUBLE PRECISION NULL,
      outcome                VARCHAR(20) NOT NULL CHECK (outcome IN ('validated','refuted','inconclusive')),
      proof_evidence_unit_id INTEGER NULL,
      notes                  TEXT NULL,
      recorded_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
      CHECK (outcome <> 'validated' OR (proof_evidence_unit_id IS NOT NULL AND observed_sample_n > 0)),
      FOREIGN KEY (experiment_id, tenant_id, project_id, study_id) REFERENCES rc_experiments(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
      FOREIGN KEY (proof_evidence_unit_id, tenant_id, project_id, study_id) REFERENCES rc_evidence_units(id, tenant_id, project_id, study_id) ON DELETE RESTRICT
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_legacy_unbacked_claims (
      id                SERIAL PRIMARY KEY,
      tenant_id         INTEGER NOT NULL,
      project_id        INTEGER NOT NULL,
      study_id          INTEGER NOT NULL,
      legacy_claim_id   INTEGER NOT NULL,
      statement         TEXT NOT NULL,
      origin_table      VARCHAR(60) NOT NULL DEFAULT 'prisma_claims',
      quarantine_reason VARCHAR(120) NOT NULL DEFAULT 'zero_evidence_units',
      triage_status     VARCHAR(24) NOT NULL DEFAULT 'quarantined' CHECK (triage_status IN ('quarantined','promoted','discarded')),
      created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE
    )""")

    _exec("""
    CREATE TABLE IF NOT EXISTS rc_projection_outbox (
      id             SERIAL PRIMARY KEY,
      tenant_id      INTEGER NOT NULL,
      project_id     INTEGER NOT NULL,
      study_id       INTEGER NOT NULL,
      aggregate_type VARCHAR(40) NOT NULL,
      aggregate_id   INTEGER NOT NULL,
      target_table   VARCHAR(60) NOT NULL,
      payload_json   JSONB NOT NULL DEFAULT '{}'::jsonb,
      status         VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','synced','failed')),
      retry_count    INTEGER NOT NULL DEFAULT 0,
      last_error     TEXT NULL,
      created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
      synced_at      TIMESTAMPTZ NULL,
      FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE
    )""")

    for idx_sql in (
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_rc_claim_single_primary_support ON rc_claim_evidence_units(claim_id) WHERE is_primary = true AND role = 'support'",
        "CREATE INDEX IF NOT EXISTS ix_rc_source_snapshots_project_sha ON rc_source_snapshots(project_id, content_sha256)",
        "CREATE INDEX IF NOT EXISTS ix_rc_evidence_units_embedding_hnsw ON rc_evidence_units USING hnsw (embedding vector_cosine_ops)",
        "CREATE INDEX IF NOT EXISTS ix_rc_sources_t_p_s ON rc_sources(tenant_id, project_id, study_id)",
        "CREATE INDEX IF NOT EXISTS ix_rc_evidence_units_t_p_s ON rc_evidence_units(tenant_id, project_id, study_id)",
        "CREATE INDEX IF NOT EXISTS ix_rc_coded_signals_t_p_s ON rc_coded_signals(tenant_id, project_id, study_id)",
        "CREATE INDEX IF NOT EXISTS ix_rc_claims_t_p_s ON rc_claims(tenant_id, project_id, study_id)",
        "CREATE INDEX IF NOT EXISTS ix_rc_experiments_t_p_s ON rc_experiments(tenant_id, project_id, study_id)",
        "CREATE INDEX IF NOT EXISTS ix_rc_projection_outbox_t_p_s ON rc_projection_outbox(tenant_id, project_id, study_id)",
    ):
        _exec(idx_sql)

    _exec("""
    CREATE OR REPLACE FUNCTION fn_rc_source_snapshots_append_only() RETURNS trigger AS $$
    BEGIN
      IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'PRISMA_SNAPSHOT_APPEND_ONLY: exclusao direta de rc_source_snapshots proibida';
      END IF;
      IF NOT (OLD.erasure_status = 'active' AND NEW.erasure_status = 'erased'
              AND NEW.id = OLD.id AND NEW.tenant_id = OLD.tenant_id AND NEW.project_id = OLD.project_id
              AND NEW.source_id = OLD.source_id AND NEW.content_sha256 = OLD.content_sha256
              AND NEW.mime_type = OLD.mime_type AND NEW.extractor_engine = OLD.extractor_engine
              AND NEW.raw_char_count = OLD.raw_char_count AND NEW.captured_at = OLD.captured_at) THEN
        RAISE EXCEPTION 'PRISMA_SNAPSHOT_APPEND_ONLY: mutacao de snapshot proibida (somente active->erased)';
      END IF;
      RETURN NEW;
    END; $$ LANGUAGE plpgsql""")
    _exec("DROP TRIGGER IF EXISTS trg_rc_source_snapshots_append_only ON rc_source_snapshots")
    _exec("CREATE TRIGGER trg_rc_source_snapshots_append_only BEFORE UPDATE OR DELETE ON rc_source_snapshots FOR EACH ROW EXECUTE FUNCTION fn_rc_source_snapshots_append_only()")

    _exec("""
    CREATE OR REPLACE FUNCTION fn_rc_coded_signals_immutable() RETURNS trigger AS $$
    BEGIN
      RAISE EXCEPTION 'PRISMA_CODED_SIGNAL_IMMUTABLE: rc_coded_signals e append-only e nao pode ser alterado ou apagado';
    END; $$ LANGUAGE plpgsql""")
    _exec("DROP TRIGGER IF EXISTS trg_rc_coded_signals_immutable ON rc_coded_signals")
    _exec("CREATE TRIGGER trg_rc_coded_signals_immutable BEFORE UPDATE OR DELETE ON rc_coded_signals FOR EACH ROW EXECUTE FUNCTION fn_rc_coded_signals_immutable()")

    _exec("""
    CREATE OR REPLACE FUNCTION fn_rc_claims_require_support() RETURNS trigger AS $$
    BEGIN
      IF EXISTS (SELECT 1 FROM rc_claims WHERE id = NEW.id)
         AND NOT EXISTS (SELECT 1 FROM rc_claim_evidence_units WHERE claim_id = NEW.id AND role = 'support') THEN
        RAISE EXCEPTION 'PRISMA_INVARIANT_VIOLATION: rc_claim % sem evidence_unit de suporte', NEW.id;
      END IF;
      RETURN NULL;
    END; $$ LANGUAGE plpgsql""")
    _exec("DROP TRIGGER IF EXISTS trg_rc_claims_require_support ON rc_claims")
    _exec("CREATE CONSTRAINT TRIGGER trg_rc_claims_require_support AFTER INSERT OR UPDATE ON rc_claims DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fn_rc_claims_require_support()")

    _exec("""
    CREATE OR REPLACE FUNCTION fn_rc_claim_ev_units_guard_support() RETURNS trigger AS $$
    BEGIN
      IF EXISTS (SELECT 1 FROM rc_claims WHERE id = OLD.claim_id)
         AND NOT EXISTS (SELECT 1 FROM rc_claim_evidence_units WHERE claim_id = OLD.claim_id AND role = 'support') THEN
        RAISE EXCEPTION 'PRISMA_INVARIANT_VIOLATION: remocao/rebaixamento deixaria rc_claim % sem suporte', OLD.claim_id;
      END IF;
      RETURN NULL;
    END; $$ LANGUAGE plpgsql""")
    _exec("DROP TRIGGER IF EXISTS trg_rc_claim_ev_units_guard_support ON rc_claim_evidence_units")
    _exec("CREATE CONSTRAINT TRIGGER trg_rc_claim_ev_units_guard_support AFTER UPDATE OF role OR DELETE ON rc_claim_evidence_units DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fn_rc_claim_ev_units_guard_support()")

    _exec("""
    CREATE OR REPLACE FUNCTION fn_rc_experiment_results_validate_proof() RETURNS trigger AS $$
    BEGIN
      IF NEW.outcome = 'validated' THEN
        IF NEW.proof_evidence_unit_id IS NULL OR NOT EXISTS (
          SELECT 1 FROM rc_evidence_units eu
          JOIN rc_sources s ON s.id = eu.source_id AND s.tenant_id = eu.tenant_id AND s.project_id = eu.project_id AND s.study_id = eu.study_id
          WHERE eu.id = NEW.proof_evidence_unit_id AND eu.tenant_id = NEW.tenant_id AND eu.project_id = NEW.project_id AND eu.study_id = NEW.study_id
            AND s.permission_status IN ('approved_internal', 'approved_commercial')
            AND s.origin_class IN ('primary_research', 'internal_operational')
        ) THEN
          RAISE EXCEPTION 'PRISMA_EXPERIMENT_PROOF_INVALID: outcome validated exige prova primaria/interna aprovada';
        END IF;
      END IF;
      RETURN NEW;
    END; $$ LANGUAGE plpgsql""")
    _exec("DROP TRIGGER IF EXISTS trg_rc_experiment_results_validate_proof ON rc_experiment_results")
    _exec("CREATE TRIGGER trg_rc_experiment_results_validate_proof BEFORE INSERT OR UPDATE ON rc_experiment_results FOR EACH ROW EXECUTE FUNCTION fn_rc_experiment_results_validate_proof()")

    _exec("""
    CREATE OR REPLACE VIEW vw_rc_claim_metrics WITH (security_invoker = true) AS
    SELECT
      c.id AS claim_id, c.tenant_id, c.project_id, c.study_id, c.claim_code,
      COUNT(ceu.id) FILTER (WHERE ceu.role = 'support') AS n_support_units,
      COUNT(ceu.id) FILTER (WHERE ceu.role = 'counter') AS n_counter_units,
      COUNT(DISTINCT eu.source_id) FILTER (WHERE ceu.role = 'support' AND eu.directness = 'direct_evidence') AS n_direct_sources,
      COUNT(DISTINCT eu.independence_group_id) FILTER (WHERE ceu.role = 'support' AND eu.directness = 'direct_evidence') AS n_independence_groups
    FROM rc_claims c
    LEFT JOIN rc_claim_evidence_units ceu ON ceu.claim_id = c.id AND ceu.tenant_id = c.tenant_id AND ceu.project_id = c.project_id AND ceu.study_id = c.study_id
    LEFT JOIN rc_evidence_units eu ON eu.id = ceu.evidence_unit_id AND eu.tenant_id = ceu.tenant_id AND eu.project_id = ceu.project_id AND eu.study_id = ceu.study_id
    GROUP BY c.id, c.tenant_id, c.project_id, c.study_id, c.claim_code""")

    _exec("""
    DO $$ BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'prisma_app_rw') THEN
        CREATE ROLE prisma_app_rw NOLOGIN NOBYPASSRLS;
      END IF;
      EXECUTE format('GRANT prisma_app_rw TO %I', current_user);
    END $$""")
    _exec("GRANT USAGE ON SCHEMA public TO prisma_app_rw")
    _exec("GRANT SELECT ON tenants, users, persona_studies, vw_rc_claim_metrics TO prisma_app_rw")

    for tbl in reversed(_RC_TABLES_REVERSE):
        proj_col = "id" if tbl == "rc_projects" else "project_id"
        _exec(f"GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE {tbl} TO prisma_app_rw")
        _exec(f"GRANT USAGE, SELECT ON SEQUENCE {tbl}_id_seq TO prisma_app_rw")
        _exec(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        _exec(f"ALTER TABLE {tbl} FORCE ROW LEVEL SECURITY")
        _exec(f"DROP POLICY IF EXISTS rc_strict_tenant_project_isolation ON {tbl}")
        _exec(f"""
        CREATE POLICY rc_strict_tenant_project_isolation ON {tbl}
          USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            AND {proj_col} = NULLIF(current_setting('app.project_id', true), '')::int
          )
          WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            AND {proj_col} = NULLIF(current_setting('app.project_id', true), '')::int
          )""")


def downgrade() -> None:
    bind = op.get_bind()
    check_downgrade_allowed(bind)
    if bind.dialect.name != "postgresql":
        return

    _exec("DROP VIEW IF EXISTS vw_rc_claim_metrics")
    for fn in (
        "fn_rc_experiment_results_validate_proof", "fn_rc_claim_ev_units_guard_support",
        "fn_rc_claims_require_support", "fn_rc_coded_signals_immutable",
        "fn_rc_source_snapshots_append_only",
    ):
        _exec(f"DROP FUNCTION IF EXISTS {fn}() CASCADE")
    for tbl in _RC_TABLES_REVERSE:
        _exec(f"DROP TABLE IF EXISTS {tbl} CASCADE")
    _exec("ALTER TABLE persona_studies DROP CONSTRAINT IF EXISTS fk_persona_studies_project_tenant")
    _exec("ALTER TABLE persona_studies DROP CONSTRAINT IF EXISTS uq_persona_studies_id_tenant_project")
    _exec("ALTER TABLE persona_studies DROP COLUMN IF EXISTS project_id")
