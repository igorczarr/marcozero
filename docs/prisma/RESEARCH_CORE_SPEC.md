# PRISMA Research Core — Especificação Contratual v1.1 (Fase 1)

**Status:** Aprovada (v1.1) — Etapas 1–2 em execução (`fase19_research_core_evidence_layer`)  
**Data:** 2026-12-18 · **Base de Código:** `d25c6da` + PRISMA 2.4.1 (`GovernanceFactsRegistry` v2, `coherence_auditor` 23 checks)  
**ADRs Vinculantes:** `ADR-01` (módulos coesos), `ADR-04` (paleta VRTICE, zero termos proibidos), `ADR-08` (Evidence Graph & Quality Gate G0–G3), `ADR-10` (separação Data Plane -> Analytical Intelligence -> Síntese & Revisão Independente), `ADR-11` (`GovernanceFactsRegistry` como fonte única da verdade).

---

## 1. Visão, Princípios & Isolamento Multi-Tenant Estrito (`tenant_id -> project_id -> study_id`)

O **PRISMA Research Core** evolui o Evidence Graph atual (`prisma_evidence`, `prisma_claims`, `fase18`) para um **Evidence Layer relacional + vetorial (`pgvector` no Neon)** governado por integridade referencial composta no banco, confiabilidade estatística imutável, governança LGPD completa e política não-destrutiva de migração.

### 1.1 Namespace `rc_*`, Coordenação de Metadata & Limite SQLite vs PostgreSQL
- **Prefixo `rc_` no schema `public`:** evita colisão com `public.hypotheses` de `database/models.py` e mantém compatibilidade com o ambiente unitário SQLite (`tests/conftest.py`).
- **Coordenação ORM (`Base.metadata`):** até a unificação futura de metadados, todos os modelos novos ficam em `database/research_core_models.py` importando explicitamente `database.models` antes de `database.marco_zero_models` e sendo registrados em `database/connection.py` e `alembic/env.py`.
- **SQLite vs PostgreSQL (fronteira explícita de garantia):**
  - **SQLite (`tests/conftest.py`) é exclusivamente ambiente de teste unitário** (testa regras de domínio, serializers e filtros explícitos da aplicação). SQLite usa um `TypeDecorator` (`PgVectorText`) para serializar/desserializar vetores JSON em coluna `TEXT`, pois `@compiles(Vector, "sqlite")` sozinho apenas resolve DDL.
  - **PostgreSQL (Neon) é o ambiente obrigatório de validação das garantias de banco:** RLS, FKs compostas com `ON DELETE RESTRICT`, constraint triggers `DEFERRABLE`, triggers append-only, `set_config(..., true)` sob connection pooling e busca `pgvector` HNSW só são considerados provados quando executados contra PostgreSQL real com a role de aplicação não-superuser.

### 1.2 Hierarquia & Tabela Âncora `rc_projects`
```sql
CREATE TABLE rc_projects (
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
);

-- Alteração aditiva em persona_studies (expand-and-contract):
ALTER TABLE persona_studies
  ADD COLUMN project_id INTEGER NULL,
  ADD CONSTRAINT fk_persona_studies_project_tenant
    FOREIGN KEY (project_id, tenant_id) REFERENCES rc_projects(id, tenant_id) ON DELETE RESTRICT,
  ADD CONSTRAINT uq_persona_studies_id_tenant_project
    UNIQUE (id, tenant_id, project_id);
```

### 1.3 Política RLS Estrita (Sem Fallback Permissivo) & Bootstrap Transacional
- **Role de runtime dedicada (`prisma_app_rw`):** sem privilégios `SUPERUSER` ou `BYPASSRLS`; o owner das tabelas (`prisma_owner`) executa apenas migrations Alembic.
- **Igualdade obrigatória em `tenant_id` E `project_id`:** todas as tabelas `rc_*` escopadas por projeto habilitam `ENABLE ROW LEVEL SECURITY` e `FORCE ROW LEVEL SECURITY` com política estrita (sem cláusula `OR project_id IS NULL`):
  ```sql
  ALTER TABLE rc_evidence_units ENABLE ROW LEVEL SECURITY;
  ALTER TABLE rc_evidence_units FORCE ROW LEVEL SECURITY;

  CREATE POLICY rc_strict_tenant_project_isolation ON rc_evidence_units
    USING (
      tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
      AND project_id = NULLIF(current_setting('app.project_id', true), '')::int
    )
    WITH CHECK (
      tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::int
      AND project_id = NULLIF(current_setting('app.project_id', true), '')::int
    );
  ```
  Consultas administrativas multi-projeto exigem endpoint/role administrativa auditada e política dedicada explícita, jamais omissão de `app.project_id`.
- **Sequência obrigatória de bootstrap transacional (compatível com Neon pooling):**
  1. Validar identidade/token do usuário (`get_current_user`).
  2. Obter `tenant_id` confiável do contexto autenticado (nunca do payload).
  3. Executar `SELECT set_config('app.tenant_id', :tenant_id, true);` (escopo estrito à transação corrente).
  4. Resolver e validar titularidade do estudo (`_owned_study` sobre `persona_studies` filtrado por `tenant_id`).
  5. Obter/resolver o `project_id` autorizado vinculado ao estudo e ao `tenant_id`.
  6. Executar `SELECT set_config('app.project_id', :project_id, true);` (escopo estrito à transação corrente).
  7. Executar as operações do Research Core sob proteção dupla (RLS + filtros explícitos no repositório).

### 1.4 Matriz Mínima de Testes Obrigatórios em PostgreSQL (`prisma_app_rw`)
1. Tenant A tentando ler dados do Tenant B -> `0` linhas (bloqueado).
2. Projeto A (mesmo tenant) tentando ler dados do Projeto B -> `0` linhas (bloqueado).
3. `INSERT` com `tenant_id` divergente do `app.tenant_id` -> erro RLS (`42501`).
4. `INSERT` com `project_id` divergente do `app.project_id` -> erro RLS (`42501`).
5. Consulta sem `app.tenant_id` ou sem `app.project_id` -> `default deny` (`0` linhas).
6. Consulta na mesma conexão após `COMMIT`/`ROLLBACK` da transação -> contexto zerado (`default deny`).
7. Reutilização de conexão sob pool transacional (pgbouncer/Neon) -> zero vazamento de GUC entre requisições.
8. Acesso pelas rotas legadas v1/v2 e leitura de projeções materializadas respeitando o mesmo tenant/projeto.

---

## 2. Schemas Canônicos, Chaves Estrangeiras Compostas & Invariantes Físicas

### 2.1 Diagrama Relacional (Mermaid)

```mermaid
erDiagram
    rc_projects ||--o{ rc_independence_groups : "agrupa"
    rc_projects ||--o{ rc_consent_records : "registra"
    rc_projects ||--o{ rc_sources : "possui"
    rc_independence_groups ||--o{ rc_sources : "normaliza"
    rc_consent_records ||--o{ rc_sources : "fundamenta"
    rc_sources ||--o{ rc_source_snapshots : "versiona"
    rc_sources ||--o{ rc_evidence_units : "origina"
    rc_source_snapshots ||--o{ rc_evidence_units : "ancora"
    rc_coding_runs ||--o{ rc_coded_signals : "gera"
    rc_evidence_units ||--o{ rc_coded_signals : "codificada em"
    rc_evidence_units ||--o{ rc_signal_adjudications : "adjudica"
    rc_claims ||--o{ rc_claim_evidence_units : "vincula N:M"
    rc_evidence_units ||--o{ rc_claim_evidence_units : "suporta ou refuta"
    rc_claim_evidence_units ||--o| rc_counter_evidence : "analisa contraponto"
    rc_claims ||--o{ rc_citation_reviews : "revisa citacao"
    rc_evidence_units ||--o{ rc_citation_reviews : "verifica suporte"
    rc_claims ||--o{ rc_hypotheses : "origina"
    rc_decisions ||--o{ rc_decision_claims : "fundamenta"
    rc_claims ||--o{ rc_decision_claims : "informa"
    rc_decisions ||--o{ rc_experiments : "testada por"
    rc_hypotheses ||--o{ rc_experiments : "falseada por"
    rc_experiments ||--o{ rc_experiment_results : "produz"
    rc_evidence_units ||--o{ rc_experiment_results : "comprova resultado"
```

### 2.2 Tabelas Auxiliares de Integridade & Governança
- **`rc_independence_groups`**: `id`, `tenant_id`, `project_id`, `group_key`, `entity_label`, `platform`, `created_at` · `UNIQUE (project_id, group_key)`, `UNIQUE (id, tenant_id, project_id)`.
- **`rc_consent_records`** *(LGPD)*: `id`, `tenant_id`, `project_id`, `consent_code`, `consent_version`, `controller_name`, `processor_name`, `purpose_scope`, `granted_at`, `expires_at`, `revoked_at`, `status` (`active|revoked|expired`), `UNIQUE (id, tenant_id, project_id)`, `UNIQUE (project_id, consent_code)`.
- **`rc_coding_runs`** *(reprodutibilidade)*: `id`, `tenant_id`, `project_id`, `study_id`, `coder_id`, `coder_kind` (`lexical|tfidf_loo|llm_a|llm_b|human`), `reliability_tier` (`machine_machine|human_machine|human_human`), `model_version`, `prompt_hash`, `taxonomy_version`, `config_json`, `input_hash`, `created_at` · `UNIQUE (id, tenant_id, project_id, study_id)`.

### 2.3 As 10 Tabelas Canônicas do Evidence Layer (com FKs Compostas Explícitas)

#### 1) `rc_sources` — Origem Metodológica, Base Legal LGPD & Permissão
Separa explicitamente origem (`origin_class`), meio (`medium`), base legal (`legal_basis`), licença e status de autorização (`DEFAULT 'pending_review'`):
```sql
CREATE TABLE rc_sources (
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
  permission_status     VARCHAR(24) NOT NULL DEFAULT 'pending_review'
                          CHECK (permission_status IN ('pending_review','approved_internal','approved_commercial','restricted','quarantined','revoked')),
  license_terms         VARCHAR(120) NOT NULL,
  retention_days        INTEGER NOT NULL DEFAULT 365 CHECK (retention_days > 0),
  retention_expires_at  TIMESTAMPTZ NULL,
  privacy_tier          VARCHAR(20) NOT NULL DEFAULT 'pseudonymized' CHECK (privacy_tier IN ('raw_pii','pseudonymized','anonymized')),
  participant_pseudonym VARCHAR(80) NULL, -- pseudonimizado != anonimizado (ANPD)
  segment_tag           VARCHAR(60) NULL,
  pii_redacted_at       TIMESTAMPTZ NULL,
  created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (legal_basis <> 'consent' OR consent_record_id IS NOT NULL),
  UNIQUE (id, tenant_id, project_id),
  UNIQUE (id, tenant_id, project_id, study_id),
  FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE,
  FOREIGN KEY (independence_group_id, tenant_id, project_id) REFERENCES rc_independence_groups(id, tenant_id, project_id) ON DELETE RESTRICT,
  FOREIGN KEY (consent_record_id, tenant_id, project_id) REFERENCES rc_consent_records(id, tenant_id, project_id) ON DELETE RESTRICT
);
```

#### 2) `rc_source_snapshots` — Snapshots Imutáveis (Append-Only)
`UNIQUE (source_id, content_sha256)` preserva ocorrências de fontes distintas com conteúdo idêntico (índice não-único em `(project_id, content_sha256)` detecta duplicidade cross-source). Trigger `BEFORE UPDATE OR DELETE` bloqueia mutações exceto transição controlada de eliminação legal (`erasure_status = 'erased'`).
```sql
CREATE TABLE rc_source_snapshots (
  id                SERIAL PRIMARY KEY,
  tenant_id         INTEGER NOT NULL,
  project_id        INTEGER NOT NULL,
  source_id         INTEGER NOT NULL,
  content_sha256    CHAR(64) NOT NULL,
  artifact_uri      VARCHAR(500) NULL, -- criptografado em repouso, acesso restrito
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
);
```

#### 3) `rc_evidence_units` — Unidades Citáveis, `directness` & `pgvector` Versionado
- `unit_code` gerado por sequence/contador transacional por estudo (zero colisão concorrente).
- `UNIQUE (snapshot_id, content_hash)` preserva ocorrências idênticas entre fontes independentes (`duplicate_cluster_id` apenas sinaliza repetição para análise).
- `embedding` fixado na v1 em `vector(1536)` + `embedding_model = 'text-embedding-3-small'` (`CHECK (embedding IS NULL OR (embedding_model IS NOT NULL AND embedding_generated_at IS NOT NULL))`).
```sql
CREATE TABLE rc_evidence_units (
  id                      SERIAL PRIMARY KEY,
  tenant_id               INTEGER NOT NULL,
  project_id              INTEGER NOT NULL,
  study_id                INTEGER NOT NULL,
  source_id               INTEGER NOT NULL,
  snapshot_id             INTEGER NOT NULL,
  independence_group_id   INTEGER NOT NULL,
  unit_code               VARCHAR(24) NOT NULL,
  excerpt_anonymized      TEXT NOT NULL,
  speaker_role            VARCHAR(40) NULL,
  segment_tag             VARCHAR(60) NULL,
  span_locator_json       JSONB NOT NULL DEFAULT '{}'::jsonb,
  directness              VARCHAR(24) NOT NULL DEFAULT 'direct_evidence'
                            CHECK (directness IN ('direct_evidence','indirect_proxy','adjacent_benchmark')),
  relevance_tier          VARCHAR(24) NOT NULL DEFAULT 'core_b2b'
                            CHECK (relevance_tier IN ('core_b2b','adjacent_benchmark','excluded','quarantine')),
  exclusion_reason        VARCHAR(80) NULL,
  epistemic_level         VARCHAR(20) NOT NULL DEFAULT 'E1_observed',
  duplicate_cluster_id    VARCHAR(64) NULL,
  embedding               vector(1536) NULL,
  embedding_model         VARCHAR(64) NULL,
  embedding_generated_at  TIMESTAMPTZ NULL,
  content_hash            VARCHAR(64) NOT NULL,
  created_at              TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (embedding IS NULL OR (embedding_model = 'text-embedding-3-small' AND embedding_generated_at IS NOT NULL)),
  UNIQUE (study_id, unit_code),
  UNIQUE (snapshot_id, content_hash),
  UNIQUE (id, tenant_id, project_id, study_id),
  FOREIGN KEY (source_id, tenant_id, project_id, study_id) REFERENCES rc_sources(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
  FOREIGN KEY (snapshot_id, tenant_id, project_id) REFERENCES rc_source_snapshots(id, tenant_id, project_id) ON DELETE CASCADE,
  FOREIGN KEY (independence_group_id, tenant_id, project_id) REFERENCES rc_independence_groups(id, tenant_id, project_id) ON DELETE RESTRICT
);
```

#### 4) `rc_coded_signals` (Imutável) + `rc_signal_adjudications` & `rc_citation_reviews`
- `rc_coded_signals` guarda exclusivamente as **codificações originais e imutáveis** de cada rodada (`coding_run_id`). **É proibido mutar `rc_coded_signals` na adjudicação.**
- `rc_signal_adjudications` guarda a resolução humana de planos VoC para uso na síntese analítica.
- `rc_citation_reviews` trata separadamente os pares `MODEL_CITATION` (`claim_id <-> evidence_unit_id`, veredito `supported|partially_supported|not_supported|contradicted`).
```sql
CREATE TABLE rc_coded_signals (
  id               SERIAL PRIMARY KEY,
  tenant_id        INTEGER NOT NULL,
  project_id       INTEGER NOT NULL,
  study_id         INTEGER NOT NULL,
  coding_run_id    INTEGER NOT NULL,
  evidence_unit_id INTEGER NOT NULL,
  voc_plane        VARCHAR(32) NOT NULL,
  jtbd_dimension   VARCHAR(40) NULL,
  score_auxiliary  FLOAT NOT NULL DEFAULT 0.0, -- sinal auxiliar; nunca substitui evidencia
  created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (coding_run_id, evidence_unit_id),
  FOREIGN KEY (coding_run_id, tenant_id, project_id, study_id) REFERENCES rc_coding_runs(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
  FOREIGN KEY (evidence_unit_id, tenant_id, project_id, study_id) REFERENCES rc_evidence_units(id, tenant_id, project_id, study_id) ON DELETE CASCADE
);

CREATE TABLE rc_signal_adjudications (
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
);
```

#### 5) `rc_claims` + Relação Canônica Única `rc_claim_evidence_units` (Invariante Física)
Elimina a triplicação de relações: `rc_claim_evidence_units` é a **única associação** entre `rc_claims` e `rc_evidence_units` (`role IN ('support','counter')`), com exatamente 1 vínculo `is_primary = true` (quando definido) e `n_direct_sources` / `n_independence_groups` calculados por consulta/view (`vw_rc_claim_metrics` criada `WITH (security_invoker = true)` para respeitar RLS sob `prisma_app_rw`), nunca por contador solto sujeito a deriva.
```sql
CREATE TABLE rc_claims (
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
  confidence_aux  FLOAT NOT NULL DEFAULT 0.5, -- score heuristico calibrado auxiliar
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (study_id, claim_code),
  UNIQUE (id, tenant_id, project_id, study_id),
  FOREIGN KEY (study_id, tenant_id, project_id) REFERENCES persona_studies(id, tenant_id, project_id) ON DELETE CASCADE
);

CREATE TABLE rc_claim_evidence_units (
  id               SERIAL PRIMARY KEY,
  tenant_id        INTEGER NOT NULL,
  project_id       INTEGER NOT NULL,
  study_id         INTEGER NOT NULL,
  claim_id         INTEGER NOT NULL,
  evidence_unit_id INTEGER NOT NULL,
  role             VARCHAR(16) NOT NULL CHECK (role IN ('support','counter')),
  is_primary       BOOLEAN NOT NULL DEFAULT false,
  weight           FLOAT NOT NULL DEFAULT 1.0,
  UNIQUE (claim_id, evidence_unit_id),
  UNIQUE (id, tenant_id, project_id, study_id, role),
  FOREIGN KEY (claim_id, tenant_id, project_id, study_id) REFERENCES rc_claims(id, tenant_id, project_id, study_id) ON DELETE CASCADE,
  FOREIGN KEY (evidence_unit_id, tenant_id, project_id, study_id) REFERENCES rc_evidence_units(id, tenant_id, project_id, study_id) ON DELETE RESTRICT
);

CREATE UNIQUE INDEX uq_rc_claim_single_primary_support
  ON rc_claim_evidence_units(claim_id) WHERE is_primary = true AND role = 'support';
```

**Duas funções de trigger separadas e seguras (Postgres `DEFERRABLE INITIALLY DEFERRED`):**
```sql
CREATE OR REPLACE FUNCTION fn_rc_claims_require_support() RETURNS trigger AS $$
BEGIN
  IF EXISTS (SELECT 1 FROM rc_claims WHERE id = NEW.id)
     AND NOT EXISTS (
       SELECT 1 FROM rc_claim_evidence_units WHERE claim_id = NEW.id AND role = 'support'
     ) THEN
    RAISE EXCEPTION 'PRISMA_INVARIANT_VIOLATION: rc_claim % sem evidence_unit de suporte', NEW.id;
  END IF;
  RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE CONSTRAINT TRIGGER trg_rc_claims_require_support
  AFTER INSERT OR UPDATE ON rc_claims
  DEFERRABLE INITIALLY DEFERRED
  FOR EACH ROW EXECUTE FUNCTION fn_rc_claims_require_support();

CREATE OR REPLACE FUNCTION fn_rc_claim_ev_units_guard_support() RETURNS trigger AS $$
BEGIN
  IF EXISTS (SELECT 1 FROM rc_claims WHERE id = OLD.claim_id)
     AND NOT EXISTS (
       SELECT 1 FROM rc_claim_evidence_units WHERE claim_id = OLD.claim_id AND role = 'support'
     ) THEN
    RAISE EXCEPTION 'PRISMA_INVARIANT_VIOLATION: remocao/rebaixamento deixaria rc_claim % sem suporte', OLD.claim_id;
  END IF;
  RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE CONSTRAINT TRIGGER trg_rc_claim_ev_units_guard_support
  AFTER UPDATE OF role OR DELETE ON rc_claim_evidence_units
  DEFERRABLE INITIALLY DEFERRED
  FOR EACH ROW EXECUTE FUNCTION fn_rc_claim_ev_units_guard_support();
```
*(No ambiente unitário SQLite, toda criação/remoção passa obrigatoriamente por `ResearchCoreClaimRepository` com validação transacional explícita antes e depois do `flush`.)*

#### 6) `rc_counter_evidence` — Análise & Resolução de Contrapontos (Sem Duplicar Vínculo)
Referencia exclusivamente um vínculo `role='counter'` em `rc_claim_evidence_units` via FK composta:
```sql
CREATE TABLE rc_counter_evidence (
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
);
```

#### 7) `rc_hypotheses`, 8) `rc_decisions` + `rc_decision_claims`, 9) `rc_experiments`, 10) `rc_experiment_results`
- **`rc_hypotheses`:** `id`, `tenant_id`, `project_id`, `study_id`, `hypothesis_code` (`UNIQUE(study_id, hypothesis_code)`), `claim_id` (FK composta nullable -> `rc_claims`), `statement`, `falsification_criteria`, `epistemic_level`, `status` (`open|testing|supported|refuted`), `created_at` · `UNIQUE (id, tenant_id, project_id, study_id)`.
- **`rc_decisions`:** `id`, `tenant_id`, `project_id`, `study_id`, `decision_code` (`UNIQUE(study_id, decision_code)`), `title`, `statement`, `owner_role`, `impact_level` (`low|medium|high`), `reversibility` (`reversible|costly|irreversible`), `epistemic_ceiling`, `status` (`proposed|approved|needs_review|superseded`), `created_at` · `UNIQUE (id, tenant_id, project_id, study_id)` *(sem `required_experiment_id` circular)*.
- **`rc_decision_claims` (junção normalizada substituindo `linked_claim_ids_json`):** `decision_id`, `claim_id`, `tenant_id`, `project_id`, `study_id`, FKs compostas para `rc_decisions` e `rc_claims`.
- **`rc_experiments` (desenho reprodutível):** `id`, `tenant_id`, `project_id`, `study_id`, `experiment_code` (`UNIQUE(study_id, experiment_code)`), `hypothesis_id` (FK composta -> `rc_hypotheses`), `decision_id` (FK composta -> `rc_decisions`), `design_type` (`pilot_test|controlled_experiment|observational`), `analysis_unit`, `control_group_desc`, `randomization_method`, `population_criteria`, `target_sample_n`, `sample_rationale`, `baseline_value DOUBLE PRECISION`, `mde_value DOUBLE PRECISION`, `statistical_power DOUBLE PRECISION`, `alpha_level DOUBLE PRECISION`, `primary_metric_name`, `metric_unit`, `metric_denominator`, `observation_window_days`, `success_threshold_operator` (`>=|<=|>|<`), `success_threshold_value DOUBLE PRECISION`, `pre_analysis_plan_uri`, `started_at`, `ended_at`, `deviations_log`, `status` · `UNIQUE (id, tenant_id, project_id, study_id)`.
- **`rc_experiment_results` (comprovação obrigatória e protegida):**
  ```sql
  CREATE TABLE rc_experiment_results (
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
  );
  ```
  Trigger adicional em `rc_experiment_results` (`BEFORE INSERT OR UPDATE`) verifica que, quando `outcome = 'validated'`, a `proof_evidence_unit_id` pertence a uma `rc_sources` com `permission_status IN ('approved_internal','approved_commercial')` e `origin_class IN ('primary_research','internal_operational')`.

---

## 3. Migração Expand-and-Contract, Quarentena Legada & Rollback Seguro

### 3.1 Mapeamento Legado <-> Research Core & Outbox de Projeção

| Tabela Legada | Destino `rc_*` | Regra de Projeção (`ResearchCoreProjector` + `rc_projection_outbox`) |
| --- | --- | --- |
| `prisma_evidence` | `rc_sources` + `rc_source_snapshots` + `rc_evidence_units` | Novas unidades aprovadas em `rc_*` projetam para `prisma_evidence` via outbox idempotente (`pending\|synced\|failed`, `retry_count`, `last_error`) |
| `prisma_claims` (com evidência) | `rc_claims` + `rc_claim_evidence_units` | `ResearchCoreProjector` sincroniza `prisma_claims` mantendo rotas v1/v2 ativas |
| `prisma_claims` (0 evidências) | **`rc_legacy_unbacked_claims`** *(quarentena)* | **Nunca** promovidos automaticamente a `rc_hypotheses`; preservados com texto e origem para triagem humana |
| `prisma_annotations` | `rc_coded_signals` + `rc_signal_adjudications` | Preserva runs originais separados de rótulos adjudicados |
| `prisma_evidence_nodes` / `edges` (`fase18`) | Projeção materializada do grafo `rc_*` | Falha na projeção não perde dado em `rc_*`: marca `rc_projection_outbox.status = 'failed'` para retentativa determinística |

### 3.2 Política de Rollback Não-Destrutivo
- **Padrão obrigatório: Forward-Fix.** Em caso de incidente após a migration `fase19`, desativam-se os endpoints/flags de escrita do Research Core mantendo as tabelas `rc_*` intactas para auditoria e correção adiante.
- **Trava anti-destruição no `downgrade()` da `fase19`:** o `downgrade()` executa verificação prévia contando linhas em `rc_sources`, `rc_evidence_units`, `rc_signal_adjudications`, `rc_claims` e `rc_experiment_results`. Se existir qualquer registro exclusivo sem backup/exportação verificada (`PRISMA_ALLOW_EXPORTED_DOWNGRADE_SHA256`), o `downgrade()` **aborta com exceção explícita** para impedir perda de histórico novo.

---

## 4. Governança LGPD & Proteção de Dados Brutos

1. **Separação conceitual obrigatória (ANPD):** `participant_pseudonym` é dado pessoal pseudonimizado, **não** dado anonimizado. Somente `excerpt_anonymized` após redação de identificadores diretos e indiretos entra no pipeline de análise.
2. **Estado inicial restritivo:** toda fonte nasce com `permission_status = 'pending_review'`. Sínteses comerciais (`G2`/`G3` e exportação ao cliente) filtram estritamente `permission_status = 'approved_commercial'` (uso interno aceita `approved_internal`).
3. **Armazenamento e acesso aos snapshots brutos (`rc_source_snapshots`):**
   - Artefatos brutos (`artifact_uri`) armazenados em bucket/cofre privado criptografado em repouso (AES-256/KMS), separados do código e inacessíveis ao frontend.
   - Leitura auditada em `audit_log` (quem acessou, quando e finalidade).
   - **Revogação & Eliminação:** revogar `rc_consent_records.status = 'revoked'` marca todas as `rc_sources` vinculadas como `permission_status = 'revoked'`, apaga o artefato bruto (`erasure_status = 'erased'`), invalida unidades dependentes no Evidence Graph (`propagate_node_invalidation`) e bloqueia futuras sínteses.
4. **Controlador, Operador & Provedores Externos de LLM:**
   - VRTICE/Cliente atua conforme contrato de Controlador/Operador documentado no `rc_consent_records`.
   - **Regra sobre provedores externos:** Langfuse self-host protege apenas telemetria/observabilidade interna — **não** torna privado o payload enviado a provedores externos de LLM (Gemini/OpenAI). Portanto, **snapshots brutos (`rc_source_snapshots`) jamais são enviados a APIs externas de LLM**; apenas `rc_evidence_units.excerpt_anonymized` pós-redação e sob política de zero-retention/DPA.

---

## 5. Confiabilidade Estatística, Adjudicação & Revisão de Citações (Fluxo Separado)

```mermaid
sequenceDiagram
    actor Pesquisador as Pesquisador VRTICE
    participant Ingest as POST /primary-ingestion
    participant LGPD as Redactor + Vault + Consent Check
    participant DB as Neon (rc_* + RLS)
    participant Runs as rc_coding_runs + rc_coded_signals (Imutavel)
    participant Adj as /adjudication (VoC)
    participant Cit as /citation-reviews (MODEL_CITATION)

    Pesquisador->>Ingest: Envia entrevista (JSON/MD/PDF) + Idempotency-Key + consent_record_id
    Ingest->>LGPD: Valida formato, redige PII e grava snapshot criptografado
    LGPD->>DB: Grava rc_sources (pending_review -> approved_internal) + rc_evidence_units
    DB->>Runs: Executa coder_a e coder_b -> grava runs originais imutaveis
    Runs-->>DB: Calcula alpha ORIGINAL (n_units, distribuicao, missing, IC, tier)
    Pesquisador->>Adj: GET/POST /adjudication/{evidence_unit_id}/resolve -> grava rc_signal_adjudications
    Note over Runs,Adj: Adjudicacao NUNCA altera rc_coded_signals nem infla o alpha original
    Pesquisador->>Cit: GET/POST /citation-reviews/{id}/resolve (16 pares MODEL_CITATION)
```

### 5.1 Regras Estatísticas Invioláveis
1. **Alpha usa apenas codificações originais (`rc_coded_signals`):** o cálculo de Krippendorff's alpha lê **exclusivamente** pares originais de `rc_coded_signals` antes de qualquer adjudicação humana. A tabela `rc_signal_adjudications` produz o conjunto analítico final para a síntese, jamais um novo alpha retroativo.
2. **Níveis distintos de confiabilidade (`reliability_tier`):**
   - `machine_machine` (ex.: `lexical` vs `tfidf_loo`): diagnóstico interno de consistência algorítmica; **não** comprova reprodutibilidade humana para `G3`.
   - `human_machine` / `human_human`: obrigatório para validação metodológica de taxonomia em estudos `G3`.
3. **Suficiência & transparência:** todo payload de alpha reporta `{alpha, n_units, n_coders, reliability_tier, category_distribution, missing_rate, confidence_interval_95, sample_sufficient}`. Se `n_units < 20` ou `missing_rate > 0.15`, sinaliza `sample_sufficient = false` (impedindo promoção artificial por amostra minúscula).
4. **Fluxo isolado para os 16 pares `MODEL_CITATION`:** armazenados em `rc_citation_reviews` (`claim_id`, `evidence_unit_id`, `reviewer_kind`, `reviewer_id`, `verdict IN ('supported','partially_supported','not_supported','contradicted')`, `rationale`, `reviewed_at`) e expostos em `/citation-reviews`, sem misturar com planos VoC.

---

## 6. Quality Gates Metodológicos & Matriz Risco × Incerteza (Decision Loop)

### 6.1 Gates por Módulo (Revisados — P0.6)

| Módulo | Critério Corrigido |
| --- | --- |
| **M1 · Coleta & LGPD** | `origin_class`, `medium`, `legal_basis` e `permission_status` explícitos; fontes `pending_review`, `restricted`, `quarantined` ou `revoked` nunca entram em síntese comercial |
| **M2 · Integridade de Filtragem** | **Não exige `excluded == 0`**: exige 100% de registros excluídos com `exclusion_reason` pré-registrado, contabilização transparente do denominador no `corpus_manifest` e zero alteração post-hoc de critério sem nova versão |
| **M3 · Concentração & Independência** | Separa canal de coleta (`origin_class='primary_research'` pode ter >50% via entrevistas mantendo participantes independentes via `rc_independence_groups`) de viés de plataforma passiva (`market_scan` mantém trava anti-monocultura de fonte digital) |
| **M4 · Directness & Corroboração** | `directness` (`direct_evidence\|indirect_proxy\|adjacent_benchmark`) desacoplado do nome da plataforma; `E2_corroborated` exige `>= 2` grupos independentes distintos com `directness='direct_evidence'` |
| **M5 · Confiabilidade & Semântica** | `G2` exige `alpha >= 0.667` com `sample_sufficient=true` e 0 erros em `coherence_auditor` (23 checks) + `prisma-eval`; `G3` exige confiabilidade humana (`human_human`/`human_machine`, `alpha >= 0.80`) + revisão de citações limpa |
| **M6 · Uso de Rótulos** | `Exploratório` = hipóteses/achados digitais ou `n` inicial; `Corroborado` = múltiplos grupos independentes diretos; **`Validado`** = exclusivamente após prova empírica (`rc_experiment_results.outcome='validated'` com `proof_evidence_unit_id` Classe A/B ou evidência primária suficiente — **1 entrevista real NÃO valida persona/preço/oferta**) |

### 6.2 Matriz Risco × Incerteza (P0.7)
- `low` impacto + `reversible` -> decisão pode ser executada sob monitoramento sem bloquear em experimento formal.
- `high` impacto **OU** `irreversible` (ex.: precificação R$ 800, reposicionamento central, promessa comercial) com `epistemic_level` em `E3–E5` -> experimento formal em `rc_experiments` obrigatório antes da decisão (`experiment_requirement_status = 'required_pending'`).

---

## 7. Contratos REST (`/primary-ingestion`, `/adjudication`, `/citation-reviews`, `/field-kit`)

- `POST /api/prisma/studies/{study_id}/primary-ingestion`
  - **Idempotência:** aceita header `Idempotency-Key`; reenvio com mesmo key+hash retorna `200` com o recurso já criado; mesmo key com payload diferente retorna `409 Conflict`.
  - **Validação por `medium` (substitui `< 12 chars`):** `interview_transcript` exige estrutura mínima de turnos/falas, idioma detectado (`pt`/`en`/`es`) e >= 150 caracteres úteis pós-extração Docling/Markdown; `crm_export` exige schema tabular válido.
  - **Segurança:** executa bootstrap transacional RLS (`set_config` `app.tenant_id` -> `_owned_study` -> `set_config` `app.project_id`); retorna `source_id`, `snapshot_id`, `permission_status='pending_review'`, `evidence_units_created`, `coding_run_ids`, `alpha_original` (com metadados de suficiência) e `outbox_status`.
- `GET /api/prisma/studies/{study_id}/adjudication` e `POST /api/prisma/studies/{study_id}/adjudication/{evidence_unit_id}/resolve`
  - Opera exclusivamente sobre divergências de planos VoC gravando `rc_signal_adjudications` (**não altera `rc_coded_signals` nem o alpha original**).
- `GET /api/prisma/studies/{study_id}/citation-reviews` e `POST /api/prisma/studies/{study_id}/citation-reviews/{review_id}/resolve`
  - Fluxo dedicado para os 16 pares `MODEL_CITATION` e revisões `claim <-> evidence_unit` com `verdict IN ('supported','partially_supported','not_supported','contradicted')`.
- `GET /api/prisma/studies/{study_id}/field-kit`
  - Roteiro JTBD + termo LGPD versionado (`rc_consent_records` template) + progresso 4×3 tratado explicitamente como *desenho exploratório inicial* (Malterud), não prova de saturação.

---

## 8. Sequência Incremental de Entrega (8 Etapas) & Critérios de Prova Ponta a Ponta

> **Escopo mantido fora da Fase 1:** Offer Intelligence/ClickBank, 10 agentes especialistas, DSPy, scrapers de anúncios, migração do Swipe File (ChromaDB) e nova UI Cockpit ficam bloqueados até conclusão das 8 etapas abaixo (Langfuse self-host + golden set humano de ~30 claims antes de Ragas + spike LangGraph comparativo após prova de 1 entrevista).

| Etapa | Entrega | Critério de Aceite Objetivo |
| --- | --- | --- |
| **1** | Schema `rc_*` + migration aditiva `fase19` | FKs compostas, índices, RLS (`FORCE`), triggers separados e `downgrade()` bloqueante aprovados em **PostgreSQL** |
| **2** | Isolamento multi-tenant | Todos os 8 testes PostgreSQL da Seção 1.4 passando sob role `prisma_app_rw` |
| **3** | Ingestão, Snapshot & LGPD | Snapshot bruto criptografado/append-only + `permission_status='pending_review'` + redação PII validada |
| **4** | `rc_evidence_units` & `pgvector` | Unidades citáveis com `unit_code` seguro, localizadores e embeddings `vector(1536)` versionados |
| **5** | Codificação independente | `rc_coding_runs` + `rc_coded_signals` imutáveis; alpha calculado só sobre originais + métricas de suficiência |
| **6** | Adjudicação & Revisão de Citações | `/adjudication` (VoC) e `/citation-reviews` (16 pares) operando em fluxos independentes |
| **7** | Governança, Outbox & Projeção | Gates M1–M6, `GovernanceFactsRegistry`, `rc_projection_outbox` e `fase18` coerentes |
| **8** | Prova ponta a ponta (1 entrevista real) | 1 entrevista real VRTICE percorre CLI + API provando que **o pipeline técnico está operacional** (sem declarar estudo `Validado`) |

### Critérios Adicionais Obrigatórios na Prova Ponta a Ponta (Etapa 8)
1. Transação com `tenant_id` inválido ou ausente não consegue persistir nem ler dados (`42501` / `0` linhas).
2. Evidência não consegue apontar para `rc_sources` ou `rc_source_snapshots` de outro estudo ou projeto (FK composta falha no DB).
3. Exclusão ou alteração do último vínculo `role='support'` de um `rc_claims` é recusada no commit pelo trigger `fn_rc_claim_ev_units_guard_support`.
4. Fonte em `permission_status='pending_review'` (ou `'revoked'`) é bloqueada de aparecer em síntese comercial.
5. Gravar uma decisão em `rc_signal_adjudications` **não** altera os registros de `rc_coded_signals` nem modifica o valor do `krippendorff_alpha` original.
6. Entrevista com insuficiência de unidades (`n_units < 20`) retorna `sample_sufficient = false` e não gera indicador artificial de confiabilidade.
7. `rc_experiment_results` com `outcome = 'validated'` sem `proof_evidence_unit_id` válido (ou com fonte não aprovada) é recusado no banco.
8. Falha simulada na projeção para `prisma_evidence` / `fase18` registra `rc_projection_outbox.status = 'failed'` sem perder dados de `rc_*` e permite retentativa bem-sucedida.
9. Tentativa de rollback (`alembic downgrade`) quando existem dados exclusivos em `rc_*` é recusada pela trava de segurança sem exportação verificada.
