# Entregavel 02 — Market Intelligence — Piloto VRTICE — Consultoria Estrategica PEMEE (`vrtice-piloto-2026`)

> O PEMEE e uma sintese metodologica fundamentada em praticas consolidadas, ainda nao declarada como cientificamente validada; sua eficacia integrada sera demonstrada progressivamente por aplicacoes reais, auditorias e resultados comerciais.

> [!CAUTION]
> **RASCUNHO — GATE ESTUDO REPROVADO (FAIL).** Proibido avancar para Modelagem ou publicar recomendacoes finais.

- **Tenant:** `7` | **Categoria:** Consultoria Estrategica B2B | **Gate Estudo:** **FAIL**

### Pendencias Bloqueantes
- Afirmacoes criticas sem revisao humana.

### Alertas Metodologicos
- Netnografia/VoC publica coletada (sem entrevistas primarias): dores e objecoes publicas possuem lastro observacional pseudonimizado, mas disposicao a pagar (WTP) e criterios reais de fechamento permanecem NAO CORROBORADAS sem win/loss real.
- Dados de primeira parte (client_first_party_crm) refletem autodeclaracao interna e nao substituem entrevistas independentes de clientes/nao-clientes.

## Escopo & Populacao
- **Publico-alvo:** Empresarios, fundadores e tomadores de decisao B2B (30-55 anos) de empresas de servicos e negocios especializados no Brasil
- **Geografia:** Brasil
- **Problema:** Estruturar e validar a oferta de consultoria estrategica completa de R$ 10.000 da VRTICE (evolucao do programa anterior de R$ 5.000), transformando realidade de mercado e funis competitivos em sistema comercial executavel para empresas B2B de servicos no Brasil.

## Fontes Institucionais & Mercado (SHA-256)
- `client_first_party_crm` | neon://client_briefings/198 | hash `f38b7d19a5331ad2` | limitacoes: Dados internos autodeclarados do fundador (ClientBriefing #198); ainda sem entrevistas independentes de clientes ou win/loss quantificado.
- `sebrae` | https://agenciasebrae.com.br/dados/operacao-digital-esta-concentrada-em-apenas-uma-pessoa-nos-pequenos-negocios-aponta-pesquisa-inedita/ | hash `a02c3c39812e6ef7` | limitacoes: Recortes metodologicos variam por estudo; conferir data e universo.
- `sebrae` | https://sebraepr.com.br/impulsiona/pesquisa-maturidade-digital-dos-pequenos-negocios-2026/ | hash `a5ced26bc04acd19` | limitacoes: Recortes metodologicos variam por estudo; conferir data e universo.

## Mapa de Codificacao Deterministica
- `competitive_positioning` / `abm_demand_gen`: **5** observacao(oes)
- `competitive_positioning` / `ai_tech_ecosystem`: **4** observacao(oes)
- `competitive_positioning` / `b2b_sales_consulting`: **16** observacao(oes)
- `competitive_positioning` / `competitor_surface_context`: **14** observacao(oes)
- `consumer_pain_and_jtbd` / `agency_burnout_distrust`: **18** observacao(oes)
- `consumer_pain_and_jtbd` / `diy_overload_pain`: **2** observacao(oes)
- `consumer_pain_and_jtbd` / `founder_self_report_baseline`: **6** observacao(oes)
- `consumer_pain_and_jtbd` / `lead_quality_gap`: **3** observacao(oes)
- `consumer_pain_and_jtbd` / `operational_bottleneck`: **2** observacao(oes)
- `consumer_pain_and_jtbd` / `social_voc_signal`: **28** observacao(oes)
- `market_structure` / `channel_concentration`: **1** observacao(oes)
- `market_structure` / `contextual_evidence`: **2** observacao(oes)
- `market_structure` / `macro_smb_digital_maturity`: **14** observacao(oes)
- `market_structure` / `solo_digital_operation`: **3** observacao(oes)
- `pricing_and_offer` / `diagnostic_cta_funnel`: **4** observacao(oes)
- `pricing_and_offer` / `explicit_price_mention`: **8** observacao(oes)
- `pricing_and_offer` / `guarantee_signal`: **1** observacao(oes)
- `pricing_and_offer` / `pricing_objection_signal`: **7** observacao(oes)

## Claims & Evidencias Auditadas
- **`clm_b978054c6fcc4d3c`** [observed | CRITICA | pendente revisao humana]: No estudo Radar Mercado Digital 2026 (Sebrae/E-Commerce Brasil, n=3.081), 59,2% dos pequenos negocios operam o digital com 1 unica pessoa (76,2% MEI, 42,2% ME, 28,9% EPP) e 78,8% atuam em apenas 1 ou 2 canais.
  - Origens: `institutional:sebrae` | Obs: `obs_5cde6c760f4f4c4f, obs_ce89a568bc0948c2, obs_5b086b92a73d4af2, obs_274b5cf7851f4ef4`
  - Limitacoes: Fonte institucional unica (Sebrae); recorte inclui MEI/e-commerce, nao devendo ser extrapolado diretamente para empresas B2B de vendas complexas.
  - *Counterclaim* `ccl_367444ced27f4af3` (population_scope_mismatch, severidade `high`, obs `obs_e544ac7833ad45f3`): Estudo Sebrae retrata majoritariamente MEI/ME/EPP no e-commerce (76,2% MEI solo), enquanto concorrentes B2B como Mkt4Sales e B2B Agency focam vendas complexas com equipe comercial; nao misturar universos na projecao de demanda.
- **`clm_3a89737bbb6e4757`** [corroborated | CRITICA | pendente revisao humana]: O gargalo central apontado tanto em dados institucionais (Sebrae) quanto no discurso de consultorias B2B independentes (Mkt4Sales, Demand Consultoria, B2B Agency) e converter esforco digital em operacao e pipeline de vendas, nao apenas ter presenca online.
  - Origens: `institutional:sebrae, competitor_domain:demandconsultoria.com.br, competitor_domain:mkt4sales.com, competitor_domain:b2bagency.com.br` | Obs: `obs_5cde6c760f4f4c4f, obs_71fbdf2080b84af2, obs_e544ac7833ad45f3, obs_d5070098eec1471a`
  - Limitacoes: Corrobora existencia do problema enquadrado por instituicao + oferta de mercado, mas nao prova disposicao a pagar nem eficacia dos concorrentes.
