# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PRISMA 2.2 + 2.3** validados localmente sobre `HEAD = 93fa429` (`61 passed` PRISMA, Estudo `#297` no Neon com `prisma-eval` `PASS` e `coherence_auditor` `PASS`, `0` erros em ambos). Próximo ciclo: fechar 2 desvios editoriais residuais (`0A` tabela de plataformas + `S02` `alpha`), rodar `verify-fast` + `@release-audit` para commit seletivo em `main`, executar pesquisa primária Classe A/B (12 entrevistas + 3–5 pilotos pagos) para destravar `G2/G3` e conectar o Cockpit VRTICE.

## 2. Marcos e Sprints Concluidos Recentemente
- [Sprints T1–T3 (`1f7b13c`..`9c9aa88`) & `copilot_v2` (`eba515a`)] Fundação v2, `brand_memory`, `decisions`, `brand_health` e `/api/copilot/*`.
- [PRISMA 2.0 (`9fad9cc`)] Fases 1–5 (Research Charter, Evidence Graph `fase18`, Quality Gate G0–G3, Domínios I–V, Strategic Book PDF e `#289`).
- [PRISMA 2.1 + Hardening (`632f83e`..`93fa429`)] Data Plane 4 tiers, Matriz VoC 8 planos, Evaluation Suite v0.1.0 (`40/40`), `24/24` adversariais e `#290`/`#291` no Neon.
- [PRISMA 2.2 (`local`)] Síntese completa 4 passos `S01..S15`, coletor público de concorrentes (`competitor_intel.py`), `decision_defense.py` (painel 3 papéis + rubrica 10D) e Estudo `#296`.
- [PRISMA 2.3 (`local`)] Saneamento P0 (`E-051`, `E-029` geodésia, `amazon` -> `adjacent_benchmark`, `google_business` sem `_nota_`, 9 naturezas, URLs oficiais de concorrentes), `coherence_auditor.py` (10 casos), upgrades comerciais `S04/S07/S08/S09/S11` e Estudo `#297` (`eval_passed=true`, `coherence_passed=true`, `61 passed`).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [Editorial/Audit #297 P0] Corrigir leitura de chaves do `corpus_manifest` na tabela `## 0A` de `prisma_complete_book_renderer.py` (renderizou 0 linhas) e adicionar checagem determinística em `coherence_auditor.py` impedindo divergência entre `alpha` real do Quality Gate (`0.615`) e texto livre de `S02` (`0.72`).
- [Release PRISMA 2.2/2.3 P0] Rodar `verify-fast` global + `@release-audit` e fazer commit seletivo em `main` (mantendo fora `frontend/`, `data/`, `storage/`, `prisma/` e `database/swipe_profiles_audit_s3.json`).
- [Pesquisa Primária P0] Coletar 12 entrevistas reais Classe A (4 grupos x 3) + 3–5 pilotos comerciais pagos (Classe B: horas reais, margem, CAC, WTP) para sair de `G1_EXPLORATORY` e elevar nota do painel 3 papéis (`59.0/100`).
- [Frontend / Cockpit VRTICE P1] Alterações locais em `frontend/` seguem fora do commit aguardando sprint dedicada do Strategic Intelligence Cockpit (`/strategic-book*`, `/decision-loop/*` e `/primary-ingestion`).
- [Quota/Providers P2] `OPENAI_API_KEY` retorna `429 credit_balance_exhausted` (síntese rodando em `PRISMA_SYNTHESIS_PROVIDER=gemini`); YouTube Data API v3 atinge 429 diário (coberto por fallback Serper).

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Ordem ORM & contratos:** importar `database.models` antes de `database.marco_zero_models`; `DATA_GOVERNANCE_MATRIX` exige `len == 9`; zero `dossiê` (ADR-04).
- **IBGE/Amazon/Google Business:** nunca incluir `query` no match de relevância IBGE/Sebrae (evita vazamento de Geodésia/Maregráfica); `amazon` é `adjacent_benchmark`; remover `| Nota X/5` e `/ Nota X/5` ao calcular `independence_group`.
- **Schema `prisma-eval` & `normalize_sections_and_findings`:** filtrar estritamente chaves permitidas em `sections[*]` (Gemini pode emitir campos extras como `depth`), garantir `experiment_id` em decisões `E3/E4/E5` e isolar verificações contextuais (ex.: `R$ 800`) por seção para evitar vazamento entre capítulos.
- **Modelos Gemini v1beta:** `gemini-2.5-flash-lite` retornou `404` e `gemini-3.5-flash-lite` oscila em `429/503`; manter pool independente `gemini-3.1-flash-lite-preview` -> `gemini-3.5-flash-lite` -> `gemini-flash-lite-latest` -> `gemini-3.1-flash-lite` -> `gemini-2.5-flash` separado do sintetizador (`gemini-3-flash-preview`).
- **Fixtures `data/`:** testes `test_prisma_phase*.py` alteram 3 JSONs em `data/` (`tenant_2.json`, `simulator_leads.json`, `tenant_15.json`) — restaurar sempre com `git checkout --`.
