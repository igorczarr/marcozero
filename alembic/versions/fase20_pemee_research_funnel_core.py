"""Fase 20: PEMEE Research & Funnel Core (9 tabelas pemee_*, append-only, FKs compostas e RLS estrito).

Revision ID: fase20_pemee_research_funnel_core
Revises: fase19_research_core_evidence_layer
Create Date: 2026-12-26 23:25:00.000000
"""
from __future__ import annotations

import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "fase20_pemee_research_funnel_core"
down_revision: Union[str, Sequence[str], None] = "fase19_research_core_evidence_layer"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_PEMEE_TABLES_REVERSE = (
    "pemee_gate_evaluations",
    "pemee_creative_assets",
    "pemee_offers",
    "pemee_competitors",
    "pemee_observations",
    "pemee_source_snapshots",
    "pemee_sources",
    "pemee_questions",
    "pemee_projects",
)

_GUARDED_DATA_TABLES = (
    "pemee_sources",
    "pemee_source_snapshots",
    "pemee_observations",
    "pemee_offers",
)


def check_pemee_downgrade_allowed(connection) -> None:
    """Bloqueia downgrade destrutivo se houver dados exclusivos em pemee_* sem SHA-256 exportado."""
    insp = sa.inspect(connection)
    existing = set(insp.get_table_names())
    total = 0
    for tbl in _GUARDED_DATA_TABLES:
        if tbl in existing:
            total += int(connection.execute(sa.text(f"SELECT COUNT(*) FROM {tbl}")).scalar() or 0)
    if total > 0 and not os.getenv("PEMEE_ALLOW_EXPORTED_DOWNGRADE_SHA256", "").strip():
        raise RuntimeError(
            f"PEMEE_DOWNGRADE_BLOCKED: {total} registro(s) em pemee_*; "
            "exporte e informe PEMEE_ALLOW_EXPORTED_DOWNGRADE_SHA256 antes do downgrade."
        )


def _exec(sql: str) -> None:
    op.execute(sa.text(sql))


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_projects (
      id           VARCHAR(64) PRIMARY KEY,
      tenant_id    INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
      slug         VARCHAR(120) NOT NULL,
      name         VARCHAR(220) NOT NULL,
      category     VARCHAR(120) NOT NULL,
      is_pilot     BOOLEAN NOT NULL DEFAULT false,
      current_step VARCHAR(24) NOT NULL DEFAULT 'pesquisa'
                   CHECK (current_step IN ('pesquisa','estudo','modelagem','execucao','aprendizagem')),
      charter_json JSONB NULL,
      created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
      updated_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_projects_tenant_slug UNIQUE (tenant_id, slug),
      CONSTRAINT uq_pemee_projects_id_tenant UNIQUE (id, tenant_id)
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_projects_tenant_id ON pemee_projects (tenant_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_questions (
      id                  VARCHAR(64) PRIMARY KEY,
      tenant_id           INTEGER NOT NULL,
      project_id          VARCHAR(64) NOT NULL,
      question_text       TEXT NOT NULL,
      dimension           VARCHAR(80) NOT NULL,
      priority            INTEGER NOT NULL DEFAULT 1 CHECK (priority >= 1 AND priority <= 5),
      selected_method_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
      created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT fk_pemee_questions_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_questions_scope ON pemee_questions (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_sources (
      id                   VARCHAR(64) PRIMARY KEY,
      tenant_id            INTEGER NOT NULL,
      project_id           VARCHAR(64) NOT NULL,
      catalog_source_id    VARCHAR(80) NOT NULL,
      url_or_ref           TEXT NOT NULL,
      access_policy        VARCHAR(40) NOT NULL,
      permissions_verified BOOLEAN NOT NULL DEFAULT false,
      limitations          TEXT NOT NULL DEFAULT '',
      metadata_json        JSONB NOT NULL DEFAULT '{}'::jsonb,
      created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_sources_scope UNIQUE (id, tenant_id, project_id),
      CONSTRAINT fk_pemee_sources_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_sources_scope ON pemee_sources (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_source_snapshots (
      id                  VARCHAR(64) PRIMARY KEY,
      tenant_id           INTEGER NOT NULL,
      project_id          VARCHAR(64) NOT NULL,
      source_id           VARCHAR(64) NOT NULL,
      content_hash        VARCHAR(64) NOT NULL,
      captured_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
      surface             VARCHAR(60) NOT NULL DEFAULT 'general',
      capture_mode        VARCHAR(32) NOT NULL DEFAULT 'manual_ingest',
      http_status         INTEGER NULL,
      content_type        VARCHAR(120) NOT NULL DEFAULT 'text/plain',
      raw_ref             TEXT NOT NULL DEFAULT '',
      raw_text            TEXT NOT NULL DEFAULT '',
      extracted_meta_json JSONB NOT NULL DEFAULT '{}'::jsonb,
      created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_snapshots_dedup UNIQUE (tenant_id, project_id, source_id, content_hash),
      CONSTRAINT uq_pemee_snapshots_scope UNIQUE (id, tenant_id, project_id),
      CONSTRAINT fk_pemee_snapshots_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE,
      CONSTRAINT fk_pemee_snapshots_source
        FOREIGN KEY (source_id, tenant_id, project_id)
        REFERENCES pemee_sources(id, tenant_id, project_id) ON DELETE RESTRICT
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_snapshots_scope ON pemee_source_snapshots (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_observations (
      id                   VARCHAR(64) PRIMARY KEY,
      tenant_id            INTEGER NOT NULL,
      project_id           VARCHAR(64) NOT NULL,
      source_id            VARCHAR(64) NOT NULL,
      snapshot_id          VARCHAR(64) NOT NULL,
      excerpt              TEXT NOT NULL,
      context_summary      TEXT NOT NULL DEFAULT '',
      entity_label         VARCHAR(200) NOT NULL DEFAULT '',
      observed_at          TIMESTAMPTZ NULL,
      pseudonymized_author VARCHAR(120) NULL,
      knowledge_state      VARCHAR(24) NOT NULL DEFAULT 'observed'
                           CHECK (knowledge_state IN ('observed','corroborated','inferred','hypothesis','unknown')),
      created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT fk_pemee_observations_source
        FOREIGN KEY (source_id, tenant_id, project_id)
        REFERENCES pemee_sources(id, tenant_id, project_id) ON DELETE CASCADE,
      CONSTRAINT fk_pemee_observations_snapshot
        FOREIGN KEY (snapshot_id, tenant_id, project_id)
        REFERENCES pemee_source_snapshots(id, tenant_id, project_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_observations_scope ON pemee_observations (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_competitors (
      id                      VARCHAR(64) PRIMARY KEY,
      tenant_id               INTEGER NOT NULL,
      project_id              VARCHAR(64) NOT NULL,
      name                    VARCHAR(200) NOT NULL,
      category                VARCHAR(120) NOT NULL,
      website_url             TEXT NOT NULL DEFAULT '',
      positioning_summary     TEXT NOT NULL DEFAULT '',
      pricing_summary         TEXT NOT NULL DEFAULT '',
      funnel_surfaces_audited JSONB NOT NULL DEFAULT '[]'::jsonb,
      strengths_observed      JSONB NOT NULL DEFAULT '[]'::jsonb,
      complaints_observed     JSONB NOT NULL DEFAULT '[]'::jsonb,
      created_at              TIMESTAMPTZ NOT NULL DEFAULT now(),
      updated_at              TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_competitors_scope UNIQUE (id, tenant_id, project_id),
      CONSTRAINT uq_pemee_competitors_name UNIQUE (tenant_id, project_id, name),
      CONSTRAINT fk_pemee_competitors_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_competitors_scope ON pemee_competitors (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_offers (
      id                    VARCHAR(64) PRIMARY KEY,
      tenant_id             INTEGER NOT NULL,
      project_id            VARCHAR(64) NOT NULL,
      competitor_id         VARCHAR(64) NULL,
      source_snapshot_id    VARCHAR(64) NULL,
      offer_name            VARCHAR(240) NOT NULL,
      target_audience       TEXT NOT NULL DEFAULT '',
      promise               TEXT NOT NULL DEFAULT '',
      mechanism_description TEXT NOT NULL DEFAULT '',
      deliverables          JSONB NOT NULL DEFAULT '[]'::jsonb,
      price_structure       TEXT NOT NULL DEFAULT '',
      guarantee_type        TEXT NOT NULL DEFAULT '',
      bonuses               JSONB NOT NULL DEFAULT '[]'::jsonb,
      performance_class     VARCHAR(40) NOT NULL DEFAULT 'unknown_result',
      verified_evidence_ref TEXT NULL,
      limitations           TEXT NOT NULL DEFAULT '',
      created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_offers_scope UNIQUE (id, tenant_id, project_id),
      CONSTRAINT ck_pemee_offers_verified_ref CHECK (
        performance_class <> 'verified_commercial_result'
        OR (verified_evidence_ref IS NOT NULL AND length(trim(verified_evidence_ref)) > 0)
      ),
      CONSTRAINT fk_pemee_offers_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE,
      CONSTRAINT fk_pemee_offers_competitor
        FOREIGN KEY (competitor_id, tenant_id, project_id)
        REFERENCES pemee_competitors(id, tenant_id, project_id) ON DELETE SET NULL,
      CONSTRAINT fk_pemee_offers_snapshot
        FOREIGN KEY (source_snapshot_id, tenant_id, project_id)
        REFERENCES pemee_source_snapshots(id, tenant_id, project_id) ON DELETE SET NULL
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_offers_scope ON pemee_offers (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_creative_assets (
      id                 VARCHAR(64) PRIMARY KEY,
      tenant_id          INTEGER NOT NULL,
      project_id         VARCHAR(64) NOT NULL,
      competitor_id      VARCHAR(64) NULL,
      offer_id           VARCHAR(64) NULL,
      source_snapshot_id VARCHAR(64) NULL,
      surface            VARCHAR(60) NOT NULL,
      format_type        VARCHAR(60) NOT NULL,
      hook               TEXT NOT NULL DEFAULT '',
      lead               TEXT NOT NULL DEFAULT '',
      cta                TEXT NOT NULL DEFAULT '',
      awareness_stage    VARCHAR(60) NOT NULL DEFAULT '',
      pattern_status     VARCHAR(40) NOT NULL DEFAULT 'observed_format',
      created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT fk_pemee_creatives_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_creatives_scope ON pemee_creative_assets (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_gate_evaluations (
      id                     VARCHAR(64) PRIMARY KEY,
      tenant_id              INTEGER NOT NULL,
      project_id             VARCHAR(64) NOT NULL,
      gate_name              VARCHAR(60) NOT NULL,
      passed                 BOOLEAN NOT NULL,
      blocking_failures      JSONB NOT NULL DEFAULT '[]'::jsonb,
      warnings               JSONB NOT NULL DEFAULT '[]'::jsonb,
      checklist_json         JSONB NOT NULL DEFAULT '{}'::jsonb,
      inventory_summary_json JSONB NOT NULL DEFAULT '{}'::jsonb,
      evaluated_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT fk_pemee_gates_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_gates_scope ON pemee_gate_evaluations (tenant_id, project_id)")

    _exec("""
    CREATE OR REPLACE FUNCTION fn_pemee_source_snapshots_append_only() RETURNS trigger AS $$
    BEGIN
      RAISE EXCEPTION 'PEMEE_INVARIANT_VIOLATION: pemee_source_snapshots e append-only (UPDATE/DELETE proibidos)';
    END; $$ LANGUAGE plpgsql""")
    _exec("DROP TRIGGER IF EXISTS trg_pemee_source_snapshots_append_only ON pemee_source_snapshots")
    _exec("""
    CREATE TRIGGER trg_pemee_source_snapshots_append_only
      BEFORE UPDATE OR DELETE ON pemee_source_snapshots
      FOR EACH ROW EXECUTE FUNCTION fn_pemee_source_snapshots_append_only()""")

    _exec("""
    DO $$ BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'pemee_app_rw') THEN
        CREATE ROLE pemee_app_rw NOLOGIN NOBYPASSRLS;
      END IF;
      EXECUTE format('GRANT pemee_app_rw TO %I', current_user);
    END $$""")
    _exec("GRANT USAGE ON SCHEMA public TO pemee_app_rw")
    _exec("GRANT SELECT ON tenants TO pemee_app_rw")

    for tbl in reversed(_PEMEE_TABLES_REVERSE):
        proj_col = "id" if tbl == "pemee_projects" else "project_id"
        if tbl == "pemee_source_snapshots":
            _exec(f"GRANT SELECT, INSERT ON TABLE {tbl} TO pemee_app_rw")
        else:
            _exec(f"GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE {tbl} TO pemee_app_rw")
        _exec(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        _exec(f"ALTER TABLE {tbl} FORCE ROW LEVEL SECURITY")
        _exec(f"DROP POLICY IF EXISTS pemee_strict_tenant_project_isolation ON {tbl}")
        _exec(f"""
        CREATE POLICY pemee_strict_tenant_project_isolation ON {tbl}
          USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            AND {proj_col} = NULLIF(current_setting('app.project_id', true), '')
          )
          WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            AND {proj_col} = NULLIF(current_setting('app.project_id', true), '')
          )""")


def downgrade() -> None:
    bind = op.get_bind()
    check_pemee_downgrade_allowed(bind)
    if bind.dialect.name != "postgresql":
        return

    _exec("DROP TRIGGER IF EXISTS trg_pemee_source_snapshots_append_only ON pemee_source_snapshots")
    _exec("DROP FUNCTION IF EXISTS fn_pemee_source_snapshots_append_only() CASCADE")
    for tbl in _PEMEE_TABLES_REVERSE:
        _exec(f"DROP TABLE IF EXISTS {tbl} CASCADE")
