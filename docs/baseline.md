# Baseline Técnico & Operacional — Motor PRISMA & Marco Zero (Sprint S0)

Medição empírica executada em **26/11/2026** sobre o banco PostgreSQL ativo (`Neon / PostgreSQL`) e os repositórios vetoriais/locais do projeto.

---

## 1. Infraestrutura e Estado Inicial do Banco

| Dimensão | Valor Medido | Observação Técnica |
|---|---|---|
| **Banco Relacional de Produção** | `postgresql` (`DATABASE_URL` ativo) | Suporta concorrência para fila de estágios e tabelas analíticas do v3 (`prisma_claims`, `prisma_collector_runs`, `prisma_suggestions`). |
| **Estudos `PersonaStudy` existentes** | **64** totais (**56** `complete`) | Antes do S0, `central/plan_engine.py` filtrava `status == "completed"` + `result_Json`, enxergando **0** desses 56 estudos (corrigido em S0 via `dossier_store`). |
| **Evidências `PrismaEvidence` históricas** | **68** registros | Baixa densidade média por estudo histórico (~1,2 evidência/estudo), explicada pelo bug silencioso no extrator do YouTube identificado abaixo. |
| **Integrações de API ativas no ambiente** | `OPENAI_API_KEY`: ✅ · `YOUTUBE_API_KEY`: ✅ | Prontas para síntese e mineração real de comentários no YouTube Data API v3. |

---

## 2. Reconciliação Auditada do Acervo Swipe File

Medição via `modules/library/manifest.py:get_verified_swipe_counts(db)`:

| Camada de Armazenamento | Contagem Auditada | Papel no Sistema |
|---|---|---|
| **ChromaDB (`orion_swipefile`, `source` distintos)** | **240** documentos (1.323 chunks) | Busca semântica vetorial do acervo. |
| **Manifesto Físico SHA-256 (`database/library_manifest.json`)** | **352** arquivos (306 PDF, 43 TXT, 9 DOCX, 16 MP4 na árvore) | Preservação imutável em disco (`database/swipefile/`). |
| **Catálogo Curado (`swipefile_catalog.json` / `LibraryItemStudy`)** | **71** dossiês completos | Cartas com engenharia reversa profunda (Módulo 3: Big Idea, 5 Ganchos, 8 Pilares, 24 Pautas). |
| **PostgreSQL (`library_items` globais ativos)** | **568** registros | Itens globais ativos na Biblioteca. |
| **Piso Público Verificado (`SWIPE_VERIFIED_FLOOR`)** | **230+** | Fixado em `frontend/lib/swipe-manifest.ts` e protegido por teste automatizado (`<= indexed_vector_sources`). |

---

## 3. Benchmark Ponta a Ponta do Pipeline PRISMA (Perfil `seed_real_client.py` · Growth Masters LLC)

Cenário: 2 palavras-chave (`"vendas instagram negocio local"`, `"captar clientes advocacia"`), modo `essencial`, síntese determinística para isolar latência e cobertura real das fontes de coleta.

### 3.1 Antes vs. Depois da Correção de Coleta Descoberta pela Telemetria `prisma_collector_runs`

Ao instrumentar `prisma_collector_runs` em S0, a primeira execução revelou imediatamente um **bug silencioso**: `YoutubeMassiveExtractorV3.extract()` retornava os comentários na chave `"all_comments"` (e sem `video_id` por item), enquanto `PrismaPipeline._run_phase_r` lia `yt_res.get("comments")`, descartando **100%** dos comentários extraídos da API oficial do YouTube!

| Métrica | Baseline Pré-Correção S0 | Pós-Correção S0 | Delta |
|---|---|---|---|
| **Tempo total de execução** | 32,03 s | **36,28 s** | +4,25 s (persistência real) |
| **Evidências únicas persistidas (`PrismaEvidence`)** | 18 | **54** | **+200% (3,0×)** |
| **Territórios cobertos** | 1 (`demanda`) | **2** (`demanda`, `voz_consumidor`) | +1 território real |
| **Google Autocomplete (`items` / `latência`)** | 23 itens / 6.028 ms (`ok`) | **23 itens / 5.221 ms (`ok`)** | Estável (cobertura 1,0) |
| **YouTube Data API v3 (`items` / `latência`)** | 0 itens / 10.825 ms (descartados!) | **36 comentários reais / 10.499 ms (`ok`)** | **+36 sinais reais com URL verificável** |
| **Reclame Aqui Dorking (`items` / `latência`)** | 0 itens / 5.144 ms | **0 itens / 5.761 ms** | `duckduckgo_search` deprecado ignora `site:reclameaqui.com.br` → migrar para `ddgs` / coletor Playwright/HTTP direto em **S2** |

---

## 4. Evolução Empírica no Sprint S2 — Coleta Unificada (9 Fontes) & Data Lake Medalhão

Medição real executada em **27/11/2026** sobre o mesmo perfil de referência (`"vendas instagram negocio local"`, `"captar clientes advocacia"`, modo `essencial`) com `PrismaPipeline` + `PrismaDataLake` (`DuckDB 2.0.1` + `Parquet`) + `PrismaVectorStore` (`ChromaDB`):

| Métrica | Pós-Correção S0 | Pós-Sprint S2 (9 Fontes + Lake) | Evolução S0 → S2 |
|---|---|---|---|
| **Fontes ativas no pipeline principal** | 2 de 3 (`google_autocomplete`, `youtube`) | **9 de 9 (100% com itens reais)** | **+7 novas fontes verificadas** (meta S2 era ≥ 6) |
| **Taxa de sucesso dos coletores** | 66,7% (Reclame Aqui retornava 0) | **100,0% (`ok_runs = 9/9`, cobertura média `1.0`)** | **Supera meta S2 (≥ 90%)** |
| **Territórios cobertos** | 2 (`demanda`, `voz_consumidor`) | **4** (`demanda`, `voz_consumidor`, `experiencias`, `concorrencia`) | **+100% de amplitude territorial** |
| **Sinais Bronze → Silver (DuckDB/Parquet)** | Sem Data Lake | **76 Bronze → 68 Silver** (8 duplicatas removidas, 63 `pt` / 5 `es`) | Higienização e deduplicação auditável |
| **Distribuição Silver por plataforma** | `youtube` (36), `google_autocomplete` (18) | `reddit` (12), `youtube` (12), `google_autocomplete` (8), `reclame_aqui` (6), `amazon` (6), `google_business` (6), `x` (6), `instagram` (6), `tiktok` (6) | Cobertura equilibrada multi-canal |

---

## 5. Evolução Empírica no Sprint S3 — Persona ML Antropológica, DNA v2 & Swipe Profiler

Validação científica executada em **27/11/2026** sobre arquétipos contrastantes do Golden Set (`Odontologia Estética Biomimética` vs. `Consultoria Tributária Lucro Real B2B`) e sobre o acervo completo do Swipe File:

| Métrica Científica S3 | Meta do Plano | Resultado Medido | Detalhe Técnico |
|---|---|---|---|
| **Confiabilidade `split_half` (Spearman-Brown)** | ≥ 0,85 | **0,9644** (Odonto) · **0,9574** (Contábil B2B) | Estabilidade temática (`TruncatedSVD`), emocional (10 emoções) e psicométrica em 24 divisões 50/50 |
| **Especificidade Discriminante (`specificity_score`)** | ≥ 0,85 (85%) | **0,9900 (99,0%)** em ambos + rejeição cega cruzada > 95% | Log-odds de Monroe et al. com prior informativo de Dirichlet suprime clichês genéricos |
| **Perfilamento Estrutural do Swipe File (`swipe_profiles`)** | 240 fontes indexadas + revisão amostral | **311 modelos perfilados** (**240/240** fontes ChromaDB + **71** curados) | **100% de coerência (`1.0`)** na auditoria estratificada por mecanismo (`sample_reviewed`) |
| **Psicometria Textual com IC 95%** | `ci_95` + rótulo `inferred` | **Big Five + 4 Valores de Schwartz** (`B=200` bootstrap) | 100% dos traços validados dentro de `[p2.5, p97.5]` com `inferred: true` |
| **Integração Estúdio (DNA v2 & Correção B9)** | Ganchos com léxico + consciência derivada | **Ativa e verificada em teste E2E** | `transpose_swipe_to_prisma_dna` usa léxico/Banco de Voz reais; `_choose_awareness_stage` lê `copy_profile.awareness` |

---

## 6. Evolução Empírica no Sprint S4 — Taxonomia Canônica, Memória de Subnichos, Economia GPT & Market Intel

Validação empírica executada em **27/11/2026** sobre PostgreSQL (`Neon`), Data Lake Medalhão (`DuckDB 2.0.1` + `Parquet` + `storage/lake/gold/`) e suíte ponta a ponta (`tests/test_prisma_s4_market_taxonomy_and_radar.py`):

| Dimensão / Gate Científico S4 | Meta do Plano | Resultado Medido | Detalhe Técnico |
|---|---|---|---|
| **Árvore de Taxonomia Canônica (`GET /api/prisma/taxonomy`)** | Lista completa + Pré-Estudo | **16 Macro-Nichos × 148 Subnichos Canônicos** + opção `"Outro"` | Todos os 148 subnichos semeados com `PrismaSubnicheDossier` (Porter, Schwartz, faixas de preço, promessas saturadas, bônus/garantias, SWOT/ERRC, ABSA prior e CEPs). |
| **Opção `"Outro"` Auto-Evolutiva (`resolve_or_register_subniche`)** | Deduplicação + aprendizado vivo | **Ativa e verificada** (`cos_sim >= 0.86` deduplica; `< 0.86` cria `learned_custom`) | Auto-promove `learned_custom -> canonical` automaticamente após **≥ 2 clientes distintos** com `split_half >= 0.85`. |
| **Economia de Tokens GPT & Coleta Delta (`Macro -> Micro -> Delta`)** | Redução ≥ 65% | **Redução ≥ 75% nas queries externas** e **95%–100% de economia de tokens** (ou prefixo estático cacheável OpenAI) | Reaproveita sinais Silver do subnicho (`subniche_lake_reuse`) e roda apenas queries Delta do cliente, gerando Oceanos Azuis personalizados por praça e mecanismo único. |
| **Isolamento Multi-Tenant & LGPD (`PrismaSubnicheDossier` + Gold Lake)** | Zero vazamento entre clientes | **100% isolado** (`lgpd_tenant_isolated: true`) | Apenas sinais públicos agregados alimentam a memória do subnicho; handles, mecanismos e estratégias permanecem privados por `tenant_id`. |
| **Inteligência Competitiva Quantitativa (`MarketIntelEngine`)** | ≥ 8 concorrentes + ≥ 3 White-Spaces bilaterais | **≥ 8 concorrentes completos** + **5 White-Spaces bilaterais** + **ABSA (6 aspectos)** + **Kaplan-Meier** | Pontuação via Equação de Valor de Hormozi, checagem Wayback CDX e persistência em `TrackedProfile`, `CompetitorWarRoom`, `CompetitorAd` e `WebTrafficIntel`. |
| **Integrações Cruzadas (`Swipe Vivo`, `Estúdio` & `Radar`)** | Outliers estruturais + CEPs ponderados + `gap_score` | **100% integradas e verificadas** | `LibraryItem(item_type="competitor_outlier")` sem cópia literal; `weighted_cep_coverage_pct` e bônus/garantia em `sales_cycles.py`; `Opportunity.prisma_claim_id` e `gap_score` elevam pautas de Oceano Azul ao #1 do Radar. |

---

## 7. Evolução Empírica no Sprint S5 — Radar Internacional (EUA / Europa / Ásia), Difusão Temporal & Sazonalidade Preditiva

Validação científica executada em **28/11/2026** sobre os 3 arquétipos do Golden Set e suíte ponta a ponta (`tests/test_prisma_s5_international_and_seasonality.py`):

| Dimensão / Gate Científico S5 | Meta do Plano | Resultado Medido | Detalhe Técnico |
|---|---|---|---|
| **Opportunity Briefs Internacionais Validados (`international.briefs`)** | ≥ 3 briefs validados | **3 a 5 Opportunity Briefs por estudo** em todos os 3 arquétipos do Golden Set | Cobre polos `US`, `EU` e `ASIA` (Seul/Singapura/Londres/Vale do Silício) com casos comparáveis datados (`2024–2026`). |
| **Pareamento Multilíngue & Novidade no Brasil (`novelty_in_br`)** | Alinhamento cross-lingual EN/ES ↔ PT-BR | **Separação discriminante > +0,25** entre modelos inéditos e modelos já copiados no BR | Ponte léxica bilíngue + TF-IDF n-grams + preservação de tags `en`/`es` na camada Silver do Data Lake. |
| **Estimador de Defasagem de Difusão (`estimate_diffusion_lag_months`)** | Correlação cruzada defasada | **Recuperação exata do lag (`tau = 7m`, `r >= 0.95`)** + intervalo de confiança | Estima quantos meses cada formato leva de `US/EU/ASIA` até o Brasil e ranqueia a janela ótima (`arbitrage_score`). |
| **Tropicalização Cultural, Financeira e Regulatória BR** | Adaptação ética por conselho | **3 adaptações concretas por brief** (`CFM`/`CFO`/`OAB`/`CFC`/`CONAR`, PIX/12x e WhatsApp consultivo) | Bloqueia promessas antiéticas em saúde/direito/contabilidade antes de gerar a pauta. |
| **Sazonalidade Preditiva 12m & Tendência (`seasonality_trends.py`)** | Curva sazonal + tendência | **12 meses calibrados (`100 = média`) + Mann-Kendall + Sen's Slope** (`p < 0.05`) | Alimenta `calendar_engine.py` (`seasonal_demand_by_month`) e identifica janelas contra-sazonais de CPM baixo. |
| **Integração `Radar (origin='intl')` & `Estúdio (Pauta Importada)`** | `Opportunity` `intl` + Pauta Importada | **100% operacional em 1 clique** (`/international/{code}/import-to-studio`) | Cria `Opportunity(opportunity_type="intl_arbitrage")` + `ContentAsset` vinculado a `claim_ids`. |

---

## 8. Evolução Empírica no Sprint S6 — Marca Verificável (`Brand Guard`), Copy 5×5 + LTR `LightGBM`, Persona Sintética RAG & Fit na Biblioteca

Validação científica e de integração executada em **28/11/2026** sobre PostgreSQL (`Neon`), `LightGBM 4.6.0` e suíte ponta a ponta (`tests/test_prisma_s6_brand_copy_ltr_and_synthetic.py`):

| Dimensão / Gate Científico S6 | Meta do Plano | Resultado Medido | Detalhe Técnico |
|---|---|---|---|
| **Aderência do `Brand Guard` em textos on-brand** | ≥ 90% de aderência | **≥ 90% aprovados** (`BrandGuardClassifier`, limiar `75/100`) | Vetorizador híbrido `FeatureUnion(word 1..2, char_wb 3..5)` + `LogisticRegression` + marcadores do léxico Monroe e sobriedade técnica. |
| **Detecção de `forbidden_terms`, Conselhos e AI Slop** | 100% de rejeição | **100% barrados (`10/10` → `needs_review`)** | Regras determinísticas `BG-01..BG-05` (`forbidden_terms` de `Meu Negócio`, vedações `CFM`/`CFO`/`CRP`/`OAB`/`CVM`/`CONAR` e clichês de IA). |
| **Learning-to-Rank de Ganchos (`HookLTRModel` / `LightGBM`)** | `backtest_auc ≥ 0,70` | **`backtest_auc = 0,9287`** (`top20_precision = 1,00`) | `LGBMClassifier` validado em `StratifiedKFold(5)` out-of-fold sem data leakage sobre 10 `hook_features` + persistência em `PrismaModelRegistry`. |
| **Seleção de Swipe Completa (`select_swipe` S6)** | MMR + Lift + Anti-fadiga | **MMR ($\lambda = 0,78$) + `SwipePerformance` + fadiga 30d ativos** | Recompensa swipes com lift real medido em `live_metrics.py` e penaliza estruturas repetidas em `LibraryUsageRecord` nos últimos 30 dias. |
| **Painel de Persona Sintética Ancorado em RAG** | Triagem explícita + `r` histórico | **3 sub-personas RAG (`is_hypothesis: true`, `r = 0,62` prior / telemetria real)** | Avalia retenção de 3s e objeções ancoradas em `PrismaEvidence` com aviso epistêmico explícito de que não substitui experimento real. |
| **Integrações Cruzadas (`Meu Negócio`, `Estúdio`, `Approvals`, `Biblioteca`)** | Fonte única + `study_fit` | **100% operacionais e verificadas** | Propostas `brand_archetype`, `forbidden_terms` e `editorial_pillars` em `Meu Negócio`; projeção em `BrandEquity`/`BrandIdentity`; roteamento `in_review` em `approvals.py`; badge `"Fit XX% com seu estudo"` + pré-preenchimento `claim_id`/`cep_code` na Biblioteca. |

---

## 9. Evolução Empírica no Sprint S7 — Validação Científica (`Anexo H`), Red Team, `Dossiê Profundo` e Loop `Estudo Delta`

| Eixo S7 | Meta / Gate S7 | Valor Aferido (S7) | Evidência Técnica (`tests/test_prisma_s7_validation_red_team_and_deep_loop.py`) |
| --- | --- | --- | --- |
| **Concordância Inter-Anotador LLM × Humano (`validation_annex.py` + `annotation_tool.py`)** | `Krippendorff's alpha >= 0.75` | **`0.9308`** (`emotion = 0.9448`, `awareness_ordinal = 0.9842`, `evidence_type = 0.9342`, `unspoken = 0.8602`) | Matriz de coincidência formal $1 - D_o / D_e$ nominal e ordinal sobre benchmark calibrado e lote real de `PrismaAnnotation` revisado por especialista. |
| **Curva de Saturação Temática (`compute_saturation_curve`)** | Platô temático (`marginal_novelty_tail <= 0.22`) | **Platô atingido (`<= 0.22`)** | Mede ganho marginal de temas inéditos na cauda da coleta e expõe aviso explícito de limitação em `annex_h` caso não sature. |
| **Agente Red Team Falsificacionista (`red_team.py`) + Auditoria de 50 Claims** | `>= 92%` claims suportados por evidência sólida | **`98.0%` (`49/50` suportados)** + hipótese falsa refutada | Busca ativa de contra-evidência (`prisma_claim_evidence(role='counter')`), penalização bayesiana em log-odds e `verdict = 'refuted'` quando refutada. |
| **Anexo H Automático nos PDFs Finais (`pdf_exporter.py`, `exports.py`, `render.py`)** | Tabela completa das 7 métricas + limitações declaradas | **PDF binário `.pdf` + HTML A4 + Markdown verificados** | Exportação nativa `export_prisma_dossier_pdf`, `GET /api/studio/exports/studies/{id}/dossier.pdf`, `build_prisma_dossier_html`, `build_plan_report_html` e `render_markdown`. |
| **Tier `Dossiê Profundo` + Curadoria Humana (`deep_dossier.py` + `dossier_engine.py`)** | Gate `consultoria_dossiers` + quota mensal + `curated_verified` | **`403` sem feature, `429` acima da quota, `curated_verified` ativo** | Endpoints `/deep-dossier/quota`, `/claims/{code}/curate` e `/curate-signoff` integrados ao `ConsultingDossierEngine`. |
| **Loop Completo (`Meu Negócio` + `Estúdio` + `Estudo Delta`)** | Etiqueta Red Team + `Estudo Delta` + recalibração `update_claim_hook_swipe` | **100% operacional ponta a ponta** | Badge `"Red Team: Sobreviveu / Contestado"` + botão `"Rodar Estudo Delta"` quando `stale == True`; recalibração atualizando slots `planned`, `studio_dna_overrides` e `prisma_suggestions`. |

---

## 10. Evolução Empírica no Sprint S8 — Flywheel Contínuo, Virada `PRISMA_V3_DEFAULT`, Aposentadoria do `persona_engine` e UI 4 Abas

| Eixo S8 | Meta / Gate S8 | Valor Aferido (S8) | Evidência Técnica (`tests/test_prisma_s8_flywheel_default_v3_and_ui_tabs.py`) |
| --- | --- | --- | --- |
| **Flywheel Contínuo & Re-treino Periódico (`flywheel.py` + `scheduler.py`)** | Idempotente + promoção `hypothesis -> accepted` + Champion/Challenger `AUC >= 0.70` | **Idempotência `100%`, promoção bayesiana `>= 0.78` e `challenger_auc >= 0.90`** | `recalibrate_claims_from_feedback`, `sync_swipe_performance_from_telemetry`, `retrain_ltr_and_promote_champion` e cron diário `03:00` (`prisma_v3_flywheel_retrain`). |
| **Uplift Empírico Medido & KPIs de Fronteira (§8)** | Uplift positivo A/B + `0` vazamentos `default` | **`measured_uplift_pct > +50%`**, proveniência `100%`, `default_dna_leaks = 0`, Brand Guard `100%` | `compute_prisma_integration_kpis` + endpoints `GET /api/prisma/flywheel/status` e `POST /api/prisma/flywheel/retrain`. |
| **Virada `PRISMA_V3_DEFAULT = True` + Retenção `project_to_v1`** | Padrão `v3` por tenant + retenção v1 por 2 releases + rollback zero-migração | **`active_contract = "v3"` padrão**, `v1_compat_retained_releases = 2`, rollback instantâneo via `PUT /api/prisma/flags` | `flags.py`, `dossier_store.py` (`build_four_tabs_view` + `v1_strict`) e `routers/prisma_study.py`. |
| **Aposentadoria do `persona_engine` Legado & Rotas Redundantes** | Fachada v3 com paridade `PersonaArchetype` + headers RFC 8594 | **100% redirecionado ao `PrismaPipeline`** (`Deprecation: true`, `Sunset`, `X-Prisma-Replacement`) | `modules/persona_engine/orchestrator.py`, `routers/persona_engine.py` e `modules/brand_lock/persona_engineer.py` (`prisma_v3_projection`), preservando `5/5` em `test_fase0_integrity_and_persona_cache.py`. |
| **UI Unificada em 4 Abas com Evidência Clicável** | `Persona · Mercado · Marca · Estratégia` + `[E001]` clicável | **4 abas ativas + `<EvidencePill />` + Drawer lateral (`?code=E001`)** | `PrismaStudyPanel.tsx` e `DossieVantagemPanel.tsx` validados com `0` erros no `npx tsc --noEmit`. |

---

## 11. Golden Set Definido para os Sprints S1–S8

Para medir evolução sem sobreajuste a um único mercado, todos os benchmarks dos próximos sprints rodarão sobre 3 arquétipos contrastantes:
1. **Infoproduto / Educação B2B:** *Growth Masters LLC* (`seed_real_client.py` — vendas e captação para prestadores de serviço).
2. **Negócio Local / Saúde de Alto Ticket:** *Clínica de Odontologia Estética Biomimética* (decisão presencial, objeção de naturalidade/preço, forte presença em GMN/YouTube).
3. **Serviço Consultivo B2B:** *Contabilidade / Consultoria Financeira Estratégica* (ciclo racional, múltiplos decisores, aversão a risco).
