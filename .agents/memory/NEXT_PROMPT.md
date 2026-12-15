/plan /grill-me

A memória em `.agents/memory/` (`SHORT.md`, `MEDIUM.md`, `LONG.md`, `INTELLIGENCE.md`) está atualizada após a entrega das Sprints **T1 (commit `1f7b13c`), T2 Backend, T3 Backend e do Kit de Validação Empírica da Etapa 03** (`LONG.md` intacto; zero código de UI 2.0 criado; **`[GATE-ETAPA-03]` travado**).

### Estado Verificado do Repositório e Artefatos
- **`HEAD` local (`1f7b13c` — 4 commits locais à frente de `e8ba804`, sem `git push`):** `0cf52e8`, `9ec6038`, `182aae6`, `1f7b13c`.
- **Working tree não commitado (Sprint T2 + T3 Backend, zero arquivos UI):** `main.py`, `modules/brand_memory/` (`__init__.py`, `serialization.py`, `governance.py`, `sufficiency.py`), `modules/strategy_v2/` (`__init__.py`, `decisions_service.py`, `brand_health_service.py`, `overview_service.py`), `routers/brand_memory_v2.py`, `routers/decisions.py`, `routers/brand_health.py`, `routers/overview_v2.py`, `scripts/backfill_brand_memory.py`, `tests/test_sprint_t2_brand_memory_backend.py`, `tests/test_sprint_t3_strategy_health_overview.py` *(mais ~679 entradas históricas em `data/`/`storage/` — proibido `git add .`)*.
- **Verificações verdes:** `pytest tests/test_sprint_t3_strategy_health_overview.py tests/test_sprint_t2_brand_memory_backend.py tests/test_sprint_t1_foundation.py tests/test_trilha0_p0_security_and_billing.py -v` (`16 passed`), `ruff check` nos arquivos T2/T3 (`0` erros), `import main` (`10` rotas v2 montadas) e `SECRET_SCAN=PASS`. *(Obs.: `verify-fast` global ainda sai com `1` por dívida legada: `tests/test_fase1_flow.py:23`, `5` testes antigos e ~1.560 alertas pré-existentes de `ruff`.)*
- **Kit Etapa 03 (`C:\Users\igorc\.gemini\antigravity\brain\f5770ccf-98fc-436d-88b7-a9d04da94771\`):** `ETAPA_03_KIT_VALIDACAO_EMPIRICA.md`, `scratch\etapa03_prototipo_navegavel_ab.html`, `scratch\etapa03_planilha_coleta.csv` (`0` respostas — `HOLD_NO_DATA`) e `scratch\etapa03_analisar_resultados.py` (`SELF_TEST_OK`).

### Contratos Arquiteturais Ativos
- **Brand Memory v2 (`CA-02..04`):** 8 blocos canônicos; `origin` (`declared`/`observed`/`inferred`) separado de `validation_status`; `inferred` nasce `pending`; dual-write restrito a `ClientBriefing` sem mutar `ContentAsset`.
- **Estratégia, Health & Overview (`RF-01`, `RF-04`, `CA-05`, `CA-06`):** `BrandDecision` + vínculo `Opportunity`; Brand Health em 2 camadas (5 Saúde Cat. A + 4 Desempenho Cat. B) com `Dados insuficientes` sem nota `0–100` opaca; NBA única + `<= 3` alertas.
- **Migração `fase10_marco_zero_2_canonical.py`:** validada em SQLite (`upgrade`/`downgrade` idempotentes), ainda não executada contra o PostgreSQL real (`alembic upgrade head`).

### Próxima Decisão Atômica (conduza o `/grill-me` a partir daqui)
1. Fechar `@release-audit` + commit explícito das Sprints **T2 + T3 Backend** (e conferência em `localhost` antes de `git push` / `alembic upgrade head` no PostgreSQL); e/ou
2. Implementar o último bloco backend v2 independente de UI — **`copilot_v2.py`** (`/api/copilot/preview`, `/execute` com `Idempotency-Key` e `copilot_action_logs`, `/operations/{key}` pós-timeout, `/undo` L2/L3) — ou sanear a **Trilha de Manutenção CI** (`verify-fast` exit `0`); e/ou
3. Analisar resultados reais se você já trouxe o `etapa03_planilha_coleta.csv` preenchido para destravar `[GATE-ETAPA-03]` e liberar as telas da UI 2.0.
