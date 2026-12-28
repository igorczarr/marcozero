# Inteligencia Organica & Critica do Projeto
<!-- Teto rigoroso: 70 linhas | Sem elogios vazios; atualize com sinais reais via handoff ou @project-pulse -->

## 1. Coerencia Produto x Codigo
- O PEMEE agora opera **Passo 01 saneado + Passo 02 deterministico + Netnografia Etica/VoC (Opcoes A + B)** no Neon (`vrtice-piloto-2026`, 15 tabelas `FORCE RLS`, 23 fontes, 69 observacoes sendo 28 VoC pseudonimizadas, 138 codigos, 9 claims, 5 counterclaims).
- Convergencia `corroborated` real entre **3 origens distintas** (`social_voc:x_social_licensed`, `social_voc:youtube_public_voc`, `competitor_domain:demandconsultoria.com.br`): desconfianca de agencias focadas em metricas de vaidade (likes/lista fria sem venda) e exigencia de imersao no negocio + ICP antes de anunciar/prospectar.
- `reddit_data_api` permanece `BLOCKED_COMMERCIAL`; PRISMA segue isolado (`PRISMA_ENABLED=false`).

## 2. Pontos Cegos, Riscos & Armadilhas Tecnicas
- **Ruido promocional no YouTube VoC:** dos 18 comentarios coletados, alguns sao spam/autopromocao de cursos (`https://...`) ou piada/iniciante pedindo curso gratis (`obs_44897f7aa5984a74`), alem de o X trazer relatos de criadores promovendo ferramentas de IA. Registrado como `counterclaim` `voc_audience_bias` (`high`) e `bilateral_blame_nuance` (`medium`).
- **Teto do Apify Free Plan:** `apidojo/tweet-scraper` funciona com `APIFY_TOKEN`, porem limita a **10 itens/execucao** no plano gratuito.
- **Lacuna comercial critica:** `vrtice.com.br` fora do ar (DNS `getaddrinfo failed`) e **zero win/loss real** — nenhuma fonte publica prova disposicao a pagar **R$ 10.000**.
- **Contratos automaticos:** todos `modules/pemee/*.py` estao `<= 300` linhas (maiores: `source_catalog.py` 294L, `voc_collectors.py` 294L, `study_service.py` 290L, `research_service.py` 285L, `public_fetcher.py` 282L). `database/pemee_models.py` segue em 311L (`SLOP-002` warn).
- **Harness local fora do git:** `.antigravityignore`, `AGENTS.md`, `.agents/CLAUDE_FLASH_PROTOCOL.md`, `.agents/CODE_SKELETON.md`, `.agents/workflows/*`, `.agents/logs/` e `.agents/memory/NEXT_PROMPT.md` (nunca usar `git add .`).

## 3. Trade-offs & Dissonancias
- **Trade-off decidido pelo usuario (substituir entrevistas formais por VoC social):** reduz atrito de agenda/baixa aderencia, mas **nao** substitui evidencia comercial de compra. Mitigado no codigo: `Gate Estudo` e `01_consumer_intelligence.md` exibem warning/banner obrigatorio deixando explicito que WTP (R$ 10.000) permanece hipotese ate win/loss passivo de propostas reais.
- Executar o Passo 02 sem LLM evita fragilidade de API (`OPENAI_API_KEY` em `429`; Gemini 3.5-lite oscila `503`), ao custo de curadoria JSON explicita e filtros deterministicos simples.
- **Nuance descoberta no X (`obs_469fae3230ec4867`):** parte do fracasso de agencias/consultorias e atribuida a falta de clareza/diretoria do proprio cliente — oportuno incluir criterios de governanca/compromisso na oferta PEMEE.

## 4. Alavancas 80/20
- **Proximo refinamento VoC barato:** filtrar links promocionais/spam e ordenar os 10 exemplos exibidos em `01_consumer_intelligence.md` pela quantidade de codigos relevantes (`agency_burnout_distrust`, `pricing_objection_signal`, `lead_quality_gap`) em vez de ordem de insercao.
- **Antes de cobrar R$ 10.000 / Etapa 4:** (1) corrigir DNS de `vrtice.com.br`; (2) revisar as 6 claims criticas via `review-claim`; (3) registrar win/loss passivo das proximas calls/DMs reais via `ingest-interview` quando ocorrerem.
