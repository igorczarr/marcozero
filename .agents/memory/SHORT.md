# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **Sprint T1 — Fundação Técnica (Fase 03)** implementada no working tree (sem `git commit` nem `git push`; `LONG.md` intacto; nenhuma tela nova do 2.0 criada antes do `[GATE-ETAPA-03]`).

## Feito Nesta Sessao (Sprint T1)
- **Cliente HTTP & WCAG 2.2 AA:** `apiFetch` e `fetchAPI` com `AbortController` timeout (`15s`), parsing seguro e preservação de `401`/`402`/`408`/`409`/`422`; `--mz-gold-text` / `--theme-gold-deep` e `raio-x/page.tsx` atualizados para `#6E5020`.
- **Multi-Tenant Backend (`resolve_authorized_tenant` + `?tenant_id=`):** isolamento `403`/`404` aplicado em `business_memory.py`, `central.py`, `projects.py`, `radar.py`, `conversion.py` e `integrations.py`.
- **Frontend Context & Erros Reais:** `useActiveClient()` + `apiFetch` conectados em `configuracoes`, `plano`, `mapa`, `integracoes`, `projetos`, `StrategyHub`, `MeuNegocioTabs`, `ContentScout`, `ConversionLoopHub` e `PrismaStudyPanel`; removidos falsos sucessos locais, telas `null` silenciosas, `404 /api/funnel/Blueprint` e WhatsApp placeholder `5511999999999`.
- **Higiene ADR-04:** strings de cliente `"dossiê"`/`"Orion"` removidas em `comunicacao/page.tsx`, `PartnerScaleHub.tsx`, `PrismaStudyPanel.tsx` e `modules/billing/plans.py`.
- **Modelos Canônicos 2.0 & Alembic:** criados `database/marco_zero_2_models.py` (5 tabelas aditivas, `CopilotActionLog.idempotency_key` UNIQUE), `alembic/versions/fase10_marco_zero_2_canonical.py` (após `fase9_prisma_s0_collector_runs`) e `tests/test_sprint_t1_foundation.py`.

## Status de Verificacao
- `pytest` (T1 + Trilha 0 + Auth + Kanban + Governança P0): `20 passed` (`0` falhas).
- `ruff check` nos arquivos novos (`marco_zero_2_models.py`, `fase10_marco_zero_2_canonical.py`, `test_sprint_t1_foundation.py`) e `plans.py`: `0` erros (routers legados mantêm apenas 28 alertas pré-existentes).
- Frontend: `npx tsc --noEmit` (`exit 0`) e `npm run build` (`39/39` rotas, `exit 0`).
- `HEAD` preservado em `182aae6` (commits `0cf52e8`, `9ec6038`, `182aae6` + Sprint T1 no working tree aguardando revisão e `@release-audit`).

## Proximo Passo Atomico
- Revisar diff da Sprint T1 e rodar conferência manual em `localhost` + `@release-audit` antes de commitar/subir commits locais; executar **Etapa 03 (Validação Empírica)** para destravar `[GATE-ETAPA-03]` antes das telas 2.0 (**Sprint T2**).
