# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PEMEE Etapa 3 Concluida (`fase21` no Neon):** Passo 01 saneado (`b2bagency.com.br` e `markp.com.br` capturados eticamente; 5 concorrentes B2B sem Sebrae), **15 tabelas `pemee_*` com `FORCE RLS` provado** (`pemee_app_rw`), Motor de Estudo deterministico (zero LLM), entrevistas LGPD via CLI, `Gate Estudo` nao-compensatorio e rascunhos `01–03` gerados em `docs/pemee/piloto_vrtice/` (aguardando revisao humana via `review-claim` e 3–5 entrevistas reais JTBD/Win-Loss).

## 2. Marcos e Sprints Concluidos Recentemente
- [Etapa 0 · Isolamento PRISMA + Higiene (`9bebe9e`)] `ADR-13` `PRISMA_ENABLED=false`, `data/` isolado em `conftest.py`, `Prisma*` excluidos do `tsconfig.json`.
- [PEMEE Etapa 1 (`8ca27e5`, `ADR-14`)] Constituicao Metodologica, `KB-01`, catalogo de fontes, 4 Stage Gates e 18 schemas.
- [PEMEE Etapa 2 + Higiene (`619e2d1`)] `fase20_pemee_research_funnel_core` no Neon (9 tabelas `pemee_*`, `FORCE RLS`, `pemee_app_rw`, trigger append-only), `public_fetcher.py`, `repository.py`, `research_service.py`, `research_audit.py`, `cli.py`.
- [Piloto Real VRTICE — Passo 01 (`009a4f4`)] `vrtice-piloto-2026` (`tenant_id=7`) no Neon, pushed para `origin/main` (`8ca27e5..009a4f4`).
- [PEMEE Etapa 3 · Saneamento Passo 01 + Motor de Estudo Passo 02]
  - **Saneamento Passo 01:** `public_fetcher.py` (preco com unidade `mil/milhoes/bilhoes`, limpeza `<nav>/<footer>/<aside>` + blocklist UI, diferenciacao etica `g-recaptcha` em `<form>` vs. challenge gate, `segment_raw_text`) e `research_service.py` (fontes institucionais fora de `competitors`/`offers`/`creative_assets`, sem truncar `raw_text[:500]`).
  - **Neon `fase21_pemee_study_engine_core`:** `uq_pemee_observations_scope` + 6 novas tabelas `FORCE RLS` (`pemee_participants`, `pemee_coded_observations`, `pemee_claims`, `pemee_counterclaims`, `pemee_segments`, `pemee_jtbds`). Isolamento real provado nas **15 tabelas** (`pemee_app_rw`: `0` rows cross-tenant e cross-project).
  - **Motor Deterministico + CLI:** `study_repository.py`, `study_coder.py` (independencia real de origens), `study_service.py`, `study_audit.py`, `study_cli.py` (7 novos subcomandos incluindo `add-participant` / `ingest-interview`), `docs/pemee/ROTEIRO_ENTREVISTA_JTBD_WINLOSS.md`.
  - **Piloto Real `vrtice-piloto-2026`:** 8 fontes, 8 snapshots intactos, 41 observacoes, 5 concorrentes B2B (`Mkt4Sales`, `Demand Consultoria`, `MktPass`, `B2B Agency`, `MarkP`), 57 codigos deterministicos, 2 segmentos, 2 JTBDs, 7 claims (3 `corroborated`, 5 `critical`, 0 `human_reviewed`), 3 counterclaims. `Gate Pesquisa = PASS`; `Gate Estudo = FAIL` intencional (`critical_claims_human_reviewed=false` + warnings de 0 entrevistas). Rascunhos `01–03` em `docs/pemee/piloto_vrtice/`.

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [PEMEE Revisao Humana P0] Inspecionar `docs/pemee/piloto_vrtice/01–03*.md` e revisar as 5 claims criticas via `review-claim` (nunca auto-aprovar por IA).
- [PEMEE Pesquisa Primaria P0] Conduzir 3–5 entrevistas reais JTBD/Win-Loss (`ROTEIRO_ENTREVISTA_JTBD_WINLOSS.md`) e ingerir via `ingest-interview` antes de cobrar R$ 10.000.
- [VRTICE Infra P1] Dominio `https://www.vrtice.com.br/` falhou DNS (`getaddrinfo failed`) durante captura baseline.
- [ORM Higiene P2] `database/pemee_models.py` esta em 311 linhas (warn `SLOP-002` do `agy-audit`, teto 300).
- [Providers LLM P2] `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.
- [Higiene Residual P2] `test_s6_ltr_lightgbm_backtest_auc_and_mmr_swipe_selection` sensivel a ordem com `s0+s3`.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Regex de preco != honorario:** em `b2bagency.com.br`, `R$ 4 mil..R$ 20 mil/mes` era faixa de verba no formulario de contato, e em `markp.com.br`, `US$ 4/US$ 1` era citacao ESG de blog — sempre conferir contexto no snapshot antes de classificar como preco.
- **RLS + `expire_on_commit`:** montar dicts de retorno ou `db.expunge(row)` antes de `db.commit()` com `FORCE ROW LEVEL SECURITY`.
- **Operacao Windows:** PowerShell 5.1 exige `;` e scripts scratch para Python multi-linha; nunca usar `git add .` por causa do harness local.
