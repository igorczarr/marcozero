# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **PRISMA 2.1 Fase A + Hardening + Evaluation Suite v0.1.0** concluidos, sincronizados no Neon (**Estudo `#291`**, `parent_study_id=287`, `G1_EXPLORATORY`, `score=79`) e enviados para `origin/main` (`verify-fast` VERDE em `383,1s`).

## Feito Nesta Sessao
- **Checkpoint PRISMA 2.0 (`9fad9cc`):** commit seletivo em `main` com Fases 1–5 (Evidence Graph, Quality Gate G0–G3, Dominios I–V e Strategic Book) preservando exclusoes de `frontend/`, `data/` e `storage/`.
- **Research Data Plane (`corpus_auditor.py`, `sources.py`, `app_reviews.py`):** auditoria em 4 tiers + 7 categorias B2B, `SOURCE_PERMISSION_REGISTRY` com quarentena legal do Reddit, filtro B2C no Google Play e exclusao de boilerplate/FAQ/off-topic (Reclame Aqui/Amazon).
- **Analytical & Decision Planes (`voc_classifier.py`, `quality_gate.py`, `evidence_graph.py`, `specialists/*`):** Matriz VoC em 8 planos, Krippendorff alpha real, poda por cosseno (`>= 0.16`), regra `>= 2` fontes `DIRECT` para `E2_corroborated`, gate nao-compensatorio e Evidence Graph completo.
- **Synthesis Plane & Estudos `#290`/`#291` (`contracts_v21.py`, `ai_synthesizer.py`, `rebuild_study_287_prisma21.py`):** contratos JSON Schema 2020-12, 12 entregaveis do Dominio II e reconstrucao auditada do `#287` sincronizada pos-hardening no Neon como **Estudo `#291`** (`184` nos, `255` arestas, `8` claims, `G1_EXPLORATORY`, `score=79`, PDF `262.469` bytes em `storage/exports/prisma_2_1_audit_bundle_290/Strategic-Intelligence-Book-VRTICE-Rebuild-290.pdf`).
- **Evaluation Suite v0.1.0 & Hardening:** `40/40` testes internos da suite (`prisma/PRISMA_2_1_EVALUATION_SUITE/`), **`24/24` (100%)** adversariais (`gpt-4o` + `gemini-3.5-flash-lite`) e **`PASS`** no `#290` (`--full-book --require-semantic-review`, `0` erros, `6` warnings).

## Arquivos em Jogo
- `modules/prisma_engine/{corpus_auditor,voc_classifier,contracts_v21,ai_synthesizer,quality_gate,evidence_graph,book_compiler}.py`, `modules/prisma_engine/{collectors,specialists}/*`, `modules/exports/prisma_book_{domain2_md,pdf}.py`.
- `scripts/{rebuild_study_287_prisma21,run_prisma_2_1_adversarial_eval,eval_study_290_with_prisma_eval}.py`, `tests/test_prisma_2_1_*.py`, `pyproject.toml`.

## Status de Verificacao
- `verify-fast` global: **VERDE** (`5` checks em `383,1s`: Secret Scan, TypeScript `5,6s`, Build `33,9s`, Ruff `0,1s`, Pytest `342,5s`).
- Direcionados: `54 passed` (`test_prisma_2_1_*.py` + `test_prisma_phase*.py`), `24/24` adversariais, `#290` `PASS` (`0` erros, `6` warnings: `used_evidence_count=4`).

## Proximo Passo Atomico
- Coletar 8–12 entrevistas primarias Classe A + dados transacionais Classe B para destravar `G2/G3`, ampliar a profundidade das demais dimensoes (Competitiva/Marca/Economica) alem do Dominio II e desenhar o Cockpit VRTICE.
