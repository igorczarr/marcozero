# Memoria de Curto Prazo (Fluxo Imediato)
<!-- Teto rigoroso: 40 linhas | Sobrescreva a cada handoff -->

## Foco Atual
- **PEMEE Etapa 3.1 (Netnografia Etica & VoC Social — Opcoes A + B) concluida e verificada** em `vrtice-piloto-2026` no Neon (`fase21_pemee_study_engine_core (head)`). Rascunhos `01–03` atualizados com **28 observacoes VoC reais pseudonimizadas** (YouTube `18`, X `10`).

## Feito Nesta Sessao
- Adicionadas 4 fontes no `source_catalog.py` (`youtube_public_voc`, `public_reviews_voc`, `x_social_licensed`, `instagram_social_licensed`), mantendo `reddit_data_api` como `BLOCKED_COMMERCIAL`.
- Criados `modules/pemee/voc_collectors.py` (294L, zero bare `except: pass`, pseudonimizacao SHA-256 + scrubbing PII) e `modules/pemee/voc_service.py` (251L, SHA-256 idempotente).
- Atualizados `study_coder.py` (138L, 1 origem por plataforma + 3 regras VoC), `study_audit.py` (245L, warning WTP + secao *Voz do Mercado & Netnografia*), `study_cli.py` (211L, 4 subcomandos `collect-*-voc`/`collect-reviews-url`) e `__init__.py` (182L).
- Criado `tests/test_pemee_voc_netnography.py` (corrigido `_get_apify_client` para nao recarregar `.env` quando `apify_token=""`).
- Coleta real em `vrtice-piloto-2026` (`tenant_id=7`): **YouTube** (`YOUTUBE_API_KEY`, 18 obs / 5 videos) + **X** (`APIFY_TOKEN` via `apidojo/tweet-scraper`, 10 obs, cap Free 10 itens/run).
- Curadas 2 novas claims (`clm_3b118c0223004439` `corroborated`/`critical` por X + YouTube + Demand Consultoria; `clm_ce9aea8878874ab1` `observed`) e 2 counterclaims (`voc_audience_bias`, `bilateral_blame_nuance`).
- Gates reavaliados (`Gate Pesquisa = PASS`, `Gate Estudo = FAIL` intencional apenas em `critical_claims_human_reviewed=false`) e relatorios em `docs/pemee/` regenerados e varridos (0 PII, 0 segredos, 0 termo legado/`dossie`).

## Status de Verificacao
- Ruff: `All checks passed!`
- `agy-audit --changed --strict`: `ERRORS=0 | WARNS=0 [PASS]`.
- Pytest (5 suites PEMEE/PRISMA): `24 passed`.
- `vrtice-piloto-2026`: 23 fontes, 23 snapshots, 69 obs (28 VoC), 138 codigos, 9 claims (4 `corroborated`, 6 `critical`, 0 `human_reviewed`), 5 counterclaims.

## Proximo Passo Atomico
1. Voce revisar `docs/pemee/piloto_vrtice/01–03*.md` e aprovar/ajustar as **6 claims criticas** via `review-claim`.
2. Se desejar, coletar `collect-instagram-voc` (ex.: perfis B2B publicos) e/ou filtrar spam/promo na amostra YouTube antes da Etapa 4 (Modelagem — Passo 03).
3. Publicar `74084b5` + commit desta Etapa 3.1 em `origin/main` quando quiser.
