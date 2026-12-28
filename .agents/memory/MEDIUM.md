# Memoria de Medio Prazo (Ciclo, Sprints & Dividas)
<!-- Teto rigoroso: 60 linhas | Poda obrigatoria: mantenha apenas os ultimos 5-8 marcos -->

## 1. Foco do Ciclo Atual
- **PEMEE Etapa 3.1 Concluida (`fase21` no Neon + Netnografia Etica A+B):** Coletores VoC eticos ativos (**YouTube Data API v3** oficial, **Reviews Publicos**, **X** e **Instagram** via `APIFY_TOKEN` licenciado; **Reddit** segue `BLOCKED_COMMERCIAL`), `vrtice-piloto-2026` enriquecido com **28 observacoes VoC reais pseudonimizadas** (YouTube `18`, X `10`), `Gate Pesquisa = PASS` (23 fontes, 69 obs), `Gate Estudo = FAIL` intencional aguardando revisao humana via `review-claim`.

## 2. Marcos e Sprints Concluidos Recentemente
- [Etapa 0 · Isolamento PRISMA + Higiene (`9bebe9e`)] `ADR-13` `PRISMA_ENABLED=false`, `data/` isolado em `conftest.py`, `Prisma*` excluidos do `tsconfig.json`.
- [PEMEE Etapa 1 (`8ca27e5`, `ADR-14`)] Constituicao Metodologica, `KB-01`, catalogo de fontes, 4 Stage Gates e 18 schemas.
- [PEMEE Etapa 2 (`619e2d1`)] `fase20_pemee_research_funnel_core` no Neon (9 tabelas `FORCE RLS`, `pemee_app_rw`, trigger append-only).
- [Piloto VRTICE Passo 01 (`009a4f4`)] `vrtice-piloto-2026` (`tenant_id=7`), pushed para `origin/main` (`8ca27e5..009a4f4`).
- [PEMEE Etapa 3 (`74084b5`)] Saneamento Passo 01, `fase21` no Neon (15 tabelas `FORCE RLS` provadas), Motor de Estudo deterministico (zero LLM), CLI + roteiro LGPD, piloto `01–03`.
- [PEMEE Etapa 3.1 · Netnografia Etica & VoC Social (Opcoes A + B)]
  - **Catalogo + Coletores:** `youtube_public_voc`, `public_reviews_voc`, `x_social_licensed`, `instagram_social_licensed` em `source_catalog.py`; novos `voc_collectors.py` (pseudonimizacao SHA-256 + PII scrubbing LGPD) e `voc_service.py` (SHA-256 idempotente + guard `expire_on_commit`). `reddit_data_api` mantido `BLOCKED_COMMERCIAL`.
  - **Motor & CLI:** independencia por plataforma em `study_coder.py` (`social_voc:<plataforma>` = 1 origem), 3 novas regras VoC, avisos/banner WTP e secao *Voz do Mercado & Netnografia* em `study_audit.py`, 4 subcomandos em `study_cli.py` (`collect-youtube-voc`, `collect-x-voc`, `collect-instagram-voc`, `collect-reviews-url`).
  - **Piloto Real `vrtice-piloto-2026`:** `YouTube` (18 obs, 5 videos) + `X` via `APIFY_TOKEN` (10 obs, plano Free cap 10 itens/run). Totais: 23 fontes, 23 snapshots, 69 obs (28 VoC), 138 codigos, 9 claims (4 `corroborated`, 6 `critical`, 0 `human_reviewed`), 5 counterclaims.

## 3. Dividas Tecnicas Abertas (Priorizadas)
- [PEMEE Revisao Humana P0] Revisar `docs/pemee/piloto_vrtice/01–03*.md` e aprovar/ajustar as **6 claims criticas** via `review-claim`.
- [PEMEE WTP Real P0] Decisao do usuario: **nao fazer entrevistas formais agendadas** (baixa aderencia), substituindo por VoC social. **Lacuna mantida explicita:** VoC corrobora dores/vocabulario, mas WTP de **R$ 10.000** segue hipotese ate win/loss passivo de propostas reais.
- [VoC Filtro Anti-Spam P1] YouTube trouxe comentarios promocionais (`curso... https://...`) e ruido curto/piada na amostra top-10 de `01_consumer_intelligence.md`; filtrar spam/promocao e ordenar amostra por densidade de codigo em proximo ciclo.
- [VRTICE Infra P1] Dominio `https://www.vrtice.com.br/` falhou DNS (`getaddrinfo failed`).
- [ORM Higiene P2] `database/pemee_models.py` em 311 linhas (`SLOP-002` warn pre-existente).
- [Providers LLM P2] `OPENAI_API_KEY` em `429` sem saldo; Gemini 3.5-lite oscila `503` em payloads >20KB.

## 4. Licoes Aprendidas & Bugs Recorrentes Resolvidos
- **Offline tests x `load_dotenv()`:** `_get_apify_client` agora so chama `load_dotenv()` quando `apify_token is None`, impedindo testes com `apify_token=""` de consumir creditos reais.
- **Apify Free Plan:** `apidojo/tweet-scraper` funciona no `APIFY_TOKEN` atual, com cap automatico de 10 itens/execucao.
- **Operacao Windows:** PowerShell 5.1 exige `;` e nunca usar `git add .` por causa do harness local.
