# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **Pos-Aposentadoria PRISMA (`ADR-13`, `PRISMA_ENABLED=false`):** motor PRISMA desativado e isolado de forma nao-destrutiva (codigo e tabelas preservados). Pronto para commit seletivo e definicao do proximo ciclo do Marco Zero via `/plan /grill-me`.

## 2. Marcos e Sprints Concluidos Recentemente
- [Sprints T1–T3 & `copilot_v2` (`eba515a`)] Fundacao v2, `brand_memory`, `decisions`, `brand_health`, `/api/copilot/*`.
- [PRISMA 2.0 (`9fad9cc`)] Research Charter, Evidence Graph, Quality Gate G0–G3, Dominios I–V, Strategic Book PDF.
- [PRISMA 2.1 + Hardening (`632f83e`..`93fa429`)] Data Plane 4 tiers, Matriz VoC, Evaluation Suite v0.1.0, adversariais.
- [PRISMA 2.2/2.3 + Hardening #297 (`cad1c7c`)] Sintese S01..S15, `decision_defense`, `GovernanceFactsRegistry` v1, 0A corrigida.
- [Governance v2 + #298 + Spec v1.1 (`c7b7f3c`)] `GovernanceFactsRegistry` v2, Estudo `#298` (`60.5/100`), `RESEARCH_CORE_SPEC.md` v1.1.
- [PRISMA 2.4 · Estudo #299 (`d25c6da`)] Saneamento P0 de corpus, 0A exaustiva, 0C, `coherence_auditor` 20 checks, 2 pecas (`68.5/100`), sincronizado com `origin/main`.
- [PRISMA 2.4.1 + Research Core Etapas 1–3 + Aposentadoria (`ADR-13`)] `23` checks, `fase19` no Neon (`rc_*` + `pgvector` + RLS estrito) + cofre LGPD AES-256-GCM preservados; PRISMA isolado (`PRISMA_ENABLED=false`), `verify-fast` VERDE (`5 checks em 370,5s`).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [Git Sync P0] Working tree acumula PRISMA 2.4.1 + Research Core Etapas 1–3 (`alembic/versions/fase19_research_core_evidence_layer.py`, `database/research_core*.py`, `modules/prisma_engine/rc_*.py`, `routers/prisma_research_core.py`) + aposentadoria/isolamento PRISMA (`main.py`, `modules/studio/`, `routers/`, `frontend/`, `tests/`); pendente commit seletivo (excluindo `data/` e `storage/`) e `git push origin main`.
- [Produto Pos-PRISMA P1] Definir proximo motor de inteligencia/diferenciacao do Marco Zero (`Meu Negocio` -> `Estudio` -> `Olavo` -> `Swipe File` -> `Raio-X`), hoje apoiado apenas no briefing autodeclarado (`ClientBriefing`) + `Swipe File`.
- [Higiene Testes & Build P2] `pytest` muta 5 fixtures rastreadas em `data/` e cria arquivos nao rastreados em `data/consultoria_meetings/tenant_*.json` e `data/style_memory/tenant_*.json`; componentes `Prisma*` preservados em `frontend/` ainda sao checados pelo `tsc`; `test_s6_ltr_lightgbm_backtest_auc_and_mmr_swipe_selection` tem sensibilidade de ordem com `s0+s3` (passa isolado e no `verify-fast` completo).
- [Providers LLM P2] `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Opt-in em testes legados:** suites `test_prisma_s{0,1,3,6}_*.py` usam `monkeypatch.setenv("PRISMA_ENABLED", "true")` via fixture `autouse`, preservando `PRISMA_ENABLED=false` como padrao no runtime e em `test_prisma_retirement_isolation.py`.
- **Contratos ORM:** manter `database.models` antes de `database.marco_zero_models`; `len(DATA_GOVERNANCE_MATRIX) == 9`.
- **Operacao Windows:** PowerShell 5.1 exige `Get-ChildItem` para glob de `pytest`; restaurar fixtures mutadas em `data/` via `git checkout --` apos rodar `pytest` (nunca usar `git add .`).
