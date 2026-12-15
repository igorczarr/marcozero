# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O backend canônico do Marco Zero 2.0 já cobre **Fundação (`1f7b13c`)**, **Brand Memory Governada + Backfill (Sprint T2)** e **Decisões Estratégicas + Brand Health 2 Camadas + Overview Cockpit (Sprint T3)** com `16/16` testes verdes e `0` erros `ruff` nos módulos novos.
- A governança está sendo cumprida: nenhuma tela nova do Marco Zero 2.0 foi codificada e `LONG.md` permanece intacto enquanto **`[GATE-ETAPA-03]` segue travado**.

## 2. Pontos Cegos & Riscos Silenciosos
- **Acúmulo de fila local sem deploy/push:** há **4 commits locais** ainda não enviados (`0cf52e8`, `9ec6038`, `182aae6`, `1f7b13c`) mais os arquivos das **Sprints T2 e T3 Backend no working tree**, além de ~679 entradas sujas em `data/`/`storage/` exigindo staging explícito (proibido `git add .`).
- **Gargalo humano em `[GATE-ETAPA-03]`:** o Kit, o protótipo A/B offline e o analisador estão prontos (`HOLD_NO_DATA`), mas com `0` participantes reais até agora; sem Rodadas 1–2 reais, todas as APIs v2 (`T2` e `T3`) ficam sem interface consumidora em produção.
- **Migração `fase10` validada só em SQLite:** `alembic/versions/fase10_marco_zero_2_canonical.py` passou no teste SQLite (`upgrade`/`downgrade`), mas **ainda precisa de `alembic upgrade head` no PostgreSQL real** antes de qualquer endpoint v2 ir ao ar — e `ContentAsset`/`StudioPlanItem` ainda não expõem `decision_id` no ORM (*expand-and-contract* intencional).
- **Sinal vermelho global no `verify-fast`:** apesar de `tsc`, `next build` (`39/39` rotas) e suítes T0–T3 estarem verdes, `verify-fast` global ainda sai com `1` por dívida legada (`tests/test_fase1_flow.py:23` `ImportError: ASAAS_WEBHOOK_TOKEN`, `5` testes antigos e ~1.560 alertas `ruff`).

## 3. Trade-offs & Dissonancias Abertas
- **Backend à frente da UI:** avançar T2/T3 Backend antes do `[GATE-ETAPA-03]` acelera a entrega futura, mas aumenta o inventário de rotas sem frontend (`brand_memory_v2`, `decisions`, `brand_health`, `overview_v2`) sujeitas a ajuste caso os Testes A–E mudem fluxos ou vocabulário.
- **Deprecação `HTTP_422_UNPROCESSABLE_ENTITY`:** Starlette/pytest emitiu warning em T3; padronizar novos roteadores para `HTTP_422_UNPROCESSABLE_CONTENT` (ou `422` literal).
- **`integracoes/page.tsx` (`>300` linhas):** dívida modular registrada na Trilha 0, a ser absorvida em `Conta e Configurações` (`Sprint T6`).

## 4. Alavancas 80/20 (Maior Retorno Agora)
1. **Desempilhar entrega com segurança:** `@release-audit` + commit explícito de T2/T3 Backend + conferência manual em `localhost` + `git push` e `alembic upgrade head` controlado.
2. **Rodar Etapa 03 com usuários reais:** preencher `etapa03_planilha_coleta.csv` (Rodada 1 `n=6–9`; Rodada 2 `n>=18`) e executar `etapa03_analisar_resultados.py` para destravar `[GATE-ETAPA-03]`.
3. **Fechar último bloco backend v2 + CI verde:** implementar `copilot_v2.py` (`Preview → Execute c/ Idempotency-Key → Undo`) e sanear `verify-fast` (`exit 0`).

## 5. Pulso Atual
- **Estado:** `HEAD = 1f7b13c` · Sprints T2 + T3 Backend testadas no working tree (`16/16` pytest) · Kit Etapa 03 pronto · `LONG.md` intacto.
- **Risco Principal:** Continuar empilhando backend v2 sem rodar a Etapa 03 real nem subir `0cf52e8..1f7b13c` + migração `fase10` para validação integrada.
