# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O PEMEE fechou o ciclo completo **Pesquisa (Passo 01) + Estudo (Passo 02) + Netnografia Etica (Opcoes A+B)** em producao no Neon (`vrtice-piloto-2026`, `tenant_id=7`, 15 tabelas `FORCE RLS`): **`Gate Pesquisa = PASS`**, **`Gate Estudo = PASS`** (6/6 claims criticas revisadas por `Igor (Fundador)`), `29` fontes, `75` observacoes (`34` VoC: YouTube `18`, X `10`, Instagram `6`), `148` codigos, `9` claims (`4 corroborated`), `5` counterclaims.
- Convergencia real corroborada (X + YouTube + Demand Consultoria): desconfianca de agencias focadas em vaidade (likes/lista fria sem venda) e exigencia de imersao no negocio + ICP antes de anunciar/prospectar.
- `reddit_data_api` segue `BLOCKED_COMMERCIAL`; PRISMA segue isolado (`PRISMA_ENABLED=false`).

## 2. Pontos Cegos, Riscos & Armadilhas Tecnicas
- **WTP de R$ 10.000 ainda sem prova comercial:** o `Gate Estudo = PASS` **nao** significa preco validado — ha `0` entrevistas formais e `0` registros de win/loss real. Ambos os warnings continuam ativos no `Gate Estudo` e em `01_consumer_intelligence.md` e devem ser herdados como restricoes na **Etapa 4 (Modelagem)**.
- **Infraestrutura do piloto:** `https://www.vrtice.com.br/` ainda falha DNS (`getaddrinfo failed`) — corrigir antes de lancar oferta de R$ 10.000.
- **Teto do Apify Free Plan:** `apidojo/tweet-scraper` limita a 10 itens/run; `apify/instagram-scraper` trouxe 6 posts publicos de `mkt4sales` e 0 de `b2bagency`.
- **Contratos automaticos:** todos `modules/pemee/*.py` estao `<= 300` linhas (maiores: `source_catalog.py` 294L, `study_service.py` 290L, `voc_collectors.py` 290L, `research_service.py` 285L, `public_fetcher.py` 282L). `database/pemee_models.py` segue em 311L (`SLOP-002` warn pre-existente).
- **Harness local fora do git:** `.antigravityignore`, `AGENTS.md`, `.agents/CLAUDE_FLASH_PROTOCOL.md`, `.agents/CODE_SKELETON.md`, `.agents/workflows/*`, `.agents/logs/` e `.agents/memory/NEXT_PROMPT.md` (nunca usar `git add .`).

## 3. Trade-offs & Dissonancias
- **Substituicao de entrevistas formais por VoC social:** destravou o aprendizado com menor atrito operacional, mas transfere o risco de validacao de preco/WTP para o primeiro ciclo comercial real (win/loss passivo). Na **Modelagem (Etapa 4)**, evitar garantias agressivas ou promessas de retorno nao demonstraveis.
- **Nuance descoberta no X (`obs_469fae3230ec4867`):** parte do fracasso de agencias/consultorias e atribuida a falta de diretoria/governanca do proprio cliente — excelente candidato a criterio de qualificacao/onboarding na oferta `06_offer_product_blueprint`.
- Motor 100% deterministico (zero LLM) eliminou fragilidade de API (`OPENAI_API_KEY` em `429`; Gemini 3.5-lite oscila `503`).

## 4. Alavancas 80/20 para a Etapa 4 (Modelagem — Passo 03)
- Em `04_strategic_opportunity`, `05_brand_positioning_blueprint` e `06_offer_product_blueprint`, **ancorar cada recomendacao** em `claim_id`s reais do Passo 02 (`clm_*`), respeitando explicitamente os 5 `counterclaim`s (`ticket_mismatch`, `population_scope_mismatch`, `pricing_signal_ambiguity`, `voc_audience_bias`, `bilateral_blame_nuance`).
- `Gate Modelagem` deve bloquear promessas sem capacidade de entrega, mecanismos nao demonstraveis, precos que ignorem custos e garantias inviaveis — mesmo com `Gate Estudo = PASS`.
