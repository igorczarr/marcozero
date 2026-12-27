"""Fase 21: PEMEE Study Engine Core (6 tabelas pemee_*, uq_pemee_observations_scope, FKs compostas e FORCE RLS).

Revision ID: fase21_pemee_study_engine_core
Revises: fase20_pemee_research_funnel_core
Create Date: 2026-12-27 11:50:00.000000
"""
from __future__ import annotations

import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "fase21_pemee_study_engine_core"
down_revision: Union[str, Sequence[str], None] = "fase20_pemee_research_funnel_core"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_STUDY_TABLES_REVERSE = (
    "pemee_jtbds",
    "pemee_counterclaims",
    "pemee_coded_observations",
    "pemee_segments",
    "pemee_claims",
    "pemee_participants",
)

_GUARDED_STUDY_TABLES = (
    "pemee_participants",
    "pemee_claims",
    "pemee_counterclaims",
    "pemee_segments",
    "pemee_jtbds",
)


def check_pemee_study_downgrade_allowed(connection) -> None:
    """Bloqueia downgrade destrutivo se houver dados exclusivos do Passo 02 sem SHA-256 exportado."""
    insp = sa.inspect(connection)
    existing = set(insp.get_table_names())
    total = 0
    for tbl in _GUARDED_STUDY_TABLES:
        if tbl in existing:
            total += int(connection.execute(sa.text(f"SELECT COUNT(*) FROM {tbl}")).scalar() or 0)
    if total > 0 and not os.getenv("PEMEE_ALLOW_EXPORTED_DOWNGRADE_SHA256", "").strip():
        raise RuntimeError(
            f"PEMEE_STUDY_DOWNGRADE_BLOCKED: {total} registro(s) no Passo 02; "
            "exporte e informe PEMEE_ALLOW_EXPORTED_DOWNGRADE_SHA256 antes do downgrade."
        )


def _exec(sql: str) -> None:
    op.execute(sa.text(sql))


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    _exec("""
    DO $$ BEGIN
      IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_pemee_observations_scope'
      ) THEN
        ALTER TABLE pemee_observations
          ADD CONSTRAINT uq_pemee_observations_scope UNIQUE (id, tenant_id, project_id);
      END IF;
    END $$""")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_participants (
      id                  VARCHAR(64) PRIMARY KEY,
      tenant_id           INTEGER NOT NULL,
      project_id          VARCHAR(64) NOT NULL,
      pseudonym           VARCHAR(120) NOT NULL,
      segment_hint        VARCHAR(200) NOT NULL DEFAULT '',
      recruitment_channel VARCHAR(120) NOT NULL DEFAULT '',
      lgpd_consent_ref    VARCHAR(200) NULL,
      created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_participants_scope UNIQUE (id, tenant_id, project_id),
      CONSTRAINT uq_pemee_participants_pseudonym UNIQUE (tenant_id, project_id, pseudonym),
      CONSTRAINT fk_pemee_participants_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_participants_scope ON pemee_participants (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_coded_observations (
      id               VARCHAR(64) PRIMARY KEY,
      tenant_id        INTEGER NOT NULL,
      project_id       VARCHAR(64) NOT NULL,
      observation_id   VARCHAR(64) NOT NULL,
      dimension        VARCHAR(80) NOT NULL,
      code_label       VARCHAR(120) NOT NULL,
      coder_id         VARCHAR(80) NOT NULL,
      codebook_version VARCHAR(32) NOT NULL DEFAULT '1.0',
      notes            TEXT NOT NULL DEFAULT '',
      created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_coded_obs_dedup
        UNIQUE (tenant_id, project_id, observation_id, dimension, code_label, coder_id),
      CONSTRAINT fk_pemee_coded_obs_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE,
      CONSTRAINT fk_pemee_coded_obs_observation
        FOREIGN KEY (observation_id, tenant_id, project_id)
        REFERENCES pemee_observations(id, tenant_id, project_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_coded_obs_scope ON pemee_coded_observations (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_claims (
      id                         VARCHAR(64) PRIMARY KEY,
      tenant_id                  INTEGER NOT NULL,
      project_id                 VARCHAR(64) NOT NULL,
      deliverable_id             VARCHAR(64) NOT NULL DEFAULT '01_consumer_intelligence'
                                 CHECK (deliverable_id IN (
                                   '01_consumer_intelligence','02_market_intelligence',
                                   '03_competitive_intelligence','04_strategic_opportunity',
                                   '05_brand_positioning_blueprint','06_offer_product_blueprint',
                                   '07_marketing_communication_blueprint','08_growth_sales_execution_plan'
                                 )),
      statement                  TEXT NOT NULL,
      knowledge_state            VARCHAR(24) NOT NULL
                                 CHECK (knowledge_state IN ('observed','corroborated','inferred','hypothesis','unknown')),
      supporting_observation_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
      independent_source_ids     JSONB NOT NULL DEFAULT '[]'::jsonb,
      limitations                TEXT NOT NULL DEFAULT '',
      is_critical                BOOLEAN NOT NULL DEFAULT false,
      human_reviewed             BOOLEAN NOT NULL DEFAULT false,
      reviewed_by                VARCHAR(120) NULL,
      reviewed_at                TIMESTAMPTZ NULL,
      review_notes               TEXT NOT NULL DEFAULT '',
      created_at                 TIMESTAMPTZ NOT NULL DEFAULT now(),
      updated_at                 TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_claims_scope UNIQUE (id, tenant_id, project_id),
      CONSTRAINT fk_pemee_claims_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE,
      CONSTRAINT ck_pemee_claims_corroborated_sources CHECK (
        knowledge_state <> 'corroborated' OR jsonb_array_length(independent_source_ids) >= 2
      ),
      CONSTRAINT ck_pemee_claims_reviewed_by CHECK (
        NOT human_reviewed OR (reviewed_by IS NOT NULL AND length(trim(reviewed_by)) > 0)
      )
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_claims_scope ON pemee_claims (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_counterclaims (
      id                 VARCHAR(64) PRIMARY KEY,
      tenant_id          INTEGER NOT NULL,
      project_id         VARCHAR(64) NOT NULL,
      claim_id           VARCHAR(64) NOT NULL,
      observation_id     VARCHAR(64) NOT NULL,
      contradiction_type VARCHAR(80) NOT NULL,
      severity           VARCHAR(24) NOT NULL DEFAULT 'medium'
                         CHECK (severity IN ('low','medium','high','critical')),
      resolution_notes   TEXT NOT NULL DEFAULT '',
      created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT fk_pemee_counterclaims_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE,
      CONSTRAINT fk_pemee_counterclaims_claim
        FOREIGN KEY (claim_id, tenant_id, project_id)
        REFERENCES pemee_claims(id, tenant_id, project_id) ON DELETE CASCADE,
      CONSTRAINT fk_pemee_counterclaims_observation
        FOREIGN KEY (observation_id, tenant_id, project_id)
        REFERENCES pemee_observations(id, tenant_id, project_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_counterclaims_scope ON pemee_counterclaims (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_segments (
      id                       VARCHAR(64) PRIMARY KEY,
      tenant_id                INTEGER NOT NULL,
      project_id               VARCHAR(64) NOT NULL,
      name                     VARCHAR(200) NOT NULL,
      defining_needs           JSONB NOT NULL DEFAULT '[]'::jsonb,
      buying_circumstances     JSONB NOT NULL DEFAULT '[]'::jsonb,
      alternatives_used        JSONB NOT NULL DEFAULT '[]'::jsonb,
      decision_unit_roles      JSONB NOT NULL DEFAULT '[]'::jsonb,
      willingness_to_pay_notes TEXT NOT NULL DEFAULT '',
      strategy_impact_note     TEXT NOT NULL DEFAULT '',
      evidence_basis           VARCHAR(40) NOT NULL DEFAULT 'secondary_and_1p',
      limitations              TEXT NOT NULL DEFAULT '',
      created_at               TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT uq_pemee_segments_scope UNIQUE (id, tenant_id, project_id),
      CONSTRAINT uq_pemee_segments_name UNIQUE (tenant_id, project_id, name),
      CONSTRAINT fk_pemee_segments_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_segments_scope ON pemee_segments (tenant_id, project_id)")

    _exec("""
    CREATE TABLE IF NOT EXISTS pemee_jtbds (
      id                         VARCHAR(64) PRIMARY KEY,
      tenant_id                  INTEGER NOT NULL,
      project_id                 VARCHAR(64) NOT NULL,
      segment_id                 VARCHAR(64) NOT NULL,
      trigger_circumstance       TEXT NOT NULL,
      desired_progress           TEXT NOT NULL,
      push_forces                JSONB NOT NULL DEFAULT '[]'::jsonb,
      pull_forces                JSONB NOT NULL DEFAULT '[]'::jsonb,
      habit_forces               JSONB NOT NULL DEFAULT '[]'::jsonb,
      anxiety_forces             JSONB NOT NULL DEFAULT '[]'::jsonb,
      supporting_observation_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
      created_at                 TIMESTAMPTZ NOT NULL DEFAULT now(),
      CONSTRAINT fk_pemee_jtbds_project
        FOREIGN KEY (project_id, tenant_id) REFERENCES pemee_projects(id, tenant_id) ON DELETE CASCADE,
      CONSTRAINT fk_pemee_jtbds_segment
        FOREIGN KEY (segment_id, tenant_id, project_id)
        REFERENCES pemee_segments(id, tenant_id, project_id) ON DELETE CASCADE
    )""")
    _exec("CREATE INDEX IF NOT EXISTS ix_pemee_jtbds_scope ON pemee_jtbds (tenant_id, project_id)")

    for tbl in reversed(_STUDY_TABLES_REVERSE):
        _exec(f"GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE {tbl} TO pemee_app_rw")
        _exec(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        _exec(f"ALTER TABLE {tbl} FORCE ROW LEVEL SECURITY")
        _exec(f"DROP POLICY IF EXISTS pemee_strict_tenant_project_isolation ON {tbl}")
        _exec(f"""
        CREATE POLICY pemee_strict_tenant_project_isolation ON {tbl}
          USING (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            AND project_id = NULLIF(current_setting('app.project_id', true), '')
          )
          WITH CHECK (
            tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
            AND project_id = NULLIF(current_setting('app.project_id', true), '')
          )""")


def downgrade() -> None:
    bind = op.get_bind()
    check_pemee_study_downgrade_allowed(bind)
    if bind.dialect.name != "postgresql":
        return

    for tbl in _STUDY_TABLES_REVERSE:
        _exec(f"DROP TABLE IF EXISTS {tbl} CASCADE")
