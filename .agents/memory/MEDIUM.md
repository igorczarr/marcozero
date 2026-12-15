# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **Sprints T2 e T3 Backend** concluídas no working tree (`16/16` pytest, `ruff exit 0`), com **`[GATE-ETAPA-03]` travado** aguardando sessões reais no protótipo A/B. Próximo bloco backend sem UI: **Copilot v2 (`copilot_v2.py`)** + execução da **Etapa 03** com usuários reais.

## 2. Marcos e Sprints Concluidos Recentemente
- [Avatar IG Durável (`9ec6038`) & Trilha 0 P0 (`182aae6`)] Proxy `no-store`, `MZ-P0-01`..`04` e sync `/dashboard/conteudo`.
- [Marco Zero 2.0 — Entregas 01 a 04] `PRODUCT_STRATEGY_VISION` → `EXPERIENCE_BLUEPRINT` (v1.1) → `PRD_MASTER` (v1.0) → `ARQUITETURA_E_PLANO_TECNICO` (v1.0).
- [Sprint T1 — Fundação Técnica (`1f7b13c`)] `apiFetch` `AbortController`, WCAG `#6E5020`, `resolve_authorized_tenant` em 6 routers, `ActiveClientContext` em 10 telas, ADR-04, `marco_zero_2_models.py` e `fase10_marco_zero_2_canonical.py`.
- [Kit Etapa 03 (`brain\f5770ccf-...`)] `ETAPA_03_KIT_VALIDACAO_EMPIRICA.md`, `etapa03_prototipo_navegavel_ab.html`, `etapa03_planilha_coleta.csv` e `etapa03_analisar_resultados.py`.
- [Sprint T2 — Brand Memory Backend (Working Tree)] `modules/brand_memory/*`, `routers/brand_memory_v2.py`, `scripts/backfill_brand_memory.py` e `tests/test_sprint_t2_brand_memory_backend.py`.
- [Sprint T3 — Estratégia, Brand Health & Overview Backend (Working Tree)] `modules/strategy_v2/*`, `routers/decisions.py`, `routers/brand_health.py`, `routers/overview_v2.py` e `tests/test_sprint_t3_strategy_health_overview.py` (`16/16` pytest, `0` erros ruff).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [Gate 0 / Push] Commits locais (`0cf52e8`, `9ec6038`, `182aae6`, `1f7b13c`) + Sprints T2/T3 Backend no working tree aguardando `@release-audit` e staging explícito (~679 entradas sujas em `data/`/`storage/`).
- [Gate Etapa 03] Executar Rodadas 1–2 reais com o protótipo A/B e consolidar em `etapa03_analisar_resultados.py` antes de criar qualquer tela 2.0 ou atualizar `LONG.md`.
- [Próximo Backend 2.0 (sem UI até Gate)] **`copilot_v2.py`** (`/api/copilot/preview`, `/execute` com `Idempotency-Key`, `/operations/{key}` pós-timeout, `/undo`).
- [P2 — Trilha Manutenção CI] `verify-fast` sai com código `1` por legado: `tests/test_fase1_flow.py:23` (`ASAAS_WEBHOOK_TOKEN`), `5` testes legados desatualizados e ~1.560 alertas pré-existentes de `ruff`.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- `accessible_tenants` já inclui `WorkspaceMember` ativos; centralizar `resolve_scoped_tenant_http` evita duplicar blocos RBAC nos roteadores v2.
- Em `brand_health_service`, `LinkpageEvent` deve filtrar `is_bot == False` e `is_test == False`, exibindo `Dados insuficientes` em vez de nota baixa quando não há canal conectado.
- `PersonaStudy` requer `platforms_config` NOT NULL em fixtures de teste ao semear `PrismaSuggestion`.
