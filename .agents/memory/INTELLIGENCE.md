# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- PRISMA 100% isolado por padrao (`PRISMA_ENABLED=false`), mas `Estudio`/`Olavo` passaram a operar apenas com `ClientBriefing` autodeclarado + `Swipe File`, sem camada ativa de evidencia externa de mercado.

## 2. Pontos Cegos & Riscos Silenciosos
- `pytest` ainda muta 5 arquivos rastreados em `data/` e gera dezenas de arquivos nao rastreados (`data/consultoria_meetings/tenant_*.json`, `data/style_memory/tenant_*.json`) — risco real de `git add .` sujar o repo.
- Componentes `Prisma*` preservados em `frontend/components/dashboard/` continuam compilados pelo `tsc`; refactors em tipos compartilhados podem quebrar build por codigo inativo.
- `test_s6_ltr_lightgbm_backtest_auc_and_mmr_swipe_selection` apresentou sensibilidade de ordem quando rodado junto com `s0+s3` (passa isolado e no `verify-fast` completo), sinalizando acoplamento no banco compartilhado.

## 3. Trade-offs & Dissonancias
- Decisao do usuario (`ADR-13`): aposentar PRISMA sem apagar codigo/tabelas (`fase19` no Neon). Reversibilidade total preservada, ao custo de manter ~306s de Pytest rodando suites PRISMA opt-in e peso cognitivo no repo.
- Risco de produto: a rasura do `#299` veio de sintese com modelo leve sem entrevistas Classe A; sem um substituto leve acoplado ao `Meu Negocio`, a qualidade da copy do Olavo fica limitada ao que o cliente sabe declarar sobre o proprio negocio.

## 4. Alavancas 80/20
- Commit seletivo limpo + `git push` para zerar o working tree de codigo antes da proxima frente.
- Isolar gravacoes de `consultoria_meetings`/`style_memory` em `tmp_path` nos testes para eliminar sujeira recorrente em `data/`.
- Definir em `/plan` o novo diferencial de inteligencia do Marco Zero integrado diretamente ao `Meu Negocio` + `Raio-X` + telemetria real do `Estudio`/`Olavo`, sem gates pesados.
