# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **Consolidacao & PRISMA Research Core (Fase 1):** commit seletivo do PRISMA 2.4 + `git push origin main` local; aprovacao final de `docs/prisma/RESEARCH_CORE_SPEC.md` v1.1 e execucao incremental das Etapas 1–8 em PostgreSQL real (Neon + pgvector + RLS + FKs compostas) com prova ponta a ponta de 1 entrevista real Classe A (termo LGPD, Docling, dupla codificacao, adjudicacao imutavel sem alterar alpha).

## 2. Marcos e Sprints Concluidos Recentemente
- [Sprints T1–T3 & `copilot_v2` (`eba515a`)] Fundacao v2, `brand_memory`, `decisions`, `brand_health`, `/api/copilot/*`.
- [PRISMA 2.0 (`9fad9cc`)] Research Charter, Evidence Graph, Quality Gate G0–G3, Dominios I–V, Strategic Book PDF.
- [PRISMA 2.1 + Hardening (`632f83e`..`93fa429`)] Data Plane 4 tiers, Matriz VoC, Evaluation Suite v0.1.0, adversariais.
- [PRISMA 2.2/2.3 + Hardening #297 (`cad1c7c`)] Sintese S01..S15, `decision_defense`, `GovernanceFactsRegistry` v1, 0A corrigida, #297 PASS/PASS.
- [Governance v2 + #298 + Spec v1.1 (`c7b7f3c`)] `GovernanceFactsRegistry` v2, Estudo `#298` PASS/PASS (`60.5/100`), `docs/prisma/RESEARCH_CORE_SPEC.md` v1.1 revisada (7 P0s da auditoria corrigidos; `fase19` ainda NAO executada).
- [PRISMA 2.4 · Estudo #299 (uncommitted)] Saneamento P0 de corpus (0 financas pessoais/IBGE racial/IPCC/TCU), funil 0A exaustivo, 3 progressoes 0C, `coherence_auditor` 20 checks, Peca 1 (Playbook Executivo + 3 SVGs + Modulo 7 `Jay Abraham #50`) + Peca 2 (`#299` PASS/PASS, `68.5/100`, 80 testes PRISMA, `verify-fast` VERDE).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [Pesquisa Primaria P0] 12 entrevistas Classe A (4 segmentos x 3) + 3–5 pilotos pagos Classe B (Margem de Contribuicao real) — caminho critico humano.
- [Research Core Spec / Etapa 1–2 P0] Aprovar `docs/prisma/RESEARCH_CORE_SPEC.md` v1.1 e executar `fase19` + testes reais de RLS/FKs compostas/triggers em PostgreSQL (Neon).
- [Git Sync P1] Commit seletivo das mudancas PRISMA 2.4 (`modules/`, `scripts/`, `tests/`) + `git push origin main` interativo (`[ahead 2]` + novo commit).
- [Frontend / Cockpit VRTICE P1] `frontend/`, `storage/`, `data/`, `prisma/` locais fora do commit, aguardando sprint do Cockpit.
- [Swipe Fit & Cobertura P2] Selecao de carta do Swipe File por aderencia de modelo de negocio/oferta B2B (evitar formatos agressivos como Dutch Auction) e ampliar cobertura de `used_evidence_count` (`9/160` -> maior cobertura nos findings).
- [Providers LLM P2] `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Gemini cross-gen:** sintese estavel com `gemini-3.1-flash-lite` (`maxOutputTokens=12288`, sem `3.5-flash` 429); revisor independente separado (`gemini-3.5-flash-lite` / `gemini-flash-lite-latest`).
- **JSON/Checkpoints LLM:** `_parse_llm_json("")` nunca pode retornar `{}` silenciosamente; validar checkpoints não-vazios antes de ler/gravar e preencher títulos canônicos `S01..S15` + podar citações `NOT_SUPPORTED` no `repair_flagged_findings`.
- **Contratos ORM/Audit:** `database.models` antes de `database.marco_zero_models`; `len(DATA_GOVERNANCE_MATRIX) == 9`; zero `dossie`; `normalize_sections_and_findings` e o enforcement unico; 1-decimal `%` de plataforma precisa estar em `corpus_manifest.selection_method`.
- **Operacao Windows:** PowerShell 5.1 exige `Get-ChildItem` para glob de `pytest`; restaurar `data/{consultoria_meetings/tenant_2,leads/simulator_leads,style_memory/tenant_15}.json` via `git checkout --`; `git push` interativo via terminal do usuario (`git-credential-manager`).
