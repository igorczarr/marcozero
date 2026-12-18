/plan /grill-me

Memoria `.agents/memory/` atualizada apos o **PRISMA 2.4 (Estudo `#299` em 2 pecas)** e revisao **v1.1** da spec do Research Core. Leia `LONG` (ADR-11 atualizado + ADR-12 novo) -> `MEDIUM` -> `SHORT` -> `INTELLIGENCE`.

## Estado Verificado
- **Git:** `HEAD = c7b7f3c` (`main...origin/main [ahead 2]`, push local bloqueado por `git-credential-manager` interativo) + alteracoes PRISMA 2.4 prontas no working tree (`modules/prisma_engine/{corpus_auditor,quality_gate,coherence_auditor,full_book_synthesizer,executive_playbook_builder,decision_defense}.py`, `modules/exports/{prisma_complete_book_renderer,prisma_executive_playbook_renderer}.py`, `scripts/generate_full_audit_study_prisma21.py`, `tests/test_prisma_governance_facts.py`). `frontend/`, `data/`, `storage/`, `prisma/` seguem fora.
- **Testes & Build:** `verify-fast` global **VERDE** (`5 checks em 345,7s`: Secret Scan, TS, Build, Ruff, Pytest); suíte PRISMA **80 passed** (montar via `Get-ChildItem`, glob nao expande no PowerShell 5.1); 3 fixtures `data/` restaurados.
- **Estudo `#299` (Neon, `G1_EXPLORATORY`):** corpus saneado (`160` evidencias B2B, teto `45.6%`, `0` financas pessoais / IBGE racial / IPCC / TCU); `prisma-eval` **PASS** (`0` erros / `9` warnings); `coherence_auditor` **PASS** (`0` erros / `2` warnings, `20` checks); revisao semantica cross-geracao (`gemini-3.1-flash-lite` synth vs `gemini-flash-lite-latest` revisor: `8 SUPPORTED`, `1 PARTIALLY_SUPPORTED`, `0 NOT_SUPPORTED`); Rubrica 10D **`68.5/100`** (`#298` era `60.5/100`).
- **Entregaveis `#299` em `storage/exports/prisma_2_3_audit_complete/`:**
  - Peca 1 (`Playbook Executivo`): `EXECUTIVE_STRATEGIC_PLAYBOOK_VRTICE_STUDY_299.md` + PDF (`175.171` bytes, 3 SVGs VRTICE, Modulo 7 modelado em `Jay Abraham Letter #50`).
  - Peca 2 (`Livro de Auditoria`): `STRATEGIC_INTELLIGENCE_BOOK_VRTICE_PRISMA_2_3_STUDY_299.md` + PDF (`292.300` bytes, 0A exaustiva, 0C 3 progressoes, warnings explícitos).
- **Spec Research Core:** `docs/prisma/RESEARCH_CORE_SPEC.md` revisada para **v1.1** (todos os 7 bloqueios P0 corrigidos: FKs compostas, RLS estrito + `set_config(..., true)`, triggers separados `DEFERRABLE`, `alpha` apenas nos codigos originais imutaveis, LGPD multi-campo + `pending_review`, rollback forward-fix, gates/experimentos normalizados). **`alembic` `fase19` ainda NAO executada.**

## Contratos-Chave
- `governance_facts.py` v2 + `normalize_sections_and_findings` (enforcement unico com titulos canonicos `S01..S15` e poda deterministica de `NOT_SUPPORTED`); `coherence_auditor` (20 checks, `< 300` linhas); `database.models` antes de `database.marco_zero_models`; `len(DATA_GOVERNANCE_MATRIX) == 9`; zero `dossiê`; nunca deixar `_parse_llm_json("")` retornar `{}` silenciosamente.
- Provedores LLM: `OPENAI_API_KEY` em `429` sem saldo; Gemini sintese estavel com `gemini-3.1-flash-lite` (`maxOutputTokens=12288`) e revisor independente `gemini-3.5-flash-lite` / `gemini-flash-lite-latest`.

## Proxima Decisao Atomica (conduza o /grill-me daqui)
1. Fazer commit seletivo das mudancas PRISMA 2.4 (`modules/`, `scripts/`, `tests/`) + orientar `git push origin main` local para proteger os commits `cad1c7c`, `c7b7f3c` e PRISMA 2.4.
2. Revisar/aprovar `docs/prisma/RESEARCH_CORE_SPEC.md` v1.1 como contrato final e executar apenas as **Etapas 1–2** (migration aditiva `fase19` + testes reais de isolamento multi-tenant/RLS/FKs compostas/triggers em PostgreSQL/Neon) rumo à prova ponta a ponta com 1 entrevista real Classe A — mantendo ClickBank, 10 especialistas, DSPy e Cockpit fora da Fase 1.
3. Decidir se calibramos antes a seleção de carta B2B em `executive_playbook_builder.py` (evitar `Dutch Auction`) e a cobertura de `used_evidence_count` (`9/160`).

Provocacao: Voce tem agora um Playbook de `68.5/100` pronto para vender e uma spec `v1.1` pronta para migrar — o maior risco e deixar o time rodar anuncios do Modulo 7 sem entrevistas Classe A ou abrir `fase19` no banco antes de garantir os testes de isolamento no PostgreSQL real e o `git push` das 3 entregas anteriores.
