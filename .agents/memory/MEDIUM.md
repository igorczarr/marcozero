# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PEMEE Etapa 2 + Piloto Real VRTICE Concluidos (`619e2d1`, `fase20` no Neon):** 9 tabelas `pemee_*` com RLS estrito (`pemee_app_rw`), fetcher etico, CLI e **primeiro vertical slice real em producao** (`vrtice-piloto-2026`, `tenant_id=7`, `Gate Pesquisa = PASS`, 26 observacoes reais, zero PII). Pronto para **Etapa 3 (Motor de Estudo — Passo 02)**.

## 2. Marcos e Sprints Concluidos Recentemente
- [PRISMA 2.4 · Estudo #299 (`d25c6da`)] Saneamento P0, 20 checks, 2 pecas (`68.5/100`).
- [PRISMA 2.4.1 + Research Core Etapas 1–3 (`a52aa06`)] `fase19` no Neon (`rc_*` + `pgvector` + RLS) preservado.
- [Etapa 0 · Isolamento PRISMA + Higiene (`9bebe9e`)] `ADR-13` `PRISMA_ENABLED=false`, `data/` isolado em `conftest.py`, `Prisma*` excluidos do `tsconfig.json`.
- [PEMEE Etapa 1 (`8ca27e5`, `ADR-14`)] Constituicao Metodologica, `KB-01`, catalogo de fontes, 4 Stage Gates e 18 schemas.
- [PEMEE Etapa 2 + Higiene (`619e2d1`)] `fase20_pemee_research_funnel_core` no Neon (9 tabelas `pemee_*`, `FORCE RLS`, `pemee_app_rw`, trigger append-only), `public_fetcher.py`, `repository.py`, `research_service.py` (guard `expire_on_commit`), `research_audit.py`, `cli.py`, isolamento de `swipe_profiles_audit_s3.json` + `classifier_annotations.jsonl` e `.gitignore` de caches.
- [Piloto Real VRTICE — Passo 01] `vrtice-piloto-2026` (`tenant_id=7`) no Neon: 1P (`ClientBriefing #198` sem PII) + 2 estudos **Sebrae** + 3 concorrentes B2B (`Mkt4Sales`, `Demand Consultoria`, `MktPass`), deduplicacao SHA-256 e RLS multi-tenant provados em producao, `Gate Pesquisa = PASS`, relatorio em `docs/pemee/PILOTO_VRTICE_PESQUISA_AUDIT.md`.

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [PEMEE Etapa 3 P0] Motor de Estudo (`CodedObservation`, `Claim`/`Counterclaim` >= 2 fontes independentes, `Segment`, `JobToBeDone`, `Gate Estudo` e entregaveis 01–03) rodando sobre `vrtice-piloto-2026`.
- [PEMEE Extrator P1] Separar fontes institucionais (`sebrae`) de criacao automatica de `Competitor`/`OfferRecord`; filtrar ruido nav/footer (`Alto contraste`, `Enviar`), regex de preco truncado (`R$ 13,5`) e diferenciar `g-recaptcha` de formulario vs. challenge gate real.
- [VRTICE Infra P1] Dominio `https://www.vrtice.com.br/` falhou DNS (`getaddrinfo failed`) durante captura baseline.
- [Providers LLM P2] `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.
- [Higiene Residual P2] `test_s6_ltr_lightgbm_backtest_auc_and_mmr_swipe_selection` tem sensibilidade de ordem com `s0+s3`.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **RLS + `expire_on_commit`:** no PostgreSQL com `FORCE ROW LEVEL SECURITY` e `set_config(..., true)`, ler atributos ORM apos `db.commit()` falha/dispara refresh sem GUC — montar dicts de retorno ou `db.expunge(row)` antes do commit.
- **Testes sem residuo:** `swipe_profiler.AUDIT_EXPORT_PATH` e `annotation_tool.DEFAULT_GOLD_DATASET_PATH` agora redirecionados para `tmp_path` em `tests/conftest.py`.
- **Operacao Windows:** PowerShell 5.1 exige `Get-ChildItem` / `;`; nunca usar `git add .` por causa do harness local.
