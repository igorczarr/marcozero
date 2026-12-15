# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **Sprints T2 e T3 Backend** concluídas no working tree (`16/16` pytest, `ruff exit 0`, `LONG.md` intacto, zero UI 2.0, **`[GATE-ETAPA-03]` travado**); `HEAD` local em `1f7b13c` (4 commits locais sem push).

## Feito Nesta Sessao
- **Sprint T1 (`1f7b13c`):** `apiFetch` `AbortController` `15s`, WCAG `#6E5020`, `resolve_authorized_tenant` em 6 routers, `ActiveClientContext` em 10 telas sem falsos sucessos/telas vazias, limpeza ADR-04, `marco_zero_2_models.py` e Alembic `fase10`.
- **Kit Etapa 03 (`brain\f5770ccf-...`):** `ETAPA_03_KIT_VALIDACAO_EMPIRICA.md`, `etapa03_prototipo_navegavel_ab.html` (`node --check exit 0`), CSV vazio e `etapa03_analisar_resultados.py` (`SELF_TEST_OK`, `HOLD_NO_DATA`).
- **Sprint T2 Backend:** `modules/brand_memory/*`, `routers/brand_memory_v2.py`, `scripts/backfill_brand_memory.py` e `tests/test_sprint_t2_brand_memory_backend.py`.
- **Sprint T3 Backend:** `modules/strategy_v2/*`, `routers/decisions.py`, `routers/brand_health.py`, `routers/overview_v2.py` e `tests/test_sprint_t3_strategy_health_overview.py`.

## Arquivos em Jogo
- Working tree T2/T3: `main.py`, `modules/brand_memory/` (4), `modules/strategy_v2/` (4), `routers/{brand_memory_v2,decisions,brand_health,overview_v2}.py`, `scripts/backfill_brand_memory.py`, `tests/test_sprint_t{2,3}_*.py`.
- Kit Etapa 03: `C:\Users\igorc\.gemini\antigravity\brain\f5770ccf-98fc-436d-88b7-a9d04da94771\{ETAPA_03_KIT_VALIDACAO_EMPIRICA.md,scratch\etapa03_*}`.

## Status de Verificacao
- `pytest` (T0+T1+T2+T3): `16 passed` (`86.18s`); `ruff check` (T2+T3): `0` erros (`RUFF_EXIT=0`); `import main`: `10` rotas v2 montadas; `SECRET_SCAN=PASS`.

## Proximo Passo Atomico
- Rodar `@release-audit` e commitar T2+T3 Backend localmente (staging explícito), depois executar **Copilot v2 (`copilot_v2.py`)** ou consolidar sessões reais da **Etapa 03** para destravar `[GATE-ETAPA-03]`.
