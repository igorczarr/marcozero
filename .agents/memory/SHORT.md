# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **PRISMA 2.0 (Fases 1, 1B, 2, 3, 4 e 5)** concluído e validado no Neon (`alembic head = fase18_prisma_evidence_graph`) e `verify-fast` VERDE, aguardando **`@release-audit` + commit seletivo** sobre `HEAD = 5ab6f2f`.

## Feito Nesta Sessao
- **Fases 1 + 1B:** `lang_gate` PT-BR (`langid`), `query_planner.py`, `research_charter.py` (AAPOR 2026), `evidence_graph.py` + `fase18` no Neon, `quality_gate.py` (`G0–G3` 8 dimensões), remoção de nota `94` hardcoded e Big Five comercial; `LONG.md` atualizado (`ADR-05`, `ADR-08`).
- **Fase 2 + Escala 10k:** `youtube_deep.py`, `app_reviews.py` (paginado), `reddit_deep.py`, `secondary_research.py`, `primary_ingestion.py` e `corpus_harvester.py` -> **`10.620` relatos limpos** em `estruturacao-operacional-crm-pme` (`pt: 10618`, `en: 2`, `es: 0`).
- **Fases 3 + 4:** coletores comerciais (`reclame_aqui_deep.py`, `ecommerce_reviews.py`, `gmaps_reviews.py`), especialistas **Domínios I–V (`D01–D15`)** em `modules/prisma_engine/specialists/`, `prospective_radar.py` e `decision_loop.py` + rotas em `routers/prisma_study.py`.
- **Fase 5:** `book_compiler.py` (4 Peças · 11 Partes), `prisma_book_pdf.py` (Markdown/HTML/PDF VRTICE, zero `"dossiê"`), rotas `/strategic-book*` e reconstrução auditada de `#287` -> **Estudo `#289`** (`184` evidências, `193` nós, `gate_level="G1_EXPLORATORY"`, PDF `342.727` bytes).
- **Verificação:** `ruff check` 0 erros, `pytest` direcionado `36 passed` e `verify-fast` global **VERDE** (5 checks em `347,2s`).

## Arquivos em Jogo
- `alembic/versions/fase18_prisma_evidence_graph.py`, `modules/prisma_engine/*`, `modules/exports/prisma_book_pdf.py`, `routers/prisma_study.py`, `scripts/{harvest_vertical_corpus,rebuild_study_287_prisma2}.py`, `tests/test_prisma_phase*.py`.
- Artefatos: `ESTUDO_PRISMA_2_0_VRTICE_REBUILD.md` e `storage/exports/Strategic-Intelligence-Book-VRTICE-Rebuild-287.pdf`.

## Status de Verificacao
- `verify-fast` global: **VERDE** (`Secret Scan`, `TypeScript 8,3s`, `Build 36,8s`, `Ruff 0,1s`, `Pytest 299s`).

## Proximo Passo Atomico
- Rodar `@release-audit` e commitar seletivamente o PRISMA 2.0 (excluindo `data/`/`storage/`), e filtrar categoria B2B no `GooglePlayReviewsCollector` para eliminar homônimos de consumo (`Asana Rebel Yoga`, `Bling Bate-papo`, `PicPay`).
