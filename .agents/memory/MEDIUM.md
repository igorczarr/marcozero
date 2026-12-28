# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PEMEE Etapa 3.1 Fechada & Liberada para Etapa 4 (Modelagem — Passo 03):** `vrtice-piloto-2026` (`tenant_id=7`, `fase21` no Neon, 15 tabelas `FORCE RLS`) atingiu **`Gate Pesquisa = PASS`** e **`Gate Estudo = PASS`** (6/6 criterios, 6/6 claims criticas revisadas por `Igor (Fundador)`, com warnings obrigatorios de WTP/VoC preservados). Pronto para abrir **Etapa 4 (`04_strategic_opportunity`, `05_brand_positioning_blueprint`, `06_offer_product_blueprint`, `fase22` RLS e `Gate Modelagem`)**.

## 2. Marcos e Sprints Concluidos Recentemente
- [Etapa 0 · Isolamento PRISMA (`9bebe9e`)] `ADR-13` `PRISMA_ENABLED=false`, `data/` isolado em `conftest.py`.
- [PEMEE Etapa 1 (`8ca27e5`, `ADR-14`)] Constituicao, `KB-01`, catalogo de fontes, 4 Stage Gates e 18 schemas.
- [PEMEE Etapa 2 (`619e2d1`)] `fase20` no Neon (9 tabelas `FORCE RLS`, `pemee_app_rw`, trigger append-only).
- [Piloto VRTICE Passo 01 (`009a4f4`)] Baseline `vrtice-piloto-2026` (`tenant_id=7`).
- [PEMEE Etapa 3 (`74084b5`)] Saneamento Passo 01, `fase21` (15 tabelas `FORCE RLS`), Motor de Estudo deterministico (zero LLM), CLI e entregaveis `01–03`.
- [PEMEE Etapa 3.1 (`879ef1d` + fechamento)] Netnografia Etica A+B (`youtube_public_voc`, `public_reviews_voc`, `x_social_licensed`, `instagram_social_licensed`; `reddit_data_api` segue `BLOCKED_COMMERCIAL`), filtro anti-spam VoC + amostragem intercalada por densidade (`study_coder.py`/`voc_collectors.py`/`study_audit.py`), coleta real Instagram (`mkt4sales`, 6 obs; `b2bagency` 0 posts publicos) e revisao humana das **6 claims criticas** por `Igor (Fundador)`.
  - **Estado Final Piloto (`vrtice-piloto-2026`):** `29` fontes, `29` snapshots, `75` obs (`34` VoC: YouTube `18`, X `10`, Instagram `6`), `5` concorrentes B2B, `148` codigos, `2` segmentos, `2` JTBDs, `9` claims (`4 corroborated`, `6 critical` — **6/6 revisadas**), `5` counterclaims. `Gate Pesquisa = PASS`, `Gate Estudo = PASS` (com warnings WTP/1P).

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [PEMEE Etapa 4 P0] Modelagem — Passo 03: `StrategicOption`, `DecisionRecord`, `OfferRecord`/Blueprint, migration `fase22` `FORCE RLS`, `Gate Modelagem` e entregaveis `04–06` sobre `vrtice-piloto-2026`.
- [PEMEE WTP Real P0] Decisao do usuario: sem entrevistas formais agendadas; **WTP R$ 10.000** segue hipotese ate win/loss passivo de propostas reais.
- [VRTICE Infra P1] Dominio `https://www.vrtice.com.br/` falhou DNS (`getaddrinfo failed`).
- [ORM Higiene P2] `database/pemee_models.py` em 311 linhas (`SLOP-002` warn pre-existente).
- [Providers LLM P2] `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Offline tests x `load_dotenv()`:** `_get_apify_client` agora so chama `load_dotenv()` quando `apify_token is None`.
- **VoC anti-spam & amostragem:** `is_voc_spam_or_noise()` + round-robin por densidade de codigos evitam poluicao promocional em `01_consumer_intelligence.md`.
- **Apify Free Plan:** `apidojo/tweet-scraper` funciona com cap de 10 itens/run; `apify/instagram-scraper` trouxe 6 posts publicos de `mkt4sales`.
- **Operacao Windows:** PowerShell 5.1 exige `;`; nunca usar `git add .` por causa do harness local.
