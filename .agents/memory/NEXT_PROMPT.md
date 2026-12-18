/plan /grill-me

A memória em `.agents/memory/` (`SHORT.md`, `MEDIUM.md`, `LONG.md`, `INTELLIGENCE.md`) está atualizada após a conclusão do ciclo **PRISMA 2.2 + 2.3** e a auditoria completa do **Estudo `#297`** (rebuild de `#287`).

### Estado Verificado do Repositório, Banco e Artefatos
- **Git:** `HEAD = 93fa429` (`docs(memory): sincroniza pacote pos-hardening no Neon antes do push`). Toda a entrega PRISMA 2.2 + 2.3 (`corpus_auditor.py`, `voc_classifier.py`, `competitor_intel.py`, `coherence_auditor.py`, `quality_gate.py`, `full_book_synthesizer.py`, `decision_defense.py`, `prisma_complete_book_renderer.py`, `generate_full_audit_study_prisma21.py` e `tests/test_prisma_2_3_coherence_and_adversarial.py`) está validada no working tree local (ainda não commitada). `frontend/`, `data/`, `storage/`, `prisma/` e `database/swipe_profiles_audit_s3.json` seguem fora do commit.
- **Neon PostgreSQL & Pacote `#297`:** Estudo `#297` (`parent_study_id=287`, `G1_EXPLORATORY`) persistido e exportado em `storage/exports/prisma_2_3_audit_complete/`:
  - `STRATEGIC_INTELLIGENCE_BOOK_VRTICE_PRISMA_2_3_STUDY_297.md` (`39.690` chars) e PDF (`267.465` bytes);
  - `prisma-eval --full-book --require-semantic-review`: **PASS** (`0` erros, `16` warnings: `14 MODEL_CITATION_REVIEW_NEEDS_ADJUDICATION` + `2 SEMANTIC_CITATION_PARTIAL`; revisão independente `gemini-3.1-flash-lite-preview`: `14 SUPPORTED`, `2 PARTIALLY_SUPPORTED`);
  - `coherence_auditor`: **PASS** (`0` erros, `1` warning: `UNREFERENCED_FINDING_EVIDENCES_IN_SECTIONS`);
  - Painel independente em 3 papéis (`three_role_audit_review.json`): `PASS_WITH_G1_LIMITS`, rubrica 10D **`59.0/100` (`REPROVADO` para liberação comercial final sem Classe A/B)**;
  - Data Plane `#297` saneado (`160` evidências, `0` `amazon` em `DIRECT`, `0` geodésia `E-029`, `0` finanças pessoais `E-051`, `0` `_nota_` em `google_business` e `7/7` concorrentes com URLs oficiais limpas).
- **Últimas Verificações:** `ruff check` `All checks passed!` (10 arquivos PRISMA 2.3) e `pytest -q` (`tests/test_prisma_2_*.py` + `tests/test_prisma_phase*.py`) = **`61 passed, 5 warnings in 29.01s`** (`data/` fixtures restauradas). `verify-fast` global ainda pendente pós-PRISMA 2.2/2.3.

### Contratos-Chave & Principal Ponto Cego
- **Contratos críticos:** importar `database.models` antes de `database.marco_zero_models`; `len(DATA_GOVERNANCE_MATRIX) == 9`; zero `dossiê` (ADR-04); `PRISMA_SYNTHESIS_PROVIDER=gemini` (OpenAI em `429` sem saldo) mantendo modelo revisor independente (`gemini-3.1-flash-lite-preview` vs sintetizador `gemini-3-flash-preview`); `normalize_sections_and_findings` deve manter whitelist de chaves em `sections[*]` e `experiment_id` em decisões `E3/E4/E5`.
- **Principal Ponto Cego observado na leitura integral do `#297`:** (1) a tabela por plataforma em `## 0A` renderizou 0 linhas porque `prisma_complete_book_renderer.py` procurou `by_platform` ausente em `corpus_audit_manifest.json`; (2) no texto livre de `S02` a LLM escreveu `Alpha de Krippendorff | 0.72 | APROVADO`, contradizendo o Quality Gate determinístico (`alpha=0.615 < 0.667`, `Não`) em `## 0`, `S05` e `S12`; e (3) `S07` marcou 7 de 8 componentes de custo como `Validado` sem pilotos pagos.

### Próxima Decisão Atômica (conduza o `/grill-me` a partir daqui)
1. **Fechar os 3 micro-fixes determinísticos do `#297`** (chaves da tabela `0A`, checagem de divergência `alpha`/status `Validado` em `S07` no `coherence_auditor.py`, re-render do `#297`) + rodar `verify-fast` global + `@release-audit` e commitar seletivamente o PRISMA 2.2/2.3 em `main`; e/ou
2. **Construir/conectar a ingestão primária Classe A/B e o Cockpit VRTICE** (`/strategic-book*`, `/decision-loop/*`, `/primary-ingestion` + adjudicação humana dos 16 pares) para destravar `G2/G3` e superar o teto de `59.0/100` na rubrica 10D.
