# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O pacote documental **Marco Zero 2.0 (Entregas 01–04)** fechou a ponte entre estratégia, UX, requisitos e engenharia sem descartar os motores já prontos (PRISMA 6 módulos, Olavo/`StyleMemory`, Estúdio v3, Conversion Loop, Swipe File `230+`).
- O núcleo arquitetural da 2.0 (5 tabelas aditivas `expand-and-contract` após `fase9_prisma_s0_collector_runs.py`, `apiFetch` único com `AbortController`, `ActiveClientContext` + `resolve_authorized_tenant` transversal, `copilot_action_logs` idempotente e `BrandHealthSnapshot` com `Dados insuficientes`) ataca diretamente as causas raiz das Auditorias 01–03.

## 2. Pontos Cegos & Riscos Silenciosos
- **Pendências de Gate antes de codar UI 2.0:** (1) pacote da Auditoria 03 ainda precisa ser conferido pelo PM; (2) commits locais `0cf52e8`/`9ec6038`/`182aae6` aguardam revisão independente e conferência em `localhost`; (3) requisitos `[GATE-ETAPA-03]` (`ADR-05`, `ADR-07`, `ADR-08`, navegação tablet/mobile, `Comunidade`) aguardam os Testes A–E em 2 rodadas (SUS + NASA-TLX).
- **Sinal verde parcial no CI local & Working tree (679 entradas):** `verify-fast` sai com `1` por `test_fase1_flow.py` (`ImportError: ASAAS_WEBHOOK_TOKEN`), `5` testes legados e `1.560` alertas `ruff`; gravações em `data/` exigem isolamento e staging explícito em todo commit.
- **Armadilhas técnicas já prevenidas no desenho:** `#8A6832` sobre `#EFEBE0` (`4.29:1`) bloqueado pelo token `#6E5020` (`6.23:1`); timeout HTTP do Copilot reconciliado via `GET /api/copilot/operations/{idempotency_key}` antes de permitir retry; redirects iniciam em `permanent: false` (`307`).
- **Split-brain residual fora de `/dashboard/conteudo`:** `9` áreas e `13/15` endpoints de `business_memory.py` continuam pendentes para a **Sprint T1 (Fase 03)**.

## 3. Trade-offs & Dissonancias Abertas
- **Manutenção técnica separada do valor ao usuário:** remoção dos `25` órfãos (`18.042` L) e saneamento do `verify-fast` foram explicitamente segregados em trilha de manutenção paralela, sem mascarar entregas funcionais.
- **`LONG.md` preservado:** permanece intocado como trava de governança até conclusão da Etapa 03.
- **Módulo `integracoes/page.tsx` (`339` linhas na Trilha 0):** acima do teto alvo de 300 linhas (`ADR-01`); será absorvido de forma modular em `Conta e Configurações` (`Sprint T6`).

## 4. Alavancas 80/20 (Maior Retorno Agora)
1. **Fechar Gate 0:** revisão pelo PM de `0cf52e8` + `9ec6038` + `182aae6` + Auditoria 03, teste manual em `localhost` e `git push`.
2. **Executar Etapa 03 (Validação Empírica):** rodar Testes A–E em 2 rodadas (com amostra definida > 5) para travar `ADR-08`/`07`/`05` e navegação tablet/mobile.
3. **Executar Sprint T1 (Fase 03):** fundação sem split-brain, `apiFetch` único com `AbortController`, zero falsos sucessos, WCAG 2.2 AA e migração Alembic `fase10`.

## 5. Pulso Atual
- **Estado:** Ciclo documental completo (**Entregas 01–04 concluídas**) · Repositório limpo após `182aae6` · `LONG.md` intacto.
- **Risco Principal:** Pular a Etapa 03 para construir telas diretamente ou demorar a sanear a trilha de CI (`verify-fast` exit 0) antes da Sprint T1.
