# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PRISMA 2.1 Fase A + Evaluation Suite + Hardening concluidos e validados (`verify-fast` VERDE em `383,1s`)** sobre `HEAD = 9fad9cc`, com Neon em `fase18_prisma_evidence_graph`, Data Lake Silver (`10.620` registros PT-BR) e Estudo `#290` (`parent_study_id=287`, `G1_EXPLORATORY`). Proximo ciclo: coleta primaria Classe A/B para G2/G3, profundidade nas dimensoes competitiva/marca/economica e UI Cockpit VRTICE.

## 2. Marcos e Sprints Concluidos Recentemente
- [Sprints T1 (`1f7b13c`) & T2+T3 (`9c9aa88`)] Fundacao v2, `brand_memory`, `decisions`, `brand_health` e `overview_v2`.
- [Backend v2 `copilot_v2` (`eba515a`) & Trilha CI (`5ab6f2f`)] `alembic fase17`, `/api/copilot/*` e `verify-fast` global `exit 0`.
- [PRISMA 2.0 commitado (`9fad9cc`)] Fases 1–5 (Research Charter AAPOR, Evidence Graph `fase18`, Quality Gate G0–G3, Dominios I–V, Strategic Book PDF e Estudo `#289`).
- [PRISMA 2.1 Fase A] Data Plane 4 tiers + 7 categorias B2B + quarentena Reddit, Matriz VoC 8 planos + Krippendorff alpha, gate nao-compensatorio, `ai_synthesizer.py` (12 entregaveis Dominio II) e Estudo `#290`.
- [PRISMA 2.1 Eval & Hardening] Evaluation Suite v0.1.0 (`40/40`), filtro boilerplate Reclame Aqui/Amazon, poda por cosseno VoC + `>= 2` fontes `DIRECT` para `E2_corroborated`, **`24/24` adversariais** e `#290` `PASS` (`0` erros, `6` warnings).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [Pesquisa Primaria P0] Coletar 8–12 entrevistas reais Classe A + dados transacionais Classe B via `/primary-ingestion` para destravar `G2_CORROBORATED` / `G3_DECISION_VALIDATED`.
- [Cobertura Editorial #290 P1] No `#290` via `prisma-eval`, `gpt-4o` passou com `0` erros mas citou apenas `4` evidencias unicas em `3` findings (`used_evidence_count=4`, `6` warnings semanticos `PARTIALLY_SUPPORTED`/`NEEDS_ADJUDICATION`) — expandir evidencias diretas B2B e cobertura de achados sem sacrificar entailment.
- [Profundidade Multi-Dimensao P1] Replicar o padrao de profundidade do Dominio II (Human/VoC) nas demais dimensoes (Inteligencia Competitiva por concorrente, Brand Equity e Inteligencia Economica).
- [Frontend / Workspace P2] Alteracoes locais em `frontend/`, `prisma/PRISMA_2_1_EVALUATION_SUITE/`, `data/`, `storage/` e `database/swipe_profiles_audit_s3.json` permanecem fora do commit aguardando sprint de Cockpit VRTICE com `/plan /grill-me`.
- [Quota YouTube P2] YouTube Data API v3 atinge HTTP 429 diario em busca (fallback Serper `/videos` segura coleta, mas depende de creditos).

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Ordem de importacao ORM:** sempre importar `database.models` antes de `database.marco_zero_models` para evitar import circular em `LibraryItem`.
- **Contratos legados PRISMA:** `DATA_GOVERNANCE_MATRIX` em `sources.py` exige `len == 9` (`EXTENDED_GOVERNANCE_MATRIX` recebe fontes extras); `Content-hash` em `PrismaEvidence` e `String(40)` (`[:40]`); `PersonaStudy.platforms_config` é `NOT NULL`.
- **Ordem de filtros em `corpus_auditor.py`:** verificar `_DIRECTORY_AND_FAQ_BOILERPLATE` e `_OFF_TOPIC_ECOM_PHRASES` antes de `detect_language_fast` para classificar corretamente lixo/FAQ como `boilerplate_faq_or_off_topic`.
- **Poda semantica + Multi-fonte em `voc_classifier.py`:** ao limitar suporte por claim em `[:6]` via cosseno (`>= 0.16`), usar round-robin priorizando plataformas `DIRECT` sobre `google_play` para preservar corroboracoes multi-fonte reais.
- **Juiz independente (`gemini-3.5-flash-lite`):** usar header `x-goog-api-key` (nao query string, e `gemini-2.5-flash` retorna 404 para esta chave) com sanitizacao de escapes invalidos antes de `json.loads(..., strict=False)`.
- **Clean-up pos-`verify-fast`:** testes legados modificam 3 JSONs em `data/` (`tenant_2.json`, `simulator_leads.json`, `tenant_15.json`) — restaurar via `git checkout -- ...` apos rodar `verify-fast`.
