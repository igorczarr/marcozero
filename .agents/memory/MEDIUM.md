# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PEMEE Etapa 1 Concluida (`ADR-14`):** Constituicao Metodologica, `KB-01 Method Library`, catalogo de fontes autorizadas, 4 Stage Gates nao-compensatorios e schemas dos 18 objetos centrais criados e testados sem acoplamento ao PRISMA. Pronto para Etapa 2 (banco `pemee_*` com RLS + captura & espionagem etica de funis no piloto **VRTICE**).

## 2. Marcos e Sprints Concluidos Recentemente
- [PRISMA 2.0–2.3 (`9fad9cc`..`c7b7f3c`)] Fundacao, Data Plane 4 tiers, `GovernanceFactsRegistry` v2, Estudo `#298`.
- [PRISMA 2.4 · Estudo #299 (`d25c6da`)] Saneamento P0, 20 checks, 2 pecas (`68.5/100`).
- [PRISMA 2.4.1 + Research Core Etapas 1–3 (`a52aa06`)] `fase19` no Neon (`rc_*` + `pgvector` + RLS) e cofre LGPD AES-256-GCM preservados.
- [Etapa 0 · Isolamento PRISMA + Higiene (`9bebe9e`)] `ADR-13` `PRISMA_ENABLED=false`, `data/` isolado em `conftest.py`, `Prisma*` inativos excluidos do `tsconfig.json`, vazamento no Olavo corrigido, `/prisma/` no `.gitignore`, pushed em `origin/main`.
- [PEMEE Etapa 1 (`ADR-14`)] `docs/pemee/CONSTITUICAO_METODOLOGICA_PEMEE.md`, `modules/pemee/{constitution,method_library,source_catalog,schemas}.py` e `tests/test_pemee_constitution_contracts.py`.

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [PEMEE Etapa 2 P0] Criar persistencia relacional `pemee_*` (migration + RLS estrito) e motor deterministico de captura/versionamento + espionagem etica de funis completos para o piloto **VRTICE**.
- [Providers LLM P2] `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.
- [Higiene Residual P2] `test_s6_ltr_lightgbm_backtest_auc_and_mmr_swipe_selection` tem sensibilidade de ordem com `s0+s3` (passa isolado e no `verify-fast` completo); `data/persona_niche_cache/...` nao rastreado local mantido fora do git.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Opt-in em testes legados:** suites `test_prisma_s{0,1,3,6}_*.py` usam `monkeypatch.setenv("PRISMA_ENABLED", "true")` via fixture `autouse`, preservando `PRISMA_ENABLED=false` como padrao no runtime e em `test_prisma_retirement_isolation.py`.
- **Contratos ORM:** manter `database.models` antes de `database.marco_zero_models`; `len(DATA_GOVERNANCE_MATRIX) == 9`.
- **Operacao Windows:** PowerShell 5.1 exige `Get-ChildItem` para glob de `pytest`; restaurar fixtures mutadas em `data/` via `git checkout --` apos rodar `pytest` (nunca usar `git add .`).
