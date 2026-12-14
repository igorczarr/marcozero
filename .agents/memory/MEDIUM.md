# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **Sprint T1 — Fundação Técnica (Fase 03)** concluída no working tree com testes e build verdes (sem `git commit`/`git push`). Próximo marco: revisão pelo PM + `@release-audit` dos pacotes locais (`0cf52e8`, `9ec6038`, `182aae6`, Sprint T1) e execução da **Etapa 03 (Validação Empírica)** (`[GATE-ETAPA-03]`) antes de iniciar **Sprint T2** (Brand Memory Governada + Backfill).

## 2. Marcos e Sprints Concluidos Recentemente
- [Estabilidade PRISMA & StyleMemory (`0cf52e8`)] Heartbeat/boot recovery no worker PRISMA, `#284` marcado `error`, `409` amigável no `StudyFormModal`, `StyleMemoryStore` híbrido e `pyproject.toml`.
- [Avatar IG Durável (`9ec6038`)] Cache-bust `?v={hash8}`, `/avatar-proxy` com `no-store` anti-cross-tenant-leak e sync `TopBar` <-> `ActiveClientContext`.
- [Auditoria 03 Concluída] Ambiente isolado Opção B (`8010`/`3010`), 39/39 rotas × 4 viewports + 15 capturas, `03_ATLAS_VISUAL_MARCO_ZERO.md` e `03_MATRIZ_UX_UI_MARCO_ZERO.md`.
- [Trilha 0 Hotfix P0 (`182aae6`)] `MZ-P0-01`..`04` + sync em `/dashboard/conteudo` e `test_trilha0_p0_security_and_billing.py` (`4/4 passed`; pendente de revisão/push pelo PM).
- [Marco Zero 2.0 — Entregas 01 a 04] `PRODUCT_STRATEGY_VISION` → `EXPERIENCE_BLUEPRINT` (v1.1) → `PRD_MASTER` (v1.0) → `ARQUITETURA_E_PLANO_TECNICO` (v1.0, Sprints `T1`–`T6`).
- [Sprint T1 — Fundação Técnica (Working Tree)] `apiFetch` com `AbortController` `15s`, WCAG `#6E5020`, `resolve_authorized_tenant` em 6 routers, `ActiveClientContext` nas 10 telas restantes sem falsos sucessos/telas vazias, limpeza ADR-04, `database/marco_zero_2_models.py` e `fase10_marco_zero_2_canonical.py` (`20/20 passed`, `tsc`/`next build` verdes).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [Gate 0 / Push] **Commits `0cf52e8`, `9ec6038`, `182aae6` apenas locais + Sprint T1 no working tree:** aguardando revisão independente do PM, conferência em `localhost` e `@release-audit` antes do `git push` (staging explícito — ~679 entradas sujas em `data/`/`storage/`).
- [Gate Etapa 03 → Sprint T2] Executar **Etapa 03 (Validação Empírica)** antes de criar telas do Marco Zero 2.0; na Sprint T2, criar script idempotente de backfill (`scripts/backfill_brand_memory.py`) e endpoints v2 de Brand Memory.
- [P2 — Manutenção Separada] Redirects temporários (`307`), remoção auditada de `25` componentes órfãos (`18.042` L) e overflow tablet/mobile após estabilização da Etapa 03/06.
- [P2 — Trilha Manutenção CI] **`verify-fast` sai com código `1` por legado:** `tests/test_fase1_flow.py:23` (`ImportError: ASAAS_WEBHOOK_TOKEN`), `5` testes legados desatualizados e ~1.560 alertas pré-existentes de `ruff` (inclui 28 avisos antigos nos 6 routers legados).

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- `require_feature(...)` chama `_check_block` internamente (`access.py`), e `AccessContext.is_consulting` não deve confiar em `self.tier` quando `self.blocked` é verdadeiro.
- `#8A6832` sobre `#EFEBE0` resulta em `4.29:1` (reprovado em texto normal WCAG 2.2 AA); `#6E5020` garante `6.23:1`.
- SQLite em testes exige colunas nullable e `batch_alter_table` na `fase10` + `sa.JSON` nos modelos aditivos antes de expor novos endpoints (expand-and-contract).
