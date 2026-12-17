# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PRISMA 2.0 (Fases 1–5) implementado e validado localmente (`verify-fast` VERDE)** sobre `HEAD = 5ab6f2f`, com Neon em `fase18_prisma_evidence_graph`, Data Lake com `10.620` relatos PT-BR e Estudo `#289` reconstruindo `#287`. Próximo foco: **`@release-audit` + commit seletivo**, saneamento do filtro B2B no `GooglePlayReviewsCollector` e evolução de UI VRTICE / coleta Classe A.

## 2. Marcos e Sprints Concluidos Recentemente
- [Sprints T1 (`1f7b13c`) & T2+T3 (`9c9aa88`)] Fundação v2, `brand_memory`, `decisions`, `brand_health` e `overview_v2`.
- [Backend v2 `copilot_v2` (`eba515a`) & Trilha CI (`5ab6f2f`)] `alembic fase17`, `/api/copilot/*` e `verify-fast` global `exit 0`.
- [PRISMA 2.0 · Fases 1 + 1B] `lang_gate` PT-BR, Query Planner, Research Charter (AAPOR 2026), Evidence Graph (`fase18` Neon), Quality Gate `G0–G3`, `ADR-05` & `ADR-08`.
- [PRISMA 2.0 · Fase 2 + Escala 10k] YouTube paginado, Google Play Reviews paginado, Reddit Arctic Shift/PRAW, OpenAlex/IBGE/Sebrae, Ingestor Classes A/B -> `10.620` registros Silver (`es: 0`).
- [PRISMA 2.0 · Fases 3 + 4] Coletores comerciais (`reclame_aqui_deep`, `ecommerce_reviews`, `gmaps_reviews`), Especialistas Domínios I–V (`D01–D15`), Radar 3 Níveis e Decision Loop causal.
- [PRISMA 2.0 · Fase 5] Strategic Intelligence Book (`4 Peças · 11 Partes`, Markdown/HTML/PDF VRTICE), 4 rotas `/strategic-book*` e Reconstrução Auditada Estudo `#289` (`parent_study_id=287`).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [Git / Deploy P0] Rodar `@release-audit` e commitar seletivamente os arquivos do PRISMA 2.0 (`alembic/`, `modules/`, `routers/`, `scripts/`, `tests/`, `.agents/memory/*`) — nunca usar `git add .` nem incluir `data/`/`storage/` ou `database/swipe_profiles_audit_s3.json`.
- [Dados / Precisão P1] Filtrar apps homônimos B2C no `GooglePlayReviewsCollector` (`genreId`/palavras de exclusão para impedir `Asana Rebel: Yoga`, `Bling - Bate-papo por vídeo` e fintechs B2C no ranking por engajamento) e re-amostrar `#289`.
- [Pesquisa Primária P1] Coletar 8–12 entrevistas reais + MaxDiff via `/primary-ingestion` para elevar Estudo `#289` de `G1_EXPLORATORY` (`market_scan`) para `G2_CORROBORATED` / `G3_DECISION_VALIDATED`.
- [Frontend / Cockpit P2] O protótipo anterior da Etapa 03 foi rejeitado por perda de identidade; desenhar o Cockpit vivo VRTICE consumindo `/strategic-book*` e `/decision-loop/*` só após alinhamento visual no `/plan /grill-me`.
- [Quota YouTube P2] YouTube Data API v3 atinge HTTP 429 diário em busca (fallback Serper `/videos` segura coleta, mas vale monitorar).

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Ordem de importação ORM:** sempre importar `database.models` antes de `database.marco_zero_models` para evitar import circular em `LibraryItem`.
- **SQLAlchemy 2.0 em `alembic/env.py`:** `connection.commit()` explícito necessário fora do modo `verify` ao rodar migrações online.
- **Limites de coluna no Postgres:** `PrismaEvidence.content_hash` é `String(40)` (truncar SHA-256 em `[:40]`); `PersonaStudy.platforms_config` é `NOT NULL`.
- **Contratos legados PRISMA:** `DATA_GOVERNANCE_MATRIX` em `sources.py` exige `len == 9` (`EXTENDED_GOVERNANCE_MATRIX` recebe fontes extras); `test_prisma_phase1_integrity.py` faz monkeypatch em `sources._serper_search` com `num=` keyword-only.
- **Clean-up pós-`verify-fast`:** testes legados modificam 3 JSONs em `data/` (`tenant_2.json`, `simulator_leads.json`, `tenant_15.json`) — restaurar via `git checkout -- ...` após rodar `verify-fast`.
