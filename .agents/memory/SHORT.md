# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **PEMEE Etapa 3 concluida e auditada** em `vrtice-piloto-2026` no Neon (`fase21_pemee_study_engine_core (head)`, 15 tabelas `FORCE RLS` provadas). Rascunhos `01–03` gerados em `docs/pemee/piloto_vrtice/` com `Gate Estudo = FAIL` **intencional** (aguardando revisao humana via `review-claim`).

## Feito Nesta Sessao
- `git push origin main` publicou `619e2d1` e `009a4f4` (`8ca27e5..009a4f4`).
- Saneados os 5 ruidos do Passo 01 em `public_fetcher.py` (282L) e `research_service.py` (285L) + limpeza cirurgica em `vrtice-piloto-2026` (sem tocar em `pemee_source_snapshots`).
- Capturadas eticamente `b2bagency.com.br` e `markp.com.br` (`RC=0`, ambas eram paginas HTTP 200 publicas com `g-recaptcha` apenas em `<form>`).
- Criados `database/pemee_study_models.py` e `alembic/versions/fase21_pemee_study_engine_core.py`, aplicada no Neon com prova real `pemee_app_rw` nas **15 tabelas** (`0` rows cross-tenant e cross-project).
- Implementados `study_repository.py`, `study_coder.py`, `study_service.py` (258L), `study_audit.py`, `study_cli.py`, extensao em `schemas.py`/`cli.py`/`__init__.py` e `docs/pemee/ROTEIRO_ENTREVISTA_JTBD_WINLOSS.md`.
- Executado Passo 02 real no Neon: `auto-code` (57 codigos), `import-study` (2 segmentos, 2 JTBDs, 7 claims, 3 counterclaims), `evaluate-study-gate` (`FAIL`, `RC=2`, unicamente `critical_claims_human_reviewed=false` + warnings de 0 entrevistas), `render-deliverables` (`01–03` em `docs/pemee/piloto_vrtice/`).
- Escrito `tests/test_pemee_study_engine_slice.py`; `docs/pemee/` inteiro varrido (0 PII, 0 segredos, 0 termo legado/`dossie`).

## Status de Verificacao
- Ruff: `All checks passed!`
- Pytest (4 suites PEMEE/PRISMA): `21 passed`.
- `agy-audit --changed --strict`: `ERRORS=0 | WARNS=1` (`database/pemee_models.py` com 311L).
- Neon: `alembic current = fase21_pemee_study_engine_core (head)`; 15 tabelas com `RLS + FORCE RLS`.
- `vrtice-piloto-2026`: `Gate Pesquisa = PASS` (8 fontes, 41 obs, 5 concorrentes B2B); `Gate Estudo = FAIL` (intencional, aguardando revisao humana).

## Proximo Passo Atomico
1. Voce revisar os 3 rascunhos em `docs/pemee/piloto_vrtice/` e rodar `review-claim` nas 5 claims criticas (so depois reavaliar `Gate Estudo`).
2. Conduzir 3–5 entrevistas reais JTBD/Win-Loss (`docs/pemee/ROTEIRO_ENTREVISTA_JTBD_WINLOSS.md`) e ingerir via `ingest-interview`.
3. Planejar Etapa 4 (Modelagem — Passo 03, entregaveis 04–06) apos o `Gate Estudo` do piloto.
