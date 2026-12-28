# Entregavel 03 — Competitive Intelligence — Piloto VRTICE — Consultoria Estrategica PEMEE (`vrtice-piloto-2026`)

> O PEMEE e uma sintese metodologica fundamentada em praticas consolidadas, ainda nao declarada como cientificamente validada; sua eficacia integrada sera demonstrada progressivamente por aplicacoes reais, auditorias e resultados comerciais.

> [!CAUTION]
> **RASCUNHO — GATE ESTUDO REPROVADO (FAIL).** Proibido avancar para Modelagem ou publicar recomendacoes finais.

- **Tenant:** `7` | **Categoria:** Consultoria Estrategica B2B | **Gate Estudo:** **FAIL**

### Pendencias Bloqueantes
- Afirmacoes criticas sem revisao humana.

### Alertas Metodologicos
- Netnografia/VoC publica coletada (sem entrevistas primarias): dores e objecoes publicas possuem lastro observacional pseudonimizado, mas disposicao a pagar (WTP) e criterios reais de fechamento permanecem NAO CORROBORADAS sem win/loss real.
- Dados de primeira parte (client_first_party_crm) refletem autodeclaracao interna e nao substituem entrevistas independentes de clientes/nao-clientes.

## Concorrentes Auditados
- **B2B Agency** (https://b2bagency.com.br/) — superficies: `site` | precos: R$ 4 mil; R$ 7 mil; R$ 10 mil; R$ 20 mil
- **Demand Consultoria** (https://demandconsultoria.com.br/) — superficies: `site` | precos: n/d
- **MarkP** (https://www.markp.com.br/) — superficies: `site` | precos: US$ 4; US$ 1
- **Mkt4Sales** (https://www.mkt4sales.com/) — superficies: `site` | precos: n/d
- **MktPass** (https://mktpass.com/) — superficies: `site` | precos: n/d

## Ofertas Observadas
- **Mkt4Sales - Consultoria comercial em estratégia de vendas B2B** (`unknown_result`) — preco: n/d | garantia: n/d
- **Consultoria de Marketing B2B e Geração de Demanda | Demand Consultoria** (`unknown_result`) — preco: n/d | garantia: n/d
- **MktPass — Marketing inteligente para profissionais** (`unknown_result`) — preco: n/d | garantia: n/d
- **B2B Agency | Marketing Digital B2B com foco em resultados** (`unknown_result`) — preco: R$ 4 mil; R$ 7 mil; R$ 10 mil; R$ 20 mil | garantia: n/d
- **MarkP: Marketing e Geração de Leads para o Mercado de TI** (`unknown_result`) — preco: US$ 4; US$ 1 | garantia: n/d

## Criativos, Hooks & CTAs
- [site/web_page] Hook: *Otimize processos e acelere suas vendas* | CTA: *Falar com especialista* (`observed_format`)
- [site/web_page] Hook: *Atraia os clientes certos e transforme marketing em oportunidades.* | CTA: *Agendar Diagnóstico* (`observed_format`)
- [site/web_page] Hook: *MktPass — Educação, tecnologia e marketing para acelerar negócios* | CTA: *n/d* (`observed_format`)
- [site/web_page] Hook: *Agência de Marketing B2B e Industrial : transformamos indústrias em máquinas de vendas* | CTA: *Quero Gerar Mais Vendas B2B* (`observed_format`)
- [site/web_page] Hook: *n/d* | CTA: *Campanha Vantagem em dobro MarkP!* (`observed_format`)

## Claims & Evidencias Auditadas
- **`clm_5a9c6f474b704340`** [corroborated | CRITICA | pendente revisao humana]: Tres concorrentes B2B independentes (Mkt4Sales, Demand Consultoria e B2B Agency) convergem no posicionamento de maquina de vendas / geracao de demanda orientada a ICP e vendas complexas.
  - Origens: `competitor_domain:mkt4sales.com, competitor_domain:b2bagency.com.br, competitor_domain:demandconsultoria.com.br` | Obs: `obs_e544ac7833ad45f3, obs_8fece4b08ca749f6, obs_d5070098eec1471a, obs_951e92d5a2fb4adc`
  - Limitacoes: Retrato apenas de homepages publicas capturadas em 2026; nao comprova taxa de conversao, entrega real ou lucro.
- **`clm_71e925a8de01407e`** [corroborated | padrao | pendente revisao humana]: Nenhum dos 5 concorrentes B2B auditados exibe honorarios ou garantias comerciais publicamente na homepage; todos direcionam para contato consultivo, diagnostico ou WhatsApp.
  - Origens: `competitor_domain:mkt4sales.com, competitor_domain:demandconsultoria.com.br, competitor_domain:mktpass.com, competitor_domain:b2bagency.com.br, competitor_domain:markp.com.br` | Obs: `obs_2e2baf5df5254baf, obs_81d1921973254df4, obs_950643788a6b4090, obs_c74637e634c94f54, obs_48451bfc4cd24b55`
  - Limitacoes: Analise restrita as homepages publicas; propostas fechadas ou paginas internas podem apresentar preco/garantia.
  - *Counterclaim* `ccl_35617b0d02584ee8` (pricing_signal_ambiguity, severidade `medium`, obs `obs_e61258e4db0d40e9`): O extrator automatico capturou 'R$ 4 mil a R$ 20 mil' em b2bagency.com.br e 'US$ 4/US$ 1' em markp.com.br; conferencia manual no snapshot provou que sao, respectivamente, faixa de verba de marketing no formulario de contato e citacao ESG da Universidade de Cornell — nao honorarios de consultoria.
- **`clm_35b17dfc2700475d`** [observed | padrao | pendente revisao humana]: Ha diferenciacao por verticalizacao e empacotamento: MarkP foca exclusivamente em canais/fabricantes de TI desde 2013, enquanto MktPass empacota escola de negocios, consultoria, ecossistema de IA e comunidade.
  - Origens: `competitor_domain:markp.com.br, competitor_domain:mktpass.com` | Obs: `obs_ae82b90790094384, obs_8199ae1287f24080, obs_950643788a6b4090, obs_21494c1ae237469a`
  - Limitacoes: Observado em paginas institucionais unicas de cada player; sem comparacao de ticket, retencao ou satisfacao de clientes.
